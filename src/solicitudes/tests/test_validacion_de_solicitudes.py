"""US-07: Panel de validación de solicitudes."""

from datetime import datetime, time, timedelta
from unittest import mock

import pytest
from django.core import mail
from django.utils import timezone

from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
from personas.models import Rol
from solicitudes.models import Solicitud
from utiles_pruebas import (
    bloque, cerrar, cliente, crear_area, crear_usuario, datos_json, dom, eliminar, enviar_solicitud, fecha_base,
    marcar_bloques, post_datos, post_horario, solicitud_directa, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us07]

MOTIVO = "La sala está ocupada por otra actividad."
FALTA_MOTIVO = "Escribe el motivo del rechazo (mínimo 10 caracteres)."
YA_RESUELTA = "Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."
EstadoV = Solicitud.EstadoValidacion
FALTA_MOTIVO_OTRAS = ("Escribe el motivo del rechazo de las otras solicitudes (mínimo 10 caracteres). "
                      "Si no las ves, recarga la página.")


def _recordar(url_base):
    """Corre la tarea programada. Se importa aquí, no en el módulo: la tarea llega con US-03."""
    from solicitudes.services import recordar_confirmaciones
    return recordar_confirmaciones(url_base)


def _reloj_en(fecha, hora=time(10, 0)):
    """Fija la hora del servidor en `fecha` a `hora`."""
    return mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(datetime.combine(fecha, hora)))


def _validador(correo="validador@uach.cl", nombre="Vera"):
    return crear_usuario(correo, roles=[Rol.VALIDADOR], nombre=nombre, apellido="Valida")


def _resolver(client, solicitud, accion, motivo="", **extra):
    return client.post(url("resolver_solicitud"), {"accion": accion, "solicitud": solicitud.pk, "motivo": motivo, **extra})


def _panel(client, nombre="panel_validador"):
    """Los datos que el panel entrega a su componente (`datos-panel`)."""
    return datos_json(client.get(url(nombre)), "datos-panel")


def _de(datos, solicitud):
    return next((s for s in datos["solicitudes"] if s["id"] == solicitud.pk), None)


# ---------------------------------------------------------------------------
# AC1 — Listado de solicitudes pendientes
# ---------------------------------------------------------------------------

def test_ac1_001_datos_de_cada_solicitud_pendiente(fases):
    """[AC1-001] Datos de cada solicitud pendiente (Happy Path)."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Solicitud pendiente de `"Rosa Pérez"` para los bloques de las 08:10 y 09:40 de la primera fecha pedible, motivo `"Grabación de clase"` y 2 personas.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Pérez")
        fecha = fecha_base()
        b1, b2 = bloque(fecha, "08:10"), bloque(fecha, "09:40")
        solicitud = solicitud_directa(solicitante, area, fecha, [b1, b2], motivo="Grabación de clase", personas=2)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)
            fila = _de(datos, solicitud)
            area_de = {a["id"]: a["nombre"] for a in datos["areas"]}
            horario = {b["id"]: (b["inicio"], b["termino"]) for b in datos["bloques"]}

        with fases.verificacion():
            # La solicitud está entre las pendientes con el solicitante `"Rosa Pérez"` y el área `"Decanatura"`.
            assert fila is not None
            assert fila["encargado"]["nombre"] == "Rosa Pérez"
            assert area_de[fila["area"]] == "Decanatura"
            # Lleva la fecha pedida y los bloques `08:10 - 09:40` y `09:40 - 11:10`.
            assert fila["fecha"] == fecha.isoformat()
            assert sorted(horario[b["bloque"]] for b in fila["bloques"]) == [("08:10", "09:40"), ("09:40", "11:10")]
            # Lleva el motivo `"Grabación de clase"` y `2` personas.
            assert fila["motivo"] == "Grabación de clase" and fila["personas"] == 2
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


def test_ac1_002_solo_solicitudes_pendientes(fases):
    """[AC1-002] Solo solicitudes pendientes por resolver."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Solicitudes del mismo solicitante en la primera fecha pedible: pendiente, aceptada, rechazada y retirada.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        fecha = fecha_base()
        pendiente = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        otras = [solicitud_directa(solicitante, area, fecha, [bloque(fecha, hora)], estado=estado)
                 for hora, estado in (("09:40", EstadoV.ACEPTADA), ("11:10", EstadoV.RECHAZADA),
                                      ("14:10", EstadoV.RETIRADA))]

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las solicitudes por resolver y las reservadas del calendario.
            datos = _panel(client)
            ids = [s["id"] for s in datos["solicitudes"]]

        with fases.verificacion():
            # Solo aparece la solicitud pendiente.
            assert ids == [pendiente.pk]
            # La aceptada figura entre las reservadas, ocupando su bloque; la rechazada y la retirada no figuran en ninguna parte.
            aceptada, rechazada, retirada = otras
            reservadas = {r["id"]: r for r in datos["reservadas"]}
            assert aceptada.pk in reservadas
            assert reservadas[aceptada.pk]["fecha"] == fecha.isoformat()
            assert reservadas[aceptada.pk]["bloques"] == [bloque(fecha, "09:40").pk]
            assert rechazada.pk not in reservadas and retirada.pk not in reservadas
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


def test_ac1_003_ninguna_pendiente_fuera_de_alcance(fases):
    """[AC1-003] Ninguna solicitud pendiente fuera de alcance."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Una solicitud pendiente tres semanas después de la primera fecha pedible.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        fecha = fecha_base()
        lejana = solicitud_directa(solicitante, area, fecha + timedelta(weeks=3), [bloque(fecha, "08:10")])
        # Otra pendiente cuyo bloque de las 09:40 se desactivó después de pedirlo.
        quitado = bloque(fecha, "09:40")
        sin_bloque = solicitud_directa(solicitante, area, fecha, [quitado])
        marcar_bloques([quitado], activo=False)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las solicitudes, las semanas y los bloques del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Ambas solicitudes están por resolver.
            assert _de(datos, lejana) is not None and _de(datos, sin_bloque) is not None
            # La semana de la solicitud lejana está entre las semanas que recorre el panel.
            lunes = lejana.fecha - timedelta(days=lejana.fecha.weekday())
            assert lunes.isoformat() in datos["semanas"]
            # El bloque desactivado sigue descrito con su horario `09:40 - 11:10`.
            descrito = next((b for b in datos["bloques"] if b["id"] == quitado.pk), None)
            assert descrito is not None, "El panel no describe el bloque desactivado"
            assert (descrito["inicio"], descrito["termino"]) == ("09:40", "11:10")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Reactivar el bloque y eliminar las solicitudes, los usuarios y el área de prueba.
            marcar_bloques([quitado], activo=True)
            eliminar(usuarios=[validador, solicitante], areas=[area])


def test_ac1_004_acceso_restringido(fases):
    """[AC1-004] Acceso restringido al validador y al administrador."""
    with fases.setup():
        # Área activa `"Decanatura"` y cuentas de validador, administrador, solicitante y personal de apoyo con sesión iniciada.
        area = crear_area("Decanatura")
        validador = _validador()
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])
        clientes = {"validador": cliente(validador), "admin": cliente(admin), "solicitante": cliente(solicitante),
                    "apoyo": cliente(apoyo), "anónimo": cliente()}
        # Configuración de la sala ya creada, como queda en producción desde la primera vez que se lee.
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` con cada cliente, y a `/configuracion/validacion/` como administrador.
            panel = {k: c.get(url("panel_validador")) for k, c in clientes.items()}
            pestana = clientes["admin"].get(url("panel_validacion"))

        with fases.verificacion():
            # El validador abre el panel (`200 OK`) y el administrador abre su pestaña Validación (`200 OK`).
            assert panel["validador"].status_code == 200
            assert pestana.status_code == 200
            # El solicitante, el personal de apoyo, el cliente sin sesión y el administrador, que no tiene el rol de validador, son redirigidos con `302` a `/validacion/entrar/`.
            for nombre in ("solicitante", "apoyo", "anónimo", "admin"):
                assert panel[nombre].status_code == 302, nombre
                assert panel[nombre]["Location"].startswith("/validacion/entrar/"), nombre
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[validador, admin, solicitante, apoyo], areas=[area])


def test_ac1_005_robustez_ante_caracteres_maliciosos(fases):
    """[AC1-005] Robustez ante caracteres especiales o maliciosos."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Solicitud pendiente de un solicitante de nombre `"<b>Rosa</b>"` con motivo `"<script>alert(1)</script> & «ñ»"`.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area], nombre="<b>Rosa</b>")
        fecha = fecha_base()
        motivo = "<script>alert(1)</script> & «ñ»"
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")], motivo=motivo)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer su HTML y sus datos.
            respuesta = client.get(url("panel_validador"))
            html = respuesta.content.decode("utf-8")
            fila = _de(datos_json(respuesta, "datos-panel"), solicitud)

        with fases.verificacion():
            # El HTML no contiene el `<script>` ni el `<b>` del usuario sin escapar.
            assert "<script>alert(1)</script>" not in html
            assert "<b>Rosa</b>" not in html
            # Los datos conservan el texto original, para mostrarlo como texto.
            assert fila["motivo"] == motivo
            assert fila["encargado"]["nombre"] == "<b>Rosa</b>"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


def test_ac1_006_panel_en_fin_de_semana(fases):
    """[AC1-006] Panel en fin de semana con una pendiente de ese fin de semana."""
    with fases.setup():
        # Área activa `"Decanatura"` y una solicitud pendiente por el bloque de las 08:10 de la primera fecha pedible, cambiada con `update()` al sábado de esa semana, como queda al editarla desde la administración de Django.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        fecha = fecha_base()
        sabado = fecha + timedelta(days=5 - fecha.weekday())
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        Solicitud.objects.filter(pk=solicitud.pk).update(fecha=sabado)
        # Reloj fijado en ese sábado a las 10:00.
        reloj = _reloj_en(sabado)
        reloj.start()
        # Validador con sesión iniciada; su cliente HTTP entrega un error interno como respuesta `500`.
        validador = _validador()
        client = cliente(validador)
        client.raise_request_exception = False

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/`.
            respuesta = client.get(url("panel_validador"))

        with fases.verificacion():
            # El panel abre (`200 OK`).
            assert respuesta.status_code == 200, (
                f"El panel responde {respuesta.status_code} en fin de semana con una pendiente de ese día")
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac1_007_carga_panel_con_120_pendientes(fases, servidor):
    """[AC1-007] Panel con 120 solicitudes pendientes abierto por seis validadores a la vez."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"` y 40 solicitantes (`"Persona 01"` a `"Persona 40"`), 20 de cada área.
        areas = [crear_area("Decanatura"), crear_area("Educación Continua")]
        solicitantes = [crear_usuario(f"persona{n:02d}@uach.cl", areas=[areas[n % 2]], nombre=f"Persona {n:02d}")
                        for n in range(1, 41)]
        # 120 solicitudes pendientes, tres por solicitante, en los diez días hábiles de las dos primeras semanas pedibles: cada uno de los 60 horarios lo piden dos personas. Cada solicitud tiene su propio motivo (`"Motivo 001"` a `"Motivo 120"`) y de 1 a 5 personas.
        lunes = fecha_base()
        dias = [lunes + timedelta(days=d) for d in (0, 1, 2, 3, 4, 7, 8, 9, 10, 11)]
        horas = (("08:10", "09:40"), ("09:40", "11:10"), ("11:10", "12:40"),
                 ("14:10", "15:40"), ("15:40", "17:10"), ("17:10", "18:40"))
        esperadas = {}
        for i in range(120):
            n = i % 40 + 1
            dia, (inicio, termino) = dias[i % 10], horas[(i // 10) % 6]
            motivo, personas = f"Motivo {i + 1:03d}", i % 5 + 1
            solicitud = solicitud_directa(solicitantes[n - 1], areas[n % 2], dia, [bloque(dia, inicio)],
                                          motivo=motivo, personas=personas)
            esperadas[solicitud.pk] = (f"Persona {n:02d}", ("Decanatura", "Educación Continua")[n % 2], dia.isoformat(),
                                       [(inicio, termino)], motivo, personas)
        # Seis validadores, cada uno con sesión iniciada en un cliente HTTP del servidor simulado.
        validadores = [_validador(f"validador{n}@uach.cl", f"Validador {n}") for n in range(1, 7)]
        clientes = [servidor.cliente(v) for v in validadores]

    try:
        with fases.ejecucion():
            # Realizar juntos los seis `GET` a `/validador/`.
            consultas = servidor.atender([lambda c=c: c.get(url("panel_validador")) for c in clientes])

        with fases.verificacion():
            # Los seis paneles retornan `200 OK`; ninguno falla ni responde `500`.
            distintos = [a for a in consultas if a.estado != 200]
            assert len(consultas) == 6 and not distintos, f"{len(distintos)} de 6 paneles no respondieron 200: {distintos}"
            paneles = [datos_json(a.respuesta, "datos-panel") for a in consultas]
            # Cada panel trae exactamente 120 solicitudes por resolver.
            cantidades = [len(p["solicitudes"]) for p in paneles]
            assert cantidades == [120] * 6, f"Solicitudes por resolver en cada panel: {cantidades}"
            # En cada panel, cada solicitud lleva su propio solicitante, área, fecha, bloque, motivo y cantidad de personas.
            for panel in paneles:
                area_de = {a["id"]: a["nombre"] for a in panel["areas"]}
                horario = {b["id"]: (b["inicio"], b["termino"]) for b in panel["bloques"]}
                mostradas = {s["id"]: (s["encargado"]["nombre"], area_de.get(s["area"]), s["fecha"],
                                       [horario.get(b["bloque"]) for b in s["bloques"]], s["motivo"], s["personas"])
                             for s in panel["solicitudes"]}
                malas = [(esperada, mostradas.get(pk)) for pk, esperada in esperadas.items() if mostradas.get(pk) != esperada]
                assert not malas, f"{len(malas)} de 120 solicitudes faltan o llevan otros datos (pedida, mostrada): {malas[:2]}"
            # Cada panel llega en menos de `5` segundos, contando la espera.
            demora = max(a.segundos for a in consultas)
            assert demora < 5, f"El panel más lento tardó {demora:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[*validadores, *solicitantes], areas=areas)


def test_ac1_008_marcas_de_las_que_superan_un_limite(fases):
    """[AC1-008] Marcas de las solicitudes que superan un límite."""
    with fases.setup():
        from configuracion.models import Parametros

        # Máximo de `2` bloques por solicitud y tope mensual por persona de `3` en la configuración vigente.
        parametros = Parametros.cargar()
        parametros.max_bloques_solicitud = 2
        parametros.tope_mensual = 3
        parametros.save()
        # Área activa `"Decanatura"` y tres solicitantes, cada uno con sesión iniciada en su propio cliente HTTP.
        area = crear_area("Decanatura")
        personas = [crear_usuario(f"{n}@uach.cl", areas=[area], nombre=n.capitalize()) for n in ("uno", "dos", "tres")]
        clientes = [cliente(p) for p in personas]
        # Tres solicitudes enviadas para la primera fecha pedible, una por solicitante: A con dos bloques, B con tres y C con cuatro.
        fecha = fecha_base()
        horas = ("08:10", "09:40", "11:10", "14:10")
        for c, cuantos in zip(clientes, (2, 3, 4)):
            enviar_solicitud(c, fecha, [bloque(fecha, h) for h in horas[:cuantos]])
        a, b, c = [Solicitud.objects.get(solicitante=p) for p in personas]
        # Validador con sesión iniciada.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las marcas de cada solicitud.
            datos = _panel(client)
            marcas = {s["id"]: sorted(s.get("marcas", [])) for s in datos["solicitudes"]}

        with fases.verificacion():
            # Las tres solicitudes están entre las pendientes.
            assert set(marcas) == {a.pk, b.pk, c.pk}
            # A no lleva marcas.
            assert marcas[a.pk] == []
            # B lleva solo la marca `"Supera el máximo por solicitud"`.
            assert marcas[b.pk] == ["Supera el máximo por solicitud"]
            # C lleva las dos: `"Supera el máximo por solicitud"` y `"Supera el tope mensual"`.
            assert marcas[c.pk] == ["Supera el máximo por solicitud", "Supera el tope mensual"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, *clientes)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Solicitudes en competencia mostradas juntas
# ---------------------------------------------------------------------------

def test_ac2_001_competencia_por_el_mismo_bloque(fases):
    """[AC2-001] Dos o más solicitudes por el mismo bloque y fecha (Happy Path)."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Tres solicitantes con una solicitud pendiente cada uno para el bloque de las 08:10 de la primera fecha pedible.
        fecha = fecha_base()
        pedido = bloque(fecha, "08:10")
        solicitantes = [crear_usuario(f"persona{i}@uach.cl", areas=[area], nombre=f"Persona {i}") for i in range(3)]
        solicitudes = [solicitud_directa(s, area, fecha, [pedido], motivo=f"Motivo {i}") for i, s in enumerate(solicitantes)]

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las pendientes.
            datos = _panel(client)

        with fases.verificacion():
            # Agrupadas por fecha y bloque, las tres quedan en el mismo grupo.
            grupos = {}
            for s in datos["solicitudes"]:
                for b in s["bloques"]:
                    grupos.setdefault((s["fecha"], b["bloque"]), []).append(s)
            grupo = grupos[(fecha.isoformat(), pedido.pk)]
            assert sorted(s["id"] for s in grupo) == sorted(s.pk for s in solicitudes)
            # Cada una lleva su solicitante y su motivo para compararlas.
            assert sorted((s["encargado"]["nombre"], s["motivo"]) for s in grupo) == [
                ("Persona 0", "Motivo 0"), ("Persona 1", "Motivo 1"), ("Persona 2", "Motivo 2")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *solicitantes], areas=[area])


def test_ac2_002_mismo_bloque_en_fechas_distintas(fases):
    """[AC2-002] Mismo bloque en fechas distintas."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Dos solicitudes pendientes del bloque de las 08:10 del lunes, en semanas distintas.
        fecha = fecha_base()
        uno = crear_usuario("uno@uach.cl", areas=[area])
        dos = crear_usuario("dos@uach.cl", areas=[area])
        a = solicitud_directa(uno, area, fecha, [bloque(fecha, "08:10")])
        b = solicitud_directa(dos, area, fecha + timedelta(weeks=1), [bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer la fecha y el bloque de cada una.
            datos = _panel(client)
            claves = {s["id"]: (s["fecha"], s["bloques"][0]["bloque"]) for s in datos["solicitudes"]}

        with fases.verificacion():
            # Piden el mismo bloque, una en la primera fecha pedible y otra una semana después, así que no forman un mismo grupo.
            assert claves[a.pk][1] == claves[b.pk][1]
            assert claves[a.pk][0] == fecha.isoformat()
            assert claves[b.pk][0] == (fecha + timedelta(weeks=1)).isoformat()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, uno, dos], areas=[area])


def test_ac2_003_coincidencia_en_uno_de_varios_bloques(fases):
    """[AC2-003] Solicitudes de varios bloques que coinciden en uno."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Solicitud A de los bloques de las 08:10 y 09:40, y solicitud B de los de las 09:40 y 11:10, misma fecha.
        fecha = fecha_base()
        b1, b2, b3 = bloque(fecha, "08:10"), bloque(fecha, "09:40"), bloque(fecha, "11:10")
        uno = crear_usuario("uno@uach.cl", areas=[area])
        dos = crear_usuario("dos@uach.cl", areas=[area])
        a = solicitud_directa(uno, area, fecha, [b1, b2])
        b = solicitud_directa(dos, area, fecha, [b2, b3])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los bloques de cada una.
            datos = _panel(client)
            bloques_de = {s["id"]: sorted(x["bloque"] for x in s["bloques"]) for s in datos["solicitudes"]}

        with fases.verificacion():
            # Comparten el bloque de las 09:40 en la misma fecha.
            assert set(bloques_de[a.pk]) & set(bloques_de[b.pk]) == {b2.pk}
            # Cada una conserva sus otros bloques para mostrarlos.
            assert bloques_de[a.pk] == sorted([b1.pk, b2.pk])
            assert bloques_de[b.pk] == sorted([b2.pk, b3.pk])
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, uno, dos], areas=[area])


def test_ac2_004_orden_por_prioridad_del_area(fases):
    """[AC2-004] Orden por prioridad del área."""
    with fases.setup():
        # Validador con sesión iniciada y áreas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        validador = _validador()
        client = cliente(validador)
        alta = crear_area("Decanatura", prioridad=1)
        baja = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10, la de prioridad baja enviada primero.
        fecha = fecha_base()
        uno = crear_usuario("uno@uach.cl", areas=[baja])
        dos = crear_usuario("dos@uach.cl", areas=[alta])
        de_baja = solicitud_directa(uno, baja, fecha, [bloque(fecha, "08:10")])
        de_alta = solicitud_directa(dos, alta, fecha, [bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las pendientes y las áreas.
            datos = _panel(client)

        with fases.verificacion():
            # Cada solicitud trae su área, la prioridad de esa área y la hora de envío (`enviada`), que desempata.
            prioridad = {a["id"]: a["prioridad"] for a in datos["areas"]}
            assert prioridad[alta.pk] == 1 and prioridad[baja.pk] == 5
            grupo = sorted((s for s in datos["solicitudes"] if s["id"] in (de_baja.pk, de_alta.pk)),
                           key=lambda s: prioridad[s["area"]])
            assert all(s.get("enviada") for s in grupo)
            # Ordenadas por prioridad, la de `"Decanatura"` queda primero aunque se envió después.
            assert [s["id"] for s in grupo] == [de_alta.pk, de_baja.pk]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, uno, dos], areas=[alta, baja])


def test_ac2_005_solicitud_sin_competencia(fases):
    """[AC2-005] Solicitud sin competencia."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Una sola solicitud pendiente para el bloque de las 08:10 de la primera fecha pedible, y otra para el bloque de las 09:40 del mismo día.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        fecha = fecha_base()
        pedido = bloque(fecha, "08:10")
        sola = solicitud_directa(solicitante, area, fecha, [pedido])
        otra = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "09:40")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer las pendientes.
            datos = _panel(client)

        with fases.verificacion():
            # Es la única de su fecha y bloque: no forma grupo con otras, aunque la del bloque de las 09:40 también está en el panel.
            mismas = [s for s in datos["solicitudes"] if s["fecha"] == fecha.isoformat()
                      and any(b["bloque"] == pedido.pk for b in s["bloques"])]
            assert [s["id"] for s in mismas] == [sola.pk]
            assert _de(datos, otra) is not None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Una sola aprobación por bloque y fecha
# ---------------------------------------------------------------------------

def _competencia(nombres=("uno", "dos")):
    """Área, solicitantes y una solicitud pendiente de cada uno por el bloque de las 08:10."""
    area = crear_area("Decanatura")
    fecha = fecha_base()
    personas = [crear_usuario(f"{n}@uach.cl", areas=[area], nombre=n.capitalize()) for n in nombres]
    solicitudes = [solicitud_directa(p, area, fecha, [bloque(fecha, "08:10")]) for p in personas]
    return area, personas, solicitudes


def test_ac3_001_aprobacion_en_competencia(fases):
    """[AC3-001] Aprobación de una solicitud en competencia (Happy Path)."""
    with fases.setup():
        # Validador con sesión iniciada.
        validador = _validador()
        client = cliente(validador)
        # Dos solicitudes pendientes en la primera fecha pedible: A por el bloque de las 08:10, y B por los de las 08:10 y 11:10.
        area, personas, (a,) = _competencia(("uno",))
        personas.append(crear_usuario("dos@uach.cl", areas=[area], nombre="Dos"))
        b = solicitud_directa(personas[1], area, a.fecha, [bloque(a.fecha, "08:10"), bloque(a.fecha, "11:10")])
        # Dos solicitudes que no compiten con A: C por el bloque de las 09:40 de esa fecha y D por el de las 08:10 una semana después.
        tres = crear_usuario("tres@uach.cl", areas=[area])
        cuatro = crear_usuario("cuatro@uach.cl", areas=[area])
        c = solicitud_directa(tres, area, a.fecha, [bloque(a.fecha, "09:40")])
        d = solicitud_directa(cuatro, area, a.fecha + timedelta(weeks=1), [bloque(a.fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Aprobar A con el motivo `"La sala está ocupada por otra actividad."` para la otra.
            respuesta = _resolver(client, a, "aprobar", MOTIVO)

        with fases.verificacion():
            # La respuesta retorna `200 OK` con `{"ok": true}`.
            assert respuesta.status_code == 200 and respuesta.json() == {"ok": True}
            # A queda aceptada y B rechazada entera con ese motivo, con sus dos bloques, aunque nadie más pedía el de las 11:10.
            for solicitud in (a, b, c, d):
                solicitud.refresh_from_db()
            assert a.estado_validacion == EstadoV.ACEPTADA
            assert b.estado_validacion == EstadoV.RECHAZADA and b.motivo_resolucion == MOTIVO
            assert b.solicitudes_bloques.count() == 2, "B no se rechazó entera"
            # C y D siguen pendientes: aprobar A no toca las que no comparten su bloque y su fecha.
            assert c.estado_validacion == EstadoV.PENDIENTE, "Aprobar A rechazó una solicitud de otro bloque del mismo día"
            assert d.estado_validacion == EstadoV.PENDIENTE, "Aprobar A rechazó una solicitud del mismo bloque en otra fecha"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas, tres, cuatro], areas=[area])


def test_ac3_002_segunda_aprobacion_del_mismo_bloque(fases):
    """[AC3-002] Segunda aprobación del mismo bloque y fecha."""
    with fases.setup():
        # Validador con sesión iniciada.
        validador = _validador()
        client = cliente(validador)
        # B pendiente por los bloques de las 08:10 y las 09:40, y A aceptada solo por el de las 09:40: el choque está en el segundo bloque de B.
        area = crear_area("Decanatura")
        fecha = fecha_base()
        personas = [crear_usuario(f"{n}@uach.cl", areas=[area], nombre=n.capitalize()) for n in ("uno", "dos")]
        b = solicitud_directa(personas[1], area, fecha, [bloque(fecha, "08:10"), bloque(fecha, "09:40")])
        a = solicitud_directa(personas[0], area, fecha, [bloque(fecha, "09:40")])
        Solicitud.objects.filter(pk=a.pk).update(estado_validacion=EstadoV.ACEPTADA)

    try:
        with fases.ejecucion():
            # Intentar aprobar B.
            respuesta = _resolver(client, b, "aprobar")

        with fases.verificacion():
            # La respuesta retorna `400 Bad Request` con `"Uno de sus bloques ya está aprobado para otra solicitud ese día."`.
            assert respuesta.status_code == 400
            assert respuesta.json()["error"] == "Uno de sus bloques ya está aprobado para otra solicitud ese día."
            # B sigue pendiente.
            b.refresh_from_db()
            assert b.estado_validacion == EstadoV.PENDIENTE
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac3_003_aprobaciones_simultaneas(fases):
    """[AC3-003] Aprobaciones simultáneas de dos validadores."""
    with fases.setup():
        # Dos validadores con sesión iniciada, cada uno con el panel ya abierto.
        v1, v2 = _validador(), _validador("validador2@uach.cl", "Valentina")
        c1, c2 = cliente(v1), cliente(v2)
        # Dos solicitudes pendientes, A y B, por el bloque de las 08:10.
        area, personas, (a, b) = _competencia()

    try:
        with fases.ejecucion():
            # El primer validador aprueba A.
            primera = _resolver(c1, a, "aprobar", MOTIVO)
            # El segundo, con la pantalla de antes, aprueba B.
            segunda = _resolver(c2, b, "aprobar", MOTIVO)

        with fases.verificacion():
            # La primera aprobación responde `200 OK`.
            assert primera.status_code == 200
            # La segunda responde `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
            assert segunda.status_code == 400 and segunda.json()["error"] == YA_RESUELTA
            # Solo A queda aceptada.
            aceptadas = list(Solicitud.objects.filter(pk__in=[a.pk, b.pk], estado_validacion=EstadoV.ACEPTADA))
            assert aceptadas == [a]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(c1, c2)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[v1, v2, *personas], areas=[area])


def test_ac3_004_solicitud_ya_resuelta_o_retirada(fases):
    """[AC3-004] Solicitud ya resuelta o retirada."""
    with fases.setup():
        # Validador con sesión iniciada y área activa `"Decanatura"`.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        # Una solicitud ya rechazada desde el panel por otro validador y otra retirada por el solicitante.
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        fecha = fecha_base()
        rechazada = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        otro = _validador("otro@uach.cl", "Otro")
        cliente_otro = cliente(otro)
        _resolver(cliente_otro, rechazada, "rechazar", MOTIVO)
        retirada = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "09:40")], estado=EstadoV.RETIRADA)

    try:
        with fases.ejecucion():
            # Intentar aprobar ambas.
            respuestas = [_resolver(client, s, "aprobar") for s in (rechazada, retirada)]

        with fases.verificacion():
            # Ambas responden `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
            for respuesta in respuestas:
                assert respuesta.status_code == 400 and respuesta.json()["error"] == YA_RESUELTA
            # Ninguna cambia de estado.
            rechazada.refresh_from_db()
            retirada.refresh_from_db()
            assert rechazada.estado_validacion == EstadoV.RECHAZADA and rechazada.resuelta_por == otro
            assert retirada.estado_validacion == EstadoV.RETIRADA
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otro)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, otro, solicitante], areas=[area])


def test_ac3_005_bloque_liberado_por_una_cancelacion(fases):
    """[AC3-005] Bloque liberado por una cancelación."""
    with fases.setup():
        # Validador con sesión iniciada.
        validador = _validador()
        client = cliente(validador)
        # Dos solicitudes por el bloque de las 08:10: A aceptada y luego cancelada, B pendiente.
        area, personas, (a, b) = _competencia()
        Solicitud.objects.filter(pk=a.pk).update(estado_validacion=EstadoV.ACEPTADA,
                                                 estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)

    try:
        with fases.ejecucion():
            # Aprobar B.
            respuesta = _resolver(client, b, "aprobar")

        with fases.verificacion():
            # La respuesta retorna `200 OK` y B queda aceptada para el mismo bloque y fecha.
            assert respuesta.status_code == 200
            b.refresh_from_db()
            assert b.estado_validacion == EstadoV.ACEPTADA
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac3_006_concurrencia_aprobaciones_en_el_mismo_instante(fases, servidor):
    """[AC3-006] Cuatro validadores aprueban en el mismo instante solicitudes que compiten."""
    with fases.setup():
        # Cuatro validadores, cada uno con sesión iniciada en su propio cliente HTTP.
        validadores = [_validador(f"validador{n}@uach.cl", f"Validador {n}") for n in range(1, 5)]
        clientes = [servidor.cliente(v) for v in validadores]
        # Área activa `"Decanatura"` y cuatro solicitantes.
        area = crear_area("Decanatura")
        solicitantes = [crear_usuario(f"rival{n}@uach.cl", areas=[area], nombre=f"Rival {n}") for n in range(1, 5)]
        # Cinco rondas, una por cada día de la primera semana pedible: en cada una, los cuatro solicitantes tienen una solicitud pendiente por el bloque de las 08:10.
        dias = [fecha_base() + timedelta(days=d) for d in range(5)]
        rondas = [[solicitud_directa(s, area, dia, [bloque(dia, "08:10")]) for s in solicitantes] for dia in dias]

    try:
        with fases.ejecucion():
            # En cada ronda, los cuatro validadores aprueban en el mismo instante una solicitud distinta, con el motivo `"La sala está ocupada por otra actividad."` para las otras.
            resultados = [
                servidor.a_la_vez(*[lambda c=c, s=s: _resolver(c, s, "aprobar", MOTIVO) for c, s in zip(clientes, rivales)])
                for rivales in rondas
            ]

        with fases.verificacion():
            # Ninguna aprobación falla ni responde `500`.
            malas = [a for aprobaciones in resultados for a in aprobaciones if a.estado is None or a.estado >= 500]
            assert not malas, f"{len(malas)} de 20 aprobaciones fallaron: {malas}"
            # En cada ronda, exactamente una aprobación responde `200 OK`.
            codigos = [[a.estado for a in aprobaciones] for aprobaciones in resultados]
            assert [c.count(200) for c in codigos] == [1] * 5, f"Códigos de las cuatro aprobaciones de cada ronda: {codigos}"
            # En cada ronda queda aceptada una sola solicitud: la que aprobó el validador que recibió el `200 OK`.
            estados = [[Solicitud.objects.get(pk=s.pk).estado_validacion for s in rivales] for rivales in rondas]
            aceptadas = [[i for i, estado in enumerate(ronda) if estado == EstadoV.ACEPTADA] for ronda in estados]
            assert aceptadas == [[c.index(200)] for c in codigos], (
                f"Posición de las aceptadas en cada ronda: {aceptadas}; códigos: {codigos}")
            # Las otras tres de cada ronda quedan rechazadas.
            rechazadas = [ronda.count(EstadoV.RECHAZADA) for ronda in estados]
            assert rechazadas == [3] * 5, f"Solicitudes rechazadas en cada ronda: {rechazadas}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los cuatro clientes HTTP.
            cerrar(*clientes)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[*validadores, *solicitantes], areas=[area])


def test_ac3_007_aviso_de_la_solicitud_aprobada(fases, django_capture_on_commit_callbacks):
    """[AC3-007] Aviso de la solicitud aprobada."""
    with fases.setup():
        # Validador con sesión iniciada y bandeja de correo vacía.
        validador = _validador()
        client = cliente(validador)
        mail.outbox.clear()
        # Una solicitud pendiente de `uno@uach.cl` por el bloque de las 08:10 de la primera fecha pedible.
        area, personas, (solicitud,) = _competencia(("uno",))
        # Otra solicitud pendiente, de `dos@uach.cl`, por el bloque de las 09:40 de esa fecha, que no compite con la primera.
        personas.append(crear_usuario("dos@uach.cl", areas=[area], nombre="Dos"))
        solicitud_directa(personas[1], area, solicitud.fecha, [bloque(solicitud.fecha, "09:40")])

    try:
        with fases.ejecucion():
            # Aprobar la solicitud de `uno@uach.cl`.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _resolver(client, solicitud, "aprobar")

        with fases.verificacion():
            # La respuesta retorna `200 OK` y la solicitud queda aceptada.
            assert respuesta.status_code == 200
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.ACEPTADA
            # Sale exactamente un correo, a `uno@uach.cl`.
            assert [m.to for m in mail.outbox] == [["uno@uach.cl"]], "El aviso de la aprobación no salió solo a quien la pidió"
            # Su asunto dice que la solicitud fue aceptada.
            correo = mail.outbox[0]
            assert "aceptada" in correo.subject.lower()
            # El texto nombra el número de la solicitud y su bloque, `"de 08:10 a 09:40"`.
            assert f"#{solicitud.pk}" in correo.body and "de 08:10 a 09:40" in correo.body
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Rechazo con motivo comunicado al solicitante
# ---------------------------------------------------------------------------

def test_ac4_001_rechazo_con_motivo(fases):
    """[AC4-001] Rechazo con motivo (Happy Path)."""
    with fases.setup():
        # Validador con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
        validador = _validador()
        client = cliente(validador)
        area, personas, (solicitud,) = _competencia(("uno",))

    try:
        with fases.ejecucion():
            # Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
            respuesta = _resolver(client, solicitud, "rechazar", MOTIVO)

        with fases.verificacion():
            # La respuesta retorna `200 OK`.
            assert respuesta.status_code == 200
            # La solicitud queda rechazada con ese motivo.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.RECHAZADA
            assert solicitud.motivo_resolucion == MOTIVO
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac4_002_rechazo_sin_motivo_suficiente(fases):
    """[AC4-002] Rechazo sin motivo o con un motivo insuficiente."""
    with fases.setup():
        # Validador con sesión iniciada y dos solicitudes pendientes por el bloque de las 08:10.
        validador = _validador()
        client = cliente(validador)
        area, personas, (solicitud, segunda) = _competencia()

    try:
        with fases.ejecucion():
            # Rechazar la primera sin motivo, con solo espacios, con `"Ocupada"` (7 caracteres) y con `"Sala llen"` (9 caracteres).
            respuestas = [_resolver(client, solicitud, "rechazar", m) for m in ("", "          ", "Ocupada", "Sala llen")]
            # Rechazar la segunda con `"Sala llena"` (10 caracteres).
            diez = _resolver(client, segunda, "rechazar", "Sala llena")

        with fases.verificacion():
            # Cada intento responde `400 Bad Request` con `"Escribe el motivo del rechazo (mínimo 10 caracteres)."`.
            for respuesta in respuestas:
                assert respuesta.status_code == 400 and respuesta.json()["error"] == FALTA_MOTIVO
            # La primera sigue pendiente y sin motivo.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.PENDIENTE and not solicitud.motivo_resolucion
            # La segunda responde `200 OK` y queda rechazada con `"Sala llena"`.
            segunda.refresh_from_db()
            assert diez.status_code == 200
            assert segunda.estado_validacion == EstadoV.RECHAZADA and segunda.motivo_resolucion == "Sala llena"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac4_003_motivo_comunicado_al_solicitante(fases, django_capture_on_commit_callbacks):
    """[AC4-003] Motivo comunicado al solicitante."""
    with fases.setup():
        # Validador con sesión iniciada, una solicitud pendiente de `uno@uach.cl` y bandeja de correo vacía.
        validador = _validador()
        client = cliente(validador)
        area, personas, (solicitud,) = _competencia(("uno",))
        cliente_solicitante = cliente(personas[0])
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
            with django_capture_on_commit_callbacks(execute=True):
                _resolver(client, solicitud, "rechazar", MOTIVO)
            # Como el solicitante, leer el motivo en `/solicitar/mis-solicitudes/`.
            motivo = dom(cliente_solicitante.get(url("mis_solicitudes"))).primero("p", clase="motivo-rechazo")

        with fases.verificacion():
            # Sale un correo a `uno@uach.cl` que incluye `"Motivo: La sala está ocupada por otra actividad."`.
            assert [m.to for m in mail.outbox] == [["uno@uach.cl"]]
            assert f"Motivo: {MOTIVO}" in mail.outbox[0].body
            # Su historial muestra el motivo del rechazo.
            assert motivo is not None and motivo.texto == MOTIVO
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac4_004_motivo_solo_al_solicitante_correspondiente(fases, django_capture_on_commit_callbacks):
    """[AC4-004] Motivo dirigido solo al solicitante correspondiente."""
    with fases.setup():
        # Validador con sesión iniciada y bandeja de correo vacía.
        validador = _validador()
        client = cliente(validador)
        mail.outbox.clear()
        # Solicitudes pendientes de `uno@uach.cl` (08:10) y de `dos@uach.cl` (09:40).
        area = crear_area("Decanatura")
        fecha = fecha_base()
        uno = crear_usuario("uno@uach.cl", areas=[area])
        dos = crear_usuario("dos@uach.cl", areas=[area])
        rechazada = solicitud_directa(uno, area, fecha, [bloque(fecha, "08:10")])
        otra = solicitud_directa(dos, area, fecha, [bloque(fecha, "09:40")])
        cliente_dos = cliente(dos)

    try:
        with fases.ejecucion():
            # Rechazar solo la de `uno@uach.cl` con el motivo `"La sala está ocupada por otra actividad."`.
            with django_capture_on_commit_callbacks(execute=True):
                _resolver(client, rechazada, "rechazar", MOTIVO)
            # Leer el historial de `dos@uach.cl`.
            historial_dos = cliente_dos.get(url("mis_solicitudes")).content.decode("utf-8")

        with fases.verificacion():
            # El único correo es para `uno@uach.cl`.
            assert [m.to for m in mail.outbox] == [["uno@uach.cl"]]
            # La solicitud de `dos@uach.cl` sigue pendiente, sin motivo, y su historial no muestra el motivo.
            otra.refresh_from_db()
            assert otra.estado_validacion == EstadoV.PENDIENTE and not otra.motivo_resolucion
            assert MOTIVO not in historial_dos
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_dos)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, uno, dos], areas=[area])


def test_ac4_005_motivo_al_aprobar_otra(fases, django_capture_on_commit_callbacks):
    """[AC4-005] Motivo de las solicitudes rechazadas al aprobar otra."""
    with fases.setup():
        # Validador con sesión iniciada y bandeja de correo vacía.
        validador = _validador()
        client = cliente(validador)
        mail.outbox.clear()
        # Tres solicitudes pendientes por el bloque de las 08:10: A, B y C.
        area, personas, (a, b, c) = _competencia(("uno", "dos", "tres"))

    try:
        with fases.ejecucion():
            # Aprobar A sin motivo.
            sin_motivo = _resolver(client, a, "aprobar")
            # Aprobar A con el motivo `"La sala está ocupada por otra actividad."`.
            with django_capture_on_commit_callbacks(execute=True):
                con_motivo = _resolver(client, a, "aprobar", MOTIVO)
            correos = {m.to[0]: m.body for m in mail.outbox}

        with fases.verificacion():
            # Sin motivo responde `400 Bad Request` con `"Escribe el motivo del rechazo de las otras solicitudes (mínimo 10 caracteres). Si no las ves, recarga la página."`.
            assert sin_motivo.status_code == 400
            assert sin_motivo.json()["error"] == FALTA_MOTIVO_OTRAS
            # Con motivo responde `200 OK`.
            assert con_motivo.status_code == 200
            # Salen exactamente tres correos, uno a cada solicitante; a B y a C les llega con `"Motivo: La sala está ocupada por otra actividad."`.
            assert sorted(m.to[0] for m in mail.outbox) == ["dos@uach.cl", "tres@uach.cl", "uno@uach.cl"]
            for correo in ("dos@uach.cl", "tres@uach.cl"):
                assert f"Motivo: {MOTIVO}" in correos[correo]
            # Al de A le llega la aprobación, sin motivo.
            assert "Motivo:" not in correos["uno@uach.cl"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Registro de cada resolución
# ---------------------------------------------------------------------------

def test_ac5_001_registro_de_validador_hora_y_motivo(fases):
    """[AC5-001] Registro de validador, hora y motivo (Happy Path)."""
    with fases.setup():
        # Validador con sesión iniciada y dos solicitudes pendientes de bloques distintos.
        validador = _validador()
        client = cliente(validador)
        area = crear_area("Decanatura")
        fecha = fecha_base()
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        aprobada = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        rechazada = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "09:40")])
        antes = timezone.now()

    try:
        with fases.ejecucion():
            # Aprobar la primera y rechazar la segunda con el motivo `"La sala está ocupada por otra actividad."`.
            _resolver(client, aprobada, "aprobar")
            _resolver(client, rechazada, "rechazar", MOTIVO)

        with fases.verificacion():
            # Ambas registran al validador y la hora de la resolución.
            aprobada.refresh_from_db()
            rechazada.refresh_from_db()
            for s in (aprobada, rechazada):
                assert s.resuelta_por == validador
                assert antes <= s.resuelta_en <= timezone.now()
            # La aprobada no lleva motivo y la rechazada lleva el suyo.
            assert aprobada.motivo_resolucion == "" and rechazada.motivo_resolucion == MOTIVO
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, solicitante], areas=[area])


def test_ac5_002_registro_de_rechazos_por_competencia(fases):
    """[AC5-002] Registro de los rechazos por competencia."""
    with fases.setup():
        # Validador con sesión iniciada y dos solicitudes pendientes, A y B, por el bloque de las 08:10.
        validador = _validador()
        client = cliente(validador)
        area, personas, (a, b) = _competencia()

    try:
        with fases.ejecucion():
            # Aprobar A con el motivo `"La sala está ocupada por otra actividad."` para B.
            _resolver(client, a, "aprobar", MOTIVO)

        with fases.verificacion():
            # B registra al mismo validador y la misma hora que A.
            a.refresh_from_db()
            b.refresh_from_db()
            assert b.resuelta_por == a.resuelta_por == validador
            assert b.resuelta_en == a.resuelta_en
            # B registra que el bloque se asignó a A.
            assert b.asignada_a_id == a.pk
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac5_003_resolucion_de_un_administrador(fases):
    """[AC5-003] Resolución hecha por un administrador."""
    with fases.setup():
        # Administrador con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR], nombre="Ana")
        client = cliente(admin)
        area, personas, (solicitud,) = _competencia(("uno",))

    try:
        with fases.ejecucion():
            # Aprobar la solicitud desde el panel como administrador.
            respuesta = _resolver(client, solicitud, "aprobar")

        with fases.verificacion():
            # La respuesta retorna `200 OK` y la resolución queda a nombre del administrador.
            assert respuesta.status_code == 200
            solicitud.refresh_from_db()
            assert solicitud.resuelta_por == admin
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, *personas], areas=[area])


def test_ac5_004_inmutabilidad_de_la_resolucion(fases):
    """[AC5-004] Inmutabilidad de la resolución."""
    with fases.setup():
        # Validador y superusuario con sesión iniciada, y una solicitud ya rechazada por el validador.
        validador = _validador()
        cliente_validador = cliente(validador)
        soporte = crear_usuario("soporte@uach.cl", roles=[Rol.ADMINISTRADOR], is_staff=True, is_superuser=True)
        cliente_soporte = cliente(soporte)
        area, personas, (solicitud,) = _competencia(("uno",))
        _resolver(cliente_validador, solicitud, "rechazar", MOTIVO)

    try:
        with fases.ejecucion():
            # Intentar aprobarla desde el panel.
            panel = _resolver(cliente_validador, solicitud, "aprobar")
            # Enviar un cambio y un borrado en `/admin/solicitudes/solicitud/<id>/`.
            editar = cliente_soporte.post(f"/admin/solicitudes/solicitud/{solicitud.pk}/change/",
                                          {"motivo_resolucion": "Otro motivo"})
            borrar = cliente_soporte.post(f"/admin/solicitudes/solicitud/{solicitud.pk}/delete/", {"post": "yes"})

        with fases.verificacion():
            # El panel responde `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
            assert panel.status_code == 400 and panel.json()["error"] == YA_RESUELTA
            # La administración de Django responde `403 Forbidden` al cambio y al borrado.
            assert editar.status_code == 403 and borrar.status_code == 403
            # La resolución sigue intacta.
            assert Solicitud.objects.filter(pk=solicitud.pk).exists(), "La solicitud resuelta se borró desde la administración"
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.RECHAZADA and solicitud.motivo_resolucion == MOTIVO
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_validador, cliente_soporte)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, soporte, *personas], areas=[area])


def test_ac5_005_datos_de_resolucion_no_falsificables(fases):
    """[AC5-005] Datos de resolución no falsificables."""
    with fases.setup():
        # Validador y otra cuenta validadora, con una solicitud pendiente por el bloque de las 08:10.
        validador = _validador()
        otro = _validador("otro@uach.cl", "Otro")
        client = cliente(validador)
        area, personas, (solicitud,) = _competencia(("uno",))
        antes = timezone.now()

    try:
        with fases.ejecucion():
            # Aprobar enviando además `resuelta_por=<otra cuenta>` y `resuelta_en=2020-01-01T00:00`.
            _resolver(client, solicitud, "aprobar", resuelta_por=otro.pk, resuelta_en="2020-01-01T00:00")

        with fases.verificacion():
            # La resolución queda a nombre del validador de la sesión.
            solicitud.refresh_from_db()
            assert solicitud.resuelta_por == validador
            # Con la hora del servidor, no la enviada.
            assert antes <= solicitud.resuelta_en <= timezone.now()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, otro, *personas], areas=[area])


def test_ac5_006_consulta_del_registro(fases):
    """[AC5-006] Consulta del registro."""
    with fases.setup():
        # Validador `"Vera Valida"` con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
        validador = _validador()
        client = cliente(validador)
        area, personas, (solicitud,) = _competencia(("uno",))

    try:
        with fases.ejecucion():
            # Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
            _resolver(client, solicitud, "rechazar", MOTIVO)
            # Realizar `GET` a `/validacion/historial/` y leer la fila de la solicitud.
            raiz = dom(client.get(url("historial_validacion")))
            fila = next(tr for tr in raiz.primero("tbody").buscar("tr") if f"#{solicitud.pk}" in tr.texto)
            celdas = {td.attrs.get("data-titulo"): td.texto for td in fila.buscar("td")}

        with fases.verificacion():
            # La fila dice `"Rechazada"`, el motivo y el validador `"Vera Valida"`.
            assert "Rechazada" in celdas["Decisión"]
            assert celdas["Motivo"] == MOTIVO
            assert celdas["Validador"] == "Vera Valida"
            # Y la fecha y hora de la resolución.
            solicitud.refresh_from_db()
            assert celdas["Resuelta"] == timezone.localtime(solicitud.resuelta_en).strftime("%d/%m/%Y %H:%M")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Ninguna solicitud aprobada sin validador
# ---------------------------------------------------------------------------

def test_ac6_001_solicitud_nueva_sin_aprobacion_automatica(fases):
    """[AC6-001] Solicitud nueva sin aprobación automática (Happy Path)."""
    with fases.setup():
        # Área activa `"Decanatura"` y solicitante con sesión iniciada, sin otras solicitudes en la sala.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        fecha = fecha_base()
        # Asistente con el bloque de las 08:10 de la primera fecha pedible y los datos de la actividad ya enviados (pasos 1 y 2).
        client.get(url("solicitar"))
        post_horario(client, fecha, [bloque(fecha, "08:10")])
        post_datos(client)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con los términos aceptados.
            envio = client.post(url("solicitar", paso=3), {"paso": "3", "acepta_terminos": "1"})

        with fases.verificacion():
            # El envío redirige con `302` a la confirmación.
            assert envio.status_code == 302
            # La solicitud queda pendiente, sin validador ni hora de resolución.
            solicitud = Solicitud.objects.get(solicitante=solicitante)
            assert solicitud.estado_validacion == EstadoV.PENDIENTE
            assert solicitud.resuelta_por is None and solicitud.resuelta_en is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac6_002_aprobacion_forzada_desde_el_envio(fases):
    """[AC6-002] Aprobación forzada desde el envío."""
    with fases.setup():
        # Área activa `"Decanatura"` y solicitante con el asistente en el paso 3.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        fecha = fecha_base()
        client.get(url("solicitar"))
        client.post(url("solicitar", paso=1), {"paso": "1", "fecha": fecha.isoformat(),
                                               "bloques": [bloque(fecha, "08:10").pk]})
        client.post(url("solicitar", paso=2), {
            "paso": "2", "motivo": "Grabación", "observaciones": "", "personas": "1",
            "form-TOTAL_FORMS": "0", "form-INITIAL_FORMS": "0", "form-MIN_NUM_FORMS": "0", "form-MAX_NUM_FORMS": "4",
            "estado_validacion": "ACEPTADA"})

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `estado_validacion=ACEPTADA` y `estado_confirmacion=CONFIRMADA`.
            envio = client.post(url("solicitar", paso=3), {"paso": "3", "acepta_terminos": "1",
                                                           "estado_validacion": "ACEPTADA",
                                                           "estado_confirmacion": "CONFIRMADA"})

        with fases.verificacion():
            # El envío se registra (`302`).
            assert envio.status_code == 302
            # La solicitud queda pendiente y sin confirmación habilitada.
            solicitud = Solicitud.objects.get(solicitante=solicitante)
            assert solicitud.estado_validacion == EstadoV.PENDIENTE
            assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.NO_HABILITADA
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac6_003_solicitud_sin_resolver_al_llegar_su_fecha(fases):
    """[AC6-003] Solicitud sin resolver al llegar su fecha."""
    with fases.setup():
        # Validador con sesión iniciada y una solicitud pendiente para la primera fecha pedible.
        validador = _validador()
        client = cliente(validador)
        area, personas, (solicitud,) = _competencia(("uno",))
        # Reloj fijado en esa fecha a las 10:00: la solicitud llega a su fecha sin que nadie la haya resuelto.
        reloj = _reloj_en(solicitud.fecha)
        reloj.start()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios y abrir el panel del validador.
            _recordar("http://testserver")
            datos = _panel(client)

        with fases.verificacion():
            # La solicitud no pasa a aprobada: queda rechazada, sin validador y con un motivo automático.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.RECHAZADA, "La solicitud vencida sigue pendiente"
            assert solicitud.resuelta_por is None and solicitud.motivo_resolucion.strip()
            # La solicitud ya no aparece en el panel del validador.
            assert _de(datos, solicitud) is None, "La solicitud vencida sigue en la bandeja del validador"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[validador, *personas], areas=[area])


def test_ac6_004_aprobacion_por_un_rol_no_autorizado(fases):
    """[AC6-004] Aprobación por un rol no autorizado."""
    with fases.setup():
        # Una solicitud pendiente de `uno@uach.cl` por el bloque de las 08:10.
        area, personas, (solicitud,) = _competencia(("uno",))
        # El mismo solicitante y una cuenta de personal de apoyo, con sesión iniciada, y un cliente sin sesión.
        apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])
        clientes = [cliente(personas[0]), cliente(apoyo), cliente()]

    try:
        with fases.ejecucion():
            # Enviar la aprobación de la solicitud con cada cliente.
            respuestas = [_resolver(c, solicitud, "aprobar") for c in clientes]

        with fases.verificacion():
            # Las tres peticiones redirigen con `302` a `/validacion/entrar/`.
            for respuesta in respuestas:
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/validacion/entrar/")
            # La solicitud sigue pendiente.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == EstadoV.PENDIENTE
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[apoyo, *personas], areas=[area])



@pytest.mark.vigilar_en_produccion
def test_ac6_005_aviso_de_la_solicitud_vencida(fases):
    """[AC6-005] Aviso de la solicitud vencida."""
    with fases.setup():
        # Dos solicitudes pendientes por el bloque de las 08:10, de `uno@uach.cl` y `dos@uach.cl`.
        area, personas, (vencida, vigente) = _competencia()
        # Reloj fijado en la fecha de la de `uno@uach.cl`, a las 10:00; la de `dos@uach.cl` pasa a una semana después.
        Solicitud.objects.filter(pk=vigente.pk).update(fecha=vigente.fecha + timedelta(weeks=1))
        reloj = _reloj_en(vencida.fecha)
        reloj.start()
        # Bandeja de correo vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Correr la tarea de recordatorios.
            _recordar("http://testserver")

        with fases.verificacion():
            # Sale un solo correo, dirigido a `uno@uach.cl`.
            assert [m.to for m in mail.outbox] == [["uno@uach.cl"]], "No se avisó la solicitud vencida"
            # El correo incluye el motivo automático guardado en la solicitud vencida.
            vencida.refresh_from_db()
            assert vencida.motivo_resolucion.strip() and vencida.motivo_resolucion in mail.outbox[0].body
            # La solicitud de `dos@uach.cl` sigue pendiente.
            vigente.refresh_from_db()
            assert vigente.estado_validacion == EstadoV.PENDIENTE
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=personas, areas=[area])