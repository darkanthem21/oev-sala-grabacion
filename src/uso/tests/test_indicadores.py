"""US-18: la base de cálculo de los indicadores (docs/indicadores-us-18.md)."""

from datetime import datetime, time, timedelta

import pytest
from django.utils import timezone

from agenda.models import Bloque, Bloqueo, Dia, Motivo
from personas.models import Area, Usuario
from solicitudes.models import Solicitud, SolicitudBloque
from uso import indicadores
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
    assert _estado(futura) == "por-venir"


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


def test_cada_estado_pertenece_a_un_grupo_de_ac3():
    assert {grupo for _, grupo in indicadores.ESTADOS.values()} == set(indicadores.GRUPOS)
