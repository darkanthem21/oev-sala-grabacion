"""US-12: Historial de sanciones (Administrador)."""

import io
from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from types import SimpleNamespace
from unittest import mock

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from utiles_pruebas import (
    avisos, celdas, cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, seleccionable, titulo, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us12]

# Miércoles: los casos fijan "hoy" en este día para que las fechas no dependan
# del día de ejecución.
HOY = date(2027, 3, 10)
MOTIVO = "Dos incidentes en la sala"
LEVANTA = "Se comprobó que el daño era previo"
PREGUNTA = "¿La sala quedó en orden?"
OBSERVACION = "Quedó un problema en la sala"


# ---------------------------------------------------------------------------
# Ayudas propias de US-12
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _entorno(settings, tmp_path):
    """Las fotos de los check-outs van a una carpeta temporal, y un reloj que
    quedó fijado porque el Setup falló antes del Teardown no pasa a otro test."""
    settings.MEDIA_ROOT = str(tmp_path)
    yield
    mock.patch.stopall()


def _reloj(dia=HOY, hora=time(15, 0)):
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. Devuelve la
    hora en UTC, como `timezone.now()`: así un día calculado en UTC se nota a
    las 23:30 de Chile."""
    momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
    reloj = mock.patch("django.utils.timezone.now", return_value=momento)
    reloj.start()
    return reloj


def _avanzar(reloj, dia, hora=time(15, 0)):
    reloj.stop()
    return _reloj(dia, hora)


def _persona(correo, nombre, apellido, areas=(), rol=None):
    """Una cuenta de prueba. Sin `rol`, solicitante. El rol se importa aquí:
    así un commit sin `personas.models.Rol` solo falla en el test que lo usa."""
    from personas.models import Rol

    roles = None if rol is None else [getattr(Rol, rol)]
    return crear_usuario(correo, roles=roles, areas=areas, nombre=nombre, apellido=apellido)


def _administrador(correo="oficina@uach.cl", nombre="Oscar", apellido="Oficina"):
    return _persona(correo, nombre, apellido, rol="ADMINISTRADOR")


def _superusuario():
    from personas.models import Usuario

    return Usuario.objects.create_superuser("soporte@uach.cl", "ClaveValida123", first_name="Sara",
                                            last_name="Soporte")


def _reserva(solicitante, area, fecha, hora=time(8, 10)):
    """Una reserva aceptada y confirmada, con el bloque de la jornada de esa hora.

    El bloque se agrega con `bulk_create`, sin las reglas del modelo, para
    poder fijar reservas en fechas pasadas (como US-15)."""
    from agenda.models import Bloque
    from solicitudes.models import Solicitud, SolicitudBloque
    from utiles_pruebas import jornada_semanal

    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=fecha, motivo="Grabación")
    SolicitudBloque.objects.bulk_create([SolicitudBloque(solicitud=solicitud, bloque=Bloque.objects.get(
        activo=True, dia=fecha.weekday(), inicio=hora, **jornada_semanal(Bloque)))])
    Solicitud.objects.filter(pk=solicitud.pk).update(
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
    )
    solicitud.refresh_from_db()
    return solicitud


def _imagen(nombre="foto.png"):
    from PIL import Image

    datos = io.BytesIO()
    Image.new("RGB", (8, 8), (200, 120, 40)).save(datos, format="PNG")
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type="image/png")


def _checkout(reserva, respuestas, apoyo=None):
    """El check-out de la reserva, guardado con el servicio de US-20.

    `respuestas` son tuplas (pregunta, cumple, observación) de un listado
    propio del caso; cada «No» lleva su foto, como exige el formulario."""
    from uso.checkout.services import guardar_reporte

    preguntas = [{"id": f"p{i}", "texto": texto} for i, (texto, _, _) in enumerate(respuestas)]
    listado = SimpleNamespace(revision=1, secciones=[
        {"id": "sala", "titulo": "Estado de la sala", "preguntas": preguntas}])
    datos = {"hora_salida": time(9, 40), "observaciones": "", "foto_final": "", "recomendaciones": ""}
    for i, (_, cumple, observacion) in enumerate(respuestas):
        datos[f"respuesta_p{i}"] = "si" if cumple else "no"
        datos[f"observacion_p{i}"] = "" if cumple else observacion
        if not cumple:
            datos[f"foto_p{i}"] = _imagen(f"p{i}.png")
    return guardar_reporte(reserva.solicitudes_bloques.first(), listado, datos, apoyo)


def _envio_checkout(respuestas_no=1):
    """El formulario de check-out del listado vigente, con asistencia y las
    primeras `respuestas_no` preguntas en «No», cada una con su observación y su foto."""
    from uso.checkout.models import FormularioCheckout

    listado = FormularioCheckout.cargar()
    preguntas = [p["id"] for seccion in listado.secciones for p in seccion["preguntas"]]
    datos = {"asistencia": "si", "revision": str(listado.revision), "hora_salida": "09:45",
             "observaciones": "La sala quedó revisada.", "foto_final": _imagen("final.png")}
    for i, clave in enumerate(preguntas):
        datos[f"respuesta_{clave}"] = "no" if i < respuestas_no else "si"
        if i < respuestas_no:
            datos[f"observacion_{clave}"] = OBSERVACION
            datos[f"foto_{clave}"] = _imagen(f"{clave}.png")
    return datos


def _noes(cantidad, pregunta=PREGUNTA, observacion=OBSERVACION):
    """`cantidad` preguntas distintas respondidas «No»."""
    return [(f"{pregunta} ({i + 1})" if cantidad > 1 else pregunta, False, observacion) for i in range(cantidad)]


def _sancionar(usuario, inicio, termino, motivo=MOTIVO, quien=None):
    """La sanción con el servicio del panel (`personas.services.aplicar`)."""
    from personas.services import aplicar

    return aplicar(usuario, motivo, quien, inicio=inicio, termino=termino)


def _levantar(sancion, motivo=LEVANTA, quien=None):
    from personas.services import levantar

    return levantar(sancion, quien, motivo)


def _sanciones(usuario):
    from personas.models import Sancion

    return list(Sancion.objects.filter(usuario=usuario).order_by("id"))


def _datos_aplicar(motivo=MOTIVO, inicio="2027-03-10", termino="2027-03-20"):
    return {"accion": "aplicar", "motivo": motivo, "inicio": inicio, "termino": termino, "volver": ""}


def _datos_levantar(sancion, motivo=LEVANTA):
    return {"accion": "levantar", "sancion": sancion.pk, "motivo": motivo, "volver": ""}


def _datos_admin(usuario, motivo=MOTIVO, inicio="2027-03-10", termino="2027-03-20"):
    return {"usuario": usuario.pk, "motivo": motivo, "inicio": inicio, "termino": termino, "_save": "Guardar"}


def _filas(raiz):
    """Las filas del listado, en orden: correo, incidentes y la celda Sanción."""
    tabla = raiz.primero("table", clase="tabla-personas")
    cuerpo = tabla.primero("tbody") if tabla is not None else None
    filas = []
    for tr in (cuerpo.buscar("tr") if cuerpo is not None else []):
        persona = tr.primero("td", data_titulo="Persona")
        datos = persona.primero("span", clase="suave") if persona is not None else None
        incidentes = tr.primero("td", data_titulo="Incidentes")
        sancion = tr.primero("td", data_titulo="Sanción")
        estado = sancion.primero("span", clase="estado") if sancion is not None else None
        filas.append({
            "correo": datos.texto.split(" · ")[0] if datos is not None else None,
            "incidentes": incidentes.texto if incidentes is not None else None,
            "estado": estado.texto if estado is not None else None,
            "sancion": sancion.texto if sancion is not None else "",
        })
    return filas


def _fila(filas, correo):
    return next((f for f in filas if f["correo"] == correo), None)


def _correos(filas):
    return [f["correo"] for f in filas]


def _eventos(raiz, tipo):
    """Los eventos del historial del detalle de ese tipo (incidente o sancion)."""
    return [li for li in raiz.buscar("li", clase="evento") if tipo in li.clases]


def _evento_con(eventos, texto):
    return next((li for li in eventos if texto in li.texto), None)


def _fecha_de(evento):
    cuando = evento.primero("p", clase="cuando") if evento is not None else None
    return cuando.texto if cuando is not None else ""


def _error_de(raiz, nombre):
    """Los errores que el formulario de aplicar muestra junto al campo `nombre`."""
    campo = next((n for n in raiz.buscar() if n.attrs.get("name") == nombre and n.tag == "input"), None)
    if campo is None or campo.padre is None:
        return []
    return [p.texto for p in campo.padre.buscar("p", clase="error")]


def _limpiar(usuarios, areas):
    """Borra los check-outs de las reservas de prueba y luego lo demás."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=[u for u in usuarios if u]).delete()
    eliminar(usuarios=usuarios, areas=areas)


# ---------------------------------------------------------------------------
# AC1 — Datos del listado por usuario
# ---------------------------------------------------------------------------

def test_ac1_001_listado_con_incidentes_y_sancion_vigente(fases):
    """[AC1-001] Listado con un solicitante con incidentes y una sanción vigente (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out registrado por el personal de apoyo y dos preguntas respondidas `"No"`.
        apoyo = _persona("pablo@uach.cl", "Pablo", "Muñoz", rol="APOYO")
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(2), apoyo)
        # La Oficina aplica a Ana una sanción desde el 2027-03-02 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        _sancionar(ana, date(2027, 3, 2), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer la fila de Ana.
            fila = _fila(_filas(dom(respuesta)), "ana@uach.cl")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila de Ana muestra `2` incidentes,
            assert fila is not None, "Ana no aparece en el listado"
            assert fila["incidentes"] == "2"
            # que tiene una sanción vigente
            assert fila["estado"] == "Vigente"
            # y la fecha de término `31/03/2027`.
            assert "31/03/2027" in fila["sancion"], f"La fila no muestra el término: {fila['sancion']!r}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, apoyo, admin], [area])


def test_ac1_002_sancion_levantada_no_se_muestra_vigente(fases):
    """[AC1-002] Solicitante con una sanción levantada antes de su término."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 3, 5), time(10, 0))
        # Un área activa y el solicitante Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        # La Oficina aplica a Bruno una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Daño en el micrófono"`.
        sancion = _sancionar(bruno, date(2027, 3, 1), date(2027, 3, 31), "Daño en el micrófono")
        # La Oficina levanta la sanción ese día, con motivo `"Se comprobó que el daño era previo"`.
        _levantar(sancion)
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer la fila de Bruno.
            fila = _fila(_filas(dom(respuesta)), "bruno@uach.cl")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila de Bruno no muestra una sanción vigente.
            assert fila is not None, "Bruno no aparece en el listado"
            assert fila["estado"] != "Vigente", "La sanción levantada sigue como vigente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[bruno, admin], areas=[area])


def test_ac1_003_sancion_vigente_hasta_su_dia_de_termino(fases):
    """[AC1-003] Sanción que termina el día de la consulta frente a una que terminó el día anterior."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 23:30, hora de Chile.
        reloj = _reloj(HOY, time(23, 30))
        # Un área activa y los solicitantes Carla Soto y Diego Vera de esa área.
        area = crear_area("Decanatura")
        carla = _persona("carla@uach.cl", "Carla", "Soto", [area])
        diego = _persona("diego@uach.cl", "Diego", "Vera", [area])
        # La Oficina aplica a Carla una sanción desde el 2027-03-01 hasta el 2027-03-10, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(carla, date(2027, 3, 1), date(2027, 3, 10), "Tres inasistencias en febrero")
        # La Oficina aplica a Diego una sanción desde el 2027-02-10 hasta el 2027-03-09, con motivo `"Daño en el trípode"`.
        _sancionar(diego, date(2027, 2, 10), date(2027, 3, 9), "Daño en el trípode")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer las filas de Carla y de Diego.
            filas = _filas(dom(respuesta))
            fila_carla, fila_diego = _fila(filas, "carla@uach.cl"), _fila(filas, "diego@uach.cl")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila de Carla muestra que tiene una sanción vigente
            assert fila_carla is not None and fila_carla["estado"] == "Vigente", \
                "La sanción deja de regir antes de las 23:59 de su día de término"
            # con la fecha de término `10/03/2027`.
            assert "10/03/2027" in fila_carla["sancion"]
            # La fila de Diego no muestra una sanción vigente.
            assert fila_diego is not None and fila_diego["estado"] != "Vigente", \
                "La sanción sigue vigente el día siguiente a su término"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los usuarios y el área de prueba.
            eliminar(usuarios=[carla, diego, admin], areas=[area])


def test_ac1_004_conteo_de_incidentes_por_solicitante(fases):
    """[AC1-004] Cantidad de incidentes de un solicitante con varios check-outs y dos áreas, junto a otro solicitante con incidentes."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Dos áreas activas, la solicitante Ana Rojas de las dos y el solicitante Bruno Díaz de la primera.
        primera, segunda = crear_area("Decanatura"), crear_area("Educación Continua Online")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [primera, segunda])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [primera])
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y dos preguntas respondidas `"No"`.
        _checkout(_reserva(ana, primera, date(2027, 3, 1)), _noes(2))
        # Una reserva aceptada de Ana para el martes 2027-03-02, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, segunda, date(2027, 3, 2)), _noes(1) + [("¿La puerta cierra?", True, "")])
        # Una reserva aceptada de Ana para el miércoles 2027-03-03, con su check-out y todas las preguntas respondidas `"Sí"`.
        _checkout(_reserva(ana, primera, date(2027, 3, 3)), [(PREGUNTA, True, ""), ("¿La puerta cierra?", True, "")])
        # Una reserva aceptada de Bruno para el jueves 2027-03-04, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(bruno, primera, date(2027, 3, 4)), _noes(1))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer las filas de Ana y de Bruno.
            filas = _filas(dom(respuesta))
            filas_ana = [f for f in filas if f["correo"] == "ana@uach.cl"]
            fila_bruno = _fila(filas, "bruno@uach.cl")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Ana aparece en una sola fila
            assert len(filas_ana) == 1, f"Ana aparece en {len(filas_ana)} filas"
            # con `3` incidentes.
            assert filas_ana[0]["incidentes"] == "3"
            # La fila de Bruno muestra `1` incidente.
            assert fila_bruno is not None and fila_bruno["incidentes"] == "1"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
            _limpiar([ana, bruno, admin], [primera, segunda])


def test_ac1_005_listado_sin_cuentas_ajenas_a_solicitantes(fases):
    """[AC1-005] Cuentas sin historial de solicitante en el listado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un miembro del personal de apoyo, Pablo Muñoz.
        pablo = _persona("pablo@uach.cl", "Pablo", "Muñoz", rol="APOYO")
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out registrado por Pablo y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(1), pablo)
        # Una validadora, Valeria Pino, sin solicitudes ni sanciones.
        valeria = _persona("valeria@uach.cl", "Valeria", "Pino", rol="VALIDADOR")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer los nombres de las filas.
            correos = _correos(_filas(dom(respuesta)))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Ana aparece en el listado.
            assert "ana@uach.cl" in correos
            # Valeria no aparece en el listado.
            assert "valeria@uach.cl" not in correos
            # Pablo no aparece en el listado.
            assert "pablo@uach.cl" not in correos
            # El administrador no aparece en el listado.
            assert "oficina@uach.cl" not in correos
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, pablo, valeria, admin], [area])


def test_ac1_006_listado_sin_rol_de_administrador(fases):
    """[AC1-006] Listado sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        client_bruno = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        validador = _persona("vera@uach.cl", "Vera", "Valida", rol="VALIDADOR")
        client_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` con los tres clientes HTTP.
            respuestas = [c.get(url("panel_sanciones")) for c in (anonimo, client_bruno, client_validador)]

        with fases.verificacion():
            # Ninguna de las tres respuestas retorna `200 OK`
            assert [r.status_code for r in respuestas if r.status_code == 200] == []
            # ni contiene el correo de Ana.
            assert all("ana@uach.cl" not in r.content.decode("utf-8") for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, client_bruno, client_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, validador], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Filtros y orden del listado
# ---------------------------------------------------------------------------

def test_ac2_001_filtro_por_area_academica(fases):
    """[AC2-001] Filtro del listado por área académica (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua Online")
        # La solicitante Ana Rojas de Decanatura y el solicitante Bruno Díaz de Educación Continua Online.
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [decanatura])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [continua])
        # Una reserva aceptada de cada uno, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, decanatura, date(2027, 3, 1)), _noes(1))
        _checkout(_reserva(bruno, continua, date(2027, 3, 2)), _noes(1))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` filtrado por el área Decanatura
            respuesta = client.get(url("panel_sanciones", area=decanatura.pk))
            # y leer los nombres de las filas.
            correos = _correos(_filas(dom(respuesta)))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Ana aparece en el listado.
            assert "ana@uach.cl" in correos
            # Bruno no aparece en el listado.
            assert "bruno@uach.cl" not in correos, "El filtro por área muestra a un solicitante de otra área"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
            _limpiar([ana, bruno, admin], [decanatura, continua])


def test_ac2_002_filtro_por_estado_de_sancion(fases):
    """[AC2-002] Filtro del listado por cada estado de sanción."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 3, 5), time(10, 0))
        # Un área activa y los solicitantes Ana Rojas, Bruno Díaz, Carla Soto y Diego Vera de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        carla = _persona("carla@uach.cl", "Carla", "Soto", [area])
        diego = _persona("diego@uach.cl", "Diego", "Vera", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # La Oficina aplica a Bruno una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Daño en el micrófono"`,
        sancion_bruno = _sancionar(bruno, date(2027, 3, 1), date(2027, 3, 31), "Daño en el micrófono")
        # y la levanta ese día, con motivo `"Se comprobó que el daño era previo"`.
        _levantar(sancion_bruno)
        # La Oficina aplica a Carla una sanción desde el 2027-02-01 hasta el 2027-02-28, con motivo `"Tres inasistencias en enero"`.
        _sancionar(carla, date(2027, 2, 1), date(2027, 2, 28), "Tres inasistencias en enero")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` filtrado por el estado vigente,
            vigente = client.get(url("panel_sanciones", estado="vigente"))
            # por el estado levantada,
            levantada = client.get(url("panel_sanciones", estado="levantada"))
            # por el estado terminada
            terminada = client.get(url("panel_sanciones", estado="terminada"))
            # y por el estado sin sanción,
            sin = client.get(url("panel_sanciones", estado="sin"))
            # y leer los nombres de las filas de cada respuesta.
            nuestros = {"ana@uach.cl", "bruno@uach.cl", "carla@uach.cl", "diego@uach.cl"}
            vistos = {
                nombre: [c for c in _correos(_filas(dom(r))) if c in nuestros]
                for nombre, r in (("vigente", vigente), ("levantada", levantada), ("terminada", terminada), ("sin", sin))
            }

        with fases.verificacion():
            # Las cuatro respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in (vigente, levantada, terminada, sin)] == [200, 200, 200, 200]
            # El filtro vigente muestra solo a Ana.
            assert vistos["vigente"] == ["ana@uach.cl"]
            # El filtro levantada muestra solo a Bruno.
            assert vistos["levantada"] == ["bruno@uach.cl"]
            # El filtro terminada muestra solo a Carla.
            assert vistos["terminada"] == ["carla@uach.cl"]
            # El filtro sin sanción muestra solo a Diego.
            assert vistos["sin"] == ["diego@uach.cl"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, carla, diego, admin], areas=[area])


def test_ac2_003_orden_por_cantidad_de_incidentes(fases):
    """[AC2-003] Orden del listado por cantidad de incidentes."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas, Bruno Díaz, Carla Soto y Diego Vera de esa área, creados en ese orden.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        carla = _persona("carla@uach.cl", "Carla", "Soto", [area])
        diego = _persona("diego@uach.cl", "Diego", "Vera", [area])
        # Reservas aceptadas con su check-out y preguntas respondidas `"No"`: `1` incidente de Ana, `3` de Bruno, ninguno de Carla y `2` de Diego.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(1))
        _checkout(_reserva(bruno, area, date(2027, 3, 2)), _noes(3))
        _checkout(_reserva(diego, area, date(2027, 3, 3)), _noes(2))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/`
            respuesta = client.get(url("panel_sanciones"))
            # y leer el orden de las filas.
            nuestros = {"ana@uach.cl", "bruno@uach.cl", "carla@uach.cl", "diego@uach.cl"}
            orden = [c for c in _correos(_filas(dom(respuesta))) if c in nuestros]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Las filas aparecen en el orden Bruno, Diego, Ana, Carla.
            assert orden == ["bruno@uach.cl", "diego@uach.cl", "ana@uach.cl", "carla@uach.cl"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, carla, diego, admin], [area])


def test_ac2_004_solicitante_de_dos_areas_al_filtrar(fases):
    """[AC2-004] Solicitante de dos áreas al filtrar por una de ellas."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Dos áreas activas y la solicitante Ana Rojas de las dos.
        primera, segunda = crear_area("Decanatura"), crear_area("Educación Continua Online")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [primera, segunda])
        # Dos reservas aceptadas de Ana, con su check-out y, entre ambas, tres preguntas respondidas `"No"`.
        _checkout(_reserva(ana, primera, date(2027, 3, 1)), _noes(2))
        _checkout(_reserva(ana, segunda, date(2027, 3, 2)), _noes(1))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` filtrado por la primera área
            respuesta = client.get(url("panel_sanciones", area=primera.pk))
            # y leer las filas.
            filas_ana = [f for f in _filas(dom(respuesta)) if f["correo"] == "ana@uach.cl"]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Ana aparece en una sola fila
            assert len(filas_ana) == 1, f"Ana aparece en {len(filas_ana)} filas"
            # con `3` incidentes.
            assert filas_ana[0]["incidentes"] == "3"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, el usuario y las áreas de prueba.
            _limpiar([ana, admin], [primera, segunda])


def test_ac2_005_filtros_manipulados(fases):
    """[AC2-005] Filtros con un área inexistente o un estado manipulado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` con el área `999999`,
            inexistente = client.get(url("panel_sanciones", area=999999))
            # con el área `abc`
            texto = client.get(url("panel_sanciones", area="abc"))
            # y con el estado `inventado`,
            inventado = client.get(url("panel_sanciones", estado="inventado"))
            # y leer los nombres de las filas de cada respuesta.
            respuestas = (inexistente, texto, inventado)
            correos = [_correos(_filas(dom(r))) if r.status_code == 200 else [] for r in respuestas]

        with fases.verificacion():
            # Las tres respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200, 200, 200]
            # Cada respuesta muestra a Ana y a Bruno.
            assert all({"ana@uach.cl", "bruno@uach.cl"} <= set(c) for c in correos)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, admin], areas=[area])


def test_ac2_006_filtros_combinados(fases):
    """[AC2-006] Filtros combinados por área y estado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # El solicitante Bruno Díaz de esa área, sin sanciones.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        # Otra área activa y la solicitante Carla Soto de esa área, con una sanción desde el 2027-03-01 hasta el 2027-03-31.
        otra = crear_area("Educación Continua Online")
        carla = _persona("carla@uach.cl", "Carla", "Soto", [otra])
        _sancionar(carla, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/sanciones/` filtrado por el área de Ana y por el estado vigente
            respuesta = client.get(url("panel_sanciones", area=area.pk, estado="vigente"))
            # y leer las filas.
            correos = _correos(_filas(dom(respuesta)))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El listado muestra solo a Ana.
            assert correos == ["ana@uach.cl"], f"El listado muestra {correos}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los usuarios y las áreas de prueba.
            eliminar(usuarios=[ana, bruno, carla, admin], areas=[area, otra])


# ---------------------------------------------------------------------------
# AC3 — Aplicar una sanción desde el detalle
# ---------------------------------------------------------------------------

def test_ac3_001_aplicar_sancion_desde_el_detalle(fases):
    """[AC3-001] Aplicación de una sanción desde el detalle del solicitante con motivo, fecha de inicio y fecha de término (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-08` y la fecha de término `2027-03-20`.
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_aplicar(inicio="2027-03-08"))

        with fases.verificacion():
            # La respuesta redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # Ana tiene una sola sanción guardada
            sanciones = _sanciones(ana)
            assert len(sanciones) == 1
            # con el motivo `"Dos incidentes en la sala"`,
            assert sanciones[0].motivo == "Dos incidentes en la sala"
            # la fecha de inicio `2027-03-08`
            assert sanciones[0].inicio.isoformat() == "2027-03-08"
            # y la fecha de término `2027-03-20`.
            assert sanciones[0].termino.isoformat() == "2027-03-20"
            # La sanción no está levantada.
            assert sanciones[0].levantada_en is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac3_002_campos_del_formulario_de_aplicacion(fases):
    """[AC3-002] Campos del formulario de aplicación en el detalle."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
            respuesta = client.get(url("sanciones_de", ana.pk))
            # y leer el formulario para aplicar una sanción.
            formulario = dom(respuesta).primero("form", clase="aplicar")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            assert formulario is not None, "El detalle no tiene el formulario para aplicar una sanción"
            # Existe un `<label>` del motivo con texto `"Motivo"`
            label_motivo, motivo = control_de(formulario, "Motivo")
            assert label_motivo is not None
            # y el campo cuyo `id` coincide con su `for`.
            assert motivo is not None and motivo.tag in ("input", "textarea")
            # Existe un `<label>` de la fecha de inicio con texto `"Desde"`
            label_inicio, inicio = control_de(formulario, "Desde")
            assert label_inicio is not None
            # y el campo de fecha de inicio cuyo `id` coincide con su `for`.
            assert inicio is not None and inicio.attrs.get("type") == "date"
            # Existe un `<label>` de la fecha de término con texto `"Hasta (incluido)"`
            label_termino, termino = control_de(formulario, "Hasta (incluido)")
            assert label_termino is not None
            # y el campo de fecha de término cuyo `id` coincide con su `for`.
            assert termino is not None and termino.attrs.get("type") == "date"
            # El formulario tiene el botón `"Sancionar"`.
            assert "Sancionar" in [b.texto for b in formulario.buscar("button")]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac3_003_motivo_vacio_no_aplica(fases):
    """[AC3-003] Motivo vacío o con solo espacios."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para aplicar una sanción del 2027-03-10 al 2027-03-20 con el motivo vacío `""`
            vacio = client.post(url("sanciones_de", ana.pk), _datos_aplicar(motivo=""))
            # y con el motivo de solo espacios `"   "`.
            espacios = client.post(url("sanciones_de", ana.pk), _datos_aplicar(motivo="   "))

        with fases.verificacion():
            # Ana no tiene ninguna sanción guardada.
            assert _sanciones(ana) == []
            # Las dos respuestas muestran en el motivo el error `"Escribe el motivo de la sanción: le llega a la persona."`.
            for r in (vacio, espacios):
                assert "Escribe el motivo de la sanción: le llega a la persona." in _error_de(dom(r), "motivo")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac3_004_fechas_invalidas_no_aplican(fases):
    """[AC3-004] Fechas mal formadas o con el término antes del inicio."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para aplicar una sanción con motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-13-45` y la fecha de término `2027-03-20`
            mal_formada = client.post(url("sanciones_de", ana.pk), _datos_aplicar(inicio="2027-13-45"))
            # y con la fecha de inicio `2027-03-10` y la fecha de término `2027-03-09`.
            al_reves = client.post(url("sanciones_de", ana.pk), _datos_aplicar(termino="2027-03-09"))

        with fases.verificacion():
            # Ninguna de las dos respuestas es un error del servidor.
            assert mal_formada.status_code < 500 and al_reves.status_code < 500
            # Ana no tiene ninguna sanción guardada.
            assert _sanciones(ana) == []
            # La primera muestra en la fecha de inicio el error `"Introduzca una fecha válida."`
            assert "Introduzca una fecha válida." in _error_de(dom(mal_formada), "inicio")
            # y la segunda, en la fecha de término, el error `"La sanción tiene que terminar el mismo día que empieza o después."`.
            assert "La sanción tiene que terminar el mismo día que empieza o después." in _error_de(dom(al_reves), "termino")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac3_005_envio_repetido_guarda_una_sancion(fases):
    """[AC3-005] Envío repetido del mismo formulario de aplicación."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            client.post(url("sanciones_de", ana.pk), _datos_aplicar())
            # Repetir el mismo `POST`.
            client.post(url("sanciones_de", ana.pk), _datos_aplicar())

        with fases.verificacion():
            # Ana tiene una sola sanción guardada.
            assert len(_sanciones(ana)) == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac3_006_aplicar_sin_rol_de_administrador(fases):
    """[AC3-006] Aplicación de una sanción sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        client_bruno = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        validador = _persona("vera@uach.cl", "Vera", "Valida", rol="VALIDADOR")
        client_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción con motivo `"Sanción no autorizada"`, desde los tres clientes HTTP.
            for c in (anonimo, client_bruno, client_validador):
                c.post(url("sanciones_de", ana.pk), _datos_aplicar(motivo="Sanción no autorizada"))

        with fases.verificacion():
            # Ana no tiene ninguna sanción guardada.
            assert _sanciones(ana) == [], "Una cuenta sin rol de administrador aplicó una sanción"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, client_bruno, client_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, validador], areas=[area])


def test_ac3_007_aplicar_a_cuenta_que_no_es_de_solicitante(fases):
    """[AC3-007] Aplicación a una cuenta que no es de solicitante, con un identificador manipulado."""
    from personas.models import Sancion

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Una validadora, Valeria Pino, sin solicitudes ni sanciones.
        valeria = _persona("valeria@uach.cl", "Valeria", "Pino", rol="VALIDADOR")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/sanciones/<id de Valeria>/` para aplicar una sanción con motivo `"Dos incidentes en la sala"`
            a_valeria = client.post(url("sanciones_de", valeria.pk), _datos_aplicar())
            # y a `/configuracion/sanciones/999999/` con el mismo formulario.
            a_nadie = client.post(url("sanciones_de", 999999), _datos_aplicar())

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `404 Not Found`.
            assert [a_valeria.status_code, a_nadie.status_code] == [404, 404]
            # No queda guardada ninguna sanción.
            assert not Sancion.objects.exists()
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, valeria, admin], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac3_008_termino_en_la_ultima_fecha_posible(fases):
    """[AC3-008] Término en la última fecha posible."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    client_ana = None
    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para aplicar una sanción con motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `9999-12-31`
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_aplicar(termino="9999-12-31"))
            # y `GET` a `/solicitar/` con la sesión de Ana.
            client_ana = cliente(ana)
            solicitar = client_ana.get(url("solicitar"))

        with fases.verificacion():
            # La respuesta al administrador no es un error del servidor.
            assert respuesta.status_code < 500, f"Aplicar la sanción respondió {respuesta.status_code}"
            # `/solicitar/` retorna código HTTP `200 OK`.
            assert solicitar.status_code == 200, f"/solicitar/ respondió {solicitar.status_code}"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_ana)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Historial completo en el detalle
# ---------------------------------------------------------------------------

def test_ac4_001_detalle_con_incidentes_y_sanciones_anteriores(fases):
    """[AC4-001] Detalle de un solicitante con incidentes y sanciones anteriores, terminadas y levantadas (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-02-01 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 2, 1), time(10, 0))
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-02-01 hasta el 2027-02-14, con motivo `"Daño en el micrófono"`.
        _sancionar(ana, date(2027, 2, 1), date(2027, 2, 14), "Daño en el micrófono")
        # Reloj avanzado al lunes 2027-02-15 a las 10:00, hora de Chile.
        reloj = _avanzar(reloj, date(2027, 2, 15), time(10, 0))
        # La Oficina aplica a Ana una sanción desde el 2027-02-15 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`,
        levantada = _sancionar(ana, date(2027, 2, 15), date(2027, 3, 31), "Tres inasistencias en febrero")
        # y la levanta ese día, con motivo `"Las inasistencias estaban justificadas"`.
        _levantar(levantada, "Las inasistencias estaban justificadas")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y la pregunta `"¿La cámara quedó en su lugar?"` respondida `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(1, "¿La cámara quedó en su lugar?"))
        # Una reserva aceptada de Ana para el martes 2027-03-02, con su check-out y la pregunta `"¿El micrófono funciona?"` respondida `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 2)), _noes(1, "¿El micrófono funciona?"))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
            respuesta = client.get(url("sanciones_de", ana.pk))
            # y leer el historial.
            raiz = dom(respuesta)
            incidentes, sanciones = _eventos(raiz, "incidente"), _eventos(raiz, "sancion")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el incidente del `01/03/2027` con la pregunta `"¿La cámara quedó en su lugar?"`.
            camara = _evento_con(incidentes, "¿La cámara quedó en su lugar?")
            assert camara is not None and "01/03/2027" in _fecha_de(camara)
            # El historial muestra el incidente del `02/03/2027` con la pregunta `"¿El micrófono funciona?"`.
            microfono = _evento_con(incidentes, "¿El micrófono funciona?")
            assert microfono is not None and "02/03/2027" in _fecha_de(microfono)
            # El historial muestra la sanción terminada con el motivo `"Daño en el micrófono"`
            terminada = _evento_con(sanciones, "Daño en el micrófono")
            assert terminada is not None and "Sanción terminada" in terminada.texto
            # y su periodo `del 1 al 14 de febrero`.
            assert "del 1 al 14 de febrero" in terminada.texto
            # El historial muestra la sanción levantada con el motivo `"Tres inasistencias en febrero"`
            anterior = _evento_con(sanciones, "Tres inasistencias en febrero")
            assert anterior is not None and "Sanción levantada" in anterior.texto
            # y su periodo `del 15 de febrero al 31 de marzo`.
            assert "del 15 de febrero al 31 de marzo" in anterior.texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac4_002_detalle_solo_con_el_historial_del_usuario(fases):
    """[AC4-002] Detalle de un solicitante junto a otro con incidentes y sanciones."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y la pregunta `"¿La cámara quedó en su lugar?"` respondida `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(1, "¿La cámara quedó en su lugar?"))
        # Una reserva aceptada de Bruno para el martes 2027-03-02, con su check-out y la pregunta `"¿El trípode está completo?"` respondida `"No"`.
        _checkout(_reserva(bruno, area, date(2027, 3, 2)), _noes(1, "¿El trípode está completo?"))
        # La Oficina aplica a Bruno una sanción desde el 2027-03-03 hasta el 2027-03-31, con motivo `"Trípode incompleto"`.
        _sancionar(bruno, date(2027, 3, 3), date(2027, 3, 31), "Trípode incompleto")
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
            respuesta = client.get(url("sanciones_de", ana.pk))
            # y leer el historial.
            historial = dom(respuesta).primero("section", clase="linea-de-tiempo")
            texto = historial.texto if historial is not None else ""

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra la pregunta `"¿La cámara quedó en su lugar?"`.
            assert "¿La cámara quedó en su lugar?" in texto
            # El historial no muestra la pregunta `"¿El trípode está completo?"`
            assert "¿El trípode está completo?" not in texto
            # ni el motivo `"Trípode incompleto"`.
            assert "Trípode incompleto" not in texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, bruno, admin], [area])


def test_ac4_003_historial_largo_y_antiguo_completo(fases):
    """[AC4-003] Historial largo y antiguo, con 26 incidentes y el primero de hace más de un año."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Una reserva aceptada de Ana para el lunes 2026-01-05, con su check-out y la pregunta `"¿La sala quedó ordenada?"` respondida `"No"`.
        _checkout(_reserva(ana, area, date(2026, 1, 5)), _noes(1, "¿La sala quedó ordenada?"))
        # Cinco reservas aceptadas de Ana en febrero de 2027, cada una con su check-out y cinco preguntas respondidas `"No"`.
        for dia in (1, 2, 3, 4, 5):
            _checkout(_reserva(ana, area, date(2027, 2, dia)), _noes(5))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
            respuesta = client.get(url("sanciones_de", ana.pk))
            # y contar los incidentes del historial.
            incidentes = _eventos(dom(respuesta), "incidente")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra `26` incidentes,
            assert len(incidentes) == 26
            # entre ellos el del `05/01/2026`.
            assert any("05/01/2026" in _fecha_de(li) for li in incidentes)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac4_004_textos_con_html_se_muestran_como_texto(fases):
    """[AC4-004] Motivo de sanción y observación de incidente con código HTML o JavaScript."""
    motivo = '<script>alert("motivo")</script>'
    observacion = '<script>alert("observacion")</script>'
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out, una pregunta respondida `"No"` y la observación `<script>alert("observacion")</script>`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(1, observacion=observacion))
        # La Oficina aplica a Ana una sanción desde el 2027-03-02 hasta el 2027-03-31, con motivo `<script>alert("motivo")</script>`.
        _sancionar(ana, date(2027, 3, 2), date(2027, 3, 31), motivo)
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
            respuesta = client.get(url("sanciones_de", ana.pk))
            # y leer el HTML y el texto visible del historial.
            html = respuesta.content.decode("utf-8")
            historial = dom(html).primero("section", clase="linea-de-tiempo")
            texto = historial.texto if historial is not None else ""

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El HTML no contiene `<script>alert("motivo")</script>` sin escapar
            assert motivo not in html, "El motivo se inserta como HTML"
            # ni `<script>alert("observacion")</script>` sin escapar.
            assert observacion not in html, "La observación se inserta como HTML"
            # El texto visible muestra el motivo `<script>alert("motivo")</script>` tal como se escribió
            assert motivo in texto
            # y la observación `<script>alert("observacion")</script>` tal como se escribió.
            assert observacion in texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([ana, admin], [area])


def test_ac4_005_detalle_sin_rol_de_administrador(fases):
    """[AC4-005] Detalle sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        client_bruno = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        validador = _persona("vera@uach.cl", "Vera", "Valida", rol="VALIDADOR")
        client_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/` con los tres clientes HTTP.
            respuestas = [c.get(url("sanciones_de", ana.pk)) for c in (anonimo, client_bruno, client_validador)]

        with fases.verificacion():
            # Ninguna de las tres respuestas retorna `200 OK`
            assert [r.status_code for r in respuestas if r.status_code == 200] == []
            # ni contiene el motivo `"Dos incidentes en la sala"`.
            assert all("Dos incidentes en la sala" not in r.content.decode("utf-8") for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, client_bruno, client_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, validador], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Levantar una sanción antes de tiempo
# ---------------------------------------------------------------------------

def test_ac5_001_levantar_sancion_con_motivo(fases):
    """[AC5-001] Levantamiento de una sanción vigente con motivo antes de su término (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_levantar(sancion))

        with fases.verificacion():
            # La respuesta redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # La sanción de Ana sigue guardada
            guardadas = _sanciones(ana)
            assert [s.pk for s in guardadas] == [sancion.pk]
            # y está levantada
            assert guardadas[0].levantada_en is not None
            # con el motivo `"Se comprobó que el daño era previo"`.
            assert guardadas[0].motivo_levantamiento == "Se comprobó que el daño era previo"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac5_002_solicitante_vuelve_a_pedir_tras_el_levantamiento(fases):
    """[AC5-002] Solicitante con la sanción recién levantada que vuelve a pedir la sala."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        client_ana = cliente(ana)
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en otro cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_levantar(sancion))
            # Realizar `GET` al formulario de solicitud `/solicitar/` con la sesión de Ana.
            raiz = dom(client_ana.get(url("solicitar")))
            dias = celdas(raiz)

        with fases.verificacion():
            # El levantamiento redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # La página de Ana muestra el formulario de solicitud: el lunes 2027-03-22 se puede elegir en el calendario
            assert seleccionable(dias.get("2027-03-22")), "El formulario no ofrece el calendario tras levantar la sanción"
            # y no muestra el mensaje `"No puedes solicitar por ahora"`.
            assert titulo(raiz) != "No puedes solicitar por ahora", "La sanción levantada sigue bloqueando"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client_ana, client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac5_003_levantar_sin_motivo(fases):
    """[AC5-003] Levantamiento sin motivo o con solo espacios."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para levantar la sanción con el motivo vacío `""`
            vacio = client.post(url("sanciones_de", ana.pk), _datos_levantar(sancion, ""), follow=True)
            # y con el motivo de solo espacios `"   "`, siguiendo las redirecciones.
            espacios = client.post(url("sanciones_de", ana.pk), _datos_levantar(sancion, "   "), follow=True)

        with fases.verificacion():
            # La sanción no está levantada.
            sancion.refresh_from_db()
            assert sancion.levantada_en is None
            # Las dos respuestas avisan `"Escribe por qué se levanta la sanción."`.
            for r in (vacio, espacios):
                assert "Escribe por qué se levanta la sanción." in avisos(dom(r))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac5_004_segundo_levantamiento_no_sobrescribe(fases):
    """[AC5-004] Segundo levantamiento de una sanción ya levantada."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Dos administradores, Olga Pérez y Pedro Lagos, cada uno con la sesión iniciada en su cliente HTTP.
        olga = _administrador("olga@uach.cl", "Olga", "Pérez")
        pedro = _administrador("pedro@uach.cl", "Pedro", "Lagos")
        client_olga, client_pedro = cliente(olga), cliente(pedro)
        # Olga levanta la sanción desde el detalle de Ana, con motivo `"Se comprobó que el daño era previo"`.
        primera = client_olga.post(url("sanciones_de", ana.pk), _datos_levantar(sancion))
        assert primera.status_code == 302, "El levantamiento de Olga no se completó"

    try:
        with fases.ejecucion():
            # Pedro realiza `POST` al detalle de Ana para levantar la misma sanción, con motivo `"Error de registro"`.
            client_pedro.post(url("sanciones_de", ana.pk), _datos_levantar(sancion, "Error de registro"))

        with fases.verificacion():
            # La sanción sigue levantada con el motivo `"Se comprobó que el daño era previo"`
            sancion.refresh_from_db()
            assert sancion.motivo_levantamiento == "Se comprobó que el daño era previo"
            # y a nombre de Olga.
            assert sancion.levantada_por_id == olga.pk
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client_olga, client_pedro)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, olga, pedro], areas=[area])


def test_ac5_005_levantar_sin_rol_de_administrador(fases):
    """[AC5-005] Levantamiento sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        client_bruno = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        validador = _persona("vera@uach.cl", "Vera", "Valida", rol="VALIDADOR")
        client_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para levantar la sanción con motivo `"Levantamiento no autorizado"`, desde los tres clientes HTTP.
            for c in (anonimo, client_bruno, client_validador):
                c.post(url("sanciones_de", ana.pk), _datos_levantar(sancion, "Levantamiento no autorizado"))

        with fases.verificacion():
            # La sanción no está levantada.
            sancion.refresh_from_db()
            assert sancion.levantada_en is None, "Una cuenta sin rol de administrador levantó la sanción"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, client_bruno, client_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, validador], areas=[area])


def test_ac5_006_levantar_desde_el_listado(fases):
    """[AC5-006] Levantamiento desde el listado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/sanciones/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
            respuesta = client.post(url("panel_sanciones"), _datos_levantar(sancion))

        with fases.verificacion():
            # La respuesta redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # La sanción está levantada
            sancion.refresh_from_db()
            assert sancion.levantada_en is not None
            # con el motivo `"Se comprobó que el daño era previo"`
            assert sancion.motivo_levantamiento == "Se comprobó que el daño era previo"
            # y a nombre del administrador.
            assert sancion.levantada_por_id == admin.pk
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac5_007_levantar_desde_el_listado_sin_rol(fases):
    """[AC5-007] Levantamiento desde el listado sin sesión o con una cuenta sin rol de administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", [area])
        client_bruno = cliente(bruno)
        # Un validador, con la sesión iniciada en un tercer cliente HTTP.
        validador = _persona("vera@uach.cl", "Vera", "Valida", rol="VALIDADOR")
        client_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/sanciones/` para levantar la sanción con motivo `"Levantamiento no autorizado"`, desde los tres clientes HTTP.
            for c in (anonimo, client_bruno, client_validador):
                c.post(url("panel_sanciones"), _datos_levantar(sancion, "Levantamiento no autorizado"))

        with fases.verificacion():
            # La sanción no está levantada.
            sancion.refresh_from_db()
            assert sancion.levantada_en is None, "Una cuenta sin rol de administrador levantó la sanción desde el listado"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, client_bruno, client_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, bruno, validador], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac5_008_identificador_de_sancion_manipulado(fases):
    """[AC5-008] Levantamiento con un identificador de sanción manipulado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para levantar la sanción `abc`, con el motivo `"Se comprobó que el daño era previo"`,
            datos = _datos_levantar(sancion)
            texto = client.post(url("sanciones_de", ana.pk), {**datos, "sancion": "abc"})
            # y la sanción vacía `""`, con el mismo motivo.
            vacia = client.post(url("sanciones_de", ana.pk), {**datos, "sancion": ""})

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `404 Not Found`.
            assert [texto.status_code, vacia.status_code] == [404, 404]
            # La sanción de Ana no está levantada.
            sancion.refresh_from_db()
            assert sancion.levantada_en is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Registro del administrador, la fecha y la hora
# ---------------------------------------------------------------------------

def test_ac6_001_aplicacion_registra_administrador_fecha_y_hora(fases):
    """[AC6-001] Aplicación de una sanción desde el detalle (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La administradora Olga Pérez, con la sesión iniciada en un cliente HTTP.
        olga = _administrador("olga@uach.cl", "Olga", "Pérez")
        client = cliente(olga)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_aplicar())

        with fases.verificacion():
            # La respuesta redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # La sanción guardada registra a Olga como quien la aplicó
            sancion = _sanciones(ana)[0]
            assert sancion.creada_por_id == olga.pk
            # y la fecha y hora `2027-03-10 15:00`, hora de Chile.
            assert timezone.localtime(sancion.creada_en).strftime("%Y-%m-%d %H:%M") == "2027-03-10 15:00"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, olga], areas=[area])


def test_ac6_002_levantamiento_registra_administrador_fecha_y_hora(fases):
    """[AC6-002] Levantamiento de una sanción."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 3, 5), time(10, 0))
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        sancion = _sancionar(ana, date(2027, 3, 1), date(2027, 3, 31))
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)
        # La administradora Olga Pérez, con la sesión iniciada en un cliente HTTP.
        olga = _administrador("olga@uach.cl", "Olga", "Pérez")
        client = cliente(olga)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
            respuesta = client.post(url("sanciones_de", ana.pk), _datos_levantar(sancion))

        with fases.verificacion():
            # La respuesta redirige con código HTTP `302 Found`.
            assert respuesta.status_code == 302
            # La sanción registra a Olga como quien la levantó
            sancion.refresh_from_db()
            assert sancion.levantada_por_id == olga.pk
            # y la fecha y hora `2027-03-10 15:00`, hora de Chile.
            assert sancion.levantada_en is not None
            assert timezone.localtime(sancion.levantada_en).strftime("%Y-%m-%d %H:%M") == "2027-03-10 15:00"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, olga], areas=[area])


def test_ac6_003_aplicacion_y_levantamiento_por_distintos_administradores(fases):
    """[AC6-003] Sanción aplicada por un administrador y levantada por otro."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(date(2027, 3, 5), time(10, 0))
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Dos administradores, Olga Pérez y Pedro Lagos, cada uno con la sesión iniciada en su cliente HTTP.
        olga = _administrador("olga@uach.cl", "Olga", "Pérez")
        pedro = _administrador("pedro@uach.cl", "Pedro", "Lagos")
        client_olga, client_pedro = cliente(olga), cliente(pedro)
        # Olga aplica a Ana, desde el detalle, una sanción desde el 2027-03-05 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
        aplicada = client_olga.post(url("sanciones_de", ana.pk), _datos_aplicar(inicio="2027-03-05", termino="2027-03-31"))
        assert aplicada.status_code == 302, "La aplicación de Olga no se completó"
        sancion = _sanciones(ana)[0]
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _avanzar(reloj, HOY)

    try:
        with fases.ejecucion():
            # Pedro realiza `POST` al detalle de Ana para levantar la sanción, con motivo `"Se comprobó que el daño era previo"`.
            client_pedro.post(url("sanciones_de", ana.pk), _datos_levantar(sancion))

        with fases.verificacion():
            sancion.refresh_from_db()
            # La sanción registra a Olga como quien la aplicó
            assert sancion.creada_por_id == olga.pk
            # con la fecha y hora `2027-03-05 10:00`.
            assert timezone.localtime(sancion.creada_en).strftime("%Y-%m-%d %H:%M") == "2027-03-05 10:00"
            # La sanción registra a Pedro como quien la levantó
            assert sancion.levantada_por_id == pedro.pk
            # con la fecha y hora `2027-03-10 15:00`.
            assert sancion.levantada_en is not None
            assert timezone.localtime(sancion.levantada_en).strftime("%Y-%m-%d %H:%M") == "2027-03-10 15:00"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client_olga, client_pedro)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, olga, pedro], areas=[area])


def test_ac6_004_registro_en_hora_de_chile(fases):
    """[AC6-004] Aplicación a las 23:30, hora de Chile."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 23:30, hora de Chile.
        reloj = _reloj(HOY, time(23, 30))
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            client.post(url("sanciones_de", ana.pk), _datos_aplicar())
            # Realizar `GET` al detalle de Ana
            raiz = dom(client.get(url("sanciones_de", ana.pk)))
            # y leer la sanción del historial.
            evento = _evento_con(_eventos(raiz, "sancion"), "Dos incidentes en la sala")
            puesta = next((p.texto for p in evento.buscar("p") if p.texto.startswith("Puesta por")), "") if evento else ""

        with fases.verificacion():
            # El historial muestra que la sanción se aplicó el `10/03/2027`
            assert " el 10/03/2027 " in f"{puesta} ", f"Registro mostrado: {puesta!r}"
            # a las `23:30`.
            assert puesta.endswith(" 23:30"), f"Registro mostrado: {puesta!r}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac6_005_aplicacion_desde_el_admin_de_django(fases):
    """[AC6-005] Aplicación de una sanción desde el panel de Django `/admin/`."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # El superusuario, con la sesión iniciada en un cliente HTTP.
        soporte = _superusuario()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Realizar `POST` al alta de sanciones de `/admin/` con Ana, el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            client.post(url("admin:personas_sancion_add"), _datos_admin(ana))

        with fases.verificacion():
            # Ana tiene una sanción guardada
            sanciones = _sanciones(ana)
            assert len(sanciones) == 1, "El alta en /admin/ no guardó la sanción"
            # que registra al superusuario como quien la aplicó
            assert sanciones[0].creada_por_id == soporte.pk
            # y la fecha y hora `2027-03-10 15:00`, hora de Chile.
            assert timezone.localtime(sanciones[0].creada_en).strftime("%Y-%m-%d %H:%M") == "2027-03-10 15:00"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, soporte], areas=[area])


# ---------------------------------------------------------------------------
# AC7 — Notificación al sancionado
# ---------------------------------------------------------------------------

def test_ac7_001_aviso_con_motivo_y_periodo(fases, django_capture_on_commit_callbacks):
    """[AC7-001] Aplicación de una sanción desde el detalle (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # La bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            with django_capture_on_commit_callbacks(execute=True):
                client.post(url("sanciones_de", ana.pk), _datos_aplicar())

        with fases.verificacion():
            # Se envía un único correo
            assert len(mail.outbox) == 1, f"Se enviaron {len(mail.outbox)} correos"
            # dirigido a Ana.
            assert mail.outbox[0].to == ["ana@uach.cl"]
            # El correo contiene el motivo `"Dos incidentes en la sala"`,
            assert "Dos incidentes en la sala" in mail.outbox[0].body
            # el periodo `del 10 al 20 de marzo`
            assert "del 10 al 20 de marzo" in mail.outbox[0].body
            # y el día de término `sábado 20 de marzo de 2027`.
            assert "sábado 20 de marzo de 2027" in mail.outbox[0].body
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


def test_ac7_002_aplicacion_rechazada_sin_aviso(fases, django_capture_on_commit_callbacks):
    """[AC7-002] Aplicación rechazada por motivo vacío."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # La bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para aplicar una sanción del 2027-03-10 al 2027-03-20 con el motivo vacío `""`.
            with django_capture_on_commit_callbacks(execute=True):
                client.post(url("sanciones_de", ana.pk), _datos_aplicar(motivo=""))

        with fases.verificacion():
            # Ana no tiene ninguna sanción guardada.
            assert _sanciones(ana) == []
            # No se envía ningún correo.
            assert mail.outbox == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac7_003_aviso_de_sancion_creada_en_el_admin(fases, django_capture_on_commit_callbacks):
    """[AC7-003] Sanción aplicada desde el panel de Django `/admin/`."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # El superusuario, con la sesión iniciada en un cliente HTTP.
        soporte = _superusuario()
        client = cliente(soporte)
        # La bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` al alta de sanciones de `/admin/` con Ana, el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            with django_capture_on_commit_callbacks(execute=True):
                client.post(url("admin:personas_sancion_add"), _datos_admin(ana))

        with fases.verificacion():
            # Ana tiene una sanción guardada.
            assert len(_sanciones(ana)) == 1, "El alta en /admin/ no guardó la sanción"
            # Se envía un único correo
            assert len(mail.outbox) == 1, "La sanción creada en /admin/ no avisa a la persona"
            # dirigido a Ana.
            assert mail.outbox[0].to == ["ana@uach.cl"]
            # El correo contiene el motivo `"Dos incidentes en la sala"`,
            assert "Dos incidentes en la sala" in mail.outbox[0].body
            # el periodo `del 10 al 20 de marzo`
            assert "del 10 al 20 de marzo" in mail.outbox[0].body
            # y el día de término `sábado 20 de marzo de 2027`.
            assert "sábado 20 de marzo de 2027" in mail.outbox[0].body
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, soporte], areas=[area])


def test_ac7_004_aplicacion_con_el_correo_caido(fases, django_capture_on_commit_callbacks):
    """[AC7-004] Aplicación con el correo caído."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un administrador, con la sesión iniciada en un cliente HTTP.
        admin = _administrador()
        client = cliente(admin)
        # El envío de correo falla con un error de conexión.
        caido = mock.patch("django.core.mail.backends.locmem.EmailBackend.send_messages",
                           side_effect=ConnectionRefusedError("Correo caído"))
        caido.start()

    try:
        with fases.ejecucion():
            # Realizar `POST` al detalle de Ana para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
            respuesta = error = None
            try:
                with django_capture_on_commit_callbacks(execute=True):
                    respuesta = client.post(url("sanciones_de", ana.pk), _datos_aplicar())
            except Exception as e:  # el aviso corre dentro de la petición: lo que lanza es un 500
                error = e

        with fases.verificacion():
            # La respuesta no es un error del servidor.
            assert error is None, f"El fallo del correo llega a la respuesta: {error!r}"
            assert respuesta.status_code < 500
            # Ana tiene una sola sanción guardada.
            assert len(_sanciones(ana)) == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el envío de correo.
            caido.stop()
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, admin], areas=[area])


# ---------------------------------------------------------------------------
# AC8 — Incidentes y duración que gatillan una sanción
# ---------------------------------------------------------------------------

@pytest.mark.decision_pendiente
def test_ac8_001_sancion_automatica_al_llegar_al_umbral(fases):
    """[AC8-001] Solicitante que llega al número de incidentes que gatilla una sanción."""
    from configuracion.models import Parametros

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un umbral de `3` incidentes para sancionar.
        umbral = 3
        # Reglas con la duración de la sanción en `30` días.
        parametros = Parametros.cargar()
        duracion_original = parametros.dias_sancion
        Parametros.objects.filter(pk=parametros.pk).update(dias_sancion=30)
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y dos preguntas respondidas `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(umbral - 1))
        # Una reserva aceptada de Ana para el miércoles 2027-03-10, ya terminada y sin check-out.
        codigo = _reserva(ana, area, HOY).solicitudes_bloques.first().ticket
        envio = _envio_checkout(1)
        # Un miembro del personal de apoyo, con la sesión iniciada en un cliente HTTP.
        apoyo = _persona("pablo@uach.cl", "Pablo", "Muñoz", rol="APOYO")
        client = cliente(apoyo)

    try:
        with fases.ejecucion():
            # El personal de apoyo registra el check-out de la reserva de Ana del 2027-03-10 con una pregunta respondida `"No"`.
            pytest.skip("Pendiente de implementación")
            client.post(url("checkout_apoyo", codigo), envio)

        with fases.verificacion():
            vigentes = [s for s in _sanciones(ana) if s.levantada_en is None]
            # Ana tiene una sanción vigente
            assert len(vigentes) == 1
            # desde el `2027-03-10`
            assert vigentes[0].inicio.isoformat() == "2027-03-10"
            # hasta el `2027-04-08`,
            assert vigentes[0].termino.isoformat() == "2027-04-08"
            # que no aplicó ningún administrador.
            assert vigentes[0].creada_por_id is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar la duración de la sanción en Reglas.
            Parametros.objects.filter(pk=parametros.pk).update(dias_sancion=duracion_original)
            # Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, apoyo], [area])


@pytest.mark.decision_pendiente
def test_ac8_002_sin_sancion_bajo_el_umbral(fases):
    """[AC8-002] Solicitante que queda un incidente por debajo de ese número."""
    from configuracion.models import Parametros

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y la solicitante Ana Rojas de esa área.
        area = crear_area("Decanatura")
        ana = _persona("ana@uach.cl", "Ana", "Rojas", [area])
        # Un umbral de `3` incidentes para sancionar.
        umbral = 3
        # Reglas con la duración de la sanción en `30` días.
        parametros = Parametros.cargar()
        duracion_original = parametros.dias_sancion
        Parametros.objects.filter(pk=parametros.pk).update(dias_sancion=30)
        # Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y una pregunta respondida `"No"`.
        _checkout(_reserva(ana, area, date(2027, 3, 1)), _noes(umbral - 2))
        # Una reserva aceptada de Ana para el miércoles 2027-03-10, ya terminada y sin check-out.
        codigo = _reserva(ana, area, HOY).solicitudes_bloques.first().ticket
        envio = _envio_checkout(1)
        # Un miembro del personal de apoyo, con la sesión iniciada en un cliente HTTP.
        apoyo = _persona("pablo@uach.cl", "Pablo", "Muñoz", rol="APOYO")
        client = cliente(apoyo)

    try:
        with fases.ejecucion():
            # El personal de apoyo registra el check-out de la reserva de Ana del 2027-03-10 con una pregunta respondida `"No"`.
            pytest.skip("Pendiente de implementación")
            client.post(url("checkout_apoyo", codigo), envio)

        with fases.verificacion():
            # Ana no tiene ninguna sanción.
            assert _sanciones(ana) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar la duración de la sanción en Reglas.
            Parametros.objects.filter(pk=parametros.pk).update(dias_sancion=duracion_original)
            # Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
            _limpiar([ana, apoyo], [area])
