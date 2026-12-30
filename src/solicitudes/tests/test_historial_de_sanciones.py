"""US-10: Historial de Sanciones (para el solicitante)."""

from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.utils import timezone

from utiles_pruebas import (
    CLAVE, celdas, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, ficha, post_confirmacion,
    preparar_confirmacion, seleccionable, solicitud_directa, titulo, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us10]

# Miércoles: los casos fijan "hoy" en este día para que las fechas no dependan
# del día de ejecución.
HOY = date(2027, 3, 10)
# La primera semana que se puede pedir el 2027-03-10 a las 15:00 (US-02).
LUNES = date(2027, 3, 22)

MOTIVO = "Tres inasistencias en febrero"
BLOQUEADO = "No puedes solicitar por ahora"
AVISO = "Tienes una sanción vigente"
REHABILITA = "jueves 1 de abril de 2027"


# ---------------------------------------------------------------------------
# Ayudas propias de US-10
# ---------------------------------------------------------------------------

def _reloj(hora=time(15, 0), dia=HOY):
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. Devuelve la
    hora en UTC, como `timezone.now()`: así un día calculado en UTC se nota a
    las 23:59 de Chile (AC5-002)."""
    momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
    reloj = mock.patch("django.utils.timezone.now", return_value=momento)
    reloj.start()
    return reloj


def _sancionar(usuario, inicio, termino, motivo=MOTIVO):
    """Una sanción con las reglas que aplica el sistema al crearla (`Sancion.clean`,
    también en /admin/): sin inicio futuro ni cruces. Se importa aquí: el modelo
    llegó con US-10 y en los commits anteriores no existe."""
    from personas.models import Sancion

    sancion = Sancion(usuario=usuario, motivo=motivo, inicio=inicio, termino=termino)
    sancion.full_clean()
    sancion.save()
    return sancion


def _levantar(sancion, motivo):
    """Levanta la sanción con el servicio que usa el panel del administrador."""
    from personas.services import levantar

    return levantar(sancion, None, motivo)


def _seccion(raiz, nombre):
    """Lo que sigue al `<h2>` con ese nombre dentro de `<main>`: la tabla o el aviso de vacío."""
    main = raiz.primero("main")
    hijos = [h for h in (main.hijos if main is not None else []) if not isinstance(h, str)]
    for i, hijo in enumerate(hijos):
        if hijo.tag == "h2" and hijo.texto == nombre:
            return hijos[i + 1] if i + 1 < len(hijos) else None
    return None


def _sanciones(seccion):
    """Las filas de una sección de Mis sanciones: motivo y fechas del periodo."""
    if seccion is None or seccion.tag != "table":
        return []
    cuerpo = seccion.primero("tbody")
    filas = []
    for tr in (cuerpo.buscar("tr") if cuerpo is not None else []):
        motivo = tr.primero("td", data_titulo="Motivo")
        periodo = tr.primero("td", data_titulo="Periodo")
        filas.append({
            "motivo": motivo.texto if motivo is not None else None,
            "fechas": [t.texto for t in periodo.buscar("time")] if periodo is not None else [],
        })
    return filas


def _franja(raiz):
    """El texto de la franja de aviso de sanción, o None."""
    franja = raiz.primero("div", clase="franja-sancion")
    return franja.texto if franja is not None else None


def _texto(raiz):
    """El texto del cuerpo de la página."""
    return (raiz.primero("body") or raiz).texto


def _campos(main):
    """Los controles para elegir área, fecha o bloques, y los días del calendario que se pueden elegir."""
    if main is None:
        return []
    nombres = {"area", "fecha", "bloques"}
    controles = [n for n in main.buscar() if n.tag in ("input", "select") and n.attrs.get("name") in nombres]
    dias = [td for td in celdas(main).values() if seleccionable(td)]
    return controles + dias


def _botones(main):
    """Los botones de envío dentro de `<main>`."""
    if main is None:
        return []
    return main.buscar("button") + [n for n in main.buscar("input") if n.attrs.get("type") == "submit"]


def _validador(correo="vera@uach.cl"):
    from personas.models import Rol

    return crear_usuario(correo, roles=[Rol.VALIDADOR], nombre="Vera", apellido="Valida")


def _administrador(correo="oficina@uach.cl"):
    from personas.models import Rol

    return crear_usuario(correo, roles=[Rol.ADMINISTRADOR], nombre="Olga", apellido="Oficina")


def _aprobada(solicitante, area, fecha, validador):
    """Una solicitud aprobada desde el panel del validador (US-07), la vía del sistema."""
    solicitud = solicitud_directa(solicitante, area, fecha, [_bloque(fecha, "08:10")])
    client_v = cliente(validador)
    respuesta = client_v.post(url("resolver_solicitud"), {"accion": "aprobar", "solicitud": solicitud.pk, "motivo": ""})
    cerrar(client_v)
    assert respuesta.status_code == 200, f"El panel no pudo aprobar la solicitud #{solicitud.pk}"
    solicitud.refresh_from_db()
    return solicitud


def _estado_en_historial(respuesta, solicitud):
    """El nombre del estado de la fila `#id` en Mis solicitudes, o None."""
    tabla = dom(respuesta).primero("table", clase="historial")
    cuerpo = tabla.primero("tbody") if tabla is not None else None
    for tr in (cuerpo.buscar("tr") if cuerpo is not None else []):
        numero = tr.primero("td", data_titulo="N.º")
        if numero is not None and numero.texto == f"#{solicitud.pk}":
            span = tr.primero("span", clase="estado")
            return span.texto if span is not None else None
    return None


def _horarios(respuesta):
    """Los horarios («08:10 - 09:40») que ofrece la lista de bloques del día."""
    return [label.attrs.get("data-hora", "") for label in dom(respuesta).buscar("label", clase="tarjeta-bloque")]


def _solicitudes(usuario):
    from solicitudes.models import Solicitud

    return list(Solicitud.objects.filter(solicitante=usuario))


# ---------------------------------------------------------------------------
# AC1 — Sanción vigente con motivo, inicio y término
# ---------------------------------------------------------------------------

def test_ac1_001_sancion_vigente_con_motivo_inicio_y_termino(fases):
    """[AC1-001] Sanción vigente en Mis sanciones con su motivo, su fecha de inicio y su fecha de término (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la sección de la sanción vigente.
            vigentes = _sanciones(_seccion(dom(respuesta), "Vigente"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La sección de la sanción vigente muestra una sola sanción
            assert len(vigentes) == 1, f"Sanciones vigentes mostradas: {vigentes}"
            # con el motivo `"Tres inasistencias en febrero"`,
            assert vigentes[0]["motivo"] == "Tres inasistencias en febrero"
            # la fecha de inicio `01/03/2027`
            assert vigentes[0]["fechas"][:1] == ["01/03/2027"], f"Fechas del periodo: {vigentes[0]['fechas']}"
            # y la fecha de término `31/03/2027`.
            assert vigentes[0]["fechas"][1:2] == ["31/03/2027"], f"Fechas del periodo: {vigentes[0]['fechas']}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_002_sancion_que_empieza_hoy_es_vigente(fases):
    """[AC1-002] Sanción que empieza el mismo día de la consulta."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Inasistencia del 2027-03-09"`.
        _sancionar(solicitante, date(2027, 3, 10), date(2027, 4, 8), "Inasistencia del 2027-03-09")
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la sección de la sanción vigente.
            vigentes = _sanciones(_seccion(dom(respuesta), "Vigente"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La sección de la sanción vigente muestra la sanción con el motivo `"Inasistencia del 2027-03-09"`
            assert [s["motivo"] for s in vigentes] == ["Inasistencia del 2027-03-09"], \
                "La sanción que empieza hoy no aparece como vigente"
            # y la fecha de inicio `10/03/2027`.
            assert vigentes[0]["fechas"][:1] == ["10/03/2027"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_003_sancion_levantada_no_se_muestra_vigente(fases):
    """[AC1-003] Sanción levantada por la Oficina antes de su término."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 3, 5))
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        sancion = _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
        _levantar(sancion, "Error en el registro de asistencia")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la sección de la sanción vigente.
            vigentes = _sanciones(_seccion(dom(respuesta), "Vigente"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Ninguna sanción aparece como vigente.
            assert vigentes == [], f"La sanción levantada aparece como vigente: {vigentes}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_004_motivo_con_html_se_muestra_como_texto(fases):
    """[AC1-004] Motivo con código HTML o JavaScript."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"<script>alert('sancion')</script> Inasistencias"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31), "<script>alert('sancion')</script> Inasistencias")
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer el HTML de la página.
            html = respuesta.content.decode("utf-8")
            vigentes = _sanciones(_seccion(dom(html), "Vigente"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página no contiene el elemento `<script>alert('sancion')</script>`.
            assert "<script>alert('sancion')</script>" not in html, "El motivo se inserta como HTML"
            # El motivo se muestra como texto: `<script>alert('sancion')</script> Inasistencias`.
            assert [s["motivo"] for s in vigentes] == ["<script>alert('sancion')</script> Inasistencias"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Formulario bloqueado con mensaje y fecha de habilitación
# ---------------------------------------------------------------------------

def test_ac2_001_formulario_bloqueado_con_mensaje_y_fecha(fases):
    """[AC2-001] Formulario de solicitud con una sanción vigente (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`
            respuesta = client.get(url("solicitar"))
            # y leer la página.
            raiz = dom(respuesta)
            main = raiz.primero("main")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página no ofrece campos para elegir la fecha o los bloques.
            assert _campos(main) == [], "La página ofrece el formulario de solicitud a un solicitante sancionado"
            # La página no ofrece un botón para avanzar o enviar la solicitud.
            assert _botones(main) == [], "La página ofrece un botón para avanzar o enviar la solicitud"
            # La página muestra el mensaje `"No puedes solicitar por ahora"`
            assert titulo(raiz) == "No puedes solicitar por ahora"
            # y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
            assert ficha(raiz).get("Podrás solicitar") == "Desde el jueves 1 de abril de 2027", f"Ficha: {ficha(raiz)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac2_002_sancion_aplicada_a_mitad_del_formulario(fases):
    """[AC2-002] Sanción aplicada con el formulario ya recorrido hasta el último paso."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # El solicitante recorre los pasos del formulario hasta el último, sin sanción, con el lunes 2027-03-22 y el bloque de 08:10 a 09:40.
        client.get(url("solicitar"))
        preparar_confirmacion(client, LUNES, bloques[:1])
        # La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 10), date(2027, 3, 31))

    try:
        with fases.ejecucion():
            # Enviar el último paso del formulario con `POST` a `/solicitar/?paso=3`
            respuesta = post_confirmacion(client)
            # y leer la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # El solicitante no tiene ninguna solicitud guardada.
            assert _solicitudes(solicitante) == [], "El envío final guardó la solicitud de un solicitante sancionado"
            # La página muestra el mensaje `"No puedes solicitar por ahora"`.
            assert titulo(raiz) == "No puedes solicitar por ahora", f"Código {respuesta.status_code}, título {titulo(raiz)!r}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac2_003_entrada_por_area_bloqueada(fases):
    """[AC2-003] Entrada al formulario por el área del solicitante."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Dos áreas activas y un solicitante de ambas, con la sesión iniciada en un cliente HTTP.
        areas = [crear_area("Decanatura"), crear_area("Educación Continua Online")]
        solicitante = crear_usuario("rosa@uach.cl", areas=areas)
        client = cliente(solicitante)
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/`, la entrada del formulario por el área
            respuesta = client.get(url("solicitar_area"))
            # y leer la página.
            raiz = dom(respuesta)
            main = raiz.primero("main")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página no ofrece campos para elegir el área, la fecha o los bloques.
            assert _campos(main) == [], "La elección del área se ofrece a un solicitante sancionado"
            # La página no ofrece un botón para avanzar o enviar la solicitud.
            assert _botones(main) == [], "La página ofrece un botón para avanzar o enviar la solicitud"
            # La página muestra el mensaje `"No puedes solicitar por ahora"`
            assert titulo(raiz) == "No puedes solicitar por ahora"
            # y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
            assert ficha(raiz).get("Podrás solicitar") == "Desde el jueves 1 de abril de 2027", f"Ficha: {ficha(raiz)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y las áreas de prueba.
            eliminar(usuarios=[solicitante], areas=areas)


def test_ac2_004_formulario_tras_levantar_la_sancion(fases):
    """[AC2-004] Formulario de solicitud después de que la Oficina levanta la sanción."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 3, 5))
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        for hora in ("08:10", "09:40"):
            _bloque(LUNES, hora)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        sancion = _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
        _levantar(sancion, "Error en el registro de asistencia")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`
            respuesta = client.get(url("solicitar"))
            # y leer la página.
            raiz = dom(respuesta)
            dias = celdas(raiz)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página ofrece el formulario de solicitud: el lunes 2027-03-22 se puede elegir en el calendario.
            assert seleccionable(dias.get("2027-03-22")), "El formulario no ofrece el calendario tras levantar la sanción"
            # La página no muestra el mensaje `"No puedes solicitar por ahora"`.
            assert titulo(raiz) != "No puedes solicitar por ahora", "La sanción levantada sigue bloqueando el formulario"
            # La página no muestra el aviso `"Tienes una sanción vigente"`.
            assert AVISO not in _texto(raiz)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Aviso de sanción visible al iniciar sesión
# ---------------------------------------------------------------------------

def test_ac3_001_aviso_visible_al_iniciar_sesion(fases):
    """[AC3-001] Aviso de sanción en la página de llegada al iniciar sesión (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con contraseña conocida.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area], clave=CLAVE)
        # Un cliente HTTP sin sesión.
        client = cliente()
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Enviar el correo y la contraseña del solicitante con `POST` a `/solicitante/entrar/`
            ingreso = client.post(url("login_solicitante"), {"username": "rosa@uach.cl", "password": CLAVE})
            # siguiendo la redirección (`HX-Redirect`)
            respuesta = client.get(ingreso.get("HX-Redirect") or ingreso.get("Location") or url("solicitar"), follow=True)
            # y leer la página de llegada.
            texto = _texto(dom(respuesta))

        with fases.verificacion():
            # La página de llegada responde `200 OK`.
            assert respuesta.status_code == 200
            # La página de llegada muestra el aviso `"Tienes una sanción vigente"`
            assert AVISO in texto, f"Sin aviso de sanción al ingresar (ingreso {ingreso.status_code})"
            # con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
            assert REHABILITA in texto, "El aviso no dice desde qué día puede volver a solicitar"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_002_aviso_visible_fuera_del_formulario(fases):
    """[AC3-002] Aviso de sanción en las páginas del solicitante distintas del formulario."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            historial = client.get(url("mis_solicitudes"))
            # y leer su página.
            franja_historial = _franja(dom(historial))
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            sanciones = client.get(url("mis_sanciones"))
            # y leer su página.
            franja_sanciones = _franja(dom(sanciones))

        with fases.verificacion():
            # Mis solicitudes muestra la franja de aviso de sanción
            assert franja_historial is not None, "Mis solicitudes no muestra el aviso de sanción"
            # con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
            assert REHABILITA in franja_historial
            # Mis sanciones muestra la franja de aviso de sanción
            assert franja_sanciones is not None, "Mis sanciones no muestra el aviso de sanción"
            # con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
            assert REHABILITA in franja_sanciones
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_003_sin_sancion_propia_no_hay_aviso(fases):
    """[AC3-003] Solicitante sin sanción mientras otro solicitante está sancionado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y dos solicitantes de esa área, A y B.
        area = crear_area("Decanatura")
        a = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana")
        b = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto")
        # La Oficina aplica a B una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(b, date(2027, 3, 1), date(2027, 3, 31))
        # Sesión de A, sin sanciones, iniciada en un cliente HTTP.
        client = cliente(a)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`
            formulario = client.get(url("solicitar"), follow=True)
            # y leer su página.
            texto_formulario = _texto(dom(formulario))
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            historial = client.get(url("mis_solicitudes"))
            # y leer su página.
            texto_historial = _texto(dom(historial))

        with fases.verificacion():
            # El formulario de solicitud no muestra el aviso `"Tienes una sanción vigente"`.
            assert AVISO not in texto_formulario, "El formulario avisa una sanción que no es del usuario"
            # Mis solicitudes no muestra el aviso `"Tienes una sanción vigente"`.
            assert AVISO not in texto_historial, "Mis solicitudes avisa una sanción que no es del usuario"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[a, b], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Consulta de las sanciones pasadas
# ---------------------------------------------------------------------------

def test_ac4_001_sanciones_pasadas_con_motivo_y_periodo(fases):
    """[AC4-001] Consulta de las sanciones pasadas en Mis sanciones con su motivo y su periodo (Happy Path)."""
    with fases.setup():
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 1, 4))
        # La Oficina aplica al solicitante la sanción A desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
        _sancionar(solicitante, date(2027, 1, 4), date(2027, 1, 15), "Dos inasistencias en diciembre")
        # Reloj avanzado al lunes 2027-02-01 a las 10:00, hora de Chile.
        reloj.stop()
        reloj = _reloj(time(10, 0), date(2027, 2, 1))
        # La Oficina aplica al solicitante la sanción B desde el 2027-02-01 hasta el 2027-02-10, con motivo `"Cancelación en la semana de la reserva"`.
        _sancionar(solicitante, date(2027, 2, 1), date(2027, 2, 10), "Cancelación en la semana de la reserva")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la sección de las sanciones anteriores.
            pasadas = {s["motivo"]: s["fechas"] for s in _sanciones(_seccion(dom(respuesta), "Anteriores"))}

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La sección de las sanciones anteriores muestra dos sanciones.
            assert len(pasadas) == 2, f"Sanciones anteriores mostradas: {pasadas}"
            # La sanción A muestra el motivo `"Dos inasistencias en diciembre"`
            assert "Dos inasistencias en diciembre" in pasadas
            # y el periodo del `04/01/2027` al `15/01/2027`.
            assert pasadas["Dos inasistencias en diciembre"] == ["04/01/2027", "15/01/2027"]
            # La sanción B muestra el motivo `"Cancelación en la semana de la reserva"`
            assert "Cancelación en la semana de la reserva" in pasadas
            # y el periodo del `01/02/2027` al `10/02/2027`.
            assert pasadas["Cancelación en la semana de la reserva"] == ["01/02/2027", "10/02/2027"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac4_002_sancion_levantada_entre_las_pasadas(fases):
    """[AC4-002] Sanción levantada por la Oficina antes de su término."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 3, 5))
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        sancion = _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
        _levantar(sancion, "Error en el registro de asistencia")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la sección de las sanciones anteriores.
            pasadas = _sanciones(_seccion(dom(respuesta), "Anteriores"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La sección de las sanciones anteriores muestra la sanción levantada
            assert len(pasadas) == 1, f"Sanciones anteriores mostradas: {pasadas}"
            # con el motivo `"Tres inasistencias en febrero"`
            assert pasadas[0]["motivo"] == "Tres inasistencias en febrero"
            # y el periodo del `01/03/2027` al `31/03/2027`.
            assert pasadas[0]["fechas"] == ["01/03/2027", "31/03/2027"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac4_003_vigente_y_pasadas_en_su_seccion(fases):
    """[AC4-003] Sanción vigente junto a sanciones pasadas."""
    with fases.setup():
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 1, 4))
        # La Oficina aplica al solicitante la sanción A desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
        _sancionar(solicitante, date(2027, 1, 4), date(2027, 1, 15), "Dos inasistencias en diciembre")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # La Oficina aplica al solicitante la sanción B desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            raiz = dom(respuesta)
            # y leer la sección de la sanción vigente
            vigentes = [s["motivo"] for s in _sanciones(_seccion(raiz, "Vigente"))]
            # y la sección de las sanciones anteriores.
            pasadas = [s["motivo"] for s in _sanciones(_seccion(raiz, "Anteriores"))]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La sección de la sanción vigente muestra solo la sanción B, con motivo `"Tres inasistencias en febrero"`.
            assert vigentes == ["Tres inasistencias en febrero"], f"Vigentes: {vigentes}"
            # La sección de las sanciones anteriores muestra solo la sanción A, con motivo `"Dos inasistencias en diciembre"`.
            assert pasadas == ["Dos inasistencias en diciembre"], f"Anteriores: {pasadas}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac4_004_sanciones_de_otro_solicitante(fases):
    """[AC4-004] Sanciones de otro solicitante."""
    with fases.setup():
        # Un área activa y dos solicitantes de esa área, A y B.
        area = crear_area("Decanatura")
        a = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana")
        b = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto")
        # Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
        reloj = _reloj(time(10, 0), date(2027, 1, 4))
        # La Oficina aplica a A una sanción desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
        _sancionar(a, date(2027, 1, 4), date(2027, 1, 15), "Dos inasistencias en diciembre")
        # Reloj avanzado al lunes 2027-01-18 a las 10:00, hora de Chile.
        reloj.stop()
        reloj = _reloj(time(10, 0), date(2027, 1, 18))
        # La Oficina aplica a B una sanción desde el 2027-01-18 hasta el 2027-01-29, con motivo `"Inasistencias de otra cuenta"`.
        _sancionar(b, date(2027, 1, 18), date(2027, 1, 29), "Inasistencias de otra cuenta")
        # Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj.stop()
        reloj = _reloj()
        # La Oficina aplica a B una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Sanción vigente de otra cuenta"`.
        _sancionar(b, date(2027, 3, 1), date(2027, 3, 31), "Sanción vigente de otra cuenta")
        # Sesión de A iniciada en un cliente HTTP.
        client = cliente(a)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/`
            respuesta = client.get(url("mis_sanciones"))
            # y leer la página.
            raiz = dom(respuesta)
            motivos = [s["motivo"] for nombre in ("Vigente", "Anteriores") for s in _sanciones(_seccion(raiz, nombre))]
            vigentes = _sanciones(_seccion(raiz, "Vigente"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página muestra la sanción propia, con motivo `"Dos inasistencias en diciembre"`.
            assert "Dos inasistencias en diciembre" in motivos
            # La página no muestra el motivo `"Inasistencias de otra cuenta"`.
            assert "Inasistencias de otra cuenta" not in respuesta.content.decode("utf-8"), "Se ve una sanción pasada ajena"
            # La página no muestra el motivo `"Sanción vigente de otra cuenta"`.
            assert "Sanción vigente de otra cuenta" not in respuesta.content.decode("utf-8"), "Se ve una sanción vigente ajena"
            # Ninguna sanción aparece como vigente.
            assert vigentes == [], f"Vigentes: {vigentes}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las sanciones, los usuarios y el área de prueba.
            eliminar(usuarios=[a, b], areas=[area])


def test_ac4_005_mis_sanciones_sin_sesion(fases):
    """[AC4-005] Consulta de Mis sanciones sin sesión."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Un cliente HTTP sin sesión.
        client = cliente()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-sanciones/` sin seguir redirecciones.
            respuesta = client.get(url("mis_sanciones"))

        with fases.verificacion():
            # La respuesta redirige (`302 Found`) a `/solicitante/entrar/`.
            assert respuesta.status_code == 302
            assert respuesta["Location"].split("?")[0] == "/solicitante/entrar/", respuesta["Location"]
            # La respuesta no contiene el motivo `"Tres inasistencias en febrero"`.
            assert "Tres inasistencias en febrero" not in respuesta.content.decode("utf-8")
    finally:
        with fases.teardown():
            # Limpiar las cookies del cliente HTTP.
            client.cookies.clear()
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Rehabilitación automática al vencer el término
# ---------------------------------------------------------------------------

def test_ac5_001_rehabilitacion_al_dia_siguiente_del_termino(fases):
    """[AC5-001] Formulario de solicitud el día siguiente al término (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Reloj avanzado al jueves 2027-04-01 a las 00:01, hora de Chile.
        reloj.stop()
        reloj = _reloj(time(0, 1), date(2027, 4, 1))
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`
            respuesta = client.get(url("solicitar"))
            # y leer la página.
            raiz = dom(respuesta)
            dias = celdas(raiz)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página ofrece el formulario de solicitud: el lunes 2027-04-12 se puede elegir en el calendario.
            assert seleccionable(dias.get("2027-04-12")), "El formulario no ofrece el calendario tras el término"
            # La página no muestra el mensaje `"No puedes solicitar por ahora"`.
            assert titulo(raiz) != "No puedes solicitar por ahora", "La sanción sigue bloqueando el día siguiente al término"
            # La página no muestra el aviso `"Tienes una sanción vigente"`.
            assert AVISO not in _texto(raiz)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac5_002_ultimo_minuto_del_termino_sigue_bloqueado(fases):
    """[AC5-002] Formulario de solicitud en el último minuto del día de término, en hora de Chile."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Reloj avanzado al miércoles 2027-03-31 a las 23:59, hora de Chile.
        reloj.stop()
        reloj = _reloj(time(23, 59), date(2027, 3, 31))
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`
            respuesta = client.get(url("solicitar"))
            # y leer la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página no ofrece campos para elegir la fecha o los bloques.
            assert _campos(raiz.primero("main")) == [], "La sanción deja de regir antes de terminar su último día"
            # La página muestra el mensaje `"No puedes solicitar por ahora"`
            assert titulo(raiz) == "No puedes solicitar por ahora"
            # y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
            assert ficha(raiz).get("Podrás solicitar") == "Desde el jueves 1 de abril de 2027", f"Ficha: {ficha(raiz)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac5_003_envio_completo_tras_el_termino(fases):
    """[AC5-003] Envío completo de una solicitud el día siguiente al término."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        lunes = date(2027, 4, 12)
        bloques = [_bloque(lunes, "08:10"), _bloque(lunes, "09:40")]
        # La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 1), date(2027, 3, 31))
        # Reloj avanzado al jueves 2027-04-01 a las 09:00, hora de Chile.
        reloj.stop()
        reloj = _reloj(time(9, 0), date(2027, 4, 1))
        # Sesión del solicitante iniciada en un cliente HTTP.
        client = cliente(solicitante)
        # El solicitante recorre los pasos del formulario hasta el último, con el lunes 2027-04-12 y el bloque de 08:10 a 09:40.
        client.get(url("solicitar"))
        preparar_confirmacion(client, lunes, bloques[:1])

    try:
        with fases.ejecucion():
            # Enviar el último paso del formulario con `POST` a `/solicitar/?paso=3`.
            respuesta = post_confirmacion(client)

        with fases.verificacion():
            # El solicitante tiene una solicitud guardada
            guardadas = _solicitudes(solicitante)
            assert len(guardadas) == 1, f"Sin solicitud guardada tras el término (código {respuesta.status_code})"
            # para el lunes 2027-04-12 con el bloque de 08:10 a 09:40.
            assert guardadas[0].fecha == lunes
            assert [sb.bloque_id for sb in guardadas[0].solicitudes_bloques.all()] == [bloques[0].id]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Estado de las reservas aprobadas antes de la sanción
# ---------------------------------------------------------------------------

def test_ac6_001_reserva_aprobada_queda_en_estado_definido(fases):
    """[AC6-001] Reserva aprobada antes de que la Oficina aplique la sanción."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Un administrador, con la sesión iniciada en otro cliente HTTP.
        administrador = _administrador()
        client_a = cliente(administrador)
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # Una reserva del solicitante para el lunes 2027-03-22 con el bloque de 08:10 a 09:40, aprobada por la Oficina.
        validador = _validador()
        reserva = _aprobada(solicitante, area, LUNES, validador)

    try:
        with fases.ejecucion():
            # El administrador aplica al solicitante, desde el panel de Sanciones, una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Tres inasistencias en febrero"`.
            aplicada = client_a.post(url("sanciones_de", solicitante.pk), {
                "accion": "aplicar", "motivo": MOTIVO, "inicio": "2027-03-10", "termino": "2027-04-08",
            })

        with fases.verificacion():
            # El panel de Sanciones aplica la sanción: responde `302 Found`.
            assert aplicada.status_code == 302, "El panel no aplicó la sanción"
            # Leer el estado de la reserva en `/solicitar/mis-solicitudes/` con la sesión del solicitante.
            estado = _estado_en_historial(client.get(url("mis_solicitudes")), reserva)
            # Leer si el calendario (`/solicitar/bloques/`) ofrece el bloque de 08:10 a 09:40 del lunes 2027-03-22.
            ofrecido = "08:10 - 09:40" in _horarios(client_a.get(url("bloques_dia", fecha=LUNES.isoformat())))
            # La reserva sigue diciendo `"Aceptada"`.
            assert estado == "Aceptada", f"Estado de la reserva tras la sanción: {estado!r}"
            # El calendario no ofrece su bloque.
            assert not ofrecido, "El calendario vuelve a ofrecer el bloque de una reserva que se mantiene"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_a)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, la sanción, los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, administrador, validador], areas=[area], solicitudes=[reserva])


def test_ac6_002_reserva_aprobada_se_mantiene_y_se_confirma(fases):
    """[AC6-002] Confirmación de una reserva aprobada antes de la sanción."""
    from solicitudes.models import Solicitud

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
        bloques = [_bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")]
        # Una reserva del solicitante para el lunes 2027-03-22 con el bloque de 08:10 a 09:40, aprobada por la Oficina.
        validador = _validador()
        reserva = _aprobada(solicitante, area, LUNES, validador)
        # La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Tres inasistencias en febrero"`.
        _sancionar(solicitante, date(2027, 3, 10), date(2027, 4, 8))

    try:
        with fases.ejecucion():
            # El solicitante confirma su asistencia a la reserva con `POST` a `/solicitar/mis-solicitudes/<id>/confirmar/`.
            client.post(url("confirmar_solicitud", reserva.pk))

        with fases.verificacion():
            reserva.refresh_from_db()
            # La reserva sigue aceptada
            assert reserva.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA, "La sanción cambió la reserva aceptada"
            # y queda confirmada.
            assert reserva.estado_confirmacion == Solicitud.EstadoConfirmacion.CONFIRMADA, \
                "La reserva aprobada antes de la sanción no se pudo confirmar"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, la sanción, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area], solicitudes=[reserva])
