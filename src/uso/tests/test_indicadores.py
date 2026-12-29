"""US-18: la base de cálculo de los indicadores (docs/indicadores-us-18.md)."""

from datetime import date, datetime, time, timedelta

import pytest
from django.utils import timezone

from agenda.models import Bloque, Bloqueo, Dia, Motivo
from personas.models import Area, Usuario
from solicitudes.models import Solicitud, SolicitudBloque
from uso import indicadores
from uso.indicadores import medidas, resumen
from uso.models import Checkout

pytestmark = pytest.mark.django_db

V = Solicitud.EstadoValidacion
C = Solicitud.EstadoConfirmacion

HOY = timezone.localdate()
LUNES_PASADO = HOY - timedelta(days=HOY.weekday() + 7)
LUNES_PROXIMO = HOY + timedelta(days=7 - HOY.weekday() + 7)
HACE_UN_MES = LUNES_PASADO - timedelta(days=28)


# --- oferta ---


@pytest.fixture
def sin_jornada():
    """Sin los bloques de la jornada por defecto, para contar solo los de la prueba."""
    Bloque.objects.all().delete()


def _bloque(dia=Dia.LUNES, inicio=time(9), termino=time(10), desde=HACE_UN_MES, hasta=None, fecha=None):
    return Bloque.objects.create(
        dia=dia, inicio=inicio, termino=termino, fecha=fecha,
        vigente_desde=desde, vigente_hasta=hasta, activo=hasta is None,
    )


def _ofrecidos(fecha):
    return indicadores.oferta(fecha, fecha).get(fecha, [])


def test_la_plantilla_se_ofrece_en_su_dia_mientras_esta_vigente(sin_jornada):
    bloque = _bloque(desde=LUNES_PASADO)

    assert _ofrecidos(LUNES_PASADO) == [bloque]
    assert _ofrecidos(LUNES_PASADO - timedelta(days=7)) == []
    assert _ofrecidos(LUNES_PASADO + timedelta(days=1)) == []


def test_un_bloque_quitado_se_ofrecia_hasta_el_dia_anterior(sin_jornada):
    bloque = _bloque(hasta=LUNES_PASADO)

    assert _ofrecidos(LUNES_PASADO - timedelta(days=7)) == [bloque]
    assert _ofrecidos(LUNES_PASADO) == []


def test_un_bloque_de_una_semana_se_ofrece_solo_en_su_fecha(sin_jornada):
    bloque = _bloque(fecha=LUNES_PASADO)

    assert _ofrecidos(LUNES_PASADO) == [bloque]
    assert _ofrecidos(LUNES_PASADO - timedelta(days=7)) == []


def test_un_bloqueo_del_dia_saca_toda_la_oferta(sin_jornada):
    _bloque()
    _bloque(inicio=time(10), termino=time(11))
    Bloqueo.objects.create(desde=LUNES_PASADO, hasta=LUNES_PASADO, motivo=Motivo.FERIADO)

    assert _ofrecidos(LUNES_PASADO) == []


def test_un_bloqueo_levantado_antes_no_saca_oferta_y_uno_levantado_despues_si(sin_jornada):
    bloque = _bloque()
    antes = Bloqueo.objects.create(desde=LUNES_PASADO, hasta=LUNES_PASADO, motivo=Motivo.MANTENCION)
    despues = Bloqueo.objects.create(
        desde=LUNES_PASADO - timedelta(days=7), hasta=LUNES_PASADO - timedelta(days=7), motivo=Motivo.MANTENCION,
    )
    un_dia_antes = timezone.make_aware(datetime.combine(LUNES_PASADO - timedelta(days=1), time(12)))
    Bloqueo.objects.filter(pk=antes.pk).update(levantado_en=un_dia_antes)
    Bloqueo.objects.filter(pk=despues.pk).update(levantado_en=un_dia_antes)

    assert _ofrecidos(LUNES_PASADO) == [bloque]
    assert _ofrecidos(LUNES_PASADO - timedelta(days=7)) == []


def test_fuera_de_jornada_saca_el_bloque_y_no_al_que_lo_reemplaza(sin_jornada):
    plantilla = _bloque()
    reemplazo = _bloque(inicio=time(9), termino=time(10, 30), fecha=LUNES_PASADO)
    Bloqueo.objects.create(desde=LUNES_PASADO, hasta=LUNES_PASADO, bloque=plantilla, motivo=Motivo.FUERA_DE_JORNADA)

    assert _ofrecidos(LUNES_PASADO) == [reemplazo]


# --- prorrateo ---


def test_prorratear_reparte_los_minutos_por_hora():
    assert indicadores.prorratear(Dia.LUNES, time(8, 10), time(9, 40)) == {(0, 8): 50, (0, 9): 40}


def test_prorratear_una_franja_justa_ocupa_una_celda():
    assert indicadores.prorratear(Dia.MARTES, time(14), time(15)) == {(1, 14): 60}


def test_la_grilla_suma_franjas_de_formas_distintas():
    total = indicadores.grilla([
        (Dia.LUNES, time(8, 10), time(9, 40)),
        (Dia.LUNES, time(8, 0), time(9, 0)),
    ])

    assert total == {(0, 8): 110, (0, 9): 40}


def test_la_grilla_de_la_oferta_cuenta_cada_fecha(sin_jornada):
    _bloque(inicio=time(8, 10), termino=time(9, 40))
    desde = LUNES_PASADO - timedelta(days=7)

    ofrecido = indicadores.oferta(desde, LUNES_PASADO)

    assert indicadores.grilla(indicadores.franjas_ofrecidas(ofrecido)) == {(0, 8): 100, (0, 9): 80}


# --- estados excluyentes ---


@pytest.fixture
def area():
    return Area.objects.create(nombre="Informática", activa=True)


@pytest.fixture
def persona(area):
    usuario = Usuario.objects.create_user(email="ana@uach.cl", password="x")
    usuario.areas.add(area)
    return usuario


def _jornada(fecha, hora):
    return Bloque.objects.get(dia=fecha.weekday(), inicio=hora, fecha__isnull=True, activo=True)


def _solicitud(persona, area, fecha, horas=(time(8, 10),), **campos):
    solicitud = Solicitud.objects.create(solicitante=persona, area=area, motivo="Grabación", fecha=fecha, **campos)
    for hora in horas:
        SolicitudBloque.objects.create(solicitud=solicitud, bloque=_jornada(fecha, hora))
    return solicitud


def _checkout(solicitud, asistio, hora=time(8, 10)):
    ticket = solicitud.solicitudes_bloques.get(bloque__inicio=hora)
    Checkout.objects.create(ticket=ticket, formulario={}, revision=1, respuestas={}, asistio=asistio)


def _estado(solicitud):
    return indicadores.estado(indicadores.solicitudes(solicitud.fecha, solicitud.fecha).get(pk=solicitud.pk))


def _a_las(fecha, hora):
    return timezone.make_aware(datetime.combine(fecha, hora))


def test_pendiente_y_retirada(persona, area):
    assert _estado(_solicitud(persona, area, LUNES_PROXIMO)) == "pendiente"
    retirada = _solicitud(persona, area, LUNES_PROXIMO, horas=(time(9, 40),), estado_validacion=V.RETIRADA)
    assert _estado(retirada) == "retirada"


def test_la_pendiente_que_llega_a_su_fecha_vence(persona, area):
    assert _estado(_solicitud(persona, area, HOY)) == "vencida"
    assert _estado(_solicitud(persona, area, LUNES_PASADO, horas=(time(9, 40),))) == "vencida"


def test_rechazada_y_rechazada_por_conflicto(persona, area):
    ganadora = _solicitud(persona, area, LUNES_PROXIMO, estado_validacion=V.ACEPTADA)
    perdio = _solicitud(persona, area, LUNES_PROXIMO, horas=(time(9, 40),),
                        estado_validacion=V.RECHAZADA, asignada_a=ganadora)
    rechazada = _solicitud(persona, area, LUNES_PROXIMO, horas=(time(11, 10),), estado_validacion=V.RECHAZADA)

    assert _estado(perdio) == "rechazada-conflicto"
    assert _estado(rechazada) == "rechazada"


@pytest.mark.parametrize(("cancelada_en", "esperado"), [
    (None, "cancelada-administracion"),
    (_a_las(LUNES_PROXIMO - timedelta(days=3), time(10)), "cancelada-a-tiempo"),
    (_a_las(LUNES_PROXIMO, time(0, 1)), "cancelada-tarde"),
])
def test_las_tres_cancelaciones(persona, area, cancelada_en, esperado):
    solicitud = _solicitud(persona, area, LUNES_PROXIMO, estado_validacion=V.ACEPTADA,
                           estado_confirmacion=C.CANCELADA, cancelada_en=cancelada_en)

    assert _estado(solicitud) == esperado


@pytest.mark.parametrize("confirmacion", [C.NO_HABILITADA, C.PENDIENTE])
def test_aceptada_sin_confirmar(persona, area, confirmacion):
    pasada = _solicitud(persona, area, LUNES_PASADO, estado_validacion=V.ACEPTADA, estado_confirmacion=confirmacion)
    futura = _solicitud(persona, area, LUNES_PROXIMO, estado_validacion=V.ACEPTADA, estado_confirmacion=confirmacion)

    assert _estado(pasada) == "no-confirmada"
    assert _estado(futura) == "por-confirmar"


@pytest.mark.parametrize(("asistencias", "esperado"), [
    ({time(8, 10): True, time(9, 40): True}, "usada"),
    ({time(8, 10): True, time(9, 40): False}, "no-asistio"),
    ({time(8, 10): True}, "sin-registro"),
    ({}, "sin-registro"),
])
def test_confirmada_segun_su_check_out(persona, area, asistencias, esperado):
    solicitud = _solicitud(persona, area, LUNES_PASADO, horas=(time(8, 10), time(9, 40)),
                           estado_validacion=V.ACEPTADA, estado_confirmacion=C.CONFIRMADA)
    for hora, asistio in asistencias.items():
        _checkout(solicitud, asistio, hora)

    assert _estado(solicitud) == esperado


def test_confirmada_que_no_termina_esta_por_venir(persona, area):
    solicitud = _solicitud(persona, area, LUNES_PROXIMO, estado_validacion=V.ACEPTADA, estado_confirmacion=C.CONFIRMADA)

    assert _estado(solicitud) == "por-venir"


def test_estado_no_hace_consultas_por_solicitud(persona, area, django_assert_num_queries):
    for hora in (time(8, 10), time(9, 40), time(11, 10)):
        _solicitud(persona, area, LUNES_PASADO, horas=(hora,),
                   estado_validacion=V.ACEPTADA, estado_confirmacion=C.CONFIRMADA)

    with django_assert_num_queries(2):
        claves = [indicadores.estado(s) for s in indicadores.solicitudes(LUNES_PASADO, LUNES_PASADO)]

    assert claves == ["sin-registro"] * 3


def test_cada_estado_pertenece_a_una_etapa_y_solo_las_salidas_llevan_color():
    for nombre, etapa, papel, color in indicadores.ESTADOS.values():
        assert etapa in indicadores.ETAPAS
        assert papel in ("avanza", "sale", "curso")
        assert (color is not None) == (papel == "sale")
    assert {etapa for _, etapa, _, _ in indicadores.ESTADOS.values()} == set(indicadores.ETAPAS)


# --- flujo (ADR-18-10) ---


@pytest.fixture
def todos_los_estados(area):
    """Una solicitud en cada estado, dos usadas y una cancelada a tiempo antes
    de su fecha, que todavía no tiene el plazo de confirmación vencido. Todas
    piden el mismo bloque: los tickets se crean sin las validaciones de la
    reserva, que no dejarían pedir un bloque ya asignado."""
    aceptada = {"estado_validacion": V.ACEPTADA}
    confirmada = {**aceptada, "estado_confirmacion": C.CONFIRMADA}
    cancelada = {**aceptada, "estado_confirmacion": C.CANCELADA}
    personas = (Usuario.objects.create_user(email=f"p{i}@uach.cl", password="x") for i in range(15))

    def _crear(fecha, **campos):
        solicitud = Solicitud.objects.create(solicitante=next(personas), area=area, motivo="Grabación",
                                             fecha=fecha, **campos)
        SolicitudBloque.objects.bulk_create([SolicitudBloque(solicitud=solicitud, bloque=_jornada(fecha, time(8, 10)))])
        return solicitud
    _crear(LUNES_PROXIMO)
    _crear(LUNES_PROXIMO, estado_validacion=V.RETIRADA)
    _crear(LUNES_PASADO, estado_validacion=V.RECHAZADA)
    ganadora = _crear(LUNES_PASADO, **confirmada)
    _checkout(ganadora, True)
    _crear(LUNES_PASADO, estado_validacion=V.RECHAZADA, asignada_a=ganadora)
    _crear(LUNES_PASADO, **cancelada, cancelada_en=_a_las(LUNES_PASADO - timedelta(days=3), time(10)))
    _crear(LUNES_PROXIMO, **cancelada, cancelada_en=_a_las(HOY, time(0, 1)))
    _crear(LUNES_PASADO, **cancelada, cancelada_en=None)
    _crear(LUNES_PASADO, **cancelada, cancelada_en=_a_las(LUNES_PASADO, time(0, 1)))
    _crear(LUNES_PASADO, **aceptada)
    _crear(LUNES_PROXIMO, **aceptada, estado_confirmacion=C.PENDIENTE)
    _checkout(_crear(LUNES_PASADO, **confirmada), False)
    _crear(LUNES_PROXIMO, **confirmada)
    _crear(LUNES_PASADO, **confirmada)
    _checkout(_crear(LUNES_PASADO, **confirmada), True)
    return list(indicadores.solicitudes(LUNES_PASADO, LUNES_PROXIMO))


def _flujo(propias):
    return indicadores.flujo(propias, timezone.now())


def _por_estado(etapa):
    return {e["clave"]: e["cantidad"] for e in etapa["salidas"] + etapa["en_curso"]}


def test_cada_etapa_cuadra_y_lo_que_avanza_entra_a_la_siguiente(todos_los_estados):
    f = _flujo(todos_los_estados)
    assert f["creadas"] == 15
    for etapa in f["etapas"]:
        assert etapa["entran"] == etapa["avanzan"] + etapa["salen"] + etapa["siguen"]
    for antes, despues in zip(f["etapas"], f["etapas"][1:]):
        assert antes["avanzan"] == despues["entran"]
    assert f["etapas"][-1]["avanzan"] == f["usadas"] == 2


def test_cada_estado_cae_en_su_etapa(todos_los_estados):
    solicitud, compromiso, uso = _flujo(todos_los_estados)["etapas"]
    assert (solicitud["entran"], solicitud["avanzan"]) == (15, 11)
    assert _por_estado(solicitud) == {"retirada": 1, "rechazada": 1, "rechazada-conflicto": 1, "vencida": 0, "pendiente": 1}
    assert (compromiso["entran"], compromiso["avanzan"]) == (11, 5)
    assert _por_estado(compromiso) == {"cancelada-a-tiempo": 2, "cancelada-administracion": 1, "no-confirmada": 1,
                                       "cancelada-tarde": 1, "por-confirmar": 1}
    assert (uso["entran"], uso["avanzan"]) == (5, 2)
    assert _por_estado(uso) == {"no-asistio": 1, "por-venir": 1, "sin-registro": 1}


def test_lo_que_sigue_en_curso_no_es_una_salida(todos_los_estados):
    solicitud, compromiso, uso = _flujo(todos_los_estados)["etapas"]
    assert (solicitud["salen"], solicitud["siguen"]) == (3, 1)
    assert (compromiso["salen"], compromiso["siguen"]) == (5, 1)
    assert (uso["salen"], uso["siguen"]) == (1, 2)


def test_la_tasa_de_paso_de_cada_etapa(todos_los_estados):
    solicitud, compromiso, uso = _flujo(todos_los_estados)["etapas"]
    # Aprobación (ADR-18-09): aprobadas sobre resueltas; la retirada no cuenta.
    assert (solicitud["tasa"]["valor"], solicitud["tasa"]["n"]) == (11 / 13, 13)
    # Confirmación (ADR-18-16): con el plazo vencido y sin las de la
    # administración. Las canceladas a tiempo y tarde cuentan como no confirmó.
    assert (compromiso["tasa"]["valor"], compromiso["tasa"]["n"]) == (4 / 7, 7)
    # Asistencia (ADR-18-02): usadas sobre usadas y no asistió.
    assert (uso["tasa"]["valor"], uso["tasa"]["n"]) == (2 / 3, 3)


def test_la_vencida_sale_del_flujo_y_cuenta_en_la_aprobacion(todos_los_estados, persona, area):
    _solicitud(persona, area, LUNES_PASADO, horas=(time(9, 40),))
    todas = list(indicadores.solicitudes(LUNES_PASADO, LUNES_PROXIMO))
    solicitud = _flujo(todas)["etapas"][0]
    assert _por_estado(solicitud)["vencida"] == 1
    assert (solicitud["salen"], solicitud["siguen"]) == (4, 1)
    assert solicitud["entran"] == solicitud["avanzan"] + solicitud["salen"] + solicitud["siguen"]
    assert (solicitud["tasa"]["parte"], solicitud["tasa"]["n"]) == (11, 14)


def test_sin_solicitudes_el_flujo_queda_en_cero():
    f = _flujo([])
    assert f["creadas"] == 0
    assert all(e["entran"] == 0 and e["tasa"] is None for e in f["etapas"])


# --- US-18b: compromiso y uso ---


def _claves(propias):
    return {s.pk: indicadores.estado(s, timezone.now()) for s in propias}


def test_la_capacidad_desperdiciada_suma_sus_tres_causas(todos_los_estados):
    d = indicadores.desperdicio(todos_los_estados, _claves(todos_los_estados), timezone.now())
    bloque = todos_los_estados[0].solicitudes_bloques.all()[0]
    horas = medidas._minutos(bloque) / 60
    # Diez aprobadas sin la cancelada por la administración, un ticket cada una.
    assert d["aprobadas"] == 10 * horas
    assert {c["clave"]: c["horas"] for c in d["causas"]} == {
        "no-confirmada": horas, "cancelada-tarde": horas, "no-asistio": horas}
    assert (d["tasa"]["porcentaje"], d["tasa"]["n"]) == (30, 10)
    # La confirmada sin check-out aún no es desperdicio: no se cuenta, y el recuadro la nombra.
    assert d["sin_checkout"] == horas


def test_la_anticipacion_de_la_cancelacion_no_cuenta_a_la_administracion(todos_los_estados):
    c = indicadores.anticipacion_cancelacion(todos_los_estados, _claves(todos_los_estados))
    # Dos canceladas a tiempo y una tarde; la de la administración no tiene fecha.
    assert c["n"] == 3
    assert sum(t["cantidad"] for t in c["tramos"]) == 3
    assert c["atenuada"]


@pytest.mark.parametrize("desde, hasta, esperado", [
    (date(2026, 12, 1), date(2026, 12, 31), (date(2026, 11, 1), date(2026, 11, 30))),
    (date(2026, 10, 1), date(2026, 12, 31), (date(2026, 7, 1), date(2026, 9, 30))),
    (date(2026, 1, 1), date(2026, 1, 31), (date(2025, 12, 1), date(2025, 12, 31))),
    (date(2026, 12, 10), date(2026, 12, 16), (date(2026, 12, 3), date(2026, 12, 9))),
])
def test_el_periodo_anterior_tiene_la_misma_duracion(desde, hasta, esperado):
    assert indicadores.periodo_anterior(desde, hasta) == esperado


def test_un_periodo_que_no_empieza_no_se_compara():
    hoy = timezone.localdate()
    assert indicadores.comparacion(hoy + timedelta(days=1), hoy + timedelta(days=7), None, timezone.now()) is None


def test_sin_casos_suficientes_no_hay_diferencia():
    hoy = timezone.localdate()
    c = indicadores.comparacion(hoy - timedelta(days=6), hoy, None, timezone.now())
    assert c["creadas"] is None and c["ocupacion"] is None
    assert all(d is None for d in c["tasas"].values())


def test_el_signo_de_una_diferencia():
    assert [resumen._con_signo(n) for n in (3, -3, 0)] == ["+3", "−3", "0"]


# --- US-18c: demanda ---

from types import SimpleNamespace as _N  # noqa: E402


def _sol(fecha, bloques=(1,), area=1, estado=V.ACEPTADA, creado=None, usados=()):
    """Una solicitud mínima para las funciones de demanda: cada bloque dura una hora."""
    tickets = [_N(bloque_id=b, bloque=_N(inicio=time(8), termino=time(9)),
                  reporte_checkout=_N(asistio=True) if b in usados else None) for b in bloques]
    creado = creado or timezone.make_aware(datetime.combine(fecha, time(12)))
    return _N(fecha=fecha, area_id=area, estado_validacion=estado, creado_en=creado,
              solicitudes_bloques=_N(all=lambda: tickets))


def test_la_tasa_de_conflicto_cuenta_pares_bloque_fecha():
    lunes, martes = date(2026, 12, 7), date(2026, 12, 8)
    todas = [
        _sol(lunes, (1, 2), area=1), _sol(lunes, (1,), area=2),  # bloque 1 el lunes: conflicto
        _sol(martes, (1,), area=1),                               # el mismo bloque otro día: no
        _sol(lunes, (2,), area=2, estado=V.RETIRADA),             # la retirada no cuenta
    ]
    c = indicadores.conflicto(todas)
    assert (c["tasa"]["parte"], c["tasa"]["n"]) == (1, 3)
    assert [g["cantidad"] for g in c["grupos"]] == [2, 1, 0]
    # Con un área: los pares que pidió, en conflicto con cualquier otra.
    c2 = indicadores.conflicto(todas, _N(pk=2))
    assert (c2["tasa"]["parte"], c2["tasa"]["n"]) == (1, 1)


def test_la_anticipacion_del_envio_cuenta_dias_de_chile():
    fecha = date(2026, 12, 10)
    # Creada a las 23:30 de Chile del 9: un día antes, aunque en UTC ya sea el 10.
    noche = timezone.make_aware(datetime(2026, 12, 9, 23, 30))
    e = indicadores.anticipacion_envio([_sol(fecha, creado=noche), _sol(fecha, creado=noche - timedelta(days=20))])
    assert e["n"] == 2 and e["mediana"] == (1 + 21) / 2
    assert [t["cantidad"] for t in e["tramos"]] == [1, 0, 0, 0, 1, 0]
    # Creada después de su fecha: no puede ocurrir y no se cuenta.
    assert indicadores.anticipacion_envio([_sol(fecha, creado=noche + timedelta(days=5))])["n"] == 0


def test_la_serie_va_por_semana_y_marca_los_tramos_incompletos():
    desde, hasta = date(2026, 11, 4), date(2026, 11, 30)  # empieza un miércoles
    ahora = timezone.make_aware(datetime(2026, 12, 20, 12))
    r = indicadores.serie([_sol(date(2026, 11, 5), (1, 2), usados=(1,)), _sol(date(2026, 11, 16))], desde, hasta, ahora)
    assert r["semanal"]
    assert [t["inicio"] for t in r["tramos"]] == [date(2026, 11, 2), date(2026, 11, 9), date(2026, 11, 16),
                                                 date(2026, 11, 23), date(2026, 11, 30)]
    assert (r["tramos"][0]["solicitadas"], r["tramos"][0]["usadas"]) == (2, 1)
    # La primera semana empieza antes del período y la última termina después.
    assert [t["incompleto"] for t in r["tramos"]] == [True, False, False, False, True]


def test_la_serie_va_por_mes_en_periodos_largos():
    ahora = timezone.make_aware(datetime(2026, 12, 20, 12))
    r = indicadores.serie([], date(2026, 1, 1), date(2026, 12, 31), ahora)
    assert not r["semanal"] and len(r["tramos"]) == 12 and not r["hay"]
    assert r["tramos"][-1]["incompleto"]  # diciembre no ha terminado


def test_unidades_cuenta_las_solicitudes_emitidas(todos_los_estados):
    assert indicadores.unidades(todos_los_estados)["filas"][0]["emitidas"] == 15


# --- US-18d: asignación ---


def test_el_tiempo_de_respuesta_va_por_fecha_de_envio_y_sin_los_rechazos_por_conflicto(persona, area):
    desde = HOY - timedelta(days=7)
    enviada = _a_las(HOY - timedelta(days=3), time(10))

    def _resuelta(horas, creado=enviada, **campos):
        s = _solicitud(persona, area, LUNES_PROXIMO, horas=(), **campos)
        Solicitud.objects.filter(pk=s.pk).update(creado_en=creado, resuelta_en=creado + timedelta(hours=horas))
        return s
    ganadora = _resuelta(2, estado_validacion=V.ACEPTADA)
    _resuelta(6, estado_validacion=V.RECHAZADA)
    _resuelta(30, estado_validacion=V.ACEPTADA)
    _resuelta(1, estado_validacion=V.RECHAZADA, asignada_a=ganadora)                      # por conflicto: no
    _resuelta(1, creado=_a_las(desde - timedelta(days=1), time(10)), estado_validacion=V.ACEPTADA)  # antes: no
    _solicitud(persona, area, LUNES_PROXIMO, horas=())                                    # pendiente: no

    r = indicadores.tiempo_respuesta(desde, HOY)

    assert (r["n"], r["mediana"], r["en_dias"], r["atenuada"]) == (3, 6, False, True)
    assert [t["cantidad"] for t in r["tramos"]] == [2, 1, 0, 0]


# --- US-18e: incidentes ---

from uso.models import FotoIntegridad, RespuestaCheckout  # noqa: E402

LISTADO = [
    {"titulo": "Sala", "preguntas": [{"id": "luces", "texto": "¿Luces apagadas?"}, {"id": "aire", "texto": "¿Aire apagado?"}]},
    {"titulo": "Equipos", "preguntas": [{"id": "camara", "texto": "¿Cámara guardada?"}]},
]


def _uso(solicitud, hora, asistio=True, no=()):
    """Un check-out del ticket de esa hora, con una foto por pregunta "No"."""
    ticket = solicitud.solicitudes_bloques.get(bloque__inicio=hora)
    checkout = Checkout.objects.create(ticket=ticket, formulario=LISTADO, revision=1, respuestas={}, asistio=asistio)
    for clave in no:
        FotoIntegridad.objects.create(checkout=checkout, pregunta=clave, archivo="x.jpg")
    return checkout


@pytest.fixture
def con_incidentes(persona, area):
    confirmada = {"estado_validacion": V.ACEPTADA, "estado_confirmacion": C.CONFIRMADA}
    doble = _solicitud(persona, area, LUNES_PASADO, horas=(time(8, 10), time(9, 40)), **confirmada)
    _uso(doble, time(8, 10), no=("luces", "camara"))
    _uso(doble, time(9, 40))
    simple = _solicitud(persona, area, LUNES_PASADO, horas=(time(11, 10),), **confirmada)
    checkout = _uso(simple, time(11, 10))
    # Una foto con su respuesta guardada cuenta igual que una sin ella.
    respuesta = RespuestaCheckout.objects.create(checkout=checkout, pregunta="luces", texto="¿Luces apagadas?",
                                                 seccion="Sala", cumple=False)
    FotoIntegridad.objects.create(checkout=checkout, pregunta="luces", archivo="x.jpg", respuesta=respuesta)
    falto = _solicitud(persona, area, LUNES_PASADO, horas=(time(14, 10),), **confirmada)
    _uso(falto, time(14, 10), asistio=False)  # no es un uso
    return list(indicadores.solicitudes(LUNES_PASADO, LUNES_PASADO))


def test_los_incidentes_se_cuentan_por_uso(con_incidentes):
    i = indicadores.incidentes_uso(con_incidentes, LUNES_PASADO, LUNES_PASADO, timezone.now())
    assert (i["usos"], i["incidentes"]) == (3, 3)
    assert (i["con_incidente"]["parte"], i["con_incidente"]["n"]) == (2, 3)
    assert i["atenuada"]
    assert i["meses"] == []  # un solo mes: no hay serie


def test_los_incidentes_van_por_mes_con_el_mes_en_curso_incompleto(con_incidentes):
    desde = (LUNES_PASADO.replace(day=1) - timedelta(days=1)).replace(day=1)
    i = indicadores.incidentes_uso(con_incidentes, desde, HOY, timezone.now())
    assert len(i["meses"]) >= 2
    assert sum(m["usos"] for m in i["meses"]) == 3
    assert sum(m["incidentes"] for m in i["meses"]) == 3
    assert i["meses"][-1]["incompleto"] and not i["meses"][0]["incompleto"]


def test_sin_usos_no_hay_incidentes(persona, area):
    _solicitud(persona, area, LUNES_PASADO)
    i = indicadores.incidentes_uso(list(indicadores.solicitudes(LUNES_PASADO, LUNES_PASADO)),
                                   LUNES_PASADO, LUNES_PASADO, timezone.now())
    assert i == {"usos": 0}


# --- niveles de alerta ---


def test_un_tramo_malo_se_colorea_solo_si_tiene_casos():
    tramos = medidas._tramos([2, 30, 200], indicadores.TRAMOS_RESPUESTA)
    assert [t["nivel"] for t in tramos] == [None, None, None, "alto"]
    tramos = medidas._tramos([2, 100], indicadores.TRAMOS_RESPUESTA)
    assert [t["nivel"] for t in tramos] == [None, None, "medio", None]


def test_los_meses_de_incidentes_se_colorean_por_umbral_y_con_base_suficiente(monkeypatch, con_incidentes):
    # Tres usos, dos con incidente (67 %): sobre el umbral alto, pero con menos
    # de N_MINIMO usos no se colorea.
    desde = (LUNES_PASADO.replace(day=1) - timedelta(days=1)).replace(day=1)
    meses = indicadores.incidentes_uso(con_incidentes, desde, HOY, timezone.now())["meses"]
    assert all(m["nivel"] is None for m in meses)
    monkeypatch.setattr(medidas, "N_MINIMO", 1)
    meses = indicadores.incidentes_uso(con_incidentes, desde, HOY, timezone.now())["meses"]
    assert {m["nivel"] for m in meses if m["usos"]} == {"alto"}
