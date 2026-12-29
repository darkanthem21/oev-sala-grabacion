"""US-04: Panel de administrador."""

from datetime import datetime, time, timedelta
from unittest import mock

import pytest
from django.core import mail
from django.utils import timezone

from agenda import services as agenda
from agenda.models import Bloque, primera_fecha_pedible
from configuracion.models import CambioParametro, Parametros
from personas.models import Rol
from solicitudes.models import Solicitud
from utiles_pruebas import (
    avisos, bloque, celdas, cerrar, cliente, crear_area, crear_usuario, dom, eliminar,
    fecha_base, filas_de_tabla, horarios_ofrecidos, jornada_semanal, marcar_bloques, post_confirmacion,
    post_datos, post_horario, seleccionable, solicitud_directa, url, calendario, datos_json, enviar_solicitud,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

NADA_QUE_CAMBIAR = "No había nada que cambiar."
CORREGIR = "Corrige lo marcado en rojo. No se guardó nada."


def _admin(correo="admin@uach.cl", **extra):
    return crear_usuario(correo, roles=[Rol.ADMINISTRADOR], nombre="Ana", apellido="Admin", **extra)


def _recordar(url_base):
    """Corre la tarea de recordatorios. Se importa aquí, no en el módulo: la tarea llega con US-03."""
    from solicitudes.services import recordar_confirmaciones
    return recordar_confirmaciones(url_base)


def _tiene_anticipacion():
    """Si el panel tiene la «Anticipación máxima». Llegó en `758fc2d`: en los commits
    anteriores los casos se miden sin ella (qa-1, 8.5)."""
    return hasattr(Parametros, "meses_anticipacion")


def _reglas(**cambios):
    """El formulario de Reglas completo con los valores vigentes y los `cambios` indicados."""
    p = Parametros.cargar()
    datos = {
        "pedir_dia": p.pedir_dia, "pedir_hora": f"{p.pedir_hora:%H:%M}", "semanas_desfase": p.semanas_desfase,
        "plazo_confirmacion_dias": p.plazo_confirmacion_dias, "tope_mensual": p.tope_mensual,
        "max_bloques_solicitud": p.max_bloques_solicitud,
        "inasistencias_para_sancion": p.inasistencias_para_sancion, "dias_sancion": p.dias_sancion,
        "intentos_maximos": p.intentos_maximos, "minutos_bloqueo": p.minutos_bloqueo, "terminos": p.terminos,
    }
    if _tiene_anticipacion():
        datos["meses_anticipacion"] = p.meses_anticipacion
    datos.update(cambios)
    return {k: str(v) for k, v in datos.items()}


def _guardar_reglas(client, **cambios):
    return client.post(url("panel_reglas"), _reglas(**cambios), follow=True)


def _editar_bloque(client, **datos):
    return client.post(url("editar_bloque"), {k: v for k, v in datos.items() if v is not None}, follow=True)


# ---------------------------------------------------------------------------
# AC1 — Parámetros mínimos configurables
# ---------------------------------------------------------------------------

def test_ac1_001_configuracion_de_un_bloque(fases):
    """[AC1-001] Configuración de un bloque de la jornada (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        cliente_solicitante.get(url("solicitar"))
        # Primera fecha pedible (lunes) y su jornada, que termina a las 18:40.
        fecha = fecha_base()

    try:
        with fases.ejecucion():
            # Enviar a `/configuracion/bloques/editar/` un bloque nuevo del lunes de `18:40` a `19:30`.
            respuesta = _editar_bloque(client, dia="0", inicio="18:40", termino="19:30", desde=fecha.isoformat())
            # Consultar como solicitante los horarios que el asistente ofrece en la primera fecha pedible.
            ofrecidos = horarios_ofrecidos(cliente_solicitante, fecha)

        with fases.verificacion():
            # Se muestra un aviso que empieza con `"Agregaste"` y dice `"Vale para las siguientes semanas."`.
            assert any(a.startswith("Agregaste") and "Vale para las siguientes semanas." in a
                       for a in avisos(dom(respuesta)))
            # El bloque queda en la jornada del lunes con término `19:30`.
            nuevo = Bloque.objects.filter(activo=True, **jornada_semanal(Bloque), dia=0, inicio=time(18, 40)).first()
            assert nuevo is not None and nuevo.termino == time(19, 30)
            # El asistente ofrece `"18:40 - 19:30"`.
            assert "18:40 - 19:30" in ofrecidos
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar el bloque nuevo, los usuarios y el área de prueba.
            Bloque.objects.filter(dia=0, inicio=time(18, 40)).delete()
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac1_002_cambio_y_retiro_de_un_bloque(fases):
    """[AC1-002] Cambio de horario y retiro de un bloque."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        cliente_solicitante.get(url("solicitar"))
        # Bloques de las 17:10 y de las 15:40 del día de la primera fecha pedible, sin solicitudes.
        fecha = fecha_base()
        ultimo, penultimo = bloque(fecha, "17:10"), bloque(fecha, "15:40")

    try:
        with fases.ejecucion():
            # Cambiar el bloque de las 17:10 a `17:10 - 18:30` en todas las semanas.
            _editar_bloque(client, bloque=ultimo.pk, inicio="17:10", termino="18:30", desde=fecha.isoformat())
            # Quitar de la jornada el bloque de las 15:40.
            _editar_bloque(client, bloque=penultimo.pk, accion="quitar", desde=fecha.isoformat())
            # Consultar como solicitante los horarios ofrecidos en la primera fecha pedible.
            ofrecidos = horarios_ofrecidos(cliente_solicitante, fecha)

        with fases.verificacion():
            # El asistente ofrece `"17:10 - 18:30"` y ya no `"17:10 - 18:40"`.
            assert "17:10 - 18:30" in ofrecidos and "17:10 - 18:40" not in ofrecidos
            # Ya no ofrece `"15:40 - 17:10"`.
            assert "15:40 - 17:10" not in ofrecidos
            # Los bloques originales no se borran: quedan inactivos.
            assert not Bloque.objects.get(pk=ultimo.pk).activo
            assert not Bloque.objects.get(pk=penultimo.pk).activo
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Restaurar los bloques originales y eliminar el bloque nuevo, los usuarios y el área de prueba.
            Bloque.objects.filter(dia=fecha.weekday(), **jornada_semanal(Bloque), inicio=time(17, 10), termino=time(18, 30)).delete()
            marcar_bloques([ultimo, penultimo], activo=True)
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac1_003_bloque_con_horario_invalido(fases):
    """[AC1-003] Bloque con horario inválido."""
    with fases.setup():
        # Administrador con sesión iniciada y la jornada por defecto del lunes.
        admin = _admin()
        client = cliente(admin)
        fecha = fecha_base()
        bloques_antes = Bloque.objects.filter(activo=True, dia=0).count()

    try:
        with fases.ejecucion():
            # Enviar un bloque del lunes de `19:30` a `19:00` (término anterior al inicio).
            invertido = _editar_bloque(client, dia="0", inicio="19:30", termino="19:00", desde=fecha.isoformat())
            # Enviar un bloque del lunes de `09:00` a `10:00`, que se cruza con el de las 08:10.
            cruzado = _editar_bloque(client, dia="0", inicio="09:00", termino="10:00", desde=fecha.isoformat())

        with fases.verificacion():
            # El horario invertido muestra el aviso `"El bloque tiene que terminar después de empezar."`.
            assert any("El bloque tiene que terminar después de empezar." in a for a in avisos(dom(invertido)))
            # El cruce muestra el aviso `"Se cruza con el bloque de 08:10 a 09:40."`.
            assert any("Se cruza con el bloque de 08:10 a 09:40." in a for a in avisos(dom(cruzado)))
            # La jornada del lunes no cambia.
            assert Bloque.objects.filter(activo=True, dia=0).count() == bloques_antes
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac1_004_configuracion_de_la_anticipacion(fases):
    """[AC1-004] Configuración de la anticipación mínima."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        # Primera fecha pedible con el desfase por defecto de 1 semana.
        antes = primera_fecha_pedible()

    try:
        with fases.ejecucion():
            # Guardar en Reglas un desfase mínimo de `2` semanas.
            respuesta = _guardar_reglas(client, semanas_desfase=2)
            # Leer como solicitante la celda de la antigua primera fecha en el calendario.
            celda = celdas(calendario(cliente_solicitante, antes)).get(antes.isoformat())

        with fases.verificacion():
            # Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
            assert "1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian." in avisos(dom(respuesta))
            # La primera fecha pedible se corre una semana.
            assert primera_fecha_pedible() == antes + timedelta(weeks=1)
            # La antigua primera fecha deja de ser seleccionable.
            assert not seleccionable(celda)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar los registros de cambio, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac1_005_configuracion_del_plazo_de_confirmacion(fases):
    """[AC1-005] Configuración del plazo de confirmación previa."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Reserva aceptada sin confirmar para la primera fecha pedible (un lunes).
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        reserva = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")],
                                    estado=Solicitud.EstadoValidacion.ACEPTADA)
        # Reloj fijado a las 10:00 del lunes anterior, dentro del horario de envío de los avisos: la reserva queda a 5 días hábiles (7 corridos).
        reloj = mock.patch("django.utils.timezone.now",
                           return_value=timezone.make_aware(datetime.combine(fecha - timedelta(weeks=1), time(10, 0))))

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios con el plazo por defecto de 2 días hábiles.
            with reloj:
                con_dos = _recordar("http://testserver")
            # Guardar en Reglas un plazo de `5` días, los hábiles que faltan para la reserva, y volver a correr la tarea.
            _guardar_reglas(client, plazo_confirmacion_dias=5)
            with reloj:
                con_nuevo = _recordar("http://testserver")

        with fases.verificacion():
            # Con 2 días no se avisa ninguna reserva.
            assert con_dos == 0, f"Con el plazo de 2 días hábiles se avisaron {con_dos} reservas a 5 días hábiles"
            # Con el plazo de 5 días se avisa la reserva y queda pendiente de confirmación.
            assert con_nuevo == 1, "Con el plazo de 5 días hábiles no se avisó la reserva del lunes siguiente, a 5 días hábiles"
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == Solicitud.EstadoConfirmacion.PENDIENTE
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac1_006_valores_fuera_de_rango(fases):
    """[AC1-006] Valores fuera de rango o mal formados."""
    with fases.setup():
        # Administrador con sesión iniciada y parámetros por defecto.
        admin = _admin()
        client = cliente(admin)
        vigentes = _reglas()

    try:
        with fases.ejecucion():
            # Enviar Reglas con desfase `-1`, con plazo `31`, con intentos `"muchos"` y con anticipación máxima `13`, cada vez cambiando además el tope a `5`.
            malos = [{"semanas_desfase": -1}, {"plazo_confirmacion_dias": 31}, {"intentos_maximos": "muchos"}]
            if _tiene_anticipacion():
                malos.append({"meses_anticipacion": 13})
            respuestas = [_guardar_reglas(client, tope_mensual=5, **malo) for malo in malos]

        with fases.verificacion():
            # Cada envío muestra el aviso `"Corrige lo marcado en rojo. No se guardó nada."`.
            for respuesta in respuestas:
                assert CORREGIR in avisos(dom(respuesta))
            # Ningún parámetro cambió, tampoco el tope.
            assert _reglas() == vigentes
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac1_007_panel_restringido_al_administrador(fases):
    """[AC1-007] Panel restringido al administrador."""
    with fases.setup():
        # Área activa `"Decanatura"`, un cliente sin sesión y un solicitante y un validador con sesión iniciada.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        clientes = {"anónimo": cliente(), "solicitante": cliente(solicitante), "validador": cliente(validador)}
        fecha = fecha_base()
        vigentes, cambio = _reglas(), _reglas(intentos_maximos=3)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/reglas/` y a `/configuracion/bloques/` con cada cliente.
            lecturas = [c.get(url(n)) for c in clientes.values() for n in ("panel_reglas", "panel_bloques")]
            # Enviar un cambio de Reglas y un bloque nuevo con cada cliente.
            envios = [c.post(url("panel_reglas"), cambio) for c in clientes.values()]
            envios += [c.post(url("editar_bloque"), {"dia": "0", "inicio": "18:40", "termino": "19:30",
                                                     "desde": fecha.isoformat()}) for c in clientes.values()]

        with fases.verificacion():
            # Cada petición redirige con `302` a `/configuracion/entrar/`.
            for respuesta in lecturas + envios:
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/configuracion/entrar/")
            # Los parámetros y la jornada no cambian.
            assert _reglas() == vigentes
            assert not Bloque.objects.filter(dia=0, inicio=time(18, 40)).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Valores por defecto editables
# ---------------------------------------------------------------------------

def test_ac2_001_valores_por_defecto(fases):
    """[AC2-001] Valores por defecto en un sistema nuevo (Happy Path)."""
    with fases.setup():
        # Base de datos recién migrada, sin configuración guardada.
        Parametros.objects.all().delete()

    try:
        with fases.ejecucion():
            # Cargar los parámetros vigentes y contar los bloques de la jornada semanal.
            p = Parametros.cargar()
            por_dia = {d: Bloque.objects.filter(activo=True, **jornada_semanal(Bloque), dia=d).count() for d in range(5)}

        with fases.verificacion():
            # Recepción: hasta el viernes (`4`) a las `10:00`, con desfase de `1` semana y anticipación máxima de `4` meses.
            assert (p.pedir_dia, p.pedir_hora, p.semanas_desfase) == (4, time(10, 0), 1)
            if _tiene_anticipacion():
                assert p.meses_anticipacion == 4
            # Reserva: confirmación `2` días antes, tope de `8` bloques al mes y `3` bloques por solicitud.
            assert (p.plazo_confirmacion_dias, p.tope_mensual, p.max_bloques_solicitud) == (2, 8, 3)
            # Sanciones: `2` inasistencias y `30` días; acceso: `5` intentos y `15` minutos de bloqueo.
            assert (p.inasistencias_para_sancion, p.dias_sancion) == (2, 30)
            assert (p.intentos_maximos, p.minutos_bloqueo) == (5, 15)
            # Los términos traen un texto por defecto.
            assert p.terminos.startswith("La sala de grabación es un recurso compartido")
            # La jornada trae `6` bloques en cada día de lunes a viernes.
            assert por_dia == {0: 6, 1: 6, 2: 6, 3: 6, 4: 6}
    finally:
        with fases.teardown():
            # Restaurar la fila de parámetros con sus valores por defecto.
            Parametros.cargar()


def test_ac2_002_edicion_de_cada_parametro(fases):
    """[AC2-002] Edición de cada parámetro."""
    with fases.setup():
        # Administrador con sesión iniciada y parámetros por defecto.
        admin = _admin()
        client = cliente(admin)
        nuevos = {"pedir_dia": 3, "pedir_hora": "12:00", "semanas_desfase": 2, "plazo_confirmacion_dias": 3,
                  "tope_mensual": 10, "max_bloques_solicitud": 4, "inasistencias_para_sancion": 3,
                  "dias_sancion": 15, "intentos_maximos": 6, "minutos_bloqueo": 20, "terminos": "Términos nuevos."}
        if _tiene_anticipacion():
            nuevos["meses_anticipacion"] = 6

    try:
        with fases.ejecucion():
            avisos_por_campo = {}
            # Guardar Reglas cambiando un solo parámetro cada vez.
            for campo, valor in nuevos.items():
                avisos_por_campo[campo] = avisos(dom(_guardar_reglas(client, **{campo: valor})))

        with fases.verificacion():
            # Cada guardado muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
            for campo, mensajes in avisos_por_campo.items():
                assert "1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian." in mensajes, campo
            # Todos los parámetros quedan con su valor nuevo.
            assert _reglas() == {k: str(v) for k, v in nuevos.items()}
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


def test_ac2_003_guardado_sin_cambios(fases):
    """[AC2-003] Guardado sin cambios."""
    with fases.setup():
        # Administrador con sesión iniciada y parámetros por defecto.
        admin = _admin()
        client = cliente(admin)
        vigentes = _reglas()

    try:
        with fases.ejecucion():
            # Guardar Reglas sin modificar ningún valor.
            respuesta = _guardar_reglas(client)

        with fases.verificacion():
            # Se muestra el aviso `"No había nada que cambiar."`.
            assert NADA_QUE_CAMBIAR in avisos(dom(respuesta))
            # La configuración queda igual.
            assert _reglas() == vigentes
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac2_004_configuracion_unica(fases):
    """[AC2-004] Configuración única."""
    with fases.setup():
        # Parámetros vigentes y superusuario de soporte con sesión iniciada.
        Parametros.cargar()
        soporte = _admin("soporte@uach.cl", is_staff=True, is_superuser=True)
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Guardar un `Parametros()` nuevo con intentos `7`.
            Parametros(intentos_maximos=7).save()
            # Realizar `GET` a `/admin/configuracion/parametros/add/`.
            agregar = client.get("/admin/configuracion/parametros/add/")

        with fases.verificacion():
            # Sigue habiendo una sola fila de parámetros y es la vigente.
            assert Parametros.objects.count() == 1
            assert Parametros.cargar().intentos_maximos == 7
            # La administración de Django no permite agregar otra (`403 Forbidden`).
            assert agregar.status_code == 403
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar los parámetros por defecto y eliminar el superusuario.
            Parametros.objects.all().delete()
            Parametros.cargar()
            eliminar(usuarios=[soporte])


# ---------------------------------------------------------------------------
# AC3 — Efecto de los cambios sobre las solicitudes enviadas
# ---------------------------------------------------------------------------

def test_ac3_001_anticipacion_con_solicitudes_enviadas(fases):
    """[AC3-001] Cambio de anticipación con solicitudes ya enviadas."""
    with fases.setup():
        # Administrador y validador con sesión iniciada, y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        cliente_validador = cliente(validador)
        area = crear_area("Decanatura")
        # Solicitud pendiente para la primera fecha pedible.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Guardar en Reglas un desfase mínimo de `3` semanas.
            _guardar_reglas(client, semanas_desfase=3)
            solicitud.refresh_from_db()
            estado_tras_cambio = solicitud.estado_validacion
            # Aprobar la solicitud como validador.
            aprobar = cliente_validador.post(url("resolver_solicitud"), {"accion": "aprobar", "solicitud": solicitud.pk})

        with fases.verificacion():
            # La fecha de la solicitud ya no es pedible con el desfase nuevo.
            assert fecha < primera_fecha_pedible()
            # La solicitud sigue pendiente después del cambio.
            assert estado_tras_cambio == Solicitud.EstadoValidacion.PENDIENTE
            # Y se puede aprobar (`200 OK`).
            assert aprobar.status_code == 200
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_validador)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, validador, solicitante], areas=[area])


def test_ac3_002_bloque_cambiado_con_solicitudes(fases, django_capture_on_commit_callbacks):
    """[AC3-002] Cambio de horario o retiro de un bloque con solicitudes existentes."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitud pendiente del bloque de las 17:10 en la primera fecha pedible, con su código en la lista de afectadas que envía la confirmación, y bandeja de correo vacía.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        pedido = bloque(fecha, "17:10")
        solicitud = solicitud_directa(solicitante, area, fecha, [pedido])
        codigos = ",".join(p.codigo for p in agenda.afectadas_bloque(pedido))
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Enviar el cambio del bloque a `17:10 - 18:30` sin confirmar.
            primera = client.post(url("editar_bloque"), {"bloque": pedido.pk, "inicio": "17:10", "termino": "18:30",
                                                         "desde": fecha.isoformat()})
            sin_confirmar = Bloque.objects.get(pk=pedido.pk).activo
            # Confirmar el cambio con la lista de solicitudes afectadas.
            with django_capture_on_commit_callbacks(execute=True):
                client.post(url("editar_bloque"), {"bloque": pedido.pk, "inicio": "17:10", "termino": "18:30",
                                                   "desde": fecha.isoformat(), "confirmadas": codigos})

        with fases.verificacion():
            # El primer envío responde `200 OK` con la lista de afectadas y no cambia nada.
            assert primera.status_code == 200 and sin_confirmar is True
            # La solicitud conserva el horario con que se pidió (`17:10 - 18:40`).
            solicitud.refresh_from_db()
            pedido_guardado = solicitud.solicitudes_bloques.get().bloque
            assert (pedido_guardado.inicio, pedido_guardado.termino) == (time(17, 10), time(18, 40))
            # Queda rechazada con un motivo y al solicitante le llega un correo.
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.RECHAZADA and solicitud.motivo_resolucion
            assert ["solicitante@uach.cl"] in [m.to for m in mail.outbox]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el bloque original, eliminar el nuevo, la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])
            Bloque.objects.filter(dia=fecha.weekday(), **jornada_semanal(Bloque), inicio=time(17, 10), termino=time(18, 30)).delete()
            marcar_bloques([pedido], activo=True)


def test_ac3_003_cambio_del_limite_de_bloques(fases):
    """[AC3-003] Cambio en el límite de bloques por solicitud."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitud pendiente con dos bloques en la primera fecha pedible.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10"), bloque(fecha, "09:40")])

    try:
        with fases.ejecucion():
            # Guardar en Reglas un máximo de `1` bloque por solicitud.
            respuesta = _guardar_reglas(client, max_bloques_solicitud=1)

        with fases.verificacion():
            # Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."` y el máximo queda en `1`.
            assert "1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian." in avisos(dom(respuesta))
            assert Parametros.cargar().max_bloques_solicitud == 1
            # La solicitud sigue pendiente y con sus dos bloques.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            assert solicitud.solicitudes_bloques.count() == 2
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac3_004_aplicacion_a_solicitudes_nuevas(fases):
    """[AC3-004] Aplicación a solicitudes nuevas."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        cliente_solicitante.get(url("solicitar"))
        fecha = fecha_base()

    try:
        with fases.ejecucion():
            # Guardar en Reglas un desfase mínimo de `2` semanas.
            _guardar_reglas(client, semanas_desfase=2)
            # Enviar el paso 1 con la antigua primera fecha pedible.
            vieja = post_horario(cliente_solicitante, fecha, [bloque(fecha, "08:10")])
            # Enviar el paso 1 con la misma fecha una semana después.
            nueva = post_horario(cliente_solicitante, fecha + timedelta(weeks=1), [bloque(fecha, "08:10")])

        with fases.verificacion():
            # La fecha que ya no es pedible retorna `200 OK` sin avanzar, con el error `"La fecha seleccionada no está dentro del período permitido."`.
            assert vieja.status_code == 200
            assert "La fecha seleccionada no está dentro del período permitido." in dom(vieja).texto
            # La fecha pedible con el valor nuevo avanza con `302` a `/solicitar/?paso=2`.
            assert nueva.status_code == 302 and nueva["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac3_005_bloque_quitado_con_reserva_aprobada(fases, django_capture_on_commit_callbacks):
    """[AC3-005] Retiro de un bloque con una reserva aprobada."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Reserva aprobada del bloque de las 17:10 en la primera fecha pedible, con su código en la lista de afectadas que envía la confirmación, y bandeja de correo vacía.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        pedido = bloque(fecha, "17:10")
        reserva = solicitud_directa(solicitante, area, fecha, [pedido], estado=Solicitud.EstadoValidacion.ACEPTADA)
        codigos = ",".join(p.codigo for p in agenda.afectadas_bloque(pedido))
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Quitar el bloque de la jornada sin confirmar.
            primera = client.post(url("editar_bloque"), {"bloque": pedido.pk, "accion": "quitar",
                                                         "desde": fecha.isoformat()})
            estado_sin_confirmar = Solicitud.objects.get(pk=reserva.pk).estado_confirmacion
            # Confirmar el retiro con la lista de solicitudes afectadas.
            with django_capture_on_commit_callbacks(execute=True):
                client.post(url("editar_bloque"), {"bloque": pedido.pk, "accion": "quitar",
                                                   "desde": fecha.isoformat(), "confirmadas": codigos})

        with fases.verificacion():
            # El primer envío responde `200 OK`, muestra el código de la reserva afectada y no la cancela.
            assert primera.status_code == 200 and codigos and codigos in dom(primera).texto
            assert estado_sin_confirmar != Solicitud.EstadoConfirmacion.CANCELADA
            # Al confirmar, la reserva queda cancelada.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == Solicitud.EstadoConfirmacion.CANCELADA
            # Conserva el horario con que se pidió (`17:10 - 18:40`).
            guardado = reserva.solicitudes_bloques.get().bloque
            assert (guardado.inicio, guardado.termino) == (time(17, 10), time(18, 40))
            # Al solicitante le llega un correo.
            assert [m.to for m in mail.outbox] == [["solicitante@uach.cl"]]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Reponer el bloque y eliminar la reserva, los usuarios y el área de prueba.
            marcar_bloques([pedido], activo=True)
            eliminar(usuarios=[admin, solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Registro de quién y cuándo cambió cada parámetro
# ---------------------------------------------------------------------------

def test_ac4_001_registro_de_un_cambio(fases):
    """[AC4-001] Registro de un cambio de parámetro (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada e intentos antes de bloquear en `5`.
        admin = _admin()
        client = cliente(admin)
        antes = timezone.now()

    try:
        with fases.ejecucion():
            # Guardar en Reglas `7` intentos antes de bloquear.
            _guardar_reglas(client, intentos_maximos=7)

        with fases.verificacion():
            # Queda un registro del cambio de `"5"` a `"7"` a nombre del administrador.
            cambios = list(CambioParametro.objects.filter(campo="intentos_maximos"))
            assert len(cambios) == 1
            cambio = cambios[0]
            assert (cambio.antes, cambio.despues, cambio.quien) == ("5", "7", admin)
            # Con la fecha y hora del guardado.
            assert antes <= cambio.cuando <= timezone.now()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


@pytest.mark.vigilar_en_produccion
def test_ac4_002_registro_de_cambios_en_la_jornada(fases):
    """[AC4-002] Registro de cambios en la jornada de bloques."""
    with fases.setup():
        # Administrador (`admin@uach.cl`) con sesión iniciada y la jornada por defecto.
        admin = _admin()
        client = cliente(admin)
        fecha = fecha_base()

    try:
        with fases.ejecucion():
            # Agregar un bloque del lunes de `18:40` a `19:30`.
            _editar_bloque(client, dia="0", inicio="18:40", termino="19:30", desde=fecha.isoformat())
            # Leer el registro de últimos cambios de la pestaña Bloques.
            raiz = dom(client.get(url("panel_bloques", vista="semana", desde=fecha.isoformat())))
            registro = " ".join(" ".join(f) for t in raiz.buscar("table") for f in filas_de_tabla(t))

        with fases.verificacion():
            # El registro muestra el bloque agregado (`18:40`) a nombre de `admin@uach.cl`.
            assert "18:40" in registro and "admin@uach.cl" in registro, "La pestaña Bloques no registra el bloque agregado ni quién lo agregó"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el bloque nuevo y el administrador.
            Bloque.objects.filter(dia=0, inicio=time(18, 40)).delete()
            eliminar(usuarios=[admin])


def test_ac4_003_varios_parametros_en_un_guardado(fases):
    """[AC4-003] Varios parámetros en un mismo guardado."""
    with fases.setup():
        # Administrador con sesión iniciada y parámetros por defecto.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas `7` intentos, `30` minutos de bloqueo y los términos `"Términos nuevos."` a la vez.
            respuesta = _guardar_reglas(client, intentos_maximos=7, minutos_bloqueo=30, terminos="Términos nuevos.")

        with fases.verificacion():
            # Se muestra el aviso `"3 cambios guardados. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
            assert "3 cambios guardados. Rigen para las solicitudes nuevas; las ya enviadas no cambian." in avisos(dom(respuesta))
            # Queda un registro por cada parámetro cambiado, también para los términos.
            assert sorted(CambioParametro.objects.values_list("campo", flat=True)) == ["intentos_maximos", "minutos_bloqueo", "terminos"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


def test_ac4_004_guardado_invalido_o_sin_cambios(fases):
    """[AC4-004] Guardado inválido o sin cambios."""
    with fases.setup():
        # Administrador con sesión iniciada y ningún registro de cambios.
        admin = _admin()
        client = cliente(admin)
        CambioParametro.objects.all().delete()

    try:
        with fases.ejecucion():
            # Guardar Reglas con `99` intentos (fuera de rango) junto a otro cambio válido.
            invalido = _guardar_reglas(client, intentos_maximos=99, minutos_bloqueo=30)
            # Guardar Reglas sin cambios.
            sin_cambios = _guardar_reglas(client)

        with fases.verificacion():
            # El inválido avisa `"Corrige lo marcado en rojo. No se guardó nada."` y el otro `"No había nada que cambiar."`.
            assert CORREGIR in avisos(dom(invalido))
            assert NADA_QUE_CAMBIAR in avisos(dom(sin_cambios))
            # No se agregó ningún registro de cambios.
            assert CambioParametro.objects.count() == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac4_005_inmutabilidad_del_registro(fases):
    """[AC4-005] Inmutabilidad del registro."""
    with fases.setup():
        # Superusuario con sesión iniciada y un registro de cambio de intentos de `"5"` a `"7"`.
        soporte = _admin("soporte@uach.cl", is_staff=True, is_superuser=True)
        client = cliente(soporte)
        cambio = CambioParametro.objects.create(campo="intentos_maximos", antes="5", despues="7", quien=soporte)

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/admin/configuracion/cambioparametro/<id>/change/` con otro valor.
            editar = client.post(f"/admin/configuracion/cambioparametro/{cambio.pk}/change/",
                                 {"campo": "intentos_maximos", "antes": "5", "despues": "20"})
            # Realizar `GET` y `POST` a `/admin/configuracion/cambioparametro/<id>/delete/`.
            ver_borrado = client.get(f"/admin/configuracion/cambioparametro/{cambio.pk}/delete/")
            borrar = client.post(f"/admin/configuracion/cambioparametro/{cambio.pk}/delete/", {"post": "yes"})

        with fases.verificacion():
            # La edición y el borrado responden `403 Forbidden`.
            assert editar.status_code == 403
            assert ver_borrado.status_code == 403 and borrar.status_code == 403
            # El registro sigue intacto.
            cambio.refresh_from_db()
            assert (cambio.antes, cambio.despues) == ("5", "7")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el registro de cambio y el superusuario.
            eliminar(usuarios=[soporte])


def test_ac4_006_consulta_del_registro(fases):
    """[AC4-006] Consulta del registro en el panel."""
    with fases.setup():
        # Administrador (`admin@uach.cl`) con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas `7` intentos antes de bloquear.
            _guardar_reglas(client, intentos_maximos=7)
            # Realizar `GET` a `/configuracion/reglas/` y leer el diálogo `"Últimos cambios"`.
            dialogo = dom(client.get(url("panel_reglas"))).primero("dialog", id="ultimos-cambios")
            filas = filas_de_tabla(dialogo.primero("table"))

        with fases.verificacion():
            # La primera fila dice `"Intentos antes de bloquear"`, `"5 → 7"` y `admin@uach.cl`.
            assert filas[0][1:] == ["Intentos antes de bloquear", "5 → 7", "admin@uach.cl"]
            # Y la fecha del cambio en formato `dd/mm/aaaa hh:mm`.
            assert filas[0][0] == timezone.localtime(CambioParametro.objects.get().cuando).strftime("%d/%m/%Y %H:%M")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC5 — Términos y condiciones editables
# ---------------------------------------------------------------------------

def test_ac5_001_edicion_de_los_terminos(fases):
    """[AC5-001] Edición del texto de los términos (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas los términos `"Respetar el horario y dejar la sala ordenada."`.
            respuesta = _guardar_reglas(client, terminos="Respetar el horario y dejar la sala ordenada.")

        with fases.verificacion():
            # Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
            assert "1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian." in avisos(dom(respuesta))
            # Los términos quedan guardados con ese texto.
            assert Parametros.cargar().terminos == "Respetar el horario y dejar la sala ordenada."
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


def test_ac5_002_texto_visible_al_solicitar(fases):
    """[AC5-002] Texto actualizado visible al solicitar."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante con el asistente en el paso 3, con el bloque de las 08:10 de la primera fecha pedible.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        cliente_solicitante.get(url("solicitar"))
        post_horario(cliente_solicitante, fecha, [bloque(fecha, "08:10")])
        post_datos(cliente_solicitante)

    try:
        with fases.ejecucion():
            # Guardar en Reglas los términos `"Respetar el horario y dejar la sala ordenada."`.
            _guardar_reglas(client, terminos="Respetar el horario y dejar la sala ordenada.")
            # Realizar `GET` a `/solicitar/?paso=3` y leer la región `"Términos y condiciones"`.
            region = dom(cliente_solicitante.get(url("solicitar", paso=3))).primero(
                "div", clase="terminos", aria_label="Términos y condiciones")

        with fases.verificacion():
            # La región muestra exactamente el texto nuevo.
            assert region is not None and region.texto == "Respetar el horario y dejar la sala ordenada."
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac5_003_formato_y_caracteres_especiales(fases):
    """[AC5-003] Formato y caracteres especiales del texto."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante con el asistente en el paso 3.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        cliente_solicitante.get(url("solicitar"))
        post_horario(cliente_solicitante, fecha, [bloque(fecha, "08:10")])
        post_datos(cliente_solicitante)
        texto = "Primera línea: «uso responsable».\nSegunda línea <script>alert(1)</script> & ñandú."

    try:
        with fases.ejecucion():
            # Guardar términos con dos líneas, comillas angulares, `<script>` y caracteres especiales.
            _guardar_reglas(client, terminos=texto)
            # Realizar `GET` a `/solicitar/?paso=3` y leer la región de términos y su HTML.
            respuesta = cliente_solicitante.get(url("solicitar", paso=3))
            region = dom(respuesta).primero("div", clase="terminos")
            html = respuesta.content.decode("utf-8")

        with fases.verificacion():
            # El texto se guarda tal cual.
            assert Parametros.cargar().terminos == texto
            # Las dos líneas quedan separadas por un solo salto de línea (`<br>`), en su orden.
            assert len(region.buscar("br")) == 1, "Las dos líneas no quedan separadas por un solo salto"
            assert region.texto.index("Primera línea") < region.texto.index("Segunda línea")
            # El `<script>` se muestra como texto escapado y no como etiqueta.
            assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
            assert region.primero("script") is None
            # Los caracteres especiales se conservan.
            assert "«uso responsable»" in region.texto and "ñandú" in region.texto
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac5_004_terminos_vacios(fases):
    """[AC5-004] Términos vacíos."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        # Términos vigentes `"Respetar el horario y dejar la sala ordenada."`.
        parametros = Parametros.cargar()
        parametros.terminos = "Respetar el horario y dejar la sala ordenada."
        parametros.save()
        registros = CambioParametro.objects.count()

    try:
        with fases.ejecucion():
            # Guardar en Reglas los términos vacíos y después con solo espacios.
            respuestas = [_guardar_reglas(client, terminos=""), _guardar_reglas(client, terminos="   ")]

        with fases.verificacion():
            # Ninguno de los dos guardados muestra el aviso de cambios guardados.
            for respuesta in respuestas:
                assert not any("guardado" in aviso for aviso in avisos(dom(respuesta))), "Se guardaron términos vacíos"
            # Cada uno muestra el aviso `"Corrige lo marcado en rojo. No se guardó nada."` y un error en el campo de los términos.
            errores = []
            for respuesta in respuestas:
                assert CORREGIR in avisos(dom(respuesta))
                seccion = next(s for s in dom(respuesta).buscar("section")
                               if s.primero("h2") is not None and s.primero("h2").texto == "Términos y condiciones")
                assert seccion.primero("p", clase="error") is not None
                errores.append(seccion.primero("p", clase="error").texto)
            # El error dice `"Escribe los términos y condiciones. Sin ellos nadie puede enviar una solicitud."`.
            assert errores == ["Escribe los términos y condiciones. Sin ellos nadie puede enviar una solicitud."] * 2
            # Los términos siguen siendo `"Respetar el horario y dejar la sala ordenada."`.
            assert Parametros.cargar().terminos == "Respetar el horario y dejar la sala ordenada."
            # No se agrega ningún registro de cambio.
            assert CambioParametro.objects.count() == registros
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los registros de cambio y el administrador.
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC6 — Otros parámetros configurables
# ---------------------------------------------------------------------------

@pytest.mark.decision_pendiente
def test_ac6_001_tope_de_reservas_por_usuario(fases):
    """[AC6-001] Tope de reservas por usuario."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas un tope de reservas por usuario, distinto del tope mensual de bloques.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # El tope de reservas queda guardado y se aplica a las solicitudes nuevas.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


@pytest.mark.decision_pendiente
def test_ac6_002_duracion_minima_de_una_reserva(fases):
    """[AC6-002] Duración mínima de una reserva."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas una duración mínima de reserva.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # La duración mínima queda guardada y se aplica al solicitar.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


@pytest.mark.decision_pendiente
def test_ac6_003_periodicidad_de_resolucion(fases):
    """[AC6-003] Periodicidad de resolución de las solicitudes."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Guardar en Reglas cada cuánto se resuelven las solicitudes.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # La periodicidad queda guardada y el sistema la respeta.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC7 — Límite de bloques por oficina y por persona
# ---------------------------------------------------------------------------

def test_ac7_001_limite_de_bloques_por_persona(fases):
    """[AC7-001] Límite de bloques por persona."""
    with fases.setup():
        # Administrador con sesión iniciada y tope mensual por persona de `1` bloque.
        admin = _admin()
        client = cliente(admin)
        _guardar_reglas(client, tope_mensual=1)
        # Área activa `"Decanatura"` y solicitante con sesión iniciada, con una solicitud aceptada de un bloque en la primera fecha pedible.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        previa = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")],
                                   estado=Solicitud.EstadoValidacion.ACEPTADA)
        # Validador con sesión iniciada.
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        cliente_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Enviar como solicitante otra solicitud de un bloque del mismo mes y revisar cómo llega al validador.
            enviar_solicitud(cliente_solicitante, fecha, [bloque(fecha, "09:40")])
            panel = datos_json(cliente_validador.get(url("panel_validador")), "datos-panel")

        with fases.verificacion():
            # La segunda solicitud se registra y llega marcada al validador por superar el tope mensual, que cuenta las pendientes y las aceptadas.
            nueva = Solicitud.objects.exclude(pk=previa.pk).get(solicitante=solicitante)
            assert nueva.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            assert nueva.sobre_tope_mensual, "La solicitud que supera el tope no quedó marcada."
            fila = next((s for s in panel["solicitudes"] if s["id"] == nueva.pk), None)
            assert fila is not None and "Supera el tope mensual" in fila["marcas"], "El validador no ve la marca."
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, cliente_solicitante, cliente_validador)
            # Eliminar las solicitudes, los registros de cambio, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante, validador], areas=[area])


def test_ac7_002_limite_de_bloques_por_oficina(fases):
    """[AC7-002] Límite de bloques por oficina."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Dos solicitantes de `"Decanatura"` con sesión iniciada.
        personas = [crear_usuario(c, areas=[area]) for c in ("ana@uach.cl", "bruno@uach.cl")]
        clientes = [cliente(p) for p in personas]
        # Límite mensual de `1` bloque configurado para `"Decanatura"`.

    try:
        with fases.ejecucion():
            # Enviar en el mismo mes una solicitud de un bloque de cada solicitante y revisar cómo llega al validador.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # La segunda solicitud se registra y llega marcada al validador: el límite suma los bloques pendientes y aceptados de todas las personas del área en el mes calendario.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, *clientes)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, *personas], areas=[area])


def test_ac7_003_limite_de_bloques_por_solicitud(fases):
    """[AC7-003] Límite de bloques por solicitud."""
    with fases.setup():
        # Máximo de `2` bloques por solicitud y tope mensual por persona de `8` en la configuración vigente.
        parametros = Parametros.cargar()
        parametros.max_bloques_solicitud = 2
        parametros.tope_mensual = 8
        parametros.save()
        # Área activa `"Decanatura"` y solicitante con sesión iniciada.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        # Validador con sesión iniciada.
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        cliente_validador = cliente(validador)

    try:
        with fases.ejecucion():
            # Enviar como solicitante una solicitud con los tres primeros bloques de la primera fecha pedible y revisar cómo llega al validador.
            enviar_solicitud(cliente_solicitante, fecha, [bloque(fecha, h) for h in ("08:10", "09:40", "11:10")])
            panel = datos_json(cliente_validador.get(url("panel_validador")), "datos-panel")

        with fases.verificacion():
            # La solicitud se registra pendiente, con sus tres bloques.
            solicitud = Solicitud.objects.filter(solicitante=solicitante).first()
            assert solicitud is not None, "La solicitud que supera el máximo no se registró"
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            assert solicitud.solicitudes_bloques.count() == 3
            # Llega al validador con la marca `"Supera el máximo por solicitud"` y ninguna otra.
            fila = next((s for s in panel["solicitudes"] if s["id"] == solicitud.pk), None)
            assert fila is not None, "La solicitud no llegó al panel del validador"
            assert fila.get("marcas") == ["Supera el máximo por solicitud"], f"Marcas que ve el validador: {fila.get('marcas')}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(cliente_solicitante, cliente_validador)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])
