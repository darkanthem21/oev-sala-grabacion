"""US-14: Vista de bloques de horarios asignados al personal de apoyo."""

from datetime import datetime, time, timedelta
from datetime import timezone as dt_timezone
from unittest import mock
from urllib.parse import urlsplit

import pytest
from django.utils import timezone

from agenda.models import Bloque
from personas.models import Rol
from solicitudes.models import Solicitud, SolicitudBloque
from utiles_pruebas import (
    cerrar, cliente, crear_area, crear_usuario, dom, eliminar, encabezados, fecha_base, jornada_semanal, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us14]

EstadoV, EstadoC = Solicitud.EstadoValidacion, Solicitud.EstadoConfirmacion
ENCABEZADOS = ["Hora", "Solicitante", "Unidad", "Personas", "Estado", "Check-out"]
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre")


def _en_utc(fecha, hora):
    """Esa hora de Santiago en UTC, como la devuelve `timezone.now()`: así una fecha
    tomada de `now()` sin pasar a la hora local se nota a las 23:30 (AC1-001)."""
    return timezone.make_aware(datetime.combine(fecha, hora)).astimezone(dt_timezone.utc)


def _reloj_en(fecha, hora):
    """Fija la hora del servidor, en la hora de Santiago, en `fecha` a `hora`."""
    return mock.patch("django.utils.timezone.now", return_value=_en_utc(fecha, hora))


def _bloques_de(fecha, *horas):
    """Bloques de la jornada del día de `fecha` (o del lunes, si cae en fin de semana)."""
    dia = fecha.weekday() if fecha.weekday() < 5 else 0
    return [Bloque.objects.get(activo=True, dia=dia, inicio=time(*map(int, h.split(":"))), **jornada_semanal(Bloque))
            for h in horas]


def _reserva(solicitante, area, fecha, horas=("08:10",), estado=EstadoV.ACEPTADA, confirmacion=None, personas=1):
    """Una reserva en `fecha` con los bloques de esas horas.

    Los bloques se agregan con `bulk_create`, sin las reglas del modelo, para
    poder fijar reservas en fechas pasadas o de hoy, como las que ya existen
    cuando el personal de apoyo abre su vista."""
    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=fecha, motivo="Grabación",
                                         personas=personas)
    SolicitudBloque.objects.bulk_create([SolicitudBloque(solicitud=solicitud, bloque=b)
                                         for b in _bloques_de(fecha, *horas)])
    cambios = {"estado_validacion": estado}
    if confirmacion is not None:
        cambios["estado_confirmacion"] = confirmacion
    Solicitud.objects.filter(pk=solicitud.pk).update(**cambios)
    solicitud.refresh_from_db()
    return solicitud


def _checkout(solicitud, quien):
    """Un check-out ya registrado para el primer bloque de la solicitud.

    Los modelos de check-out se importan aquí y no al inicio del archivo, para
    que los demás tests se puedan medir en commits sin US-15. `asistio` llegó
    en `72ac1e6`: antes no se envía."""
    from uso.checkout.models import Checkout, FormularioCheckout

    listado = FormularioCheckout.cargar()
    extra = {"asistio": True} if any(f.name == "asistio" for f in Checkout._meta.get_fields()) else {}
    return Checkout.objects.create(ticket=solicitud.solicitudes_bloques.first(), formulario=listado.secciones,
                                   revision=listado.revision, respuestas={}, registrado_por=quien, **extra)


def _borrar_checkouts(**filtro):
    from uso.checkout.models import Checkout

    Checkout.objects.filter(**filtro).delete()


def _tabla(client, fecha=None):
    """Las filas de la vista del día como diccionarios por encabezado, y el árbol de la página."""
    raiz = dom(client.get(url("panel_apoyo", **({"fecha": fecha.isoformat()} if fecha else {}))))
    return _filas(raiz), raiz


def _filas(raiz):
    """Las filas de la tabla de bloques de una página ya leída."""
    tabla = raiz.primero("table", clase="bloques")
    if tabla is None:
        return []
    columnas = encabezados(tabla)
    filas = []
    for tr in tabla.primero("tbody").buscar("tr"):
        celdas = tr.buscar("td")
        fila = {c: td.texto for c, td in zip(columnas, celdas)}
        fila["_tr"], fila["_checkout"] = tr, celdas[-1]
        filas.append(fila)
    return filas


def _escenario(*correos, nombres=None):
    """Área `"Decanatura"`, una cuenta de apoyo con sesión y los solicitantes indicados."""
    area = crear_area("Decanatura")
    apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Apoyo")
    personas = [crear_usuario(c, areas=[area], nombre=(nombres or {}).get(c, c.split("@")[0].capitalize()),
                              apellido="Pérez") for c in correos]
    return area, apoyo, cliente(apoyo), personas


# ---------------------------------------------------------------------------
# AC1 — Listado de bloques del día ordenado por hora
# ---------------------------------------------------------------------------

def test_ac1_001_bloques_del_dia_en_curso(fases):
    """[AC1-001] Bloques del día en curso por defecto (Happy Path)."""
    with fases.setup():
        # Reloj del servidor fijado hoy a las 23:30 de Santiago, cuando en UTC ya es mañana.
        hoy = timezone.localdate()
        reloj = _reloj_en(hoy, time(23, 30))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada, área `"Decanatura"` y solicitante `rosa@uach.cl`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Una reserva confirmada para hoy y otra aprobada para mañana.
        _reserva(rosa, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(rosa, area, hoy + timedelta(days=1), ("09:40",))

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` sin fecha y leer el título y las filas.
            filas, raiz = _tabla(client)

        with fases.verificacion():
            # El título del día empieza con `"Hoy,"`.
            assert raiz.primero("div", clase="dia").primero("h2").texto.startswith("Hoy,")
            # Solo se lista la reserva de hoy, con el horario `08:10–09:40`.
            assert [f["Hora"] for f in filas] == ["08:10–09:40"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac1_002_orden_por_hora_de_inicio(fases):
    """[AC1-002] Orden por hora de inicio."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
        area, apoyo, client, (rosa, luis) = _escenario("rosa@uach.cl", "luis@uach.cl")
        # Reservas de hoy registradas en este orden: 15:40 (Rosa), 08:10 (Luis) y 11:10 (Rosa).
        hoy = timezone.localdate()
        _reserva(rosa, area, hoy, ("15:40",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(luis, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(rosa, area, hoy, ("11:10",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer las horas de las filas.
            filas, _ = _tabla(client)

        with fases.verificacion():
            # Las filas van de menor a mayor hora de inicio.
            assert [f["Hora"] for f in filas] == ["08:10–09:40", "11:10–12:40", "15:40–17:10"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, luis], areas=[area])


def test_ac1_003_solicitud_con_varios_bloques(fases):
    """[AC1-003] Solicitud con varios bloques."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
        area, apoyo, client, (rosa, luis) = _escenario("rosa@uach.cl", "luis@uach.cl")
        # Una reserva de hoy de Rosa con los bloques de las 08:10 y 14:10, y otra de Luis a las 09:40.
        hoy = timezone.localdate()
        _reserva(rosa, area, hoy, ("08:10", "14:10"), confirmacion=EstadoC.CONFIRMADA)
        _reserva(luis, area, hoy, ("09:40",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer la hora y el solicitante de cada fila.
            filas, _ = _tabla(client)

        with fases.verificacion():
            # Cada bloque de la reserva de Rosa es una fila propia, en su posición horaria.
            assert [(f["Hora"], f["Solicitante"]) for f in filas] == [
                ("08:10–09:40", "Rosa Pérez"), ("09:40–11:10", "Luis Pérez"), ("14:10–15:40", "Rosa Pérez")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, luis], areas=[area])


def test_ac1_004_dia_sin_reservas(fases):
    """[AC1-004] Día sin reservas."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y ninguna reserva para la primera fecha pedible.
        area, apoyo, client, _ = _escenario()
        fecha = fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, raiz = _tabla(client, fecha)
            vacio = raiz.primero("p", clase="vacio")

        with fases.verificacion():
            # No hay tabla de bloques.
            assert filas == []
            # Se muestra el aviso `"No hay bloques reservados para este día."`.
            assert vacio is not None and vacio.texto == "No hay bloques reservados para este día."
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta de apoyo y el área de prueba.
            eliminar(usuarios=[apoyo], areas=[area])


def test_ac1_005_acceso_restringido(fases):
    """[AC1-005] Acceso restringido al personal de apoyo."""
    with fases.setup():
        # Área `"Decanatura"`, un cliente sin sesión y un solicitante y un validador con sesión iniciada.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        clientes = [cliente(), cliente(solicitante), cliente(validador)]

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` con cada cliente.
            respuestas = [c.get(url("panel_apoyo")) for c in clientes]

        with fases.verificacion():
            # Cada uno es redirigido con `302` a `/apoyo/entrar/`.
            for respuesta in respuestas:
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/apoyo/entrar/")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Datos de cada bloque
# ---------------------------------------------------------------------------

def test_ac2_001_presencia_y_semantica_de_los_datos(fases):
    """[AC2-001] Presencia y semántica de los datos del bloque (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante `"Rosa Pérez"` del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Reserva de hoy a las 08:10 con 3 personas declaradas.
        _reserva(rosa, area, timezone.localdate(), ("08:10",), confirmacion=EstadoC.CONFIRMADA, personas=3)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer los encabezados y la fila.
            filas, raiz = _tabla(client)
            columnas = encabezados(raiz.primero("table", clase="bloques"))

        with fases.verificacion():
            # Los encabezados son `"Hora"`, `"Solicitante"`, `"Unidad"`, `"Personas"`, `"Estado"` y `"Check-out"`.
            assert columnas == ENCABEZADOS
            # La fila muestra `08:10–09:40`, `"Rosa Pérez"`, `"Decanatura"` y `3` personas.
            fila = filas[0]
            assert (fila["Hora"], fila["Solicitante"], fila["Unidad"], fila["Personas"]) == (
                "08:10–09:40", "Rosa Pérez", "Decanatura", "3")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac2_002_coherencia_con_la_solicitud(fases):
    """[AC2-002] Coherencia con la solicitud registrada."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y áreas `"Decanatura"` y `"Educación Continua"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        continua = crear_area("Educación Continua")
        luis = crear_usuario("luis@uach.cl", areas=[continua], nombre="Luis", apellido="Soto")
        # Reservas de hoy: Rosa (`"Decanatura"`, 2 personas) a las 08:10 y Luis (`"Educación Continua"`, 4 personas) a las 09:40.
        hoy = timezone.localdate()
        _reserva(rosa, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA, personas=2)
        _reserva(luis, continua, hoy, ("09:40",), confirmacion=EstadoC.CONFIRMADA, personas=4)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer las filas.
            filas, _ = _tabla(client)

        with fases.verificacion():
            # Cada fila trae exactamente los datos de su propia solicitud.
            assert [(f["Solicitante"], f["Unidad"], f["Personas"]) for f in filas] == [
                ("Rosa Pérez", "Decanatura", "2"), ("Luis Soto", "Educación Continua", "4")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y las áreas de prueba.
            eliminar(usuarios=[apoyo, rosa, luis], areas=[area, continua])


def test_ac2_003_solicitante_sin_nombre(fases):
    """[AC2-003] Solicitante sin nombre registrado."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y un solicitante sin nombre (`anonima@uach.cl`).
        area, apoyo, client, _ = _escenario()
        anonima = crear_usuario("anonima@uach.cl", areas=[area])
        # Reserva de hoy a las 08:10.
        _reserva(anonima, area, timezone.localdate(), ("08:10",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer el solicitante de la fila.
            filas, _ = _tabla(client)

        with fases.verificacion():
            # La fila muestra el correo `anonima@uach.cl`.
            assert filas[0]["Solicitante"] == "anonima@uach.cl"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, anonima], areas=[area])


def test_ac2_004_robustez_ante_caracteres_maliciosos(fases):
    """[AC2-004] Robustez ante caracteres especiales o maliciosos."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y área `"<b>Área</b>"`.
        apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])
        client = cliente(apoyo)
        area = crear_area("<b>Área</b>")
        # Solicitante de nombre `"<script>alert(1)</script>"` con una reserva de hoy.
        rosa = crear_usuario("rosa@uach.cl", areas=[area], nombre="<script>alert(1)</script>")
        _reserva(rosa, area, timezone.localdate(), ("08:10",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` y leer el HTML.
            html = client.get(url("panel_apoyo")).content.decode("utf-8")
            filas = _filas(dom(html))

        with fases.verificacion():
            # El HTML no contiene el `<script>` ni el `<b>` sin escapar.
            assert "<script>alert(1)</script>" not in html and "<b>Área</b>" not in html
            # La fila los muestra como texto.
            assert filas[0]["Solicitante"] == "<script>alert(1)</script>"
            assert filas[0]["Unidad"] == "<b>Área</b>"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Consulta de otros días
# ---------------------------------------------------------------------------

def test_ac3_001_consulta_de_un_dia_proximo(fases):
    """[AC3-001] Consulta de un día próximo (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Una reserva para hoy a las 08:10 y otra para la primera fecha pedible a las 09:40.
        fecha = fecha_base()
        _reserva(rosa, area, timezone.localdate(), ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(rosa, area, fecha, ("09:40",))

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, raiz = _tabla(client, fecha)
            titulo = raiz.primero("div", clase="dia").primero("h2").texto

        with fases.verificacion():
            # El título es la fecha consultada, sin `"Hoy"`: el día de la semana, el número y el mes, como `"lunes 4 de enero"`.
            assert titulo == f"{DIAS[fecha.weekday()]} {fecha.day} de {MESES[fecha.month - 1]}"
            # Solo se lista la reserva de esa fecha (`09:40–11:10`).
            assert [f["Hora"] for f in filas] == ["09:40–11:10"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac3_002_navegacion_entre_dias(fases):
    """[AC3-002] Navegación al día anterior, al siguiente y a hoy."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada.
        area, apoyo, client, _ = _escenario()

    try:
        with fases.ejecucion():
            enlaces = {}
            # Realizar `GET` a `/apoyo/` con el viernes `2027-01-01`, el `2027-12-31` y el `2028-03-01`.
            for fecha in ("2027-01-01", "2027-12-31", "2028-03-01"):
                raiz = dom(client.get(url("panel_apoyo", fecha=fecha)))
                enlaces[fecha] = {a.attrs.get("aria-label") or a.texto: a.attrs["href"]
                                  for a in raiz.primero("div", clase="dia").buscar("a")}

        with fases.verificacion():
            # Desde el viernes `2027-01-01`, el siguiente es el sábado `2027-01-02` y el anterior el `2026-12-31`.
            assert enlaces["2027-01-01"]["Día siguiente"] == "?fecha=2027-01-02"
            assert enlaces["2027-01-01"]["Día anterior"] == "?fecha=2026-12-31"
            # Desde el `2027-12-31`, el siguiente cruza el año: `2028-01-01`.
            assert enlaces["2027-12-31"]["Día siguiente"] == "?fecha=2028-01-01"
            # Desde el `2028-03-01`, el anterior es el 29 de febrero del año bisiesto.
            assert enlaces["2028-03-01"]["Día anterior"] == "?fecha=2028-02-29"
            # El enlace `"Hoy"` vuelve a `/apoyo/` sin fecha.
            destino = urlsplit(enlaces["2027-01-01"]["Hoy"])
            assert (destino.path or "/apoyo/", destino.query) == ("/apoyo/", "")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta de apoyo y el área de prueba.
            eliminar(usuarios=[apoyo], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac3_003_fecha_invalida(fases):
    """[AC3-003] Fecha inválida en la dirección."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada; su cliente HTTP entrega un error interno como respuesta `500`.
        area, apoyo, client, _ = _escenario()
        client.raise_request_exception = False

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` con `fecha=2027-13-45`, `fecha=2027-02-30`, `fecha=abc` y `fecha=` vacía.
            invalidas = {f: client.get(url("panel_apoyo", fecha=f)) for f in ("2027-13-45", "2027-02-30", "abc", "")}
            # Realizar `GET` a `/apoyo/` con las fechas extremas `fecha=9999-12-31` y `fecha=0001-01-01`.
            extremas = {f: client.get(url("panel_apoyo", fecha=f)) for f in ("9999-12-31", "0001-01-01")}

        with fases.verificacion():
            for fecha, respuesta in invalidas.items():
                # Cada fecha mal formada o inexistente responde `200 OK` con el día actual (`"Hoy,"`).
                assert respuesta.status_code == 200, fecha
                assert dom(respuesta).primero("div", clase="dia").primero("h2").texto.startswith("Hoy,"), fecha
            for fecha, respuesta in extremas.items():
                # Cada fecha extrema responde sin error interno (`200 OK`).
                assert respuesta.status_code == 200, f"La fecha {fecha} respondió {respuesta.status_code}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta de apoyo y el área de prueba.
            eliminar(usuarios=[apoyo], areas=[area])


def test_ac3_004_consulta_de_un_dia_pasado(fases):
    """[AC3-004] Consulta de un día pasado."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Una reserva confirmada de hace una semana con los bloques de las 08:10 y 09:40, con check-out registrado solo para el de las 08:10.
        pasada = timezone.localdate() - timedelta(weeks=1)
        reserva = _reserva(rosa, area, pasada, ("08:10", "09:40"), confirmacion=EstadoC.CONFIRMADA)
        _checkout(reserva, apoyo)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<hace una semana>`.
            filas, _ = _tabla(client, pasada)

        with fases.verificacion():
            # El bloque de las 08:10 dice `"Completado"` con el enlace `"Ver check-out"`, y el de las 09:40 `"Hacer check-out"`.
            assert [(f["Hora"], f["Check-out"]) for f in filas] == [
                ("08:10–09:40", "Completado Ver check-out"), ("09:40–11:10", "Hacer check-out")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _borrar_checkouts(registrado_por=apoyo)
            eliminar(usuarios=[apoyo, rosa], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Solo reservas aprobadas o confirmadas
# ---------------------------------------------------------------------------

def test_ac4_001_reservas_aprobadas_y_confirmadas(fases):
    """[AC4-001] Reservas aprobadas y confirmadas listadas (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # En la primera fecha pedible: aprobada sin confirmación habilitada (08:10), pendiente de confirmar (09:40) y confirmada (11:10).
        fecha = fecha_base()
        _reserva(rosa, area, fecha, ("08:10",))
        _reserva(rosa, area, fecha, ("09:40",), confirmacion=EstadoC.PENDIENTE)
        _reserva(rosa, area, fecha, ("11:10",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>` y leer el estado de cada fila.
            filas, _ = _tabla(client, fecha)

        with fases.verificacion():
            # Se listan las tres con su estado: `"Aprobada"`, `"Aprobada"` y `"Confirmada"`.
            assert [(f["Hora"], f["Estado"]) for f in filas] == [
                ("08:10–09:40", "Aprobada"), ("09:40–11:10", "Aprobada"), ("11:10–12:40", "Confirmada")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac4_002_pendientes_excluidas(fases):
    """[AC4-002] Solicitudes pendientes excluidas."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
        area, apoyo, client, (rosa, luis) = _escenario("rosa@uach.cl", "luis@uach.cl")
        # En la primera fecha pedible, una pendiente de Luis a las 08:10 y una aprobada de Rosa en el mismo bloque.
        fecha = fecha_base()
        _reserva(luis, area, fecha, ("08:10",), estado=EstadoV.PENDIENTE)
        _reserva(rosa, area, fecha, ("08:10",))

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, _ = _tabla(client, fecha)

        with fases.verificacion():
            # Solo se lista la aprobada de Rosa.
            assert [f["Solicitante"] for f in filas] == ["Rosa Pérez"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, luis], areas=[area])


def test_ac4_003_rechazadas_o_retiradas_excluidas(fases):
    """[AC4-003] Solicitudes rechazadas o retiradas excluidas."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # En la primera fecha pedible, una solicitud rechazada (08:10) y otra retirada (09:40).
        fecha = fecha_base()
        _reserva(rosa, area, fecha, ("08:10",), estado=EstadoV.RECHAZADA)
        _reserva(rosa, area, fecha, ("09:40",), estado=EstadoV.RETIRADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, raiz = _tabla(client, fecha)

        with fases.verificacion():
            # No se lista ninguna y se muestra el aviso de día sin reservas.
            assert filas == []
            assert raiz.primero("p", clase="vacio") is not None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac4_004_aparicion_al_aprobarse(fases):
    """[AC4-004] Aparición al aprobarse."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada, validador y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        from solicitudes.services import resolver
        # Solicitud pendiente de Rosa para la primera fecha pedible a las 08:10.
        fecha = fecha_base()
        solicitud = _reserva(rosa, area, fecha, ("08:10",), estado=EstadoV.PENDIENTE)

    try:
        with fases.ejecucion():
            # Leer la vista de esa fecha, aprobar la solicitud como validador y leerla de nuevo.
            antes, _ = _tabla(client, fecha)
            resolver(solicitud.pk, True, "", validador)
            despues, _ = _tabla(client, fecha)

        with fases.verificacion():
            # Antes de aprobarse no aparece.
            assert antes == []
            # Después aparece como `"Aprobada"`.
            assert [(f["Solicitante"], f["Estado"]) for f in despues] == [("Rosa Pérez", "Aprobada")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, validador], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Reservas canceladas
# ---------------------------------------------------------------------------

def test_ac5_001_reserva_cancelada(fases):
    """[AC5-001] Reserva cancelada por el solicitante (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Ayer: una reserva cancelada (08:10) y otra confirmada (09:40), ambas ya terminadas.
        ayer = timezone.localdate() - timedelta(days=1)
        _reserva(rosa, area, ayer, ("08:10",), confirmacion=EstadoC.CANCELADA)
        _reserva(rosa, area, ayer, ("09:40",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<ayer>`.
            filas, _ = _tabla(client, ayer)
            cancelada, vigente = filas

        with fases.verificacion():
            # La cancelada se marca como `"Cancelada"`, con la clase `cancelada` en su fila.
            assert cancelada["Estado"] == "Cancelada" and "cancelada" in cancelada["_tr"].clases
            # No ofrece check-out (`"—"`), aunque el bloque ya terminó.
            assert cancelada["Check-out"] == "—"
            # La vigente no lleva esa marca y sí ofrece `"Hacer check-out"`.
            assert "cancelada" not in vigente["_tr"].clases and vigente["Check-out"] == "Hacer check-out"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac5_002_reserva_no_confirmada(fases):
    """[AC5-002] Reserva no confirmada a tiempo."""
    with fases.setup():
        # Reloj del servidor fijado hoy a las 00:00, antes de que empiece ningún bloque.
        hoy = timezone.localdate()
        ayer = hoy - timedelta(days=1)
        reloj = _reloj_en(hoy, time(0, 0))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        # Dos reservas aprobadas que nunca se confirmaron, a las 08:10: una de ayer y otra de hoy.
        for fecha in (ayer, hoy):
            _reserva(rosa, area, fecha, ("08:10",), confirmacion=EstadoC.PENDIENTE)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<ayer>`.
            de_ayer, _ = _tabla(client, ayer)
            # Realizar `GET` a `/apoyo/?fecha=<hoy>`.
            de_hoy, _ = _tabla(client, hoy)

        with fases.verificacion():
            # La de ayer se muestra como `"No confirmada"`, marcada como cancelada y sin check-out.
            assert [f["Estado"] for f in de_ayer] == ["No confirmada"]
            assert "cancelada" in de_ayer[0]["_tr"].clases and de_ayer[0]["Check-out"] == "—"
            # La de hoy se muestra igual, aunque su bloque todavía no empieza.
            assert [f["Estado"] for f in de_hoy] == ["No confirmada"], "La reserva sin confirmar no se marca durante su propio día"
            assert "cancelada" in de_hoy[0]["_tr"].clases and de_hoy[0]["Check-out"] == "—"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac5_003_reserva_cancelada_por_bloqueo(fases):
    """[AC5-003] Reserva cancelada por un bloqueo de la sala."""
    with fases.setup():
        from agenda import services as agenda
        from agenda.models import Bloqueo, Motivo

        # Reloj del servidor fijado en la primera fecha pedible a las 07:00, antes de su primer bloque.
        fecha = fecha_base()
        reloj = _reloj_en(fecha, time(7, 0))
        ahora = reloj.start()
        # Cuenta de apoyo con sesión iniciada, administrador y solicitante del área `"Decanatura"`.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        # Reserva confirmada de Rosa ese día a las 08:10.
        reserva = _reserva(rosa, area, fecha, ("08:10",), confirmacion=EstadoC.CONFIRMADA)

    bloqueo = None
    try:
        with fases.ejecucion():
            # Bloquear la sala todo ese día por mantención, con las reservas afectadas confirmadas.
            bloqueo = Bloqueo(desde=fecha, hasta=fecha, motivo=Motivo.MANTENCION, detalle="Cambio de focos")
            agenda.bloquear(bloqueo, admin, agenda.afectadas(bloqueo))
            # Avanzar el reloj a las 10:00 de ese día, cuando el bloque de las 08:10 ya terminó.
            ahora.return_value = _en_utc(fecha, time(10, 0))
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, raiz = _tabla(client, fecha)

        with fases.verificacion():
            # La reserva queda cancelada.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == EstadoC.CANCELADA
            # Su bloque aparece una sola vez, tachado (clase `cancelada`), con el estado `"Cancelada"` y la nota `"Sala bloqueada"`, sin check-out aunque ya terminó.
            assert len(filas) == 1, "La reserva cancelada por el bloqueo no aparece en la lista"
            assert "cancelada" in filas[0]["_tr"].clases
            assert filas[0]["Estado"] == "Cancelada Sala bloqueada"
            assert filas[0]["Check-out"] == "—"
            # La vista avisa `"La sala está bloqueada"`.
            assert raiz.primero("div", clase="bloqueos").primero("strong").texto == "La sala está bloqueada"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el bloqueo, la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, admin], areas=[area], otros=[bloqueo])
            # Restaurar el reloj.
            reloj.stop()


def test_ac5_004_bloque_cancelado_y_vuelto_a_aprobar(fases):
    """[AC5-004] Bloque cancelado y vuelto a aprobar."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
        area, apoyo, client, (rosa, luis) = _escenario("rosa@uach.cl", "luis@uach.cl")
        # En la primera fecha pedible a las 08:10: la reserva de Rosa cancelada y la de Luis aprobada después.
        fecha = fecha_base()
        _reserva(rosa, area, fecha, ("08:10",), confirmacion=EstadoC.CANCELADA)
        _reserva(luis, area, fecha, ("08:10",))

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
            filas, _ = _tabla(client, fecha)
            por_persona = {f["Solicitante"]: f for f in filas}

        with fases.verificacion():
            # Hay exactamente dos filas: la de Rosa aparece `"Cancelada"` y la de Luis `"Aprobada"`, sin confundirse.
            assert len(filas) == 2
            assert por_persona["Rosa Pérez"]["Estado"] == "Cancelada"
            assert "cancelada" in por_persona["Rosa Pérez"]["_tr"].clases
            assert por_persona["Luis Pérez"]["Estado"] == "Aprobada"
            assert "cancelada" not in por_persona["Luis Pérez"]["_tr"].clases
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa, luis], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Estado del check-out de cada bloque
# ---------------------------------------------------------------------------

def test_ac6_001_bloque_con_checkout_completado(fases):
    """[AC6-001] Bloque con check-out completado (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada de ayer con su check-out registrado.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        ayer = timezone.localdate() - timedelta(days=1)
        reserva = _reserva(rosa, area, ayer, ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        registro = _checkout(reserva, apoyo)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<ayer>` y seguir el enlace del check-out.
            filas, _ = _tabla(client, ayer)
            enlace = filas[0]["_checkout"].primero("a")
            detalle = client.get(enlace.attrs["href"])

        with fases.verificacion():
            # La fila indica `"Completado"` con el enlace `"Ver check-out"` al registro.
            assert filas[0]["Check-out"] == "Completado Ver check-out"
            assert enlace.attrs["href"] == url("checkout_apoyo", registro.ticket.ticket)
            # El registro se puede consultar (`200 OK`) y dice `"Check-out completado"`.
            assert detalle.status_code == 200
            assert dom(detalle).primero(clase="completado").texto == "Check-out completado"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _borrar_checkouts(pk=registro.pk)
            eliminar(usuarios=[apoyo, rosa], areas=[area])


def test_ac6_002_bloque_terminado_sin_checkout(fases):
    """[AC6-002] Bloque terminado sin check-out."""
    with fases.setup():
        # Reloj del servidor fijado hoy a las 09:41, un minuto después del término del bloque de las 08:10.
        hoy = timezone.localdate()
        reloj = _reloj_en(hoy, time(9, 41))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada y dos reservas confirmadas a las 08:10 sin check-out: una de ayer y otra de hoy.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        ayer = hoy - timedelta(days=1)
        reservas = {"ayer": _reserva(rosa, area, ayer, ("08:10",), confirmacion=EstadoC.CONFIRMADA),
                    "hoy": _reserva(rosa, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA)}

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<ayer>` y a `/apoyo/` (hoy).
            filas = {"ayer": _tabla(client, ayer)[0], "hoy": _tabla(client)[0]}

        with fases.verificacion():
            for dia, reserva in reservas.items():
                # Cada fila ofrece `"Hacer check-out"` con el enlace a su formulario, también la de hoy.
                accion = filas[dia][0]["_checkout"].primero("a") if filas[dia] else None
                assert accion is not None and accion.texto == "Hacer check-out", dia
                assert accion.attrs["href"] == url("checkout_apoyo", reserva.solicitudes_bloques.get().ticket), dia
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac6_003_bloque_aun_no_terminado(fases):
    """[AC6-003] Bloque aún no terminado."""
    with fases.setup():
        # Reloj del servidor fijado hoy a las 09:39, un minuto antes del término del bloque de las 08:10.
        hoy = timezone.localdate()
        reloj = _reloj_en(hoy, time(9, 39))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada y dos reservas confirmadas a las 08:10: una en la primera fecha pedible y otra de hoy.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        fecha = fecha_base()
        codigos = {"futura": _reserva(rosa, area, fecha, ("08:10",), confirmacion=EstadoC.CONFIRMADA).solicitudes_bloques.get().ticket,
                   "hoy": _reserva(rosa, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA).solicitudes_bloques.get().ticket}

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>` y a `/apoyo/` (hoy).
            filas = {"futura": _tabla(client, fecha)[0], "hoy": _tabla(client)[0]}
            # Abrir directamente `/apoyo/checkout/<código>/` de cada una.
            directos = {dia: client.get(url("checkout_apoyo", codigo)) for dia, codigo in codigos.items()}

        with fases.verificacion():
            for dia in codigos:
                # Ninguna fila ofrece check-out (`"—"`), tampoco la de hoy.
                assert [f["Check-out"] for f in filas[dia]] == ["—"], dia
                # Las direcciones directas responden `404 Not Found`.
                assert directos[dia].status_code == 404, dia
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, rosa], areas=[area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac6_004_estado_compartido_entre_el_personal(fases):
    """[AC6-004] Estado compartido entre el personal de apoyo."""
    with fases.setup():
        # Dos cuentas de apoyo con sesión iniciada y una reserva confirmada de ayer.
        area, apoyo, client, (rosa,) = _escenario("rosa@uach.cl")
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        ayer = timezone.localdate() - timedelta(days=1)
        reserva = _reserva(rosa, area, ayer, ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        # La primera cuenta ya registró el check-out del bloque.
        registro = _checkout(reserva, apoyo)

    try:
        with fases.ejecucion():
            # La segunda realiza `GET` a `/apoyo/?fecha=<ayer>`.
            filas, _ = _tabla(cliente_otra, ayer)

        with fases.verificacion():
            # La segunda cuenta ve el bloque como `"Completado"`, con el enlace `"Ver check-out"`.
            assert filas[0]["Check-out"] == "Completado Ver check-out"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _borrar_checkouts(pk=registro.pk)
            eliminar(usuarios=[apoyo, otra, rosa], areas=[area])


# ---------------------------------------------------------------------------
# AC7 — Asignación de los bloques al personal de apoyo
# ---------------------------------------------------------------------------

def test_ac7_001_todo_el_personal_ve_todos_los_bloques(fases):
    """[AC7-001] Todo el personal de apoyo ve todos los bloques del día."""
    with fases.setup():
        # Dos cuentas de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
        area, apoyo, client, (rosa, luis) = _escenario("rosa@uach.cl", "luis@uach.cl")
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        # Tres reservas de hoy.
        hoy = timezone.localdate()
        _reserva(rosa, area, hoy, ("08:10",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(luis, area, hoy, ("09:40",), confirmacion=EstadoC.CONFIRMADA)
        _reserva(rosa, area, hoy, ("14:10",), confirmacion=EstadoC.CONFIRMADA)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/` con cada cuenta.
            primera = [(f["Hora"], f["Solicitante"]) for f in _tabla(client)[0]]
            segunda = [(f["Hora"], f["Solicitante"]) for f in _tabla(cliente_otra)[0]]

        with fases.verificacion():
            # Ambas ven exactamente los mismos tres bloques.
            assert len(primera) == 3
            assert primera == segunda
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, otra, rosa, luis], areas=[area])
