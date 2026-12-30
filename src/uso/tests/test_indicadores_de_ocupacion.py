"""US-18: Indicador visual de ocupacion.

Los casos leen la página de indicadores (`panel_indicadores`, desde `3ab1b1c`) como la
ve la administradora: cada gráfico se busca por su título, y sus datos, en su tabla.
Las reglas de cálculo son las decididas en ADR-G-32 y en los ADR de US-18; su resumen
está en `docs/indicadores-us-18.md`.

En los commits de `main` anteriores a `3ab1b1c` la página no existe y los casos fallan
al abrirla. En los siguientes, la página cambió de forma varias veces: el flujo por
etapas y los títulos de hoy llegaron con `c40d4c4`.
"""

import re
from datetime import date, datetime, time, timedelta
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.utils import timezone

from utiles_pruebas import (
    cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, solicitud_directa, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us18]

# Los modelos y los servicios se importan dentro de las funciones: la herramienta
# QA colecciona este archivo en commits de `main` anteriores a ellos (qa-1, 8.5).

VISTA = "panel_indicadores"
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


def _registrar_checkout(solicitud, asistio=True):
    """El check-out de cada bloque de la reserva, con la asistencia o la ausencia."""
    from uso.checkout.models import Checkout

    for ticket in solicitud.solicitudes_bloques.all():
        Checkout.objects.create(ticket=ticket, formulario={}, revision=1, respuestas={}, asistio=asistio)


def _usada(validador, solicitante, area, fecha, *horas):
    """Una reserva confirmada a la que el solicitante asistió, según el check-out."""
    solicitud = _confirmada(validador, solicitante, area, fecha, *horas)
    _registrar_checkout(solicitud)
    return solicitud


def _limpiar(usuarios, areas):
    """Borra los check-outs de las reservas de prueba y luego lo demás."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=usuarios).delete()
    eliminar(usuarios=usuarios, areas=areas)


# ---------------------------------------------------------------------------
# Ayudas de US-18: lectura de la página
# ---------------------------------------------------------------------------

def _pagina(client, desde=None, hasta=None, area=None, **cabeceras):
    """`GET` de la página de indicadores con los filtros indicados."""
    filtros = {k: v for k, v in (("desde", desde), ("hasta", hasta), ("area", area)) if v is not None}
    return client.get(url(VISTA, **filtros), **cabeceras)


def _grafico(respuesta, titulo):
    """La sección del gráfico con ese título, o None si la página no lo muestra."""
    return next((seccion for seccion in dom(respuesta).buscar("section", clase="grafico")
                 if any(n.texto == titulo and n.attrs.get("id") == seccion.attrs.get("aria-labelledby")
                        for n in seccion.buscar())), None)


def _titulos(respuesta):
    """Los títulos de los gráficos de la página, en su orden."""
    return [h.texto for seccion in dom(respuesta).buscar("section", clase="grafico") for h in seccion.buscar("h4")]


def _filas(grafico):
    """Las filas de las tablas del gráfico, por su encabezado: `{"Usada": ["4,5", "30 %"], ...}`."""
    filas = {}
    for tr in grafico.buscar("tr") if grafico is not None else []:
        th = tr.primero("th")
        if th is not None and th.attrs.get("scope") == "row":
            filas[th.texto] = [td.texto for td in tr.buscar("td")]
    return filas


def _tasa(respuesta):
    """La cifra principal del gráfico Ocupación, la tasa usada (`"30 %"`), o None si no la muestra."""
    grafico = _grafico(respuesta, "Ocupación")
    cifra = grafico.primero("p", clase="cifra-principal") if grafico is not None else None
    return cifra.texto if cifra is not None else None


def _tasas(respuesta):
    """Las tres tasas de ocupación: `{"Asignada": "30 %", "Confirmada": "20 %", "Usada": "10 %"}`."""
    return {etapa: celdas[1] for etapa, celdas in _filas(_grafico(respuesta, "Ocupación")).items() if etapa != "Ofrecida"}


def _cifra(respuesta, titulo):
    """La cifra principal del gráfico con ese título y la línea que la explica:
    `("50 %", "1 de 2 bloques pedidos …")`."""
    grafico = _grafico(respuesta, titulo)
    partes = [grafico.primero("p", clase=c) if grafico is not None else None for c in ("cifra-principal", "bajo-cifra")]
    return tuple(p.texto if p is not None else "" for p in partes)


def _errores(respuesta):
    """Los errores que muestra el formulario de filtros."""
    return [p.texto for p in dom(respuesta).buscar("p", clase="error")]


def _horas_ofrecidas(respuesta):
    """Las horas ofrecidas que acompañan a la cifra principal, como `"15 h"`."""
    grafico = _grafico(respuesta, "Ocupación")
    horas = re.search(r"usada de (\S+ h) ofrecidas", grafico.texto) if grafico is not None else None
    return horas.group(1) if horas else None


def _unidades(respuesta):
    """Las filas de la tabla de unidades, en orden: (área, horas solicitadas, horas aprobadas)."""
    grafico = _grafico(respuesta, "Unidades académicas")
    filas = []
    for tr in grafico.buscar("tr") if grafico is not None else []:
        celdas = {td.attrs.get("data-titulo"): td.texto for td in tr.buscar("td")}
        if "Solicitadas" in celdas:
            filas.append((tr.primero("th").texto, celdas["Solicitadas"], celdas["Aprobadas"]))
    return filas


def _de_area(unidades, nombre):
    """Las horas (solicitadas, aprobadas) de cada fila de esa área."""
    return [(solicitadas, aprobadas) for area, solicitadas, aprobadas in unidades if area == nombre]


def _flujo(respuesta):
    """Las solicitudes de cada estado del flujo: `{"creadas": 10, "aprobadas": 7, "rechazada": 3, ...}`."""
    grafico = _grafico(respuesta, "Flujo de solicitudes")
    flujo = {estado.split(": ", 1)[-1]: int(celdas[0]) for estado, celdas in _filas(grafico).items()}
    creadas = re.search(r"entran (\d+) creadas", grafico.texto) if grafico is not None else None
    if creadas:
        flujo["creadas"] = int(creadas.group(1))
    return flujo


def _franjas(respuesta, extremo):
    """Las franjas de `"Mayor demanda"` o `"Menor demanda"`, en orden: `[("Lunes 08:00", "1,00"), ...]`."""
    grafico = _grafico(respuesta, "Presión de demanda por franja")
    listas = grafico.primero("div", clase="extremos") if grafico is not None else None
    hijos = [n for n in listas.hijos if not isinstance(n, str)] if listas is not None else []
    lista = next((sigue for titulo, sigue in zip(hijos, hijos[1:]) if titulo.texto == extremo), None)
    return [tuple(li.texto.rsplit(" ", 1)) for li in lista.buscar("li")] if lista is not None else []


def _cabecera(respuesta):
    """Los datos de la línea que encabeza los gráficos: el periodo, el cálculo, el último check-out…"""
    linea = dom(respuesta).primero("p", clase="meta")
    return [span.texto for span in linea.buscar("span")] if linea is not None else []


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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con los dos bloques.
        _usada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el miércoles 2027-04-07, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer el gráfico Ocupación.
            tasa, ofrecidas = _tasa(respuesta), _horas_ofrecidas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La cifra principal del gráfico es `30 %`: 4,5 horas de uso (3 bloques)
            assert tasa == "30 %"
            # de `15 h` ofrecidas (10 bloques de 90 minutos).
            assert ofrecidas == "15 h"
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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con los dos bloques.
        _usada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el miércoles 2027-04-07, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el martes 2027-04-13, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 13), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09,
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
            # La tasa de la primera semana es `30 %`: 4,5 horas de uso de 15 ofrecidas.
            assert tasas[0] == "30 %"
            # La tasa de la segunda semana es `10 %`: 1,5 horas de uso de 15 ofrecidas.
            assert tasas[1] == "10 %"
            # La tasa de las dos semanas juntas es `20 %`: 6 horas de uso de 30 ofrecidas.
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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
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
        # Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 09:50, y el check-out de que no asistió.
        _registrar_checkout(_confirmada(valeria, sofia, decanatura, date(2027, 4, 9), "09:50"), asistio=False)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las tres tasas del gráfico Ocupación.
            tasas = _tasas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa usada es `10 %`: solo la reserva del lunes usó la sala.
            assert tasas.get("Usada") == "10 %"
            # La tasa confirmada es `20 %`: suma la reserva a la que nadie asistió.
            assert tasas.get("Confirmada") == "20 %"
            # La tasa asignada es `30 %`: suma además la reserva que Sofía no confirmó.
            assert tasas.get("Asignada") == "30 %"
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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el jueves 2027-04-08, con los dos bloques.
        _usada(valeria, sofia, decanatura, date(2027, 4, 8), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tasa de ocupación, la cifra principal del gráfico Ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `40 %`: 3 horas de uso de las 7,5 que se ofrecieron.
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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-12 al 2027-04-16, sin reservas,
            semana = _pagina(client, "2027-04-12", "2027-04-16")
            # y con el periodo del 2027-04-10 al 2027-04-11, un fin de semana sin bloques.
            finde = _pagina(client, "2027-04-10", "2027-04-11")
            # Leer el gráfico Ocupación de las dos respuestas.
            tasa_semana, tasa_finde, grafico_finde = _tasa(semana), _tasa(finde), _grafico(finde, "Ocupación")

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [semana.status_code, finde.status_code] == [200, 200]
            # La tasa de la semana sin reservas es `0 %`.
            assert tasa_semana == "0 %"
            # En el fin de semana, el gráfico Ocupación dice `"Sin horas ofrecidas en el período."`
            assert grafico_finde is not None, "La página no muestra el gráfico Ocupación"
            assert "Sin horas ofrecidas en el período." in grafico_finde.texto
            # y no muestra ningún porcentaje.
            assert tasa_finde is None and "%" not in grafico_finde.texto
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
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
        _usada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tasa de ocupación, la cifra principal del gráfico Ocupación.
            tasa = _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `10 %`: 1,5 horas de uso de las 15 que se ofrecieron esa semana.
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
        # Una solicitud rechazada de Bruno para el viernes 2027-04-09, con los dos bloques.
        _rechazada(valeria, bruno, decanatura, date(2027, 4, 9), "08:10", "09:50")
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas de la tabla Unidades académicas.
            unidades = _unidades(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tabla muestra las áreas en este orden: `"Educación Continua Online"`, `"Decanatura"` y `"Postgrado"`.
            assert [fila[0] for fila in unidades] == ["Educación Continua Online", "Decanatura", "Postgrado"]
            # `"Educación Continua Online"` tiene `6 h` solicitadas y `3 h` aprobadas.
            assert _de_area(unidades, "Educación Continua Online") == [("6 h", "3 h")]
            # `"Decanatura"` tiene `7,5 h` solicitadas y `1,5 h` aprobadas.
            assert _de_area(unidades, "Decanatura") == [("7,5 h", "1,5 h")]
            # `"Postgrado"` tiene `1,5 h` solicitadas y `0 h` aprobadas.
            assert _de_area(unidades, "Postgrado") == [("1,5 h", "0 h")]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas de la tabla Unidades académicas.
            filas = _de_area(_unidades(respuesta), "Decanatura")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tabla muestra una vez el área `"Decanatura"`
            assert len(filas) == 1, "La tabla no muestra una vez el área desactivada"
            # con `3 h` solicitadas y `3 h` aprobadas.
            assert filas[0] == ("3 h", "3 h")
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas de la tabla Unidades académicas.
            unidades = _unidades(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tabla muestra una sola vez el área `"Decanatura"`
            assert len(_de_area(unidades, "Decanatura")) == 1
            # con `3 h` solicitadas y `3 h` aprobadas.
            assert _de_area(unidades, "Decanatura")[0] == ("3 h", "3 h")
            # El área `"Educación Continua Online"` no aparece.
            assert _de_area(unidades, "Educación Continua Online") == []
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer las filas de la tabla Unidades académicas.
            unidades = _unidades(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tabla muestra el nombre del área como texto, con `1,5 h` solicitadas y aprobadas.
            assert unidades == [("</script><script>alert(1)</script>", "1,5 h", "1,5 h")]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer la tabla del gráfico Flujo de solicitudes.
            flujo = _flujo(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Entran 10 solicitudes creadas.
            assert flujo.get("creadas") == 10
            # Avanzan 7 aprobadas,
            assert flujo.get("aprobadas") == 7
            # salen 3 rechazadas,
            assert flujo.get("rechazada") == 3
            # salen 2 canceladas a tiempo
            assert flujo.get("cancelada a tiempo") == 2
            # y sale 1 no confirmada.
            assert flujo.get("no confirmada") == 1
            # Avanzan 4 confirmadas.
            assert flujo.get("confirmadas") == 4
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tabla del gráfico Flujo de solicitudes.
            flujo = _flujo(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Avanza 1 aprobada.
            assert flujo.get("aprobadas") == 1
            # Sale 1 retirada.
            assert flujo.get("retirada") == 1
            # Salen 2 vencidas sin resolver: las dos en revisión, cuya fecha ya pasó.
            assert flujo.get("vencida sin resolver") == 2
            # Salen 0 rechazadas,
            assert flujo.get("rechazada") == 0
            # 0 canceladas, a tiempo o tarde,
            assert [flujo.get(e) for e in ("cancelada a tiempo", "cancelada tarde")] == [0, 0]
            # y 0 que no asistieron o no confirmaron.
            assert [flujo.get(e) for e in ("no asistió", "no confirmada")] == [0, 0]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tabla del gráfico Flujo de solicitudes.
            flujo = _flujo(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Avanzan 3 aprobadas.
            assert flujo.get("aprobadas") == 3
            # Sale 1 no confirmada,
            assert flujo.get("no confirmada") == 1
            # sale 1 cancelada tarde
            assert flujo.get("cancelada tarde") == 1
            # y sale 1 que no asistió.
            assert flujo.get("no asistió") == 1
            # Ninguna de las tres se repite en otro estado: 0 canceladas a tiempo, 0 usadas y 0 confirmadas sin check-out.
            assert [flujo.get(e) for e in ("cancelada a tiempo", "usadas", "confirmada sin check-out aún")] == [0, 0, 0]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-23")
            # y leer las franjas de mayor y de menor demanda.
            mayor, menor = _franjas(respuesta, "Mayor demanda"), _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La franja de mayor demanda es la del lunes a las `08:00`, con `1,00`.
            assert mayor[:1] == [("Lunes 08:00", "1,00")]
            # La franja de las `09:00`, que comparten los dos primeros bloques, marca `0,93`.
            assert ("Lunes 09:00", "0,93") in mayor
            # La franja de menor demanda es la del lunes a las `12:00`, con `0,33`.
            assert menor[:1] == [("Lunes 12:00", "0,33")]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer las franjas de menor demanda.
            menor = _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La franja de menor demanda es la del lunes a las `12:00`, con `0,00`.
            assert menor[:1] == [("Lunes 12:00", "0,00")]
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
        # Una solicitud retirada por Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
        _retirada(sofia, decanatura, date(2027, 4, 12), "08:10")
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-16")
            # y leer las franjas de mayor y de menor demanda.
            mayor, menor = _franjas(respuesta, "Mayor demanda"), _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La franja de mayor demanda es la del lunes a las `08:00`, con `2,00`.
            assert mayor[:1] == [("Lunes 08:00", "2,00")]
            # La franja de menor demanda es la del lunes a las `12:00`, con `0,50`.
            assert menor[:1] == [("Lunes 12:00", "0,50")]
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-30")
            # y leer las franjas de mayor y de menor demanda.
            mayor, menor = _franjas(respuesta, "Mayor demanda"), _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La franja de mayor demanda es la del lunes a las `08:00`, con `0,75`.
            assert mayor[:1] == [("Lunes 08:00", "0,75")]
            # La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,50`.
            assert menor[:1] in ([("Lunes 10:00", "0,50")], [("Lunes 11:00", "0,50")])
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
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tabla de unidades, el flujo de solicitudes y las franjas de mayor y menor demanda.
            unidades, flujo = _unidades(respuesta), _flujo(respuesta)
            mayor, menor = _franjas(respuesta, "Mayor demanda"), _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # En la tabla de unidades, `"Decanatura"` tiene `3 h` solicitadas y `1,5 h` aprobadas.
            assert _de_area(unidades, "Decanatura") == [("3 h", "1,5 h")]
            # El área `"Educación Continua Online"` no aparece.
            assert _de_area(unidades, "Educación Continua Online") == []
            # En el flujo avanza 1 solicitud aprobada
            assert flujo.get("aprobadas") == 1
            # y sale 1 rechazada.
            assert flujo.get("rechazada") == 1
            # La franja de mayor demanda es la del lunes a las `08:00`, con `2,00`.
            assert mayor[:1] == [("Lunes 08:00", "2,00")]
            # La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,00`.
            assert menor[:1] in ([("Lunes 10:00", "0,00")], [("Lunes 11:00", "0,00")])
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
        # Reservas usadas de Sofía (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para el lunes 2027-04-05, el martes 2027-04-06, el viernes 2027-04-09 y el lunes 2027-04-12.
        for dia in (5, 6, 9, 12):
            _usada(valeria, sofia, decanatura, date(2027, 4, dia), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-06 al 2027-04-09
            respuesta = _pagina(client, "2027-04-06", "2027-04-09")
            # y leer el flujo de solicitudes y la tasa de ocupación.
            flujo, tasa = _flujo(respuesta), _tasa(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # En el flujo avanzan 2 solicitudes aprobadas: la del primer y la del último día del rango.
            assert flujo.get("aprobadas") == 2
            # La tasa de ocupación es `25 %`: 3 horas de uso de 12 ofrecidas.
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
        # Reservas usadas de Bruno (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _usada(valeria, bruno, decanatura, date(2027, 4, dia), "08:10")
        # Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 09:50.
        _rechazada(valeria, carla, educacion, date(2027, 4, 5), "09:50")
        # Reservas usadas de Sofía (confirmadas y con el check-out de que asistió) con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
        for dia in (5, 12):
            _usada(valeria, sofia, educacion, date(2027, 4, dia), "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
            respuesta = _pagina(client, "2027-04-05", "2027-04-16", decanatura.pk)
            # y leer la tasa de ocupación, la tabla de unidades, el flujo y las franjas de mayor y menor demanda.
            tasa, unidades, flujo = _tasa(respuesta), _unidades(respuesta), _flujo(respuesta)
            mayor, menor = _franjas(respuesta, "Mayor demanda"), _franjas(respuesta, "Menor demanda")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `50 %`: 3 horas de uso del área, de las 6 que ofreció la sala.
            assert tasa == "50 %"
            # En el flujo avanzan 2 solicitudes aprobadas
            assert flujo.get("aprobadas") == 2
            # y salen 0 rechazadas.
            assert flujo.get("rechazada") == 0
            # La franja de mayor demanda es la del lunes a las `08:00`, con `1,00`.
            assert mayor[:1] == [("Lunes 08:00", "1,00")]
            # La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,00`.
            assert menor[:1] in ([("Lunes 10:00", "0,00")], [("Lunes 11:00", "0,00")])
            # La tabla de unidades sigue mostrando las dos áreas: `"Decanatura"` con `3 h` solicitadas y `3 h` aprobadas,
            assert _de_area(unidades, "Decanatura") == [("3 h", "3 h")]
            # y `"Educación Continua Online"` con `4,5 h` y `3 h`.
            assert _de_area(unidades, "Educación Continua Online") == [("4,5 h", "3 h")]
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
        # Una reserva usada de Bruno (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
        _usada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva usada de Bruno (confirmada y con el check-out de que asistió) para el lunes 2027-04-12, con los dos bloques.
        _usada(valeria, bruno, decanatura, date(2027, 4, 12), "08:10", "09:50")
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el martes 2027-04-06, con los dos bloques.
        _usada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`
            respuesta = _pagina(client, "2027-04-05", "2027-04-09", decanatura.pk)
            # y leer la tasa de ocupación, la tabla de unidades y el flujo de solicitudes.
            tasa, unidades, flujo = _tasa(respuesta), _unidades(respuesta), _flujo(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de ocupación es `10 %`: 1,5 horas de uso de 15 ofrecidas.
            assert tasa == "10 %"
            # En la tabla de unidades, `"Decanatura"` tiene `1,5 h` solicitadas y `1,5 h` aprobadas.
            assert _de_area(unidades, "Decanatura") == [("1,5 h", "1,5 h")]
            # En el flujo avanza 1 solicitud aprobada.
            assert flujo.get("aprobadas") == 1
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
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, y una desactivada, `"Postgrado"`.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        postgrado = crear_area("Postgrado", activa=False)
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores
            respuesta = _pagina(client)
            # y leer el formulario de filtros.
            raiz = dom(respuesta)
            label_desde, desde = control_de(raiz, "Desde")
            label_hasta, hasta = control_de(raiz, "Hasta")
            label_area, area = control_de(raiz, "Unidad")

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
            # que ofrece las áreas `"Decanatura"`, `"Educación Continua Online"` y `"Postgrado"`.
            assert {"Decanatura", "Educación Continua Online", "Postgrado"} <= {o.texto for o in area.buscar("option")}
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora y las áreas de prueba.
            _limpiar([andrea], [decanatura, educacion, postgrado])


def test_ac5_007_rango_en_el_limite_y_fuera_de_el(fases):
    """[AC5-007] Rango de fechas en el límite y fuera de él."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-01-01 al 2028-01-01, de 366 días,
            en_el_limite = _pagina(client, "2027-01-01", "2028-01-01")
            # con el periodo del 2027-01-01 al 2028-01-02, de 367 días,
            largo = _pagina(client, "2027-01-01", "2028-01-02")
            # y con el periodo del 1999-12-31 al 2000-01-31.
            antiguo = _pagina(client, "1999-12-31", "2000-01-31")

        with fases.verificacion():
            # Las tres respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in (en_el_limite, largo, antiguo)] == [200] * 3
            # La primera no muestra ningún error y su cabecera indica `"Del 1 de enero de 2027 al 1 de enero de 2028"`.
            assert _errores(en_el_limite) == []
            assert "Del 1 de enero de 2027 al 1 de enero de 2028" in _cabecera(en_el_limite)
            # La segunda muestra el error `"El período puede tener como máximo 366 días."`
            assert _errores(largo) == ["El período puede tener como máximo 366 días."]
            # y la tercera, `"Elige fechas entre 2000 y 2100."`.
            assert _errores(antiguo) == ["Elige fechas entre 2000 y 2100."]
            # La cabecera de las dos indica el mes en curso, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`.
            assert all("Del 1 de mayo de 2027 al 31 de mayo de 2027" in _cabecera(r) for r in (largo, antiguo))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea], [])


def test_ac5_008_otros_indicadores_con_rango_y_area(fases):
    """[AC5-008] Otros indicadores con un rango y un área."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una solicitud rechazada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _rechazada(valeria, sofia, educacion, date(2027, 4, 5), "08:10")
        # Reservas usadas de Bruno (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-19.
        for dia in (5, 19):
            _usada(valeria, bruno, decanatura, date(2027, 4, dia), "08:10")
        # Una reserva aceptada de Bruno para el lunes 2027-04-12, con el bloque de las 08:10, que no confirma.
        _aceptada(valeria, bruno, decanatura, date(2027, 4, 12), "08:10")
        # Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-12, con el bloque de las 09:50.
        _usada(valeria, sofia, educacion, date(2027, 4, 12), "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
            respuesta = _pagina(client, "2027-04-05", "2027-04-16", decanatura.pk)
            # y leer la cifra de los gráficos Tasa de conflicto, Capacidad desperdiciada e Incidentes.
            conflicto, desperdicio, incidentes = (
                _cifra(respuesta, t) for t in ("Tasa de conflicto", "Capacidad desperdiciada", "Incidentes"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa de conflicto es `50 %`, 1 de 2 bloques pedidos por el área.
            assert conflicto[0] == "50 %" and conflicto[1].startswith("1 de 2 bloques pedidos")
            # La capacidad desperdiciada es `50 %`, 1,5 h de 3 h aprobadas.
            assert desperdicio[0] == "50 %" and desperdicio[1].startswith("1,5 h de 3 h aprobadas")
            # Los incidentes son `0 %`, de 1 uso.
            assert incidentes[0] == "0 %" and incidentes[1].startswith("de 1 uso ")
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
        reserva = _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Con el reloj en el lunes 2027-04-05 a las 09:45, el check-out de esa reserva: Sofía asistió.
        reloj.mover(date(2027, 4, 5), time(9, 45))
        _registrar_checkout(reserva)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la línea de datos de la cabecera.
            cabecera = _cabecera(respuesta)
            graficos = _titulos(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La cabecera indica el periodo, `"Del 5 de abril de 2027 al 9 de abril de 2027"`,
            assert "Del 5 de abril de 2027 al 9 de abril de 2027" in cabecera
            # la hora del cálculo, `"Calculado a las 10:00"`,
            assert "Calculado a las 10:00" in cabecera
            # y hasta cuándo llegan los datos, `"Último check-out el 05/04 a las 09:45"`.
            assert "Último check-out el 05/04 a las 09:45" in cabecera
            # Es una sola línea, encima de todos los gráficos.
            assert graficos and len(dom(respuesta).buscar("p", clase="meta")) == 1
            html = respuesta.content.decode("utf-8")
            assert html.index('class="meta"') < html.index(f">{graficos[0]}<")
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
        # Una reserva confirmada de Sofía para el miércoles 2027-05-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 5, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores sin elegir un periodo
            respuesta = _pagina(client)
            # y leer la línea de datos de la cabecera y el flujo de solicitudes.
            cabecera, flujo = _cabecera(respuesta), _flujo(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La cabecera indica el mes en curso, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`.
            assert "Del 1 de mayo de 2027 al 31 de mayo de 2027" in cabecera
            # El flujo cuenta solo la solicitud de ese mes: 1 creada.
            assert flujo.get("creadas") == 1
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
        # Reloj fijado en el lunes 2027-05-31 a las 23:30, hora de Chile.
        reloj.mover(date(2027, 5, 31), time(23, 30))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores sin elegir un periodo
            respuesta = _pagina(client)
            # y leer la línea de datos de la cabecera.
            cabecera = _cabecera(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La cabecera indica la hora de Chile, `"Calculado a las 23:30"`,
            assert "Calculado a las 23:30" in cabecera, cabecera
            # y el mes en curso en Chile, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`, y no junio, que es el mes de ese momento en UTC.
            assert "Del 1 de mayo de 2027 al 31 de mayo de 2027" in cabecera, cabecera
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
        # La página existe desde `3ab1b1c`: en un commit anterior el caso falla al abrirla en la
        # Ejecución, y no aquí (qa-1, 8.5).
        if _existe_la_pagina():
            _pagina(client, "2027-04-05", "2027-04-09")
        # Con el reloj en el miércoles 2027-03-03 a las 09:00, otra reserva confirmada de Sofía para el martes 2027-04-06, con el bloque de las 08:10.
        reloj.mover(date(2027, 3, 3), time(9, 0))
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 6), "08:10")
        # Reloj fijado en el miércoles 2027-03-03 a las 11:00.
        reloj.mover(date(2027, 3, 3), time(11, 0))

    try:
        with fases.ejecucion():
            # Como Andrea, volver a abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
            respuesta = _pagina(client, "2027-04-05", "2027-04-09")
            # y leer la tasa confirmada del gráfico Ocupación y la línea de datos de la cabecera.
            tasas, cabecera = _tasas(respuesta), _cabecera(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La tasa confirmada es `20 %`: incluye la reserva posterior a la primera consulta.
            assert tasas.get("Confirmada") == "20 %"
            # La cabecera indica la hora de la segunda consulta, `"Calculado a las 11:00"`.
            assert "Calculado a las 11:00" in cabecera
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
            panel = client.get("/configuracion/", follow=True)
            # y seguir el enlace a la página de indicadores.
            enlace = next((a for a in dom(panel).buscar("a") if a.attrs.get("href") == url(VISTA)), None)
            respuesta = client.get(enlace.attrs["href"]) if enlace is not None else None

        with fases.verificacion():
            # El panel de administración tiene un enlace a la página de indicadores.
            assert enlace is not None, "El panel de administración no enlaza a los indicadores"
            # La página de indicadores retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # y muestra el gráfico Ocupación.
            assert _grafico(respuesta, "Ocupación") is not None, "La página no muestra la tasa de ocupación"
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
            respuestas = [_pagina(c, "2027-04-05", "2027-04-09") for c in clientes]
            # y pedir lo mismo como lo haría htmx, con la cabecera `HX-Request: true`.
            respuestas += [_pagina(c, "2027-04-05", "2027-04-09", headers={"HX-Request": "true"}) for c in clientes]

        with fases.verificacion():
            # Ninguna de las ocho respuestas retorna código HTTP `200 OK`.
            assert [r.status_code for r in respuestas if r.status_code == 200] == []
            # Ninguna de las ocho respuestas muestra el gráfico Ocupación.
            assert [_grafico(r, "Ocupación") for r in respuestas] == [None] * 8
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
