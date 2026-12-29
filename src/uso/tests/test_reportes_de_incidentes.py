"""US-13: Revisar reportes de incidentes (Administrador).

El listado (`incidencias_checkout_admin`) y el reporte (`detalle_incidencias_admin`)
existen. Los filtros (AC4), la sanción desde el reporte (AC5) y la sanción derivada
(AC7) todavía no: esos casos terminan en `pytest.skip("Pendiente de implementación")`
al empezar la Ejecución, y el código que sigue al `skip` ya está escrito.

Contrato provisional que leen las ayudas de esos casos. Quien implemente la parte que
falta lo cumple o cambia estas ayudas, no lo que esperan los casos (ADR-G-14):

- el listado recibe los filtros por GET: `fecha` (aaaa-mm-dd), `area` y `usuario` (ids);
- el reporte tiene un `<form class="aplicar">` que se envía a su misma dirección, con
  los campos del detalle de Sanciones (US-12): `accion`, `motivo`, `inicio` y `termino`;
- los errores del formulario van en `<p class="error">`;
- el reporte indica su sanción derivada en un elemento con `data-campo="sancion"`, que
  dice «No derivó en una sanción» si no la tiene.
"""

import io
import json
import re
import shutil
from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from types import SimpleNamespace
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from utiles_pruebas import cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, url

pytestmark = [pytest.mark.django_db, pytest.mark.us13]

# Los modelos y los servicios se importan dentro de las funciones: la herramienta
# QA colecciona este archivo en commits de `main` anteriores a ellos (qa-1, 8.5).

HOY = date(2027, 3, 10)  # miércoles
LUNES = date(2027, 3, 8)
MARTES = date(2027, 3, 9)
HORAS = (time(8, 10), time(9, 40), time(11, 10), time(14, 10), time(15, 40), time(17, 10))

MICROFONO = "¿El micrófono funciona?"
TRIPODE = "¿El trípode está completo?"
ORDEN = "¿La sala quedó ordenada?"
NO_ENCIENDE = "El micrófono no enciende"


# ---------------------------------------------------------------------------
# Ayudas de US-13: datos
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _entorno(settings, tmp_path):
    """Las fotos van a una carpeta temporal, y un reloj que quedó fijado porque el
    Setup falló no pasa a otro test."""
    settings.MEDIA_ROOT = str(tmp_path)
    yield
    mock.patch.stopall()


def _reloj(dia=HOY, hora=time(15, 0)):
    """Fija la hora del servidor (America/Santiago) hasta `stop()`."""
    momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
    reloj = mock.patch("django.utils.timezone.now", return_value=momento)
    reloj.start()
    return reloj


def _avanzar(reloj, dia, hora=time(15, 0)):
    reloj.stop()
    return _reloj(dia, hora)


def _persona(correo, nombre, apellido, areas=(), roles=("SOLICITANTE",)):
    """Cuenta con los roles `roles` (nombres de los atributos de `Rol`)."""
    from personas.models import Rol

    return crear_usuario(correo, roles=[getattr(Rol, r) for r in roles], areas=areas,
                         nombre=nombre, apellido=apellido)


def _ana(*areas):
    return _persona("ana@uach.cl", "Ana", "Rojas", areas)


def _bruno(*areas):
    return _persona("bruno@uach.cl", "Bruno", "Díaz", areas)


def _pablo():
    return _persona("pablo@uach.cl", "Pablo", "Muñoz", roles=("APOYO",))


def _validadora():
    return _persona("valeria@uach.cl", "Valeria", "Pino", roles=("VALIDADOR",))


def _administrador():
    return _persona("oficina@uach.cl", "Oscar", "Oficina", roles=("ADMINISTRADOR",))


def _superusuario():
    """Superusuario con el rol de administrador."""
    from django.contrib.auth.models import Group

    from personas.models import Rol, Usuario

    usuario = Usuario.objects.create_superuser("soporte@uach.cl", "ClaveValida123", first_name="Sara",
                                               last_name="Soporte")
    usuario.groups.add(Group.objects.get_or_create(name=Rol.ADMINISTRADOR)[0])
    return usuario


def _reserva(solicitante, area, fecha, *horas):
    """Una reserva aceptada y confirmada, con los bloques de la jornada de esas horas
    (el de las 08:10 si no se dice). Los bloques se agregan con `bulk_create`, sin las
    reglas del modelo, para poder fijar reservas en fechas pasadas (como US-12)."""
    from agenda.models import Bloque
    from solicitudes.models import Solicitud, SolicitudBloque
    from utiles_pruebas import jornada_semanal

    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=fecha, motivo="Grabación")
    SolicitudBloque.objects.bulk_create([
        SolicitudBloque(solicitud=solicitud, bloque=Bloque.objects.get(
            activo=True, dia=fecha.weekday(), inicio=hora, **jornada_semanal(Bloque)))
        for hora in horas or HORAS[:1]
    ])
    Solicitud.objects.filter(pk=solicitud.pk).update(
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
        resuelta_en=timezone.now(),
    )
    solicitud.refresh_from_db()
    return solicitud


def _imagen(ancho=8, alto=8, formato="PNG"):
    from PIL import Image

    datos = io.BytesIO()
    Image.new("RGB", (ancho, alto), (200, 120, 40)).save(datos, format=formato)
    return SimpleUploadedFile(f"foto.{formato.lower()}", datos.getvalue(), content_type=f"image/{formato.lower()}")


def _no(pregunta=MICROFONO, observacion=NO_ENCIENDE, foto=None):
    """Una pregunta respondida «No», con su observación y su foto."""
    return pregunta, False, observacion, foto


def _si(pregunta=ORDEN):
    return pregunta, True, "", None


def _secciones(*preguntas):
    """Un listado de check-out con la sección «Equipamiento» y esas preguntas. El
    identificador de cada una es su posición."""
    return [{"id": "equipamiento", "titulo": "Equipamiento", "preguntas": [
        {"id": f"p{i}", "texto": texto} for i, texto in enumerate(preguntas)]}]


def _checkout(ticket, *respuestas, apoyo=None, final=None):
    """El check-out de un bloque (o del primero de una reserva), guardado con el
    servicio de US-20. Sin `respuestas`, un incidente con el micrófono."""
    from uso.checkout.services import guardar_reporte

    if hasattr(ticket, "solicitudes_bloques"):
        ticket = ticket.solicitudes_bloques.first()
    respuestas = respuestas or (_no(),)
    listado = SimpleNamespace(revision=1, secciones=_secciones(*[r[0] for r in respuestas]))
    datos = {"hora_salida": time(9, 40), "observaciones": "La sala quedó revisada.",
             "foto_final": final or _imagen(), "recomendaciones": ""}
    for i, (_, cumple, observacion, foto) in enumerate(respuestas):
        datos[f"respuesta_p{i}"] = "si" if cumple else "no"
        if not cumple:
            datos[f"observacion_p{i}"] = observacion
            datos[f"foto_p{i}"] = foto or _imagen()
    return guardar_reporte(ticket, listado, datos, apoyo)


def _inasistencia(reserva):
    from uso.checkout.services import guardar_reporte

    listado = SimpleNamespace(revision=1, secciones=_secciones(MICROFONO))
    return guardar_reporte(reserva.solicitudes_bloques.first(), listado, {}, None, asistio=False)


def _sancionar(usuario, inicio, termino, motivo):
    from personas.services import aplicar

    return aplicar(usuario, motivo, None, inicio=inicio, termino=termino)


def _sanciones(usuario):
    from personas.models import Sancion

    return list(Sancion.objects.filter(usuario=usuario).order_by("id"))


def _limpiar(usuarios, areas):
    """Borra los check-outs de las reservas de prueba, que las protegen, y luego lo demás."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=[u for u in usuarios if u]).delete()
    eliminar(usuarios=usuarios, areas=areas)


def _borrar_archivos(carpeta):
    """Vacía la carpeta temporal de las fotos."""
    shutil.rmtree(carpeta, ignore_errors=True)


# ---------------------------------------------------------------------------
# Ayudas de US-13: el listado y el reporte
# ---------------------------------------------------------------------------

def _listado(**filtros):
    return url("incidencias_checkout_admin", **filtros)


def _reporte(registro):
    return url("detalle_incidencias_admin", registro.pk)


def _reportes(respuesta):
    """Los ids de los reportes de una página del listado, uno por fila y en orden."""
    ids = []
    for tr in dom(respuesta).buscar("tr"):
        enlaces = [re.search(r"/configuracion/checkout/incidencias/(\d+)/$", a.attrs.get("href", ""))
                   for a in tr.buscar("a")]
        ids.extend(int(e.group(1)) for e in enlaces if e is not None)
    return ids


def _paginas_siguientes(client, respuesta):
    """Las respuestas de cada página «Siguiente» del listado, hasta la última."""
    respuestas = []
    while len(respuestas) < 20:
        siguiente = next((a for a in dom(respuesta).buscar("a") if a.texto == "Siguiente"), None)
        if siguiente is None:
            break
        respuesta = client.get(_listado() + siguiente.attrs["href"])
        respuestas.append(respuesta)
    return respuestas


def _texto(respuesta):
    """El texto visible del contenido principal."""
    principal = dom(respuesta).primero("main")
    return principal.texto if principal is not None else ""


def _incidentes(respuesta):
    """Los incidentes del reporte: pregunta -> su sección del documento."""
    return {s.primero("h3").texto: s for s in dom(respuesta).buscar("section", clase="checkout-incidencia")}


def _foto(nodo, ruta="/apoyo/evidencia/"):
    """La foto que ofrece esa parte del reporte: su dirección y si se ve en la página.
    Si hay una imagen y además un enlace, la dirección es la del enlace, que lleva a
    la foto completa."""
    imagenes = [i.attrs["src"] for i in nodo.buscar("img") if i.attrs.get("src", "").startswith(ruta)]
    enlaces = [a.attrs["href"] for a in nodo.buscar("a") if a.attrs.get("href", "").startswith(ruta)]
    direcciones = enlaces + imagenes
    assert direcciones, f"El reporte no ofrece una foto en {ruta}"
    return SimpleNamespace(direccion=direcciones[0], en_pagina=bool(imagenes))


def _bajar(client, foto):
    """La respuesta de la foto y su contenido."""
    respuesta = client.get(foto.direccion)
    contenido = b"".join(respuesta.streaming_content) if respuesta.streaming else respuesta.content
    return respuesta, contenido


def _medidas(contenido):
    from PIL import Image

    with Image.open(io.BytesIO(contenido)) as imagen:
        return imagen.size


def _datos_sancion(motivo="Daño en el micrófono", inicio="2027-03-10", termino="2027-03-20"):
    return {"accion": "aplicar", "motivo": motivo, "inicio": inicio, "termino": termino}


def _es_reporte_de(respuesta, registro):
    """Si la página es el reporte de ese check-out."""
    h2 = dom(respuesta).primero("h2")
    return h2 is not None and registro.ticket.ticket in h2.texto


def _errores(respuesta):
    return " ".join(p.texto for p in dom(respuesta).buscar("p", clase="error"))


def _sancion_indicada(respuesta):
    """Lo que el reporte indica sobre su sanción derivada."""
    nodo = dom(respuesta).primero(data_campo="sancion")
    return nodo.texto if nodo is not None else ""


# ---------------------------------------------------------------------------
# AC1 — Listado de reportes de incidente
# ---------------------------------------------------------------------------

def test_ac1_001_listado_con_reportes_de_dos_solicitantes(fases):
    """[AC1-001] Listado con los reportes de dos solicitantes (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        ana, bruno = _ana(area), _bruno(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        de_ana = _checkout(_reserva(ana, area, LUNES))
        # Una reserva aceptada de Bruno para el martes 2027-03-09, con su check-out y una pregunta respondida `"No"`.
        de_bruno = _checkout(_reserva(bruno, area, MARTES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/checkout/incidencias/`
            respuesta = client.get(_listado())
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra el reporte de Ana.
            assert de_ana.pk in reportes, "El reporte de Ana no está en el listado"
            # El listado muestra el reporte de Bruno.
            assert de_bruno.pk in reportes, "El reporte de Bruno no está en el listado"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, admin], [area])


def test_ac1_002_checkouts_sin_incidentes_no_son_reportes(fases):
    """[AC1-002] Check-out sin incumplimientos y check-out de una inasistencia."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas, Bruno Díaz y Carla Soto de esa área.
        area = crear_area("Decanatura")
        ana, bruno = _ana(area), _bruno(area)
        carla = _persona("carla@uach.cl", "Carla", "Soto", [area])
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        de_ana = _checkout(_reserva(ana, area, LUNES))
        # Una reserva aceptada de Bruno para el lunes 2027-03-08, con su check-out y todas las preguntas respondidas `"Sí"`.
        _checkout(_reserva(bruno, area, LUNES, HORAS[1]), _si(MICROFONO), _si(ORDEN))
        # Una reserva aceptada de Carla para el martes 2027-03-09, con su check-out marcado como inasistencia.
        _inasistencia(_reserva(carla, area, MARTES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/checkout/incidencias/`
            respuesta = client.get(_listado())
            # y leer los reportes del listado.
            reportes, texto = _reportes(respuesta), _texto(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra el reporte de Ana.
            assert de_ana.pk in reportes, "El reporte de Ana no está en el listado"
            # El listado no muestra el check-out de Bruno
            assert "Bruno Díaz" not in texto, "Un check-out sin incumplimientos aparece como reporte"
            # ni el de Carla.
            assert "Carla Soto" not in texto, "Una inasistencia aparece como reporte de incidente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, carla, admin], [area])


def test_ac1_003_reporte_antiguo_en_el_listado(fases):
    """[AC1-003] Reporte generado hace más de tres meses."""
    with fases.setup():
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Reloj fijado en el martes 2026-12-01 a las 15:00, hora de Chile.
        reloj = _reloj(date(2026, 12, 1))
        # Una reserva aceptada de Ana para el martes 2026-12-01, con su check-out registrado ese día y una pregunta respondida `"No"`.
        diciembre = _checkout(_reserva(ana, area, date(2026, 12, 1)))
        # Reloj avanzado al lunes 2027-02-15 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, date(2027, 2, 15))
        # Una reserva aceptada de Ana para el lunes 2027-02-15, con su check-out registrado ese día y una pregunta respondida `"No"`.
        febrero = _checkout(_reserva(ana, area, date(2027, 2, 15)))
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/checkout/incidencias/`
            primera = client.get(_listado())
            # y a cada página siguiente que ofrece el listado,
            respuestas = [primera, *_paginas_siguientes(client, primera)]
            # y leer los reportes de todas las páginas.
            reportes = [pk for r in respuestas for pk in _reportes(r)]

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * len(respuestas)
            # El listado muestra el reporte del 2027-02-15.
            assert febrero.pk in reportes, "El reporte de febrero no está en el listado"
            # El listado muestra el reporte del 2026-12-01.
            assert diciembre.pk in reportes, "El reporte de diciembre no está en el listado"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac1_004_listado_con_31_reportes(fases):
    """[AC1-004] Listado con 31 reportes."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Treinta y un bloques reservados y aceptados de Ana antes del 2027-03-10, cada uno con su check-out y una pregunta respondida `"No"`.
        dias = [date(2027, 3, d) for d in (1, 2, 3, 4, 5, 8)]
        bloques = [b for dia in dias for b in _reserva(ana, area, dia, *HORAS).solicitudes_bloques.all()]
        esperados = {_checkout(b).pk for b in bloques[:31]}
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/checkout/incidencias/`
            primera = client.get(_listado())
            # y a cada página siguiente que ofrece el listado,
            respuestas = [primera, *_paginas_siguientes(client, primera)]
            # y leer los reportes de todas las páginas.
            reportes = [pk for r in respuestas for pk in _reportes(r)]

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * len(respuestas)
            # Las páginas suman `31` reportes
            assert len(reportes) == 31
            # y ninguno está repetido.
            assert set(reportes) == esperados, "La paginación repite un reporte y pierde otro"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac1_005_listado_sin_rol_de_administrador(fases):
    """[AC1-005] Listado sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, area, LUNES))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _bruno(area)
        solicitante = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        valeria = _validadora()
        validador = cliente(valeria)
        # Una cuenta de personal de apoyo, con la sesión iniciada en un cuarto cliente HTTP.
        pablo = _pablo()
        apoyo = cliente(pablo)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/checkout/incidencias/` con los cuatro clientes HTTP.
            respuestas = [c.get(_listado()) for c in (anonimo, solicitante, validador, apoyo)]

        with fases.verificacion():
            # Ninguna de las cuatro respuestas retorna `200 OK`
            assert 200 not in [r.status_code for r in respuestas]
            # ni contiene el nombre `"Ana Rojas"`.
            assert not any("Ana Rojas" in r.content.decode("utf-8") for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los cuatro clientes HTTP.
            cerrar(anonimo, solicitante, validador, apoyo)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, bruno, valeria, pablo], [area])


# ---------------------------------------------------------------------------
# AC2 — Datos de cada reporte
# ---------------------------------------------------------------------------

def test_ac2_001_reporte_con_sus_cinco_datos(fases):
    """[AC2-001] Reporte de un check-out con un incidente (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Un miembro del personal de apoyo, Pablo Muñoz.
        pablo = _pablo()
        # Una reserva aceptada de Ana para el lunes 2027-03-08, de 08:10 a 09:40.
        reserva = _reserva(ana, area, LUNES, time(8, 10))
        # El check-out de esa reserva, registrado por Pablo, con la pregunta `"¿El micrófono funciona?"` de la sección `"Equipamiento"` respondida `"No"` y la observación `"El micrófono no enciende"`.
        registro = _checkout(reserva, _no(MICROFONO, NO_ENCIENDE), apoyo=pablo)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y leer el texto visible del reporte.
            texto = _texto(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El reporte muestra la fecha del bloque, `08/03/2027`,
            assert "08/03/2027" in texto, "El reporte no muestra la fecha del bloque"
            # y su horario, `08:10–09:40`.
            assert "08:10–09:40" in texto, "El reporte no muestra el horario del bloque"
            # El reporte muestra a la solicitante `"Ana Rojas"`.
            assert "Ana Rojas" in texto, "El reporte no muestra a la solicitante"
            # El reporte muestra al personal de apoyo que lo generó, Pablo, por su nombre o por su correo.
            assert "Pablo Muñoz" in texto or "pablo@uach.cl" in texto, "El reporte no muestra quién lo generó"
            # El reporte muestra el tipo de incidente: la sección `"Equipamiento"` y la pregunta `"¿El micrófono funciona?"`.
            assert "Equipamiento" in texto and "¿El micrófono funciona?" in texto, "Falta el tipo de incidente"
            # El reporte muestra la descripción `"El micrófono no enciende"`.
            assert "El micrófono no enciende" in texto, "Falta la descripción del incidente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, pablo, admin], [area])


def test_ac2_002_cada_incidente_con_su_descripcion(fases):
    """[AC2-002] Reporte con dos incidentes y una pregunta cumplida."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08.
        reserva = _reserva(ana, area, LUNES)
        # Su check-out, con la pregunta `"¿El micrófono funciona?"` respondida `"No"` y la observación `"El micrófono no enciende"`,
        microfono = _no("¿El micrófono funciona?", "El micrófono no enciende")
        # la pregunta `"¿El trípode está completo?"` respondida `"No"` y la observación `"Falta una pata del trípode"`,
        tripode = _no("¿El trípode está completo?", "Falta una pata del trípode")
        # y la pregunta `"¿La sala quedó ordenada?"` respondida `"Sí"`.
        registro = _checkout(reserva, microfono, tripode, _si("¿La sala quedó ordenada?"))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y leer cada incidente del reporte.
            incidentes, texto = _incidentes(respuesta), _texto(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El reporte muestra `2` incidentes.
            assert len(incidentes) == 2, f"Incidentes del reporte: {list(incidentes)}"
            # El incidente `"¿El micrófono funciona?"` lleva la descripción `"El micrófono no enciende"`.
            assert "El micrófono no enciende" in incidentes["¿El micrófono funciona?"].texto
            # El incidente `"¿El trípode está completo?"` lleva la descripción `"Falta una pata del trípode"`.
            assert "Falta una pata del trípode" in incidentes["¿El trípode está completo?"].texto
            # El reporte no muestra la pregunta `"¿La sala quedó ordenada?"`.
            assert "¿La sala quedó ordenada?" not in texto, "El reporte informa como incidente algo que se cumplió"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac2_003_tipo_de_incidente_tras_cambiar_el_formulario(fases):
    """[AC2-003] Reporte anterior a un cambio del formulario de check-out."""
    from uso.checkout.models import FormularioCheckout

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y la pregunta `"¿El micrófono funciona?"` respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES), _no("¿El micrófono funciona?"))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # El administrador publica el formulario de check-out con esa pregunta cambiada a `"¿La consola quedó apagada?"`.
        formulario = FormularioCheckout.cargar()
        original = {"secciones": formulario.secciones, "revision": formulario.revision,
                    "actualizado_por_id": formulario.actualizado_por_id}
        publicado = client.post(url("panel_checkout"), {
            "revision": str(formulario.revision),
            "secciones": json.dumps(_secciones("¿La consola quedó apagada?"), ensure_ascii=False)})
        assert publicado.status_code == 302, "El Setup no pudo publicar el formulario"

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y leer el texto visible del reporte.
            texto = _texto(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El reporte muestra la pregunta `"¿El micrófono funciona?"`.
            assert "¿El micrófono funciona?" in texto, "El reporte perdió la pregunta que se respondió"
            # El reporte no muestra la pregunta `"¿La consola quedó apagada?"`.
            assert "¿La consola quedó apagada?" not in texto, "El reporte usa el formulario vigente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario de check-out.
            FormularioCheckout.objects.update_or_create(pk=1, defaults=original)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac2_004_descripcion_con_html_se_muestra_como_texto(fases):
    """[AC2-004] Descripción con código HTML o JavaScript."""
    codigo = '<script>alert("descripcion")</script>'
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `<script>alert("descripcion")</script>`.
        registro = _checkout(_reserva(ana, area, LUNES), _no(observacion=codigo))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y leer el HTML y el texto visible del reporte.
            html, texto = respuesta.content.decode("utf-8"), _texto(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El HTML no contiene `<script>alert("descripcion")</script>` sin escapar.
            assert '<script>alert("descripcion")</script>' not in html, "La descripción se entrega como código"
            # El texto visible del reporte contiene `<script>alert("descripcion")</script>`.
            assert '<script>alert("descripcion")</script>' in texto, "La descripción no se muestra como texto"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac2_005_reporte_sin_permiso_para_abrirlo(fases):
    """[AC2-005] Reporte abierto sin sesión, por el solicitante responsable, por un validador o por el personal de apoyo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
        registro = _checkout(_reserva(ana, area, LUNES), _no(observacion="El micrófono no enciende"))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # Ana, con la sesión iniciada en otro cliente HTTP.
        solicitante = cliente(ana)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        valeria = _validadora()
        validador = cliente(valeria)
        # Una cuenta de personal de apoyo, con la sesión iniciada en un cuarto cliente HTTP.
        pablo = _pablo()
        apoyo = cliente(pablo)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/` con los cuatro clientes HTTP.
            respuestas = [c.get(_reporte(registro)) for c in (anonimo, solicitante, validador, apoyo)]

        with fases.verificacion():
            # Ninguna de las cuatro respuestas retorna `200 OK`
            assert 200 not in [r.status_code for r in respuestas]
            # ni contiene la descripción `"El micrófono no enciende"`.
            assert not any("El micrófono no enciende" in r.content.decode("utf-8") for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los cuatro clientes HTTP.
            cerrar(anonimo, solicitante, validador, apoyo)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, valeria, pablo], [area])


# ---------------------------------------------------------------------------
# AC3 — Evidencia fotográfica legible
# ---------------------------------------------------------------------------

def test_ac3_001_fotos_del_reporte_en_tamano_legible(fases, settings, tmp_path):
    """[AC3-001] Reporte con una fotografía de 4000 × 3000 píxeles y la foto final de la sala (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08.
        reserva = _reserva(ana, area, LUNES)
        # Su check-out, con una pregunta respondida `"No"` y una foto JPEG de 4000 × 3000 píxeles,
        incidente = _no(foto=_imagen(4000, 3000, "JPEG"))
        # y una foto final de la sala JPEG de 3000 × 2000 píxeles.
        registro = _checkout(reserva, incidente, final=_imagen(3000, 2000, "JPEG"))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y a la dirección de cada foto que ofrece el reporte.
            raiz = dom(respuesta)
            foto, contenido = _bajar(client, _foto(raiz, "/apoyo/evidencia/"))
            final, contenido_final = _bajar(client, _foto(raiz, "/apoyo/cierre/"))

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [respuesta.status_code, foto.status_code, final.status_code] == [200, 200, 200]
            # La foto del incidente que ofrece el reporte mide al menos `1280` píxeles de ancho.
            assert _medidas(contenido)[0] >= 1280, f"La foto del incidente mide {_medidas(contenido)}"
            # La foto final que ofrece el reporte mide al menos `1280` píxeles de ancho.
            assert _medidas(contenido_final)[0] >= 1280, f"La foto final mide {_medidas(contenido_final)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([ana, admin], [area])
            _borrar_archivos(tmp_path)


def test_ac3_002_cada_incidente_con_su_foto(fases, settings, tmp_path):
    """[AC3-002] Reporte con dos incidentes y una fotografía distinta en cada uno."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08.
        reserva = _reserva(ana, area, LUNES)
        # Su check-out, con la pregunta `"¿El micrófono funciona?"` respondida `"No"` y una foto de 40 × 30 píxeles,
        microfono = _no("¿El micrófono funciona?", foto=_imagen(40, 30))
        # y la pregunta `"¿El trípode está completo?"` respondida `"No"` y una foto de 50 × 20 píxeles.
        tripode = _no("¿El trípode está completo?", "Falta una pata del trípode", _imagen(50, 20))
        registro = _checkout(reserva, microfono, tripode)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y a la dirección de la foto de cada incidente.
            fotos = {pregunta: _bajar(client, _foto(nodo)) for pregunta, nodo in _incidentes(respuesta).items()}

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [respuesta.status_code, *(r.status_code for r, _ in fotos.values())] == [200, 200, 200]
            # La foto del incidente `"¿El micrófono funciona?"` es la de 40 × 30 píxeles.
            assert _medidas(fotos["¿El micrófono funciona?"][1]) == (40, 30)
            # La foto del incidente `"¿El trípode está completo?"` es la de 50 × 20 píxeles.
            assert _medidas(fotos["¿El trípode está completo?"][1]) == (50, 20)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([ana, admin], [area])
            _borrar_archivos(tmp_path)


@pytest.mark.vigilar_en_produccion
def test_ac3_003_evidencia_en_cada_formato_admitido(fases, settings, tmp_path):
    """[AC3-003] Evidencia en cada formato admitido."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08.
        reserva = _reserva(ana, area, LUNES)
        # Su check-out, con tres preguntas respondidas `"No"`, la primera con una foto JPEG, la segunda con una PNG y la tercera con una WebP,
        incidencias = [_no(pregunta, foto=_imagen(40, 30, formato))
                       for pregunta, formato in ((MICROFONO, "JPEG"), (TRIPODE, "PNG"), (ORDEN, "WEBP"))]
        # y una foto final de la sala.
        registro = _checkout(reserva, *incidencias, final=_imagen(60, 40, "JPEG"))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
            respuesta = client.get(_reporte(registro))
            # y a la dirección de la foto de cada incidente
            incidentes = _incidentes(respuesta)
            fotos = [_foto(incidentes[pregunta]) for pregunta in (MICROFONO, TRIPODE, ORDEN)]
            entregas = [_bajar(client, foto)[0] for foto in fotos]
            # y a la de la foto final de la sala.
            foto_final = _foto(dom(respuesta), "/apoyo/cierre/")
            entrega_final = _bajar(client, foto_final)[0]

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in (respuesta, *entregas, entrega_final)] == [200] * 5
            # Las fotos se entregan con los tipos de contenido `image/jpeg`, `image/png` e `image/webp`.
            assert [e["Content-Type"] for e in entregas] == ["image/jpeg", "image/png", "image/webp"]
            # El reporte muestra cada foto en la página, o su enlace la abre en el navegador sin descargarla.
            for foto, entrega in zip(fotos, entregas):
                descarga = entrega.get("Content-Disposition", "").startswith("attachment")
                assert foto.en_pagina or not descarga, \
                    "El reporte no muestra la foto: solo ofrece un enlace que la descarga como archivo adjunto"
            # El reporte muestra también la foto final de la sala en la página, o su enlace la abre en el navegador sin descargarla.
            descarga = entrega_final.get("Content-Disposition", "").startswith("attachment")
            assert foto_final.en_pagina or not descarga, \
                "El reporte no muestra la foto final: solo ofrece un enlace que la descarga como archivo adjunto"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([ana, admin], [area])
            _borrar_archivos(tmp_path)


# ---------------------------------------------------------------------------
# AC4 — Filtros del listado
# ---------------------------------------------------------------------------

def test_ac4_001_filtro_por_fecha(fases):
    """[AC4-001] Filtro por una fecha (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas, Bruno Díaz y Carla Soto de esa área.
        area = crear_area("Decanatura")
        ana, bruno = _ana(area), _bruno(area)
        carla = _persona("carla@uach.cl", "Carla", "Soto", [area])
        # Una reserva aceptada de Ana para el lunes 2027-03-01, otra de Bruno para el martes 2027-03-02 y otra de Carla para el miércoles 2027-03-03.
        reservas = [_reserva(p, area, date(2027, 3, d)) for p, d in ((ana, 1), (bruno, 2), (carla, 3))]
        # El check-out de cada reserva, registrado el mismo día del bloque, con una pregunta respondida `"No"`.
        registros = []
        for reserva in reservas:
            reloj = _avanzar(reloj, reserva.fecha)
            registros.append(_checkout(reserva))
        reloj = _avanzar(reloj, HOY)
        de_ana, de_bruno, de_carla = (r.pk for r in registros)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-02
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado(fecha="2027-03-02"))
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra el reporte de Bruno.
            assert de_bruno in reportes
            # El listado no muestra el reporte de Ana
            assert de_ana not in reportes, "El filtro incluye un reporte del día anterior"
            # ni el de Carla.
            assert de_carla not in reportes, "El filtro incluye un reporte del día siguiente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, carla, admin], [area])


def test_ac4_002_filtro_por_area_academica(fases):
    """[AC4-002] Filtro por un área académica."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua Online")
        # La solicitante Ana Rojas de Decanatura y el solicitante Bruno Díaz de Educación Continua Online.
        ana, bruno = _ana(decanatura), _bruno(continua)
        # Una reserva aceptada de cada uno para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        de_ana = _checkout(_reserva(ana, decanatura, LUNES))
        de_bruno = _checkout(_reserva(bruno, continua, LUNES, HORAS[1]))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por el área Decanatura
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado(area=decanatura.pk))
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra el reporte de Ana.
            assert de_ana.pk in reportes
            # El listado no muestra el reporte de Bruno.
            assert de_bruno.pk not in reportes, "El filtro incluye un reporte de otra área"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
            _limpiar([ana, bruno, admin], [decanatura, continua])


def test_ac4_003_filtro_por_usuario_responsable(fases):
    """[AC4-003] Filtro por un usuario responsable."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        ana, bruno = _ana(area), _bruno(area)
        # Dos reservas aceptadas de Ana, para el lunes 2027-03-01 y el lunes 2027-03-08, y una de Bruno para el martes 2027-03-02.
        reservas = [_reserva(ana, area, date(2027, 3, 1)), _reserva(ana, area, LUNES),
                    _reserva(bruno, area, date(2027, 3, 2))]
        # El check-out de cada reserva, con una pregunta respondida `"No"`.
        primero, segundo, de_bruno = (_checkout(r).pk for r in reservas)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por la usuaria responsable Ana
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado(usuario=ana.pk))
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra el reporte de Ana del 2027-03-01
            assert primero in reportes
            # y el del 2027-03-08.
            assert segundo in reportes
            # El listado no muestra el reporte de Bruno.
            assert de_bruno not in reportes, "El filtro incluye un reporte de otra persona"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, admin], [area])


def test_ac4_004_filtros_combinados(fases):
    """[AC4-004] Filtros de fecha, área y usuario a la vez."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua Online")
        # La solicitante Ana Rojas de las dos áreas y el solicitante Bruno Díaz de Decanatura.
        ana, bruno = _ana(decanatura, continua), _bruno(decanatura)
        # Una reserva aceptada de Ana para el lunes 2027-03-08 a las 08:10, por Decanatura, que cumple los tres filtros.
        cumple = _reserva(ana, decanatura, LUNES, time(8, 10))
        # Una reserva aceptada de Ana para el martes 2027-03-09, por Decanatura, que no cumple la fecha.
        otra_fecha = _reserva(ana, decanatura, MARTES)
        # Una reserva aceptada de Ana para el lunes 2027-03-08 a las 09:40, por Educación Continua Online, que no cumple el área.
        otra_area = _reserva(ana, continua, LUNES, time(9, 40))
        # Una reserva aceptada de Bruno para el lunes 2027-03-08 a las 11:10, por Decanatura, que no cumple el usuario.
        otra_persona = _reserva(bruno, decanatura, LUNES, time(11, 10))
        # El check-out de cada reserva, con una pregunta respondida `"No"`.
        esperado = _checkout(cumple).pk
        for reserva in (otra_fecha, otra_area, otra_persona):
            _checkout(reserva)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-08, el área Decanatura y la usuaria responsable Ana
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado(fecha="2027-03-08", area=decanatura.pk, usuario=ana.pk))
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra un solo reporte,
            assert len(reportes) == 1, f"El listado muestra {len(reportes)} reportes"
            # el de Ana del 2027-03-08 a las 08:10.
            assert reportes == [esperado]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
            _limpiar([ana, bruno, admin], [decanatura, continua])


def test_ac4_005_area_de_la_reserva_y_no_del_solicitante(fases):
    """[AC4-005] Solicitante de dos áreas con un reporte en cada una."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Las áreas activas `"Decanatura"` y `"Educación Continua Online"`, y la solicitante Ana Rojas de las dos.
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua Online")
        ana = _ana(decanatura, continua)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, por Decanatura.
        por_decanatura = _reserva(ana, decanatura, LUNES)
        # Una reserva aceptada de Ana para el martes 2027-03-09, por Educación Continua Online.
        por_continua = _reserva(ana, continua, MARTES)
        # El check-out de cada reserva, con una pregunta respondida `"No"`.
        del_lunes, del_martes = _checkout(por_decanatura).pk, _checkout(por_continua).pk
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por el área Decanatura
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado(area=decanatura.pk))
            # y leer los reportes del listado.
            reportes = _reportes(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra una sola vez el reporte del 2027-03-08.
            assert reportes.count(del_lunes) == 1
            # El listado no muestra el reporte del 2027-03-09.
            assert del_martes not in reportes, "El filtro usa las áreas de la persona y no la de la reserva"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
            _limpiar([ana, admin], [decanatura, continua])


def test_ac4_006_fecha_del_bloque_y_no_del_registro(fases):
    """[AC4-006] Check-out registrado el día siguiente al del bloque."""
    with fases.setup():
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Reloj fijado en el martes 2027-03-09 a las 10:00, hora de Chile.
        reloj = _reloj(MARTES, time(10, 0))
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out registrado el martes 2027-03-09 y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-08
            pytest.skip("Pendiente de implementación")
            del_bloque = client.get(_listado(fecha="2027-03-08"))
            # y por la fecha 2027-03-09,
            del_registro = client.get(_listado(fecha="2027-03-09"))
            # y leer los reportes de las dos respuestas.
            por_bloque, por_registro = _reportes(del_bloque), _reportes(del_registro)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [del_bloque.status_code, del_registro.status_code] == [200, 200]
            # El filtro del 2027-03-08 muestra el reporte de Ana.
            assert registro.pk in por_bloque
            # El filtro del 2027-03-09 no lo muestra.
            assert registro.pk not in por_registro, "El filtro usa la fecha de registro y no la del bloque"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac4_007_filtros_con_valores_manipulados(fases):
    """[AC4-007] Filtros con valores manipulados en la petición."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # Un error del servidor llega como un `500` y no como una excepción de la prueba.
        client.raise_request_exception = False

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente con la fecha `2027-13-45`,
            pytest.skip("Pendiente de implementación")
            codigos = {"fecha=2027-13-45": client.get(_listado(fecha="2027-13-45")).status_code}
            # con el área `999999`,
            codigos["area=999999"] = client.get(_listado(area="999999")).status_code
            # con el área `abc`,
            codigos["area=abc"] = client.get(_listado(area="abc")).status_code
            # con el usuario `999999`
            codigos["usuario=999999"] = client.get(_listado(usuario="999999")).status_code
            # y con el usuario `abc`.
            codigos["usuario=abc"] = client.get(_listado(usuario="abc")).status_code

        with fases.verificacion():
            # Ninguna de las cinco respuestas es un error del servidor.
            assert all(codigo < 500 for codigo in codigos.values()), f"Códigos: {codigos}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac4_008_campos_de_filtro_con_su_etiqueta(fases):
    """[AC4-008] Campos de filtro del listado."""
    with fases.setup():
        # Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua Online")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el listado de reportes de incidente
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_listado())
            # y leer su formulario de filtros.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe un `<label for>` con texto `"Fecha"`, vinculado a un campo de tipo `date`.
            label, campo = control_de(raiz, "Fecha")
            assert label is not None and campo is not None, "Falta el filtro por fecha o su etiqueta"
            assert campo.attrs.get("type") == "date"
            # Existe un `<label for>` con texto `"Área académica"`, vinculado a una lista de opciones
            label, lista = control_de(raiz, "Área académica")
            assert label is not None and lista is not None, "Falta el filtro por área o su etiqueta"
            assert lista.tag == "select"
            # que incluye `"Decanatura"` y `"Educación Continua Online"`.
            assert {"Decanatura", "Educación Continua Online"} <= {o.texto for o in lista.buscar("option")}
            # Existe un `<label for>` con texto `"Usuario responsable"`, vinculado a su campo.
            label, campo = control_de(raiz, "Usuario responsable")
            assert label is not None and campo is not None, "Falta el filtro por usuario o su etiqueta"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC5 — Sanción desde el reporte
# ---------------------------------------------------------------------------

def test_ac5_001_aplicar_sancion_desde_el_reporte(fases):
    """[AC5-001] Aplicación de una sanción desde el reporte (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`
            pytest.skip("Pendiente de implementación")
            datos = _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20")
            # y seguir la redirección, si la hay.
            respuesta = client.post(_reporte(registro), datos, follow=True)

        with fases.verificacion():
            sanciones = _sanciones(ana)
            # Ana tiene una sola sanción,
            assert len(sanciones) == 1, f"Ana tiene {len(sanciones)} sanciones"
            # con el motivo `"Daño en el micrófono"`,
            assert sanciones[0].motivo == "Daño en el micrófono"
            # desde el `2027-03-10` hasta el `2027-03-20`.
            assert (sanciones[0].inicio.isoformat(), sanciones[0].termino.isoformat()) == ("2027-03-10", "2027-03-20")
            # La respuesta final es el mismo reporte de Ana, con código HTTP `200 OK`.
            assert respuesta.status_code == 200 and _es_reporte_de(respuesta, registro), \
                "Al sancionar, el administrador sale del reporte"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac5_002_formulario_de_sancion_del_reporte(fases):
    """[AC5-002] Formulario de sanción del reporte."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir el reporte de Ana
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(_reporte(registro))
            # y leer su formulario de sanción.
            formulario = dom(respuesta).primero("form", clase="aplicar")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            assert formulario is not None, "El reporte no tiene un formulario de sanción"
            # Existe un `<label for>` con texto `"Motivo"`, vinculado a un campo de texto obligatorio.
            label, motivo = control_de(formulario, "Motivo")
            assert label is not None and motivo is not None, "Falta el motivo o su etiqueta"
            assert (motivo.tag == "textarea" or motivo.attrs.get("type") == "text") and "required" in motivo.attrs
            # Existe un `<label for>` con texto `"Desde"`, vinculado a un campo de tipo `date`.
            label, desde = control_de(formulario, "Desde")
            assert label is not None and desde is not None and desde.attrs.get("type") == "date"
            # Existe un `<label for>` con texto `"Hasta (incluido)"`, vinculado a un campo de tipo `date`.
            label, hasta = control_de(formulario, "Hasta (incluido)")
            assert label is not None and hasta is not None and hasta.attrs.get("type") == "date"
            # El formulario tiene el botón `"Sancionar"`.
            assert "Sancionar" in [b.texto for b in formulario.buscar("button")]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac5_003_sancion_rechazada_en_el_mismo_reporte(fases):
    """[AC5-003] Sanción sin motivo o cruzada con otra vigente."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        ana, bruno = _ana(area), _bruno(area)
        # Una reserva aceptada de cada uno para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        de_ana = _checkout(_reserva(ana, area, LUNES))
        de_bruno = _checkout(_reserva(bruno, area, LUNES, HORAS[1]))
        # La Oficina aplica a Bruno una sanción desde el 2027-03-09 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        previa = _sancionar(bruno, MARTES, date(2027, 3, 31), "Tres inasistencias en febrero")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte de Ana con el motivo vacío, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            sin_motivo = client.post(_reporte(de_ana), _datos_sancion("", "2027-03-10", "2027-03-20"))
            # Enviar el formulario de sanción del reporte de Bruno con el motivo `"Daño en el trípode"` y las mismas fechas.
            cruzada = client.post(_reporte(de_bruno), _datos_sancion("Daño en el trípode", "2027-03-10", "2027-03-20"))

        with fases.verificacion():
            # Las dos respuestas son el mismo reporte desde el que se envió, con código HTTP `200 OK`.
            assert [sin_motivo.status_code, cruzada.status_code] == [200, 200]
            assert _es_reporte_de(sin_motivo, de_ana) and _es_reporte_de(cruzada, de_bruno)
            # La primera informa que falta el motivo.
            assert "Escribe el motivo de la sanción" in _errores(sin_motivo)
            # La segunda informa que el periodo se cruza con otra sanción.
            assert "Se cruza con otra sanción de la misma persona" in _errores(cruzada)
            # Ana no tiene ninguna sanción.
            assert _sanciones(ana) == []
            # Bruno tiene solo la sanción que ya tenía.
            assert _sanciones(bruno) == [previa]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, admin], [area])


def test_ac5_004_envio_repetido_de_la_sancion(fases):
    """[AC5-004] Envío repetido de la misma sanción."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # Un error del servidor llega como un `500` y no como una excepción de la prueba.
        client.raise_request_exception = False

    try:
        with fases.ejecucion():
            # Enviar dos veces seguidas el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            datos = _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20")
            codigos = [client.post(_reporte(registro), datos).status_code for _ in range(2)]

        with fases.verificacion():
            # Ninguna de las dos respuestas es un error del servidor.
            assert all(codigo < 500 for codigo in codigos), f"Códigos: {codigos}"
            # Ana tiene una sola sanción.
            assert len(_sanciones(ana)) == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac5_005_sancion_sin_rol_de_administrador(fases):
    """[AC5-005] Sanción enviada sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Un miembro del personal de apoyo, Pablo Muñoz.
        pablo = _pablo()
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out registrado por Pablo y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES), apoyo=pablo)
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # Pablo, con la sesión iniciada en otro cliente HTTP.
        apoyo = cliente(pablo)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        valeria = _validadora()
        validador = cliente(valeria)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte de Ana con los tres clientes HTTP, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            for client in (anonimo, apoyo, validador):
                client.post(_reporte(registro), _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20"))

        with fases.verificacion():
            # Ana no tiene ninguna sanción.
            assert _sanciones(ana) == [], "Una cuenta sin rol de administrador sancionó desde el reporte"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, apoyo, validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, pablo, valeria], [area])


# ---------------------------------------------------------------------------
# AC6 — Reportes de solo lectura
# ---------------------------------------------------------------------------

def test_ac6_001_sin_acciones_para_modificar_ni_eliminar(fases):
    """[AC6-001] Listado y reporte abiertos por el administrador (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out recién registrado y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES), _no(MICROFONO))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al listado `/configuracion/checkout/incidencias/`
            listado = client.get(_listado())
            # y al reporte `/configuracion/checkout/incidencias/<id>/`,
            reporte = client.get(_reporte(registro))
            # y leer los enlaces, los botones y los formularios de las dos páginas.
            paginas = [dom(listado), dom(reporte)]
            destinos = [n.attrs.get(atributo, "") for raiz in paginas for tag, atributo in (
                ("a", "href"), ("form", "action"), ("button", "formaction")) for n in raiz.buscar(tag)]
            textos = [n.texto or n.attrs.get("value", "") for raiz in paginas for tag in ("a", "button", "input")
                      for n in raiz.buscar(tag)]

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [listado.status_code, reporte.status_code] == [200, 200]
            # El listado muestra el check-out de Ana y el reporte muestra su incidente.
            assert registro.pk in _reportes(listado) and list(_incidentes(reporte)) == ["¿El micrófono funciona?"]
            # Ningún enlace, botón ni formulario de las dos páginas lleva a `/apoyo/checkout/<código>/editar/`.
            assert not [d for d in destinos if "/editar/" in d], "Se ofrece la edición del check-out"
            # Ningún enlace ni botón de las dos páginas dice `"Modificar"`, `"Editar"`, `"Eliminar"` ni `"Borrar"`.
            acciones = [t for t in textos if re.search(r"\b(modificar|editar|eliminar|borrar)\b", t, re.I)]
            assert acciones == [], f"Se ofrecen acciones sobre el reporte: {acciones}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac6_002_peticiones_directas_no_alteran_el_reporte(fases):
    """[AC6-002] Peticiones directas para editar y para eliminar un reporte recién generado."""
    from uso.checkout.models import Checkout

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Un miembro del personal de apoyo, Pablo Muñoz.
        pablo = _pablo()
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out recién registrado por Pablo, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
        registro = _checkout(_reserva(ana, area, LUNES), _no(MICROFONO, "El micrófono no enciende"), apoyo=pablo)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # Otro administrador, que también tiene el rol de apoyo, con la sesión iniciada en un segundo cliente HTTP.
        doble = _persona("doble@uach.cl", "Diana", "Doble", roles=("ADMINISTRADOR", "APOYO"))
        client_doble = cliente(doble)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/apoyo/checkout/<código>/editar/` con los dos clientes HTTP, para dejar el check-out como inasistencia.
            for c in (client, client_doble):
                c.post(url("editar_checkout", registro.ticket.ticket), {"asistencia": "no"})
            # Realizar `POST` y `DELETE` al reporte del administrador `/configuracion/checkout/incidencias/<id>/` con los dos clientes HTTP.
            for c in (client, client_doble):
                c.post(_reporte(registro), {"asistencia": "no"})
                c.delete(_reporte(registro))

        with fases.verificacion():
            # El check-out sigue registrado con la asistencia de Ana.
            actual = Checkout.objects.filter(pk=registro.pk).first()
            assert actual is not None, "Un administrador eliminó el reporte"
            assert actual.asistio is True, "Un administrador cambió la asistencia"
            # Sigue teniendo una sola pregunta respondida `"No"`,
            faltas = list(actual.respuestas_detalladas.filter(cumple=False))
            assert len(faltas) == 1
            # con la observación `"El micrófono no enciende"`
            assert faltas[0].observacion == "El micrófono no enciende"
            # y sin marca de edición.
            assert actual.editado_en is None
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_doble)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, pablo, admin, doble], [area])


def test_ac6_003_reserva_con_reporte_no_se_borra_en_admin(fases):
    """[AC6-003] Eliminación de la reserva desde el panel de Django `/admin/`."""
    from solicitudes.models import Solicitud
    from uso.checkout.models import Checkout

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
        reserva = _reserva(ana, area, LUNES)
        registro = _checkout(reserva, _no(MICROFONO, "El micrófono no enciende"))
        # Un superusuario, con el rol de administrador y la sesión iniciada en un cliente HTTP.
        soporte = _superusuario()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Realizar `POST` a la eliminación de la reserva en `/admin/`, con la confirmación.
            client.post(f"/admin/solicitudes/solicitud/{reserva.pk}/delete/", {"post": "yes"})
            # Realizar `POST` a la acción de eliminar las reservas seleccionadas del listado de `/admin/`, con la confirmación.
            client.post("/admin/solicitudes/solicitud/", {
                "action": "delete_selected", "_selected_action": [reserva.pk], "post": "yes"})

        with fases.verificacion():
            # La reserva de Ana sigue registrada.
            assert Solicitud.objects.filter(pk=reserva.pk).exists(), "La reserva se borró desde /admin/"
            # Su check-out sigue registrado, con la observación `"El micrófono no enciende"`.
            actual = Checkout.objects.filter(pk=registro.pk).first()
            assert actual is not None, "El reporte se borró junto con la reserva"
            assert [r.observacion for r in actual.respuestas_detalladas.all()] == ["El micrófono no enciende"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, soporte], [area])


# ---------------------------------------------------------------------------
# AC7 — Sanción derivada del reporte
# ---------------------------------------------------------------------------

def test_ac7_001_reporte_con_su_sancion_derivada(fases):
    """[AC7-001] Reporte desde el que se aplicó una sanción (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            client.post(_reporte(registro), _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20"))
            # Abrir el reporte de Ana
            respuesta = client.get(_reporte(registro))
            # y leer lo que indica sobre su sanción.
            indicada = _sancion_indicada(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El reporte indica que derivó en una sanción,
            assert indicada and "No derivó en una sanción" not in indicada, "El reporte no indica su sanción"
            # con el motivo `"Daño en el micrófono"`
            assert "Daño en el micrófono" in indicada
            # y el periodo `del 10 al 20 de marzo`.
            assert "del 10 al 20 de marzo" in indicada
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac7_002_sancion_solo_en_el_reporte_del_que_deriva(fases):
    """[AC7-002] Dos reportes de un solicitante con una sanción anterior, y otra derivada solo del primero."""
    with fases.setup():
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Reloj fijado en el lunes 2027-02-01 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 2, 1), time(10, 0))
        # La Oficina aplica a Ana una sanción desde el 2027-02-01 hasta el 2027-02-14, con motivo `"Tres inasistencias en enero"`.
        _sancionar(ana, date(2027, 2, 1), date(2027, 2, 14), "Tres inasistencias en enero")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Dos reservas aceptadas de Ana, para el lunes 2027-03-08 y el martes 2027-03-09, cada una con su check-out y una pregunta respondida `"No"`.
        del_lunes, del_martes = _checkout(_reserva(ana, area, LUNES)), _checkout(_reserva(ana, area, MARTES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte del 2027-03-08, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            client.post(_reporte(del_lunes), _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20"))
            # Abrir los dos reportes
            respuestas = [client.get(_reporte(r)) for r in (del_lunes, del_martes)]
            # y leer lo que indica cada uno sobre su sanción.
            lunes, martes = (_sancion_indicada(r) for r in respuestas)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200, 200]
            # El reporte del 2027-03-08 indica la sanción con el motivo `"Daño en el micrófono"`.
            assert "Daño en el micrófono" in lunes
            # El reporte del 2027-03-09 indica que no derivó en una sanción.
            assert "No derivó en una sanción" in martes, f"El reporte del martes indica: {martes!r}"
            # Ninguno de los dos indica la sanción con el motivo `"Tres inasistencias en enero"`.
            assert "Tres inasistencias en enero" not in lunes + martes
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac7_003_reporte_con_su_sancion_levantada(fases):
    """[AC7-003] Reporte cuya sanción se levantó antes de tiempo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _ana(area)
        # Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
        registro = _checkout(_reserva(ana, area, LUNES))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            pytest.skip("Pendiente de implementación")
            client.post(_reporte(registro), _datos_sancion("Daño en el micrófono", "2027-03-10", "2027-03-20"))
            # Levantar esa sanción, con el motivo `"Se comprobó que el daño era previo"`.
            client.post(url("sanciones_de", ana.pk), {
                "accion": "levantar", "sancion": _sanciones(ana)[0].pk, "motivo": "Se comprobó que el daño era previo"})
            # Abrir el reporte de Ana
            respuesta = client.get(_reporte(registro))
            # y leer lo que indica sobre su sanción.
            indicada = _sancion_indicada(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El reporte indica que derivó en la sanción con el motivo `"Daño en el micrófono"`
            assert "Daño en el micrófono" in indicada, "El reporte perdió la sanción al levantarse"
            # y que esa sanción está levantada.
            assert "levantada" in indicada.lower(), "El reporte no dice que la sanción ya no rige"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])
