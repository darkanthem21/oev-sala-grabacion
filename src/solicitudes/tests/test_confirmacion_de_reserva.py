"""US-03: Notificación para confirmar la reserva solicitada."""

import io
from datetime import datetime, time, timedelta
from unittest import mock

import pytest
from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone

from agenda.models import Bloque
from configuracion.models import Parametros
from personas.models import Rol
from solicitudes.models import Solicitud, SolicitudBloque
from utiles_pruebas import (
    CLAVE, avisos, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, fecha_base, horarios_ofrecidos,
    jornada_semanal, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us03]

EstadoV, EstadoC = Solicitud.EstadoValidacion, Solicitud.EstadoConfirmacion
URL_BASE = "http://testserver"


def _reserva(solicitante, area, dias=2, estado=EstadoV.ACEPTADA, confirmacion=None, motivo="Grabación de clase",
             validador=None, fecha=None):
    """Una reserva a `dias` días de hoy con el bloque de las 08:10 de ese día de la semana.

    Los casos fijan el reloj en un día hábil, así que la fecha cae siempre en
    un día con jornada. Los bloques se agregan con `bulk_create`, sin las
    reglas del modelo, para poder crear también reservas de hoy o de ayer."""
    fecha = fecha or timezone.localdate() + timedelta(days=dias)
    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=fecha, motivo=motivo)
    bloque_0810 = Bloque.objects.get(activo=True, dia=fecha.weekday(), inicio=time(8, 10), **jornada_semanal(Bloque))
    SolicitudBloque.objects.bulk_create([SolicitudBloque(solicitud=solicitud, bloque=bloque_0810)])
    cambios = {"estado_validacion": estado, "resuelta_por": validador}
    if confirmacion is not None:
        cambios["estado_confirmacion"] = confirmacion
    Solicitud.objects.filter(pk=solicitud.pk).update(**cambios)
    solicitud.refresh_from_db()
    return solicitud


def _base(*correos):
    """Área `"Decanatura"` y un solicitante por correo, con nombre."""
    area = crear_area("Decanatura")
    personas = [crear_usuario(c, areas=[area], nombre=c.split("@")[0].capitalize(), apellido="Pérez") for c in correos]
    return area, personas


def _recordar(url_base):
    """Corre `recordar_confirmaciones`. Se importa aquí, no en el módulo: la función
    llegó en `da01bef` y AC3-003 se mide desde antes (qa-1, 8.5)."""
    from solicitudes.services import recordar_confirmaciones

    return recordar_confirmaciones(url_base)


def _tarea():
    """Corre la tarea programada `recordar_confirmaciones` y devuelve su salida."""
    salida = io.StringIO()
    call_command("recordar_confirmaciones", stdout=salida)
    return salida.getvalue()


def _jueves_a_las(hora):
    """El jueves siguiente a hoy, a la hora local dada: un día con fin de semana entre él y el lunes."""
    hoy = timezone.localdate()
    jueves = hoy + timedelta(days=(3 - hoy.weekday()) % 7 or 7)
    return timezone.make_aware(datetime.combine(jueves, hora))


def _lunes_a_las(hora):
    """El lunes siguiente a hoy, a la hora local dada: a dos días corridos y hábiles del miércoles."""
    hoy = timezone.localdate()
    lunes = hoy + timedelta(days=(7 - hoy.weekday()) % 7 or 7)
    return timezone.make_aware(datetime.combine(lunes, hora))


def _con_reloj(momento):
    """Fija la hora del sistema en `momento` mientras dura el bloque."""
    return mock.patch("django.utils.timezone.now", return_value=momento)


def _franja(client):
    """La franja de reservas por confirmar en `/solicitar/mis-solicitudes/`, o None."""
    return dom(client.get(url("mis_solicitudes"))).primero("div", clase="franja-confirmar")


MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


def _formulario_de_accion(respuesta, boton):
    """El formulario `POST` cuyo botón de envío dice `boton`, o None. No sirve el primero
    de la página: es el de «Cerrar sesión» de la banda."""
    for form in dom(respuesta).buscar("form", method="post"):
        if any(b.texto == boton for b in form.buscar("button")):
            return form
    return None


# ---------------------------------------------------------------------------
# AC1 — Identificación diaria de las reservas por confirmar
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac1_001_reservas_a_dos_dias(fases):
    """[AC1-001] Reservas aprobadas a dos días de su fecha (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el jueves siguiente a las 10:00.
        momento = _jueves_a_las(time(10, 0))
        # Plazo de confirmación previa por defecto (`2` días hábiles) y bandeja de correo vacía.
        Parametros.cargar()
        mail.outbox.clear()
        # Dos solicitantes con una reserva aceptada sin confirmar para el lunes siguiente cada uno: a dos días hábiles y cuatro corridos.
        area, personas = _base("rosa@uach.cl", "luis@uach.cl")
        lunes = timezone.localdate(momento) + timedelta(days=4)
        reservas = [_reserva(p, area, fecha=lunes) for p in personas]

    try:
        with fases.ejecucion():
            # Correr la tarea programada `recordar_confirmaciones` con el reloj fijado.
            with _con_reloj(momento):
                salida = _tarea()

        with fases.verificacion():
            # La tarea informa `recordatorios enviados: 2`.
            assert salida.strip().endswith("recordatorios enviados: 2"), f"El jueves no se avisaron las reservas del lunes, a dos días hábiles: {salida.strip()!r}"
            # Ambas reservas quedan pendientes de confirmación con la marca del recordatorio.
            for r in reservas:
                r.refresh_from_db()
                assert r.estado_confirmacion == EstadoC.PENDIENTE and r.recordatorio_enviado_en is not None
            # Sale un correo a cada solicitante.
            assert sorted(m.to[0] for m in mail.outbox) == ["luis@uach.cl", "rosa@uach.cl"]
    finally:
        with fases.teardown():
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=personas, areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac1_002_reservas_fuera_del_plazo(fases):
    """[AC1-002] Reservas fuera del plazo."""
    with fases.setup():
        # Reloj fijado en el jueves siguiente a las 10:00.
        momento = _jueves_a_las(time(10, 0))
        jueves = timezone.localdate(momento)
        # Plazo por defecto y reservas aceptadas sin confirmar para el martes siguiente (a tres días hábiles), para hoy y de ayer.
        Parametros.cargar()
        area, (persona,) = _base("rosa@uach.cl")
        reservas = [_reserva(persona, area, fecha=jueves + timedelta(days=d)) for d in (5, 0, -1)]
        # Una reserva aceptada sin confirmar para el lunes siguiente (a dos días hábiles).
        lunes = _reserva(persona, area, fecha=jueves + timedelta(days=4))
        # Una reserva aceptada sin confirmar para el viernes (a un día hábil y uno corrido), que a las 07:59 ya está dentro del plazo con cualquier forma de contar.
        viernes = _reserva(persona, area, fecha=jueves + timedelta(days=1))
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios con el reloj fijado a las 07:59 del jueves.
            with _con_reloj(_jueves_a_las(time(7, 59))):
                temprano = _recordar(URL_BASE)
            correos_temprano = len(mail.outbox)
            # Correr la tarea de recordatorios con el reloj fijado a las 10:00 del jueves.
            with _con_reloj(momento):
                avisadas = _recordar(URL_BASE)

        with fases.verificacion():
            # A las 07:59 no se avisa ninguna reserva ni sale ningún correo.
            assert temprano == 0 and correos_temprano == 0, "Se enviaron avisos antes de las 08:00"
            # A las 10:00 se avisan solo las reservas del viernes y del lunes.
            for r in (*reservas, lunes, viernes):
                r.refresh_from_db()
            assert avisadas == 2, f"A las 10:00 se avisaron {avisadas} reservas; se esperaban la del viernes y la del lunes"
            assert lunes.estado_confirmacion == EstadoC.PENDIENTE and viernes.estado_confirmacion == EstadoC.PENDIENTE
            # Las del martes, de hoy y de ayer siguen sin confirmación habilitada.
            assert all(r.estado_confirmacion == EstadoC.NO_HABILITADA for r in reservas)
    finally:
        with fases.teardown():
            # Eliminar las reservas, el usuario y el área de prueba.
            eliminar(usuarios=[persona], areas=[area])


def test_ac1_003_solicitudes_que_no_corresponde_notificar(fases):
    """[AC1-003] Solicitudes que no corresponde notificar."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Plazo por defecto y, a dos días de hoy, solicitudes pendiente, rechazada y retirada, y reservas confirmada y cancelada.
        Parametros.cargar()
        area, (persona,) = _base("rosa@uach.cl")
        reservas = [_reserva(persona, area, estado=e) for e in (EstadoV.PENDIENTE, EstadoV.RECHAZADA, EstadoV.RETIRADA)]
        reservas += [_reserva(persona, area, confirmacion=c) for c in (EstadoC.CONFIRMADA, EstadoC.CANCELADA)]
        # Una reserva aceptada sin confirmar a dos días de hoy, que sí corresponde avisar (control).
        control = _reserva(persona, area)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios.
            avisadas = _recordar(URL_BASE)

        with fases.verificacion():
            # Solo se avisa la reserva de control, con un único correo.
            assert avisadas == 1 and [m.to for m in mail.outbox] == [["rosa@uach.cl"]]
            control.refresh_from_db()
            assert control.recordatorio_enviado_en is not None
            # Ninguna de las otras queda marcada como recordada.
            assert not Solicitud.objects.filter(pk__in=[r.pk for r in reservas], recordatorio_enviado_en__isnull=False).exists()
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[persona], areas=[area])


def test_ac1_004_ejecuciones_repetidas(fases):
    """[AC1-004] Ejecuciones repetidas de la tarea."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Plazo por defecto y una reserva aceptada sin confirmar a dos días de hoy.
        Parametros.cargar()
        area, (persona,) = _base("rosa@uach.cl")
        reserva = _reserva(persona, area)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea dos veces seguidas.
            primera = _recordar(URL_BASE)
            segunda = _recordar(URL_BASE)
            # Correrla de nuevo con la fecha del día siguiente.
            with _con_reloj(timezone.now() + timedelta(days=1)):
                manana = _recordar(URL_BASE)

        with fases.verificacion():
            # Solo la primera ejecución avisa la reserva.
            assert (primera, segunda, manana) == (1, 0, 0)
            # Sale un solo correo.
            assert len(mail.outbox) == 1
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[persona], areas=[area])


def test_ac1_005_recuperacion_tras_tarea_detenida(fases):
    """[AC1-005] Recuperación tras una tarea detenida o un envío fallido."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Plazo por defecto, una reserva a un día de hoy que nunca se avisó y otra para hoy.
        Parametros.cargar()
        area, (persona,) = _base("rosa@uach.cl")
        a_tiempo = _reserva(persona, area, dias=1)
        pasada = _reserva(persona, area, dias=0)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea con el envío de correo fallando.
            with mock.patch("solicitudes.services.avisar", side_effect=OSError("servidor de correo caído")):
                con_falla = _recordar(URL_BASE)
            a_tiempo.refresh_from_db()
            sin_marca = a_tiempo.recordatorio_enviado_en is None
            # Correr la tarea de nuevo con el correo funcionando.
            recuperada = _recordar(URL_BASE)

        with fases.verificacion():
            # Con el envío fallido no se avisa ninguna y la reserva queda sin marca.
            assert con_falla == 0 and sin_marca
            a_tiempo.refresh_from_db()
            pasada.refresh_from_db()
            # La ejecución siguiente avisa la reserva que sigue a tiempo.
            assert recuperada == 1 and a_tiempo.estado_confirmacion == EstadoC.PENDIENTE
            assert [m.to for m in mail.outbox] == [["rosa@uach.cl"]]
            # La reserva de hoy ya no se avisa.
            assert pasada.recordatorio_enviado_en is None
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las reservas, el usuario y el área de prueba.
            eliminar(usuarios=[persona], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac1_006_plazo_tomado_de_la_configuracion(fases):
    """[AC1-006] Plazo tomado de la configuración."""
    with fases.setup():
        # Reloj fijado en el jueves siguiente a las 10:00.
        momento = _jueves_a_las(time(10, 0))
        # Una reserva aceptada sin confirmar para el miércoles siguiente: a cuatro días hábiles.
        area, (persona,) = _base("rosa@uach.cl")
        reserva = _reserva(persona, area, fecha=timezone.localdate(momento) + timedelta(days=6))
        parametros = Parametros.cargar()

    try:
        with fases.ejecucion():
            # Correr la tarea con el plazo por defecto de `2` días hábiles.
            with _con_reloj(momento):
                con_dos = _recordar(URL_BASE)
            # Cambiar el plazo de confirmación previa a `4` días hábiles y correrla de nuevo.
            parametros.plazo_confirmacion_dias = 4
            parametros.save()
            with _con_reloj(momento):
                con_cuatro = _recordar(URL_BASE)

        with fases.verificacion():
            # Con 2 días no se avisa y con 4 días sí.
            assert con_dos == 0, "Con el plazo de 2 días hábiles se avisó una reserva a 4 días hábiles"
            assert con_cuatro == 1, "Con el plazo de 4 días hábiles no se avisó la reserva del miércoles siguiente, a 4 días hábiles"
    finally:
        with fases.teardown():
            # Restaurar el plazo por defecto y eliminar la reserva, el usuario y el área de prueba.
            parametros.plazo_confirmacion_dias = 2
            parametros.save()
            eliminar(usuarios=[persona], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Notificación por correo y en la plataforma
# ---------------------------------------------------------------------------

def test_ac2_001_notificacion_por_correo(fases):
    """[AC2-001] Notificación por correo electrónico (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada sin confirmar a dos días de hoy de `rosa@uach.cl`, otro solicitante sin reservas y bandeja vacía.
        Parametros.cargar()
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        reserva = _reserva(rosa, area)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios.
            _recordar(URL_BASE)

        with fases.verificacion():
            # Sale un solo correo, dirigido a `rosa@uach.cl`.
            assert [m.to for m in mail.outbox] == [["rosa@uach.cl"]]
            # Su asunto es `"Confirma tu reserva de la sala de grabación del dd/mm"`.
            assert mail.outbox[0].subject == f"Confirma tu reserva de la sala de grabación del {reserva.fecha:%d/%m}"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis], areas=[area])


def test_ac2_002_alerta_dentro_de_la_plataforma(fases):
    """[AC2-002] Alerta dentro de la plataforma."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada sin confirmar de `rosa@uach.cl` a dos días de hoy, con su sesión iniciada.
        Parametros.cargar()
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        reserva = _reserva(rosa, area)
        client = cliente(rosa)
        # Reserva aceptada sin confirmar de `luis@uach.cl` a nueve días de hoy, fuera del plazo de confirmación, con su sesión iniciada.
        _reserva(luis, area, dias=9)
        client_luis = cliente(luis)

    try:
        with fases.ejecucion():
            # Leer la franja de reservas por confirmar de `luis@uach.cl`.
            franja_luis = _franja(client_luis)
            # Leer la franja de `rosa@uach.cl` antes y después de correr la tarea.
            antes = _franja(client)
            _recordar(URL_BASE)
            despues = _franja(client)

        with fases.verificacion():
            # A `luis@uach.cl`, con su reserva fuera del plazo, no se le muestra ninguna franja.
            assert franja_luis is None
            # A `rosa@uach.cl` le aparece desde antes del recordatorio, con `role="status"` y el texto `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
            esperado = f"Tienes 1 reserva por confirmar, el miércoles {reserva.fecha:%d/%m}."
            assert antes is not None and antes.attrs.get("role") == "status"
            assert antes.primero("strong").texto == esperado
            # Después del recordatorio sigue con el mismo texto.
            assert despues is not None and despues.primero("strong").texto == esperado
            # Con el enlace `"Confirmar asistencia"` a la página para confirmar esa reserva.
            enlace = despues.primero("a")
            assert enlace.texto == "Confirmar asistencia"
            assert enlace.attrs["href"] == url("confirmar_solicitud", reserva.pk)
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, client_luis)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis], areas=[area])


def test_ac2_003_alerta_que_desaparece(fases):
    """[AC2-003] Alerta que desaparece al resolverse."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Tres reservas aceptadas sin confirmar a dos días de hoy, ya recordadas, con su solicitante con sesión iniciada.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        uno, dos, tres = (_reserva(rosa, area) for _ in range(3))
        _recordar(URL_BASE)
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Leer la franja; confirmar una reserva, cancelar otra y leerla de nuevo.
            con_tres = _franja(client).primero("strong").texto
            client.post(url("confirmar_solicitud", uno.pk))
            client.post(url("cancelar_solicitud", dos.pk))
            con_una = _franja(client).primero("strong").texto
            # Leerla con la fecha del día de la última reserva.
            with _con_reloj(timezone.make_aware(datetime.combine(tres.fecha, time(10, 0)))):
                el_dia = _franja(client)

        with fases.verificacion():
            # Primero dice `"Tienes 3 reservas por confirmar."`.
            assert con_tres == "Tienes 3 reservas por confirmar."
            # Tras confirmar una y cancelar otra dice `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
            assert con_una == f"Tienes 1 reserva por confirmar, el miércoles {tres.fecha:%d/%m}."
            # El día de la reserva ya no se muestra.
            assert el_dia is None
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac2_004_alerta_solo_para_su_dueno(fases):
    """[AC2-004] Alerta visible solo para su dueño."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva recordada de `rosa@uach.cl` y otro solicitante `luis@uach.cl` con sesión iniciada.
        Parametros.cargar()
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        reserva = _reserva(rosa, area)
        _recordar(URL_BASE)
        client = cliente(luis)
        # `rosa@uach.cl` con sesión iniciada en otro cliente HTTP (control).
        client_rosa = cliente(rosa)

    try:
        with fases.ejecucion():
            # Leer la franja de reservas por confirmar como `luis@uach.cl`.
            franja = _franja(client)
            # Leer la franja como `rosa@uach.cl`.
            franja_rosa = _franja(client_rosa)

        with fases.verificacion():
            # No se le muestra ninguna franja.
            assert franja is None
            # A `rosa@uach.cl` sí: `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
            assert franja_rosa is not None
            assert franja_rosa.primero("strong").texto == f"Tienes 1 reserva por confirmar, el miércoles {reserva.fecha:%d/%m}."
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, client_rosa)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac2_005_alerta_con_un_fin_de_semana_entre_medio(fases):
    """[AC2-005] Alerta con un fin de semana entre medio."""
    with fases.setup():
        # Reloj fijado en el jueves siguiente a las 10:00.
        reloj = _con_reloj(_jueves_a_las(time(10, 0)))
        reloj.start()
        # Plazo de confirmación previa por defecto (`2` días hábiles).
        Parametros.cargar()
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        # Reserva aceptada sin confirmar de `rosa@uach.cl` para el lunes siguiente (a dos días hábiles), con su sesión iniciada.
        reserva = _reserva(rosa, area, dias=4)
        client_rosa = cliente(rosa)
        # Reserva aceptada sin confirmar de `luis@uach.cl` para el martes siguiente (a tres días hábiles), con su sesión iniciada.
        _reserva(luis, area, dias=5)
        client_luis = cliente(luis)

    try:
        with fases.ejecucion():
            # Leer la franja de reservas por confirmar de `rosa@uach.cl`.
            franja_rosa = _franja(client_rosa)
            # Leer la franja de `luis@uach.cl`.
            franja_luis = _franja(client_luis)

        with fases.verificacion():
            # A `rosa@uach.cl` le aparece `"Tienes 1 reserva por confirmar, el lunes <dd/mm>."`.
            assert franja_rosa is not None, "El jueves, la alerta no muestra la reserva del lunes (dos días hábiles)"
            assert franja_rosa.primero("strong").texto == f"Tienes 1 reserva por confirmar, el lunes {reserva.fecha:%d/%m}."
            # A `luis@uach.cl`, con su reserva fuera del plazo, no se le muestra ninguna franja.
            assert franja_luis is None
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client_rosa, client_luis)
            # Eliminar las reservas, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Contenido y acciones del mensaje
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac3_001_resumen_de_la_reserva(fases):
    """[AC3-001] Resumen de la reserva en el mensaje (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada a dos días de hoy, con motivo `"Grabación de clase"`, y bandeja vacía.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios y leer el cuerpo del correo.
            _recordar(URL_BASE)
            cuerpo = mail.outbox[0].body

        with fases.verificacion():
            # El correo menciona la reserva y su área `"Decanatura"`.
            assert f"#{reserva.pk}" in cuerpo and "Decanatura" in cuerpo
            # Incluye la fecha en palabras (`"miércoles <día> de <mes>"`) y el horario `"de 08:10 a 09:40"`.
            assert f"miércoles {reserva.fecha.day} de {MESES[reserva.fecha.month - 1]}" in cuerpo
            assert "de 08:10 a 09:40" in cuerpo
            # Incluye el motivo `"Grabación de clase"`.
            assert "Grabación de clase" in cuerpo, "El resumen del correo no incluye el motivo"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac3_002_botones_de_confirmar_y_cancelar(fases):
    """[AC3-002] Botones «Confirmar asistencia» y «Cancelar reserva»."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada a dos días de hoy y bandeja vacía.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area)
        mail.outbox.clear()
        # Dirección base del sitio fijada en `https://oev.example` (`URL_BASE`).
        base = override_settings(URL_BASE="https://oev.example")
        base.enable()

    try:
        with fases.ejecucion():
            # Correr la tarea programada y leer el correo.
            _tarea()
            correo = mail.outbox[0]
            contenido = correo.body + "".join(c for c, _ in getattr(correo, "alternatives", []))

        with fases.verificacion():
            # El mensaje ofrece la acción `"Confirmar asistencia"` con la dirección completa `https://oev.example/solicitar/mis-solicitudes/<id>/confirmar/`.
            assert "Confirmar asistencia" in contenido, "El correo no ofrece el botón «Confirmar asistencia»"
            assert f"https://oev.example/solicitar/mis-solicitudes/{reserva.pk}/confirmar/" in contenido
            # Y la acción `"Cancelar reserva"` con la dirección completa `https://oev.example/solicitar/mis-solicitudes/<id>/cancelar/`.
            assert "Cancelar reserva" in contenido, "El correo no ofrece el botón «Cancelar reserva»"
            assert f"https://oev.example/solicitar/mis-solicitudes/{reserva.pk}/cancelar/" in contenido
            # El mensaje tiene una versión HTML además del texto plano (ADR-03-02).
            assert any(tipo == "text/html" for _, tipo in getattr(correo, "alternatives", [])), "El correo no tiene versión HTML (ADR-03-02)"
    finally:
        with fases.teardown():
            # Restaurar la dirección base.
            base.disable()
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac3_003_botones_sin_sesion_iniciada(fases):
    """[AC3-003] Botones abiertos sin sesión iniciada."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada a dos días de hoy de `rosa@uach.cl` y un cliente sin sesión.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area)
        client = cliente()
        destino = url("confirmar_solicitud", reserva.pk)

    try:
        with fases.ejecucion():
            # Abrir el enlace de confirmación sin sesión.
            abrir = client.get(destino)
            # Ingresar por `/solicitante/entrar/` con `next` igual a ese enlace.
            ingreso = client.post(url("login_solicitante"), {"username": "rosa@uach.cl", "password": CLAVE,
                                                             "next": destino})

        with fases.verificacion():
            # El enlace redirige con `302` a `/solicitante/entrar/?next=` con la dirección de la acción.
            assert abrir.status_code == 302
            assert abrir["Location"] == f"/solicitante/entrar/?next={destino}"
            # Tras ingresar, vuelve a esa misma acción (`HX-Redirect`).
            assert ingreso.status_code == 204 and ingreso["HX-Redirect"] == destino
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac3_004_botones_sobre_una_reserva_ajena(fases):
    """[AC3-004] Botones usados sobre una reserva ajena."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada de `rosa@uach.cl` y otro solicitante `luis@uach.cl` con sesión iniciada.
        Parametros.cargar()
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        reserva = _reserva(rosa, area)
        client = cliente(luis)

    try:
        with fases.ejecucion():
            # Abrir y enviar los enlaces de confirmar y de cancelar de la reserva de Rosa.
            respuestas = [client.get(url("confirmar_solicitud", reserva.pk)),
                          client.post(url("confirmar_solicitud", reserva.pk)),
                          client.get(url("cancelar_solicitud", reserva.pk)),
                          client.post(url("cancelar_solicitud", reserva.pk))]

        with fases.verificacion():
            # Todas responden `404 Not Found`.
            assert [r.status_code for r in respuestas] == [404, 404, 404, 404]
            # La reserva no cambia.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == EstadoC.NO_HABILITADA
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis], areas=[area])


def test_ac3_005_robustez_ante_caracteres_maliciosos(fases):
    """[AC3-005] Robustez ante caracteres especiales o maliciosos."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada de `rosa@uach.cl` con motivo `"<script>alert(1)</script>"` y su solicitante con sesión iniciada.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area, motivo="<script>alert(1)</script>")
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Abrir las páginas de confirmar y de cancelar.
            paginas = [client.get(url(n, reserva.pk)).content.decode("utf-8")
                       for n in ("confirmar_solicitud", "cancelar_solicitud")]

        with fases.verificacion():
            for html in paginas:
                # El motivo se muestra escapado (`&lt;script&gt;`) y nunca como etiqueta.
                assert "<script>alert(1)</script>" not in html
                assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Resultado de confirmar o cancelar
# ---------------------------------------------------------------------------

def test_ac4_001_confirmacion_de_la_asistencia(fases):
    """[AC4-001] Confirmación de la asistencia (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada a dos días de hoy, ya recordada, con su solicitante con sesión iniciada.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area)
        _recordar(URL_BASE)
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/solicitar/mis-solicitudes/<id>/confirmar/` siguiendo la redirección.
            respuesta = client.post(url("confirmar_solicitud", reserva.pk), follow=True)

        with fases.verificacion():
            # Llega a `/solicitar/mis-solicitudes/?vista=proximas` con el aviso `"Confirmaste tu asistencia a la reserva #N."`.
            assert respuesta.redirect_chain[-1][0] == "/solicitar/mis-solicitudes/?vista=proximas"
            assert f"Confirmaste tu asistencia a la reserva #{reserva.pk}." in avisos(dom(respuesta))
            # La reserva queda `"Confirmada"`.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == EstadoC.CONFIRMADA
            assert reserva.get_estado_confirmacion_display() == "Confirmada"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac4_002_cancelacion_de_la_reserva(fases, django_capture_on_commit_callbacks):
    """[AC4-002] Cancelación de la reserva."""
    with fases.setup():
        # Validador que aprobó la reserva y bandeja de correo vacía.
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        mail.outbox.clear()
        # Reserva aceptada del bloque de las 08:10 de la primera fecha pedible y su solicitante con sesión iniciada.
        area, (rosa, luis) = _base("rosa@uach.cl", "luis@uach.cl")
        fecha = fecha_base()
        reserva = _reserva(rosa, area, fecha=fecha, validador=validador)
        client = cliente(rosa)
        # Otro solicitante con el asistente abierto.
        otro = cliente(luis)
        otro.get(url("solicitar"))
        # Horarios que el asistente le ofrece esa fecha antes de cancelar.
        antes = horarios_ofrecidos(otro, fecha)

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/solicitar/mis-solicitudes/<id>/cancelar/` siguiendo la redirección.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = client.post(url("cancelar_solicitud", reserva.pk), follow=True)
            # Consultar de nuevo los horarios ofrecidos.
            despues = horarios_ofrecidos(otro, fecha)

        with fases.verificacion():
            # Llega a Mis solicitudes con el aviso `"Cancelaste la reserva #N. Su horario queda libre y la Oficina ya está avisada."`.
            assert (f"Cancelaste la reserva #{reserva.pk}. Su horario queda libre y la Oficina ya está avisada."
                    in avisos(dom(respuesta)))
            # La reserva queda cancelada.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == EstadoC.CANCELADA
            # El horario `"08:10 - 09:40"` vuelve a ofrecerse.
            assert "08:10 - 09:40" not in antes and "08:10 - 09:40" in despues
            # El validador que la aprobó recibe un correo.
            assert ["validador@uach.cl"] in [m.to for m in mail.outbox]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, otro)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[rosa, luis, validador], areas=[area])


def test_ac4_003_apertura_del_enlace_sin_accion(fases):
    """[AC4-003] Protección frente a aperturas automáticas del enlace."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reserva aceptada a dos días de hoy y su solicitante con sesión iniciada.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        reserva = _reserva(rosa, area)
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Abrir con `GET` los enlaces de confirmar y de cancelar.
            confirmar = client.get(url("confirmar_solicitud", reserva.pk))
            cancelar = client.get(url("cancelar_solicitud", reserva.pk))

        with fases.verificacion():
            # Ambas páginas responden `200 OK` con el formulario `POST` de la acción (botón `"Confirmar asistencia"` o `"Sí, cancelar la reserva"`), que envía a la misma dirección.
            for respuesta, boton, accion in ((confirmar, "Confirmar asistencia", "confirmar_solicitud"),
                                             (cancelar, "Sí, cancelar la reserva", "cancelar_solicitud")):
                assert respuesta.status_code == 200
                form = _formulario_de_accion(respuesta, boton)
                assert form is not None, f"La página no ofrece el formulario «{boton}»"
                assert form.attrs.get("action", "") in ("", url(accion, reserva.pk))
            # La reserva sigue sin confirmar ni cancelar.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == EstadoC.NO_HABILITADA
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac4_004_accion_repetida_o_fuera_de_plazo(fases):
    """[AC4-004] Acción repetida o fuera de plazo."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Reservas de `rosa@uach.cl`: confirmada, cancelada y una aceptada para hoy, con su sesión iniciada.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        confirmada = _reserva(rosa, area, confirmacion=EstadoC.CONFIRMADA)
        cancelada = _reserva(rosa, area, confirmacion=EstadoC.CANCELADA)
        hoy = _reserva(rosa, area, dias=0)
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Confirmar la confirmada y la de hoy, y cancelar la cancelada.
            re_confirmar = client.post(url("confirmar_solicitud", confirmada.pk), follow=True)
            hoy_confirmar = client.post(url("confirmar_solicitud", hoy.pk), follow=True)
            re_cancelar = client.post(url("cancelar_solicitud", cancelada.pk), follow=True)

        with fases.verificacion():
            # Las confirmaciones avisan `"La reserva #N ya no se puede confirmar."`.
            assert f"La reserva #{confirmada.pk} ya no se puede confirmar." in avisos(dom(re_confirmar))
            assert f"La reserva #{hoy.pk} ya no se puede confirmar." in avisos(dom(hoy_confirmar))
            # La cancelación avisa `"La reserva #N ya no se puede cancelar."`.
            assert f"La reserva #{cancelada.pk} ya no se puede cancelar." in avisos(dom(re_cancelar))
            # Ninguna cambia de estado.
            for r in (confirmada, cancelada, hoy):
                r.refresh_from_db()
            assert (confirmada.estado_confirmacion, cancelada.estado_confirmacion, hoy.estado_confirmacion) == (
                EstadoC.CONFIRMADA, EstadoC.CANCELADA, EstadoC.NO_HABILITADA)
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])


def test_ac4_005_confirmar_y_cancelar_a_la_vez(fases):
    """[AC4-005] Confirmar y cancelar a la vez."""
    with fases.setup():
        # Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
        reloj = _con_reloj(_lunes_a_las(time(10, 0)))
        reloj.start()
        # Dos reservas aceptadas de `rosa@uach.cl` a dos días de hoy y dos pestañas con su sesión.
        Parametros.cargar()
        area, (rosa,) = _base("rosa@uach.cl")
        una, otra = _reserva(rosa, area), _reserva(rosa, area)
        pestana_1, pestana_2 = cliente(rosa), cliente(rosa)

    try:
        with fases.ejecucion():
            # En la primera reserva, confirmar en una pestaña y luego cancelar en la otra.
            pestana_1.post(url("confirmar_solicitud", una.pk))
            pestana_2.post(url("cancelar_solicitud", una.pk))
            # En la segunda, cancelar en una pestaña y luego confirmar en la otra.
            pestana_1.post(url("cancelar_solicitud", otra.pk))
            pestana_2.post(url("confirmar_solicitud", otra.pk))

        with fases.verificacion():
            # Ambas quedan en un solo estado coherente: canceladas, con su fecha de cancelación.
            for r in (una, otra):
                r.refresh_from_db()
                assert r.estado_confirmacion == EstadoC.CANCELADA and r.cancelada_en is not None
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(pestana_1, pestana_2)
            # Eliminar las reservas, el usuario y el área de prueba.
            eliminar(usuarios=[rosa], areas=[area])
