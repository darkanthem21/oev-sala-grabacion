"""US-18: Indicador visual de ocupacion.

La página de indicadores existe desde `3ab1b1c` (PR #87), pero no sigue el contrato
de abajo, y las reglas de cálculo que suponen los casos están sin decidir (ADR-G-32).
Mientras tanto, los casos de AC1 a AC7 terminan en
`pytest.skip("Pendiente de implementación")` al empezar la Ejecución. El Setup y
el Teardown sí corren, y el código que sigue al `skip` ya está escrito. AC8-001 no
usa el contrato: lee los títulos de los gráficos de la página (ADR-G-33).

Contrato provisional que leen las ayudas (`_pagina`, `_grafico` y las que siguen).
Quien active los casos adapta la página o estas ayudas, no lo que esperan los casos
(ADR-G-14):

- la vista se llama `panel_indicadores` (constante `VISTA`; US-19 usa el mismo nombre
  en `test_exportar_calendario_y_metricas.py`) y recibe `desde`, `hasta` y `area`;
- cada gráfico va en un elemento con `data-indicador`: `tasa`, `ranking`,
  `distribucion` o `demanda`;
- dentro de él, `data-campo="periodo"` y `data-campo="actualizado"` llevan sus
  fechas como `dd/mm/aaaa`;
- la tasa va en `data-campo="valor"`;
- el ranking y la distribución llevan sus datos en una tabla, que además hace
  accesible el gráfico: área, solicitados y aprobados; estado y cantidad;
- los bloques extremos van en `data-demanda="mayor"` y `data-demanda="menor"`,
  como «08:10 a 09:40 · 3 solicitudes».
"""

import re
from datetime import date, datetime, time, timedelta
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.utils import timezone

from utiles_pruebas import (
    cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, filas_de_tabla, solicitud_directa, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us18]

# Los modelos y los servicios se importan dentro de las funciones: la herramienta
# QA colecciona este archivo en commits de `main` anteriores a ellos (qa-1, 8.5).

VISTA = "panel_indicadores"
INDICADORES = ("tasa", "ranking", "distribucion", "demanda")
# Los títulos de los gráficos de la lista que aprobó el cliente (ADR-G-33).
LISTA_CONFIRMADA = (
    "Flujo de solicitudes", "Ocupación", "Demanda y uso por semana", "Presión de demanda por franja",
    "Tasa de conflicto", "Anticipación del envío", "Tiempo de respuesta", "Capacidad desperdiciada",
    "Anticipación de la cancelación", "Incidentes", "Unidades académicas",
)
MOTIVO = "La sala está ocupada por otra actividad."


# ---------------------------------------------------------------------------
# Ayudas de US-18: datos
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _sin_reloj_pendiente():
    """Un reloj que quedó fijado porque el Setup falló no pasa a otro test."""
    yield
    mock.patch.stopall()


class _Reloj:
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. La sesión de un
    cliente caduca según este reloj: se inicia después del último `mover`."""

    def __init__(self, dia, hora=time(10, 0)):
        self._parche = None
        self.mover(dia, hora)

    def mover(self, dia, hora=time(10, 0)):
        self.stop()
        momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
        self._parche = mock.patch("django.utils.timezone.now", return_value=momento)
        self._parche.start()

    def stop(self):
        if self._parche is not None:
            self._parche.stop()
            self._parche = None


def _hora(texto):
    hora, minuto = (int(p) for p in texto.split(":"))
    return time(hora, minuto)


def _agregar_bloque(dia, inicio):
    """Un bloque de 90 minutos en la jornada semanal."""
    from agenda.models import Bloque

    termino = (datetime.combine(date(2027, 1, 1), _hora(inicio)) + timedelta(minutes=90)).time()
    return Bloque.objects.create(dia=dia, inicio=_hora(inicio), termino=termino)


def _jornada(dias, horas):
    """Reemplaza la jornada semanal por la del caso. Devuelve la que venía en la
    base, para `_restaurar_jornada`."""
    from agenda.models import Bloque

    anterior = list(Bloque.objects.all())
    Bloque.objects.all().delete()
    for dia in dias:
        for inicio in horas:
            _agregar_bloque(dia, inicio)
    return anterior


def _restaurar_jornada(anterior):
    from agenda.models import Bloque

    Bloque.objects.all().delete()
    Bloque.objects.bulk_create(anterior)


def _persona(correo, nombre, apellido, rol="SOLICITANTE", areas=()):
    """Cuenta con el rol `rol` (nombre del atributo de `Rol`)."""
    from personas.models import Rol

    return crear_usuario(correo, roles=[getattr(Rol, rol)], areas=areas, nombre=nombre, apellido=apellido)


def _solicitud(solicitante, area, fecha, *horas):
    """Una solicitud en revisión con los bloques de la jornada de esas horas."""
    return solicitud_directa(solicitante, area, fecha, [_bloque(fecha, h) for h in horas], motivo="Grabación")


def _resolver(validador, solicitud, aprobar):
    """Aprueba o rechaza desde el panel del validador (US-07), la vía del sistema."""
    client = cliente(validador)
    accion = "aprobar" if aprobar else "rechazar"
    client.post(url("resolver_solicitud"), {
        "accion": accion, "solicitud": solicitud.pk, "motivo": "" if aprobar else MOTIVO})
    cerrar(client)
    solicitud.refresh_from_db()
    esperado = "ACEPTADA" if aprobar else "RECHAZADA"
    assert solicitud.estado_validacion == esperado, f"El Setup no pudo {accion} la solicitud del {solicitud.fecha}."
    return solicitud


def _como_solicitante(solicitud, nombre_vista, campo, esperado):
    """El solicitante retira, confirma o cancela desde Mis solicitudes."""
    client = cliente(solicitud.solicitante)
    client.post(url(nombre_vista, solicitud.pk))
    cerrar(client)
    solicitud.refresh_from_db()
    assert getattr(solicitud, campo) == esperado, f"El Setup no pudo dejar {esperado} la del {solicitud.fecha}."
    return solicitud


def _rechazada(validador, solicitante, area, fecha, *horas):
    return _resolver(validador, _solicitud(solicitante, area, fecha, *horas), aprobar=False)


def _aceptada(validador, solicitante, area, fecha, *horas):
    return _resolver(validador, _solicitud(solicitante, area, fecha, *horas), aprobar=True)


def _retirada(solicitante, area, fecha, *horas):
    return _como_solicitante(_solicitud(solicitante, area, fecha, *horas), "retirar_solicitud",
                             "estado_validacion", "RETIRADA")


def _confirmada(validador, solicitante, area, fecha, *horas):
    return _como_solicitante(_aceptada(validador, solicitante, area, fecha, *horas), "confirmar_solicitud",
                             "estado_confirmacion", "CONFIRMADA")


def _cancelar(solicitud):
    return _como_solicitante(solicitud, "cancelar_solicitud", "estado_confirmacion", "CANCELADA")


def _limpiar(usuarios, areas):
    """Borra los check-outs de las reservas de prueba y luego lo demás."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=usuarios).delete()
    eliminar(usuarios=usuarios, areas=areas)


# ---------------------------------------------------------------------------
# Ayudas de US-18: lectura de la página (contrato provisional)
# ---------------------------------------------------------------------------

def _pagina(client, desde=None, hasta=None, area=None, **cabeceras):
    """`GET` de la página de indicadores con los filtros indicados."""
    filtros = {k: v for k, v in (("desde", desde), ("hasta", hasta), ("area", area)) if v is not None}
    return client.get(url(VISTA, **filtros), **cabeceras)


def _grafico(respuesta, nombre):
    """El elemento del gráfico `nombre`, o None si la página no lo muestra."""
    return next((n for n in dom(respuesta).buscar() if n.attrs.get("data-indicador") == nombre), None)


def _titulos(respuesta):
    """Los títulos de los gráficos de la página, en su orden."""
    return [h.texto for seccion in dom(respuesta).buscar("section", clase="grafico") for h in seccion.buscar("h4")]


def _campo(grafico, campo):
    """El texto de `data-campo` dentro de un gráfico, o cadena vacía."""
    nodo = grafico.primero(data_campo=campo) if grafico is not None else None
    return nodo.texto if nodo is not None else ""


def _tasa(respuesta):
    """La tasa de ocupación como `"30 %"`, o None si no hay un porcentaje."""
    valor = re.search(r"(\d+(?:,\d+)?)\s*%", _campo(_grafico(respuesta, "tasa"), "valor"))
    return f"{valor.group(1)} %" if valor else None


def _tabla(respuesta, nombre):
    grafico = _grafico(respuesta, nombre)
    return filas_de_tabla(grafico.primero("table")) if grafico is not None else []


def _ranking(respuesta):
    """Las filas del ranking, en orden: (área, bloques solicitados, bloques aprobados)."""
    return [(fila[0], int(fila[1]), int(fila[2])) for fila in _tabla(respuesta, "ranking")]


def _de_area(ranking, nombre):
    """Las cantidades (solicitados, aprobados) de cada fila de esa área."""
    return [(solicitados, aprobados) for area, solicitados, aprobados in ranking if area == nombre]


def _distribucion(respuesta):
    """Las solicitudes por estado: `{"aprobadas": 4, "rechazadas": 3, ...}`."""
    return {fila[0].lower(): int(fila[1]) for fila in _tabla(respuesta, "distribucion")}


def _demanda(respuesta, extremo):
    """El bloque de demanda `"mayor"` o `"menor"`: (horario, solicitudes)."""
    grafico = _grafico(respuesta, "demanda")
    nodo = grafico.primero(data_demanda=extremo) if grafico is not None else None
    texto = nodo.texto if nodo is not None else ""
    horario = re.search(r"\d\d:\d\d a \d\d:\d\d", texto)
    cantidad = re.search(r"(\d+) solicitud", texto)
    return (horario.group(0) if horario else None, int(cantidad.group(1)) if cantidad else None)


def _fechas(respuesta, campo):
    """Las fechas `dd/mm/aaaa` de `data-campo` en cada uno de los cuatro gráficos."""
    return {nombre: re.findall(r"\d\d/\d\d/\d{4}", _campo(_grafico(respuesta, nombre), campo))
            for nombre in INDICADORES}


def _tiene_filtros(respuesta):
    """Si la página muestra un formulario con los campos `desde`, `hasta` y `area`."""
    return any({"desde", "hasta", "area"} <= {n.attrs.get("name") for n in form.buscar()}
               for form in dom(respuesta).buscar("form"))


def _existe_la_pagina():
    """Si el proyecto ya tiene la vista de indicadores."""
    from django.urls import NoReverseMatch

    try:
        url(VISTA)
    except NoReverseMatch:
        return False
    return True


# ---------------------------------------------------------------------------
# AC1 — Tasa de ocupación de la sala
# ---------------------------------------------------------------------------

def test_ac1_001_tasa_de_ocupacion_de_una_semana(fases):
    """[AC1-001] Tasa de ocupación de una semana con reservas de uno y de dos bloques (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el indicador de la tasa de ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página muestra el indicador de la tasa de ocupación
            assert _grafico(respuesta, "tasa") is not None, "La página no muestra la tasa de ocupación"
            # con el valor `30 %`: 3 bloques ocupados de 10.
            assert tasa == "30 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_002_tasa_de_tres_periodos(fases):
    """[AC1-002] Tasa de la misma sala en tres periodos distintos."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Una reserva confirmada de Sofía para el martes 2027-04-13, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 13), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09,
            pytest.skip("Pendiente de implementación")
            primera = _pagina(client, "2027-04-05", "2027-04-09")
            # con el periodo del 2027-04-12 al 2027-04-16
            segunda = _pagina(client, "2027-04-12", "2027-04-16")
            # y con el periodo del 2027-04-05 al 2027-04-16.
            juntas = _pagina(client, "2027-04-05", "2027-04-16")
            # Leer la tasa de ocupación de las tres respuestas.
            tasas = [_tasa(r) for r in (primera, segunda, juntas)]

        with fases.verificacion():
            # Las tres respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in (primera, segunda, juntas)] == [200, 200, 200]
            # La tasa de la primera semana es `30 %`: 3 bloques ocupados de 10.
            assert tasas[0] == "30 %"
            # La tasa de la segunda semana es `10 %`: 1 bloque ocupado de 10.
            assert tasas[1] == "10 %"
            # La tasa de las dos semanas juntas es `20 %`: 4 bloques ocupados de 20.
            assert tasas[2] == "20 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_003_solicitudes_que_no_ocupan_la_sala(fases):
    """[AC1-003] Semana con solicitudes que no ocupan la sala."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una solicitud de Sofía en revisión para el martes 2027-04-06, con el bloque de las 08:10.
        _solicitud(sofia, decanatura, date(2027, 4, 6), "08:10")
        # Una solicitud rechazada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _rechazada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
        _retirada(sofia, decanatura, date(2027, 4, 8), "08:10")
        # Una reserva aceptada para el jueves 2027-04-08, con el bloque de las 09:50, que Sofía no confirma.
        _aceptada(valeria, sofia, decanatura, date(2027, 4, 8), "09:50")
        # Una reserva de Sofía para el viernes 2027-04-09, con el bloque de las 08:10, que cancela antes de la semana de la reserva.
        _cancelar(_confirmada(valeria, sofia, decanatura, date(2027, 4, 9), "08:10"))
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el indicador de la tasa de ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `10 %`: solo ocupa la sala la reserva confirmada del lunes.
            assert tasa == "10 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_004_tasa_sobre_los_bloques_ofrecidos(fases):
    """[AC1-004] Semana con días bloqueados y un bloque quitado."""
    from agenda.models import Bloqueo, Motivo
    from agenda.services import bloquear, quitar

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # La sala bloqueada por un feriado, todo el día, desde el lunes 2027-04-05 hasta el martes 2027-04-06.
        bloquear(Bloqueo(desde=date(2027, 4, 5), hasta=date(2027, 4, 6), motivo=Motivo.FERIADO), None)
        # El bloque de las 09:50 del miércoles 2027-04-07, quitado solo por esa semana.
        quitar(_bloque(date(2027, 4, 7), "09:50"), None, fecha=date(2027, 4, 7))
        # Una reserva confirmada de Sofía para el jueves 2027-04-08, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 8), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el indicador de la tasa de ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `40 %`: 2 bloques ocupados de los 5 que se ofrecieron.
            assert tasa == "40 %"
    finally:
        with fases.teardown():
            # Eliminar los bloqueos de prueba.
            Bloqueo.objects.all().delete()
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_005_periodo_sin_reservas_y_sin_bloques(fases):
    """[AC1-005] Periodo sin reservas y periodo sin bloques."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-12 al 2027-04-16, sin reservas,
            pytest.skip("Pendiente de implementación")
            semana = _pagina(client, "2027-04-12", "2027-04-16")
            # y con el periodo del 2027-04-10 al 2027-04-11, un fin de semana sin bloques.
            finde = _pagina(client, "2027-04-10", "2027-04-11")
            # Leer la tasa de ocupación de las dos respuestas.
            tasa_semana, tasa_finde = _tasa(semana), _tasa(finde)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [semana.status_code, finde.status_code] == [200, 200]
            # La tasa de la semana sin reservas es `0 %`.
            assert tasa_semana == "0 %"
            # La página del fin de semana muestra el indicador de la tasa de ocupación
            assert _grafico(finde, "tasa") is not None, "La página no muestra la tasa de ocupación"
            # sin ningún porcentaje mayor que `0 %`.
            assert tasa_finde in (None, "0 %")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_006_tasa_anterior_a_un_cambio_de_jornada(fases):
    """[AC1-006] Tasa de un periodo anterior a un cambio de la jornada."""
    from agenda.services import quitar

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Con el reloj en el lunes 2027-05-03 a las 09:00, los cinco bloques de las 09:50 quitados de la jornada.
        reloj.mover(date(2027, 5, 3), time(9, 0))
        for dia in range(3, 8):
            quitar(_bloque(date(2027, 5, dia), "09:50"), None)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el indicador de la tasa de ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `10 %`: 1 bloque ocupado de los 10 que se ofrecieron esa semana.
            assert tasa == "10 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC2 — Ranking de unidades
# ---------------------------------------------------------------------------

def test_ac2_001_ranking_de_tres_areas(fases):
    """[AC2-001] Ranking de tres áreas con distinta cantidad de bloques (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Tres áreas activas, `"Decanatura"`, `"Educación Continua Online"` y `"Postgrado"`, con un solicitante cada una: Bruno Díaz, Sofía Solicitante y Carla Soto.
        decanatura, educacion, postgrado = (
            crear_area(nombre) for nombre in ("Decanatura", "Educación Continua Online", "Postgrado"))
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        carla = _persona("carla@uach.cl", "Carla", "Soto", areas=[postgrado])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 5), "08:10", "09:50")
        # Una solicitud rechazada de Sofía para el martes 2027-04-06, con los dos bloques.
        _rechazada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Una reserva confirmada de Bruno para el miércoles 2027-04-07, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 7), "08:10")
        # Una solicitud rechazada de Bruno para el miércoles 2027-04-07, con el bloque de las 09:50.
        _rechazada(valeria, bruno, decanatura, date(2027, 4, 7), "09:50")
        # Una solicitud de Bruno en revisión para el jueves 2027-04-08, con el bloque de las 08:10.
        _solicitud(bruno, decanatura, date(2027, 4, 8), "08:10")
        # Una solicitud de Carla en revisión para el viernes 2027-04-09, con el bloque de las 08:10.
        _solicitud(carla, postgrado, date(2027, 4, 9), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas del ranking de áreas.
            ranking = _ranking(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El ranking muestra las áreas en este orden: `"Educación Continua Online"`, `"Decanatura"` y `"Postgrado"`.
            assert [fila[0] for fila in ranking] == ["Educación Continua Online", "Decanatura", "Postgrado"]
            # `"Educación Continua Online"` tiene 4 bloques solicitados y 2 aprobados.
            assert _de_area(ranking, "Educación Continua Online") == [(4, 2)]
            # `"Decanatura"` tiene 3 bloques solicitados y 1 aprobado.
            assert _de_area(ranking, "Decanatura") == [(3, 1)]
            # `"Postgrado"` tiene 1 bloque solicitado y ninguno aprobado.
            assert _de_area(ranking, "Postgrado") == [(1, 0)]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, carla, valeria, andrea], [decanatura, educacion, postgrado])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_002_area_desactivada_en_el_ranking(fases):
    """[AC2-002] Área desactivada con solicitudes en el periodo."""
    from personas.services import cambiar_estado

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # El área `"Decanatura"` desactivada después de aceptada la reserva.
        cambiar_estado(decanatura, False, None)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas del ranking de áreas.
            filas = _de_area(_ranking(respuesta), "Decanatura")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El ranking muestra el área `"Decanatura"`
            assert len(filas) == 1, "El ranking no muestra una vez el área desactivada"
            # con 2 bloques solicitados y 2 aprobados.
            assert filas[0] == (2, 2)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_003_solicitante_de_dos_areas(fases):
    """[AC2-003] Solicitante que pertenece a dos áreas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, y la solicitante Sofía Solicitante de las dos.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura, educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía, pedida con el área `"Decanatura"`, para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas del ranking de áreas.
            ranking = _ranking(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El ranking muestra una sola vez el área `"Decanatura"`
            assert len(_de_area(ranking, "Decanatura")) == 1
            # con 2 bloques solicitados y 2 aprobados.
            assert _de_area(ranking, "Decanatura")[0] == (2, 2)
            # El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
            assert _de_area(ranking, "Educación Continua Online") in ([], [(0, 0)])
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_004_nombre_de_area_con_codigo(fases):
    """[AC2-004] Área con código HTML o JavaScript en su nombre."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa llamada `</script><script>alert(1)</script>` y la solicitante Sofía Solicitante de esa área.
        area = crear_area("</script><script>alert(1)</script>")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, area, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas del ranking de áreas.
            ranking = _ranking(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El ranking muestra el nombre del área como texto, con 1 bloque solicitado.
            assert ranking == [("</script><script>alert(1)</script>", 1, 1)]
            # El HTML de la página no contiene `<script>alert(1)</script>` sin escapar.
            assert "<script>alert(1)</script>" not in respuesta.content.decode("utf-8")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [area])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC3 — Distribución de solicitudes por estado
# ---------------------------------------------------------------------------

def test_ac3_001_distribucion_en_los_cuatro_estados(fases):
    """[AC3-001] Distribución con solicitudes en los cuatro estados (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Cuatro reservas confirmadas de Sofía: para el lunes 2027-04-05 con los dos bloques, y para el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08 con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        for dia in (6, 7, 8):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Tres solicitudes rechazadas de Sofía, para el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08, con el bloque de las 09:50.
        for dia in (6, 7, 8):
            _rechazada(valeria, sofia, decanatura, date(2027, 4, dia), "09:50")
        # Dos reservas de Sofía para el viernes 2027-04-09, una con el bloque de las 08:10 y otra con el de las 09:50, que cancela antes de la semana de la reserva.
        for hora in ("08:10", "09:50"):
            _cancelar(_confirmada(valeria, sofia, decanatura, date(2027, 4, 9), hora))
        # Una reserva aceptada para el lunes 2027-04-12, con el bloque de las 08:10, que Sofía no confirma.
        _aceptada(valeria, sofia, decanatura, date(2027, 4, 12), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer la distribución de solicitudes por estado.
            distribucion = _distribucion(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La distribución muestra 4 solicitudes aprobadas,
            assert distribucion.get("aprobadas") == 4
            # 3 rechazadas,
            assert distribucion.get("rechazadas") == 3
            # 2 canceladas
            assert distribucion.get("canceladas") == 2
            # y 1 inasistencia.
            assert distribucion.get("inasistencias") == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_002_solicitudes_en_revision_y_retiradas(fases):
    """[AC3-002] Solicitudes en revisión y retiradas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Dos solicitudes de Sofía en revisión, para el martes 2027-04-06 y el miércoles 2027-04-07, con el bloque de las 08:10.
        for dia in (6, 7):
            _solicitud(sofia, decanatura, date(2027, 4, dia), "08:10")
        # Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
        _retirada(sofia, decanatura, date(2027, 4, 8), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la distribución de solicitudes por estado.
            distribucion = _distribucion(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La distribución muestra 1 solicitud aprobada,
            assert distribucion.get("aprobadas") == 1
            # 0 rechazadas,
            assert distribucion.get("rechazadas") == 0
            # 0 canceladas
            assert distribucion.get("canceladas") == 0
            # y 0 inasistencias.
            assert distribucion.get("inasistencias") == 0
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_003_inasistencias_por_sus_tres_causas(fases):
    """[AC3-003] Inasistencias por cada una de sus tres causas."""
    from uso.checkout.models import Checkout

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # El personal de apoyo Pablo Apoyo.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        ausente = _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva aceptada para el miércoles 2027-04-07, con el bloque de las 08:10, que Sofía no confirma.
        _aceptada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 08:10.
        tardia = _confirmada(valeria, sofia, decanatura, date(2027, 4, 9), "08:10")
        # Con el reloj en el lunes 2027-04-05 a las 12:00, Pablo registra en el check-out que Sofía no asistió.
        reloj.mover(date(2027, 4, 5), time(12, 0))
        cliente_pablo = cliente(pablo)
        cliente_pablo.post(url("checkout_apoyo", ausente.solicitudes_bloques.get().ticket), {"asistencia": "no"})
        cerrar(cliente_pablo)
        registrada = Checkout.objects.filter(ticket__solicitud=ausente, asistio=False)
        assert registrada.exists(), "El Setup no registró la ausencia"
        # Con el reloj en el martes 2027-04-06 a las 10:00, Sofía cancela la reserva del viernes.
        reloj.mover(date(2027, 4, 6))
        _cancelar(tardia)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la distribución de solicitudes por estado.
            distribucion = _distribucion(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La distribución muestra 3 inasistencias,
            assert distribucion.get("inasistencias") == 3
            # 0 solicitudes aprobadas
            assert distribucion.get("aprobadas") == 0
            # y 0 canceladas.
            assert distribucion.get("canceladas") == 0
    finally:
        with fases.teardown():
            # Eliminar el check-out de prueba.
            Checkout.objects.filter(ticket__solicitud=ausente).delete()
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, pablo, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC4 — Bloques con mayor y menor demanda
# ---------------------------------------------------------------------------

def test_ac4_001_bloques_con_mayor_y_menor_demanda(fases):
    """[AC4-001] Demanda de tres bloques horarios (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50", "11:30"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Reservas confirmadas de Sofía con el bloque de las 08:10 para los lunes 2027-04-05, 2027-04-12 y 2027-04-19.
        for dia in (5, 12, 19):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "09:50")
        # Una reserva confirmada de Sofía con el bloque de las 11:30 para el lunes 2027-04-05.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "11:30")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-23
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-23")
            # y leer los bloques con mayor y menor demanda.
            mayor, menor = _demanda(respuesta, "mayor"), _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de mayor demanda es el de `08:10` a `09:40`,
            assert mayor[0] == "08:10 a 09:40"
            # con 3 solicitudes.
            assert mayor[1] == 3
            # El bloque de menor demanda es el de `11:30` a `13:00`,
            assert menor[0] == "11:30 a 13:00"
            # con 1 solicitud.
            assert menor[1] == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac4_002_bloque_que_nadie_pidio(fases):
    """[AC4-002] Bloque de la jornada que nadie pidió."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50", "11:30"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Reservas confirmadas de Sofía con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Una reserva confirmada de Sofía con el bloque de las 09:50 para el lunes 2027-04-05.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "09:50")
        # Ninguna solicitud con el bloque de las 11:30.
        assert not _bloque(date(2027, 4, 5), "11:30").solicitudes.exists()
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer el bloque con menor demanda.
            menor = _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de menor demanda es el de `11:30` a `13:00`,
            assert menor[0] == "11:30 a 13:00"
            # con 0 solicitudes.
            assert menor[1] == 0
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac4_003_demanda_con_pocas_aprobaciones(fases):
    """[AC4-003] Bloque muy pedido con pocas aprobaciones."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50", "11:30"))
        # Un área activa `"Decanatura"` y los solicitantes Sofía Solicitante y Bruno Díaz de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una solicitud rechazada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _rechazada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una solicitud rechazada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _rechazada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una solicitud de Bruno en revisión para el lunes 2027-04-12, con el bloque de las 08:10.
        _solicitud(bruno, decanatura, date(2027, 4, 12), "08:10")
        # Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "09:50")
        # Una reserva confirmada de Sofía con el bloque de las 11:30 para el lunes 2027-04-05.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "11:30")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer los bloques con mayor y menor demanda.
            mayor, menor = _demanda(respuesta, "mayor"), _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de mayor demanda es el de `08:10` a `09:40`,
            assert mayor[0] == "08:10 a 09:40"
            # con 3 solicitudes.
            assert mayor[1] == 3
            # El bloque de menor demanda es el de `11:30` a `13:00`,
            assert menor[0] == "11:30 a 13:00"
            # con 1 solicitud.
            assert menor[1] == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, bruno, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac4_004_horario_quitado_y_vuelto_a_agregar(fases):
    """[AC4-004] Bloque horario quitado y vuelto a agregar a la jornada."""
    from agenda.services import quitar

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "09:50")
        # Con el reloj en el martes 2027-04-06 a las 10:00, el bloque de las 08:10 quitado de la jornada
        reloj.mover(date(2027, 4, 6))
        quitar(_bloque(date(2027, 4, 5), "08:10"), None)
        # y vuelto a agregar con el mismo horario.
        _agregar_bloque(0, "08:10")
        # Con el mismo reloj, reservas confirmadas de Sofía con el bloque de las 08:10 agregado, para los lunes 2027-04-19 y 2027-04-26.
        for dia in (19, 26):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-30
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-30")
            # y leer los bloques con mayor y menor demanda.
            mayor, menor = _demanda(respuesta, "mayor"), _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de mayor demanda es el de `08:10` a `09:40`,
            assert mayor[0] == "08:10 a 09:40"
            # con 3 solicitudes.
            assert mayor[1] == 3
            # El bloque de menor demanda es el de `09:50` a `11:20`,
            assert menor[0] == "09:50 a 11:20"
            # con 2 solicitudes.
            assert menor[1] == 2
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC5 — Filtros de los indicadores
# ---------------------------------------------------------------------------

def test_ac5_001_indicadores_con_un_rango_de_fechas(fases):
    """[AC5-001] Ranking, distribución y demanda con un rango de fechas (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz y Carla Soto, solicitantes de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        carla = _persona("carla@uach.cl", "Carla", "Soto", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 08:10.
        _rechazada(valeria, carla, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-12, 2027-04-19 y 2027-04-26.
        for dia in (12, 19, 26):
            _confirmada(valeria, sofia, educacion, date(2027, 4, dia), "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el ranking, la distribución por estado y los bloques con mayor y menor demanda.
            ranking, distribucion = _ranking(respuesta), _distribucion(respuesta)
            mayor, menor = _demanda(respuesta, "mayor"), _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # En el ranking, `"Decanatura"` tiene 2 bloques solicitados y 1 aprobado.
            assert _de_area(ranking, "Decanatura") == [(2, 1)]
            # El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
            assert _de_area(ranking, "Educación Continua Online") in ([], [(0, 0)])
            # La distribución muestra 1 solicitud aprobada
            assert distribucion.get("aprobadas") == 1
            # y 1 rechazada.
            assert distribucion.get("rechazadas") == 1
            # El bloque de mayor demanda es el de `08:10` a `09:40`,
            assert mayor[0] == "08:10 a 09:40"
            # con 2 solicitudes.
            assert mayor[1] == 2
            # El bloque de menor demanda es el de `09:50` a `11:20`,
            assert menor[0] == "09:50 a 11:20"
            # con 0 solicitudes.
            assert menor[1] == 0
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, carla, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_002_reservas_en_los_extremos_del_rango(fases):
    """[AC5-002] Reservas en los extremos del rango."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Reservas confirmadas de Sofía con el bloque de las 08:10 para el lunes 2027-04-05, el martes 2027-04-06, el viernes 2027-04-09 y el lunes 2027-04-12.
        for dia in (5, 6, 9, 12):
            _confirmada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-06 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-06", "2027-04-09")
            # y leer la distribución por estado y la tasa de ocupación.
            distribucion, tasa = _distribucion(respuesta), _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La distribución muestra 2 solicitudes aprobadas: la del primer y la del último día del rango.
            assert distribucion.get("aprobadas") == 2
            # La tasa de ocupación es `25 %`: 2 bloques ocupados de 8.
            assert tasa == "25 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_003_indicadores_de_un_area(fases):
    """[AC5-003] Los cuatro indicadores con un área elegida."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante y Carla Soto, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        carla = _persona("carla@uach.cl", "Carla", "Soto", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Reservas confirmadas de Bruno con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, bruno, decanatura, date(2027, 4, dia), "08:10")
        # Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 09:50.
        _rechazada(valeria, carla, educacion, date(2027, 4, 5), "09:50")
        # Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _confirmada(valeria, sofia, educacion, date(2027, 4, dia), "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-16", decanatura.pk)
            # y leer los cuatro indicadores.
            tasa, ranking = _tasa(respuesta), _ranking(respuesta)
            distribucion = _distribucion(respuesta)
            mayor, menor = _demanda(respuesta, "mayor"), _demanda(respuesta, "menor")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `50 %`: 2 bloques ocupados por el área de 4.
            assert tasa == "50 %"
            # En el ranking, `"Decanatura"` tiene 2 bloques solicitados y 2 aprobados.
            assert _de_area(ranking, "Decanatura") == [(2, 2)]
            # El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
            assert _de_area(ranking, "Educación Continua Online") in ([], [(0, 0)])
            # La distribución muestra 2 solicitudes aprobadas
            assert distribucion.get("aprobadas") == 2
            # y 0 rechazadas.
            assert distribucion.get("rechazadas") == 0
            # El bloque de mayor demanda es el de `08:10` a `09:40`,
            assert mayor[0] == "08:10 a 09:40"
            # con 2 solicitudes.
            assert mayor[1] == 2
            # El bloque de menor demanda es el de `09:50` a `11:20`,
            assert menor[0] == "09:50 a 11:20"
            # con 0 solicitudes.
            assert menor[1] == 0
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, carla, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_004_rango_y_area_a_la_vez(fases):
    """[AC5-004] Rango de fechas y área a la vez."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 12), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09", decanatura.pk)
            # y leer la tasa de ocupación, el ranking y la distribución por estado.
            tasa, ranking, distribucion = _tasa(respuesta), _ranking(respuesta), _distribucion(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `10 %`: 1 bloque ocupado de 10.
            assert tasa == "10 %"
            # En el ranking, `"Decanatura"` tiene 1 bloque solicitado y 1 aprobado.
            assert _de_area(ranking, "Decanatura") == [(1, 1)]
            # La distribución muestra 1 solicitud aprobada.
            assert distribucion.get("aprobadas") == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_005_filtros_con_valores_manipulados(fases):
    """[AC5-005] Filtros con valores manipulados en la petición."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el inicio `2027-13-45`, que no es una fecha,
            pytest.skip("Pendiente de implementación")
            respuestas = [_pagina(client, "2027-13-45", "2027-04-09")]
            # con el periodo invertido, del 2027-04-09 al 2027-04-05,
            respuestas.append(_pagina(client, "2027-04-09", "2027-04-05"))
            # con el identificador de un área que no existe
            respuestas.append(_pagina(client, "2027-04-05", "2027-04-09", decanatura.pk + 1000))
            # y con el área `abc`, que no es un identificador.
            respuestas.append(_pagina(client, "2027-04-05", "2027-04-09", "abc"))

        with fases.verificacion():
            # Ninguna de las cuatro respuestas retorna un error del servidor (`5xx`).
            assert [r.status_code for r in respuestas if r.status_code >= 500] == []
            # Las cuatro respuestas muestran los filtros de la página de indicadores.
            assert [_tiene_filtros(r) for r in respuestas] == [True] * 4
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_006_campos_de_filtro(fases):
    """[AC5-006] Campos de filtro de la página."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client)
            # y leer el formulario de filtros.
            raiz = dom(respuesta)
            label_desde, desde = control_de(raiz, "Desde")
            label_hasta, hasta = control_de(raiz, "Hasta")
            label_area, area = control_de(raiz, "Área académica")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe un `<label>` para el inicio del periodo
            assert label_desde is not None
            # vinculado por su `for` a un `<input>` de fecha.
            assert desde is not None and desde.tag == "input" and desde.attrs.get("type") == "date"
            # Existe un `<label>` para el término del periodo
            assert label_hasta is not None
            # vinculado por su `for` a un `<input>` de fecha.
            assert hasta is not None and hasta.tag == "input" and hasta.attrs.get("type") == "date"
            # Existe un `<label>` para el área académica
            assert label_area is not None
            # vinculado por su `for` a un `<select>`
            assert area is not None and area.tag == "select"
            # que ofrece las áreas `"Decanatura"` y `"Educación Continua Online"`.
            assert {"Decanatura", "Educación Continua Online"} <= {o.texto for o in area.buscar("option")}
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora y las áreas de prueba.
            _limpiar([andrea], [decanatura, educacion])


# ---------------------------------------------------------------------------
# AC6 — Periodo y actualización de cada gráfico
# ---------------------------------------------------------------------------

def test_ac6_001_periodo_y_actualizacion_de_cada_grafico(fases):
    """[AC6-001] Gráficos con un periodo elegido (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer los cuatro gráficos.
            periodos, actualizados = _fechas(respuesta, "periodo"), _fechas(respuesta, "actualizado")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Los cuatro gráficos indican el inicio del periodo, `05/04/2027`,
            assert {n: p[:1] for n, p in periodos.items()} == {n: ["05/04/2027"] for n in INDICADORES}
            # y su término, `09/04/2027`.
            assert {n: p[1:] for n, p in periodos.items()} == {n: ["09/04/2027"] for n in INDICADORES}
            # Los cuatro gráficos indican la fecha de actualización de los datos, `03/05/2027`.
            assert actualizados == {n: ["03/05/2027"] for n in INDICADORES}
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac6_002_graficos_sin_elegir_un_periodo(fases):
    """[AC6-002] Gráficos sin elegir un periodo."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores sin elegir un periodo
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client)
            # y leer los cuatro gráficos.
            periodos = _fechas(respuesta, "periodo")
            # Volver a abrirla con el periodo que indica la tasa de ocupación y leer la distribución por estado de las dos respuestas.
            elegido = [datetime.strptime(f, "%d/%m/%Y").date().isoformat() for f in periodos["tasa"][:2]]
            distribuciones = [_distribucion(r) for r in (respuesta, _pagina(client, *elegido))]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Los cuatro gráficos indican una fecha de inicio y una de término.
            assert {n: len(p) for n, p in periodos.items()} == {n: 2 for n in INDICADORES}
            # El periodo es el mismo en los cuatro gráficos.
            assert all(p == periodos["tasa"] for p in periodos.values())
            # La fecha de inicio no es posterior a la de término.
            inicio, termino = (datetime.strptime(f, "%d/%m/%Y").date() for f in periodos["tasa"])
            assert inicio <= termino
            # La distribución por estado es la misma en las dos respuestas.
            assert distribuciones[0] == distribuciones[1], "Los datos no son del periodo que indican los gráficos"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac6_003_fecha_de_actualizacion_nocturna(fases):
    """[AC6-003] Fecha de actualización de una consulta nocturna."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
        reloj.mover(date(2027, 5, 3), time(23, 30))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer los cuatro gráficos.
            actualizados = _fechas(respuesta, "actualizado")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Los cuatro gráficos indican la fecha de actualización `03/05/2027`.
            assert all("03/05/2027" in fechas for fechas in actualizados.values()), actualizados
            # Ninguno indica la fecha `04/05/2027`, que es la de ese momento en UTC.
            assert not any("04/05/2027" in fechas for fechas in actualizados.values()), actualizados
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac6_004_datos_que_cambian_entre_dos_consultas(fases):
    """[AC6-004] Datos que cambian entre dos consultas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Con el reloj en el martes 2027-03-02 a las 10:00, Andrea ya abrió la página de indicadores con el periodo del 2027-04-05 al 2027-04-09.
        reloj.mover(date(2027, 3, 2))
        # La página existe desde `3ab1b1c`: en los commits anteriores no hay qué abrir. Al
        # activar el caso se quitan esta condición y `_existe_la_pagina`.
        if _existe_la_pagina():
            _pagina(client, "2027-04-05", "2027-04-09")
        # Con el reloj en el miércoles 2027-03-03 a las 09:00, otra reserva confirmada de Sofía para el martes 2027-04-06, con el bloque de las 08:10.
        reloj.mover(date(2027, 3, 3), time(9, 0))
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 6), "08:10")
        # Reloj fijado en el miércoles 2027-03-03 a las 10:00.
        reloj.mover(date(2027, 3, 3))

    try:
        with fases.ejecucion():
            # Como Andrea, volver a abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el indicador de la tasa de ocupación.
            tasa, actualizado = _tasa(respuesta), _fechas(respuesta, "actualizado")["tasa"]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El indicador muestra `20 %` con la fecha de actualización `03/03/2027`, o `10 %` con la fecha `02/03/2027`.
            assert (tasa, actualizado) in (("20 %", ["03/03/2027"]), ("10 %", ["02/03/2027"]))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC7 — Acceso solo para el administrador
# ---------------------------------------------------------------------------

def test_ac7_001_acceso_desde_el_panel(fases):
    """[AC7-001] Acceso de una administradora desde su panel (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el panel de administración `/configuracion/`
            pytest.skip("Pendiente de implementación")
            panel = client.get("/configuracion/", follow=True)
            # y seguir el enlace a la página de indicadores.
            enlace = next((a for a in dom(panel).buscar("a") if a.attrs.get("href") == url(VISTA)), None)
            respuesta = client.get(enlace.attrs["href"]) if enlace is not None else None

        with fases.verificacion():
            # El panel de administración tiene un enlace a la página de indicadores.
            assert enlace is not None, "El panel de administración no enlaza a los indicadores"
            # La página de indicadores retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # y muestra el indicador de la tasa de ocupación.
            assert _grafico(respuesta, "tasa") is not None, "La página no muestra la tasa de ocupación"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea], [])


def test_ac7_002_acceso_sin_sesion_o_con_otro_rol(fases):
    """[AC7-002] Acceso sin sesión o con una cuenta de otro rol."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # El personal de apoyo Pablo Apoyo.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # Un cliente HTTP sin sesión, otro con la sesión de Sofía, otro con la de Valeria y otro con la de Pablo.
        clientes = [cliente(), cliente(sofia), cliente(valeria), cliente(pablo)]

    try:
        with fases.ejecucion():
            # Con cada uno de los cuatro clientes, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuestas = [_pagina(c, "2027-04-05", "2027-04-09") for c in clientes]
            # y pedir lo mismo como lo haría htmx, con la cabecera `HX-Request: true`.
            respuestas += [_pagina(c, "2027-04-05", "2027-04-09", headers={"HX-Request": "true"}) for c in clientes]

        with fases.verificacion():
            # Ninguna de las ocho respuestas retorna código HTTP `200 OK`.
            assert [r.status_code for r in respuestas if r.status_code == 200] == []
            # Ninguna de las ocho respuestas muestra el indicador de la tasa de ocupación.
            assert [_grafico(r, "tasa") for r in respuestas] == [None] * 8
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(*clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, pablo], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC8 — Lista de indicadores confirmada por el cliente
# ---------------------------------------------------------------------------

def test_ac8_001_indicadores_de_la_lista_confirmada(fases):
    """[AC8-001] Indicadores de la página frente a la lista confirmada."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores
            respuesta = _pagina(client)
            # y leer los títulos de sus gráficos.
            titulos = _titulos(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página muestra exactamente estos once gráficos: `"Flujo de solicitudes"`, `"Ocupación"`, `"Demanda y uso por semana"`, `"Presión de demanda por franja"`, `"Tasa de conflicto"`, `"Anticipación del envío"`, `"Tiempo de respuesta"`, `"Capacidad desperdiciada"`, `"Anticipación de la cancelación"`, `"Incidentes"` y `"Unidades académicas"`.
            assert sorted(titulos) == sorted(LISTA_CONFIRMADA), f"Gráficos de la página: {titulos}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea], [])
