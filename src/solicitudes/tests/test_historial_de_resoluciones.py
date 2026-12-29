"""US-11: Historial de Solicitudes (Validador)."""

from datetime import date, datetime, time, timedelta
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.utils import timezone

from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
from utiles_pruebas import cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, solicitud_directa, url
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us11]

# Los modelos y los roles se importan dentro de las funciones: la herramienta QA
# colecciona este archivo en commits de `main` anteriores a `Rol` (qa-1, 8.5).

MOTIVO = "La sala está ocupada por otra actividad."
MOTIVO_2 = "La sala está en mantenimiento ese día."
LUNES = date(2027, 3, 1)


# ---------------------------------------------------------------------------
# Ayudas de US-11
# ---------------------------------------------------------------------------

class _Reloj:
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. Se inicia
    antes de crear los clientes, para que la sesión caduque según este reloj, y
    `mover` lo cambia sin soltarlo."""

    def __init__(self, dia=LUNES, hora=time(10, 0)):
        self._parche = None
        self.mover(dia, hora)

    def mover(self, dia, hora):
        if self._parche is not None:
            self._parche.stop()
        momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
        self._parche = mock.patch("django.utils.timezone.now", return_value=momento)
        self._parche.start()

    def stop(self):
        if self._parche is not None:
            self._parche.stop()
            self._parche = None


def _dias_habiles(desde, cantidad):
    """`cantidad` fechas de lunes a viernes, desde `desde` inclusive."""
    dias, dia = [], desde
    while len(dias) < cantidad:
        if dia.weekday() < 5:
            dias.append(dia)
        dia += timedelta(days=1)
    return dias


def _solicitud(solicitante, area, fecha, horas=("08:10",), **extra):
    """Una solicitud en revisión con los bloques de la jornada de esas horas."""
    return solicitud_directa(solicitante, area, fecha, [_bloque(fecha, h) for h in horas], **extra)


def _con_rol(correo, rol, nombre, apellido, **extra):
    """Cuenta con el rol `rol` (nombre del atributo de `Rol`: `"VALIDADOR"`, `"APOYO"`…)."""
    from personas.models import Rol

    return crear_usuario(correo, roles=[getattr(Rol, rol)], nombre=nombre, apellido=apellido, **extra)


def _validador(correo, nombre, apellido):
    return _con_rol(correo, "VALIDADOR", nombre, apellido)


def _soporte():
    """Administrador con acceso a /admin/ (la cuenta técnica de US-08, ADR-08-03)."""
    return _con_rol("soporte@uach.cl", "ADMINISTRADOR", "Soporte", "Técnico", is_staff=True, is_superuser=True)


def _resolver(quien, solicitud, aprobar, motivo=""):
    """Aprueba o rechaza desde el panel del validador (US-07), la vía del sistema."""
    client = cliente(quien)
    accion = "aprobar" if aprobar else "rechazar"
    respuesta = client.post(url("resolver_solicitud"), {"accion": accion, "solicitud": solicitud.pk, "motivo": motivo})
    cerrar(client)
    assert respuesta.status_code == 200, f"El panel no pudo {accion} la solicitud #{solicitud.pk}: {respuesta.content!r}"


def _como_solicitante(usuario, nombre_vista, solicitud):
    """`POST` del solicitante a una acción de Mis solicitudes (retirar, cancelar)."""
    client = cliente(usuario)
    client.post(url(nombre_vista, solicitud.pk))
    cerrar(client)


def _historial(**filtros):
    return url("historial_validacion", **filtros)


def _detalle(solicitud_o_id):
    return url("historial_resolucion", getattr(solicitud_o_id, "pk", solicitud_o_id))


def _filas(respuesta):
    """Las filas del historial, en orden, como (número `"#12"`, fila)."""
    tabla = dom(respuesta).primero("table")
    cuerpo = tabla.primero("tbody") if tabla is not None else None
    if cuerpo is None:
        return []
    filas = []
    for tr in cuerpo.buscar("tr"):
        enlace = tr.primero("a")
        if enlace is not None and enlace.texto.startswith("#"):
            filas.append((enlace.texto, tr))
    return filas


def _registros(respuesta):
    return dict(_filas(respuesta))


def _registro(registros, solicitud):
    return registros.get(f"#{solicitud.pk}")


def _numeros(solicitudes):
    return sorted(f"#{s.pk}" for s in solicitudes)


def _celda(tr, titulo):
    return tr.primero("td", data_titulo=titulo) if tr is not None else None


def _texto(tr, titulo):
    celda = _celda(tr, titulo)
    return celda.texto if celda is not None else None


def _decision(tr):
    celda = _celda(tr, "Decisión")
    if celda is None:
        return None
    span = celda.primero("span", clase="estado")
    return span.texto if span is not None else celda.texto


def _bloques(tr):
    celda = _celda(tr, "Bloques")
    return [li.texto for li in celda.buscar("li")] if celda is not None else None


def _datos_bloque(bloque, inicio, termino):
    """El formulario de `/admin/` de un bloque con otro horario y lo demás como estaba.
    `fecha`, `areas` y `vigente_desde` llegaron después que el historial: se envían solo si
    existen. Sin `vigente_desde`, que es obligatorio, el formulario se rechazaría y el caso
    pasaría sin haber editado nada."""
    datos = {"dia": bloque.dia, "inicio": inicio, "termino": termino}
    if bloque.activo:
        datos["activo"] = "on"
    if hasattr(bloque, "fecha"):
        datos["fecha"] = bloque.fecha.isoformat() if bloque.fecha else ""
    if hasattr(bloque, "areas"):
        datos["areas"] = [area.pk for area in bloque.areas.all()]
    if hasattr(bloque, "vigente_desde"):
        datos["vigente_desde"] = bloque.vigente_desde.isoformat()
    return datos


def _enlace(tr):
    """La dirección del enlace a la solicitud del registro (celda Solicitud), o None."""
    celda = _celda(tr, "Solicitud")
    enlace = celda.primero("a") if celda is not None else None
    return enlace.attrs.get("href") if enlace is not None else None


def _recorrer(client, direccion, maximo=10):
    """Sigue el enlace a la página siguiente desde `direccion`; devuelve las respuestas."""
    respuestas = []
    while direccion and len(respuestas) < maximo:
        respuesta = client.get(direccion)
        respuestas.append(respuesta)
        siguiente = dom(respuesta).primero("a", rel="next")
        direccion = siguiente.attrs.get("href") if siguiente is not None else None
    return respuestas


def _envio(raiz):
    """Los pares `<dt>`/`<dd>` de la primera lista de la ficha: lo que se envió."""
    dl = raiz.primero("dl")
    pares, termino = {}, None
    for hijo in (dl.hijos if dl is not None else []):
        if isinstance(hijo, str):
            continue
        if hijo.tag == "dt":
            termino = hijo.texto
        elif hijo.tag == "dd" and termino is not None:
            pares[termino] = hijo.texto
    return pares


def _opciones(select):
    return [o.texto for o in select.buscar("option")] if select is not None else []


def _local(momento):
    return timezone.localtime(momento).replace(tzinfo=None) if momento is not None else None


# ---------------------------------------------------------------------------
# AC1 — Resoluciones de todos los validadores
# ---------------------------------------------------------------------------

def test_ac1_001_resoluciones_de_todos_los_validadores(fases):
    """[AC1-001] Resoluciones del validador con sesión y de otro validador (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        victor = _validador("victor@uach.cl", "Víctor", "Lagos")
        client = cliente(valeria)
        # Las solicitudes A, B, C y D de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08.
        a, b, c, d = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 4))
        # Valeria aprueba la solicitud A
        _resolver(valeria, a, True)
        # y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, b, False, MOTIVO)
        # Víctor aprueba la solicitud C
        _resolver(victor, c, True)
        # y rechaza la solicitud D con el motivo `"La sala está en mantenimiento ese día."`.
        _resolver(victor, d, False, MOTIVO_2)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra los registros de las solicitudes que resolvió Valeria, `#A` y `#B`,
            assert {f"#{a.pk}", f"#{b.pk}"} <= set(registros), "Faltan resoluciones del validador de la sesión"
            # y los de las que resolvió Víctor, `#C` y `#D`.
            assert {f"#{c.pk}", f"#{d.pk}"} <= set(registros), "Faltan resoluciones de otro validador"
            # No muestra otros registros.
            assert sorted(registros) == _numeros((a, b, c, d)), f"Registros del historial: {sorted(registros)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, victor], areas=[area])


def test_ac1_002_solicitudes_en_revision_y_retiradas(fases):
    """[AC1-002] Solicitudes en revisión y retiradas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A, B y C de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
        a, b, c = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 3))
        # Valeria aprueba la solicitud A.
        _resolver(valeria, a, True)
        # Sofía retira la solicitud C, que queda retirada.
        _como_solicitante(sofia, "retirar_solicitud", c)
        c.refresh_from_db()
        assert c.estado_validacion == c.EstadoValidacion.RETIRADA, "Sofía no pudo retirar la solicitud C"

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#A`.
            assert _registro(registros, a) is not None, "El historial no muestra la solicitud aprobada"
            # No muestra el registro `#B`, que sigue en revisión,
            assert _registro(registros, b) is None, "El historial muestra una solicitud en revisión"
            # ni el `#C`, que se retiró.
            assert _registro(registros, c) is None, "El historial muestra una solicitud retirada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac1_003_resoluciones_de_un_administrador(fases):
    """[AC1-003] Resoluciones hechas por un administrador."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # El administrador Andrés Admin, sin el rol Validador.
        andres = _con_rol("andres@uach.cl", "ADMINISTRADOR", "Andrés", "Admin")
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # El administrador rechaza la solicitud A con el motivo `"La sala está reservada para la Decanatura."`.
        _resolver(andres, a, False, "La sala está reservada para la Decanatura.")
        # Valeria aprueba la solicitud B.
        _resolver(valeria, b, True)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#A`, que resolvió el administrador,
            assert _registro(registros, a) is not None, "El historial no muestra la resolución del administrador"
            # y el registro `#B`, que resolvió Valeria.
            assert _registro(registros, b) is not None, "El historial no muestra la resolución del validador"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, andres], areas=[area])


def test_ac1_004_historial_de_varias_paginas(fases):
    """[AC1-004] Historial con más resoluciones de las que caben en una página."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # 25 solicitudes de Sofía, en revisión, una por día hábil desde el lunes 2027-04-05, con el bloque de 08:10 a 09:40.
        solicitudes = [_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 25)]
        # Valeria rechaza las 25, sin mover el reloj, con el motivo `"La sala está ocupada por otra actividad."`.
        for s in solicitudes:
            _resolver(valeria, s, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            direccion = _historial()
            # y seguir el enlace a la página siguiente hasta la última.
            respuestas = _recorrer(client, direccion)
            # Juntar los números de solicitud de los registros de todas las páginas.
            numeros = [numero for r in respuestas for numero, _ in _filas(r)]

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * len(respuestas)
            # El historial ocupa más de una página.
            assert len(respuestas) > 1, "El historial de 25 resoluciones no tiene enlace a una página siguiente"
            # Cada una de las 25 solicitudes aparece exactamente una vez.
            assert sorted(numeros) == _numeros(solicitudes), f"Registros recorridos: {sorted(numeros)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac1_005_acceso_sin_sesion_o_sin_rol(fases):
    """[AC1-005] Acceso sin sesión o con una cuenta que no valida."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal y el personal de apoyo Pablo Apoyo.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        pablo = _con_rol("pablo@uach.cl", "APOYO", "Pablo", "Apoyo")
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Un cliente HTTP sin sesión, otro con la sesión de Sofía y otro con la de Pablo.
        clientes = [cliente(), cliente(sofia), cliente(pablo)]

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validacion/historial/` con cada uno de los tres clientes.
            respuestas = [c.get(_historial()) for c in clientes]

        with fases.verificacion():
            # Ninguna de las tres respuestas retorna código HTTP `200 OK`.
            assert [r.status_code for r in respuestas].count(200) == 0, f"Códigos: {[r.status_code for r in respuestas]}"
            # Ninguna de las tres respuestas muestra el motivo `"La sala está ocupada por otra actividad."`.
            assert not any(MOTIVO in r.content.decode("utf-8") for r in respuestas), "Una cuenta sin rol de validación ve el historial"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(*clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, pablo], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac1_006_carga_historial_de_150_resoluciones(fases, servidor):
    """[AC1-006] Historial de 150 resoluciones recorrido por tres validadores a la vez."""
    from solicitudes.models import Solicitud

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y tres validadores.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        validadores = [_validador("valeria@uach.cl", "Valeria", "Vidal"), _validador("victor@uach.cl", "Víctor", "Lagos"),
                       _validador("violeta@uach.cl", "Violeta", "Mora")]
        # 150 solicitudes de Sofía rechazadas, 50 por cada validador, una por minuto desde las 10:00, para los seis bloques de 25 días hábiles desde el lunes 2027-04-05.
        horas = ("08:10", "09:40", "11:10", "14:10", "15:40", "17:10")
        pedidos = [(dia, hora) for dia in _dias_habiles(date(2027, 4, 5), 25) for hora in horas]
        inicio = timezone.now()
        solicitudes = [
            _solicitud(sofia, area, dia, horas=(hora,), estado=Solicitud.EstadoValidacion.RECHAZADA, motivo_resolucion=MOTIVO,
                       resuelta_por=validadores[n % 3], resuelta_en=inicio + timedelta(minutes=n))
            for n, (dia, hora) in enumerate(pedidos)
        ]
        # Reloj movido al martes 2027-03-02 a las 10:00.
        reloj.mover(date(2027, 3, 2), time(10, 0))
        # Las direcciones de todas las páginas del historial, siguiendo el enlace a la página siguiente.
        guia, direcciones, direccion = cliente(validadores[0]), [], _historial()
        while direccion and len(direcciones) < 10:
            direcciones.append(direccion)
            siguiente = dom(guia.get(direccion)).primero("a", rel="next")
            direccion = siguiente.attrs.get("href") if siguiente is not None else None
        # Un cliente HTTP del servidor simulado por cada validador y cada página, con la sesión iniciada.
        clientes = [[servidor.cliente(v) for _ in direcciones] for v in validadores]

    try:
        with fases.ejecucion():
            # Realizar juntos los `GET` de los tres validadores a todas las páginas de `/validacion/historial/`.
            consultas = servidor.atender([lambda c=c, d=d: c.get(d) for suyos in clientes for c, d in zip(suyos, direcciones)])

        with fases.verificacion():
            # Todas las páginas retornan código HTTP `200 OK`; ninguna falla ni responde `500`.
            distintos = [a for a in consultas if a.estado != 200]
            assert not distintos, f"{len(distintos)} de {len(consultas)} páginas no respondieron 200: {distintos}"
            # Entre sus páginas, cada validador ve las 150 resoluciones, cada una exactamente una vez.
            paginas = len(direcciones)
            for i, validador in enumerate(validadores):
                numeros = [numero for a in consultas[i * paginas:(i + 1) * paginas] for numero, _ in _filas(a.respuesta)]
                assert sorted(numeros) == _numeros(solicitudes), (
                    f"{validador.email} ve {len(numeros)} registros de {len(set(numeros))} resoluciones en {paginas} páginas, no 150")
            # Cada página llega en menos de `5` segundos, contando la espera.
            demora = max(a.segundos for a in consultas)
            assert demora < 5, f"La página más lenta tardó {demora:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(guia, *[c for suyos in clientes for c in suyos])
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, *validadores], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Datos de cada registro
# ---------------------------------------------------------------------------

def test_ac2_001_registro_de_un_rechazo_con_dos_bloques(fases):
    """[AC2-001] Registro de una solicitud rechazada con dos bloques (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        horas = ("08:10", "09:40")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05 con los dos bloques.
        a = _solicitud(sofia, area, date(2027, 4, 5), horas=horas)
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer el registro `#A`.
            fila = _registro(_registros(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El registro `#A` muestra la fecha de la solicitud, `05/04/2027`.
            assert fila is not None, "El historial no muestra la solicitud rechazada"
            assert "05/04/2027" in (_texto(fila, "Solicitud") or ""), f"Celda de la solicitud: {_texto(fila, 'Solicitud')!r}"
            # Muestra los dos bloques, `08:10–09:40`
            bloques = _bloques(fila) or []
            assert "08:10–09:40" in bloques, f"Bloques del registro: {bloques}"
            # y `09:40–11:10`.
            assert "09:40–11:10" in bloques, f"El registro no muestra todos los bloques: {bloques}"
            # Muestra la decisión `"Rechazada"`.
            assert _decision(fila) == "Rechazada"
            # Muestra el motivo `"La sala está ocupada por otra actividad."`.
            assert _texto(fila, "Motivo") == MOTIVO
            # Muestra la fecha y hora de la resolución, `01/03/2027 10:00`.
            assert _texto(fila, "Resuelta") == "01/03/2027 10:00"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac2_002_registros_de_una_aprobacion_y_un_rechazo(fases):
    """[AC2-002] Registros de una aprobación y de un rechazo."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # Valeria aprueba la solicitud A
        _resolver(valeria, a, True)
        # y rechaza la solicitud B con el motivo `"La sala está en mantenimiento ese día."`.
        _resolver(valeria, b, False, MOTIVO_2)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer los registros `#A` y `#B`.
            registros = _registros(respuesta)
            fila_a, fila_b = _registro(registros, a), _registro(registros, b)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El registro `#A` muestra la decisión `"Aprobada"`
            assert _decision(fila_a) == "Aprobada"
            # y no muestra el motivo `"La sala está en mantenimiento ese día."`.
            assert MOTIVO_2 not in (fila_a.texto if fila_a is not None else ""), "La aprobación muestra el motivo de otra resolución"
            # El registro `#B` muestra la decisión `"Rechazada"`
            assert _decision(fila_b) == "Rechazada"
            # y el motivo `"La sala está en mantenimiento ese día."`.
            assert _texto(fila_b, "Motivo") == MOTIVO_2
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac2_003_fecha_y_hora_de_una_resolucion_nocturna(fases):
    """[AC2-003] Fecha y hora de una resolución nocturna."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, enviada con ese reloj para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Con el reloj en el miércoles 2027-03-03 a las 22:30, hora de Chile, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        reloj.mover(date(2027, 3, 3), time(22, 30))
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer el registro `#A`.
            fila = _registro(_registros(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El registro `#A` muestra como fecha y hora de la resolución `03/03/2027 22:30`.
            assert _texto(fila, "Resuelta") == "03/03/2027 22:30"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac2_004_aprobada_y_despues_cancelada(fases):
    """[AC2-004] Solicitud aprobada que después se canceló."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria aprueba la solicitud A.
        _resolver(valeria, a, True)
        # Sofía cancela la reserva A, que queda cancelada.
        _como_solicitante(sofia, "cancelar_solicitud", a)
        a.refresh_from_db()
        assert a.estado_confirmacion == a.EstadoConfirmacion.CANCELADA, "Sofía no pudo cancelar la reserva A"

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer el registro `#A`.
            fila = _registro(_registros(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El registro `#A` muestra la decisión `"Aprobada"`.
            assert _decision(fila) == "Aprobada", "El registro no muestra la decisión del validador"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac2_005_motivo_con_codigo_html(fases):
    """[AC2-005] Motivo con código HTML o JavaScript."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"<script>alert('x')</script> Sala ocupada"`.
        motivo = "<script>alert('x')</script> Sala ocupada"
        _resolver(valeria, a, False, motivo)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer el registro `#A`.
            fila = _registro(_registros(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El HTML no contiene la etiqueta `<script>alert('x')</script>`.
            assert "<script>alert('x')</script>" not in respuesta.content.decode("utf-8"), "El motivo se inserta como HTML"
            # El registro `#A` muestra el motivo como texto: `<script>alert('x')</script> Sala ocupada`.
            assert _texto(fila, "Motivo") == motivo
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Filtros del historial
# ---------------------------------------------------------------------------

def test_ac3_001_filtro_por_rango_de_fechas(fases):
    """[AC3-001] Filtro por rango de fechas de resolución (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 08:00.
        reloj = _Reloj(LUNES, time(8, 0))
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A, B y C de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
        a, b, c = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 3))
        # Con el reloj en el lunes 2027-03-01 a las 10:00, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        reloj.mover(date(2027, 3, 1), time(10, 0))
        _resolver(valeria, a, False, MOTIVO)
        # Con el reloj en el miércoles 2027-03-03 a las 10:00, Valeria rechaza la solicitud B con el mismo motivo.
        reloj.mover(date(2027, 3, 3), time(10, 0))
        _resolver(valeria, b, False, MOTIVO)
        # Con el reloj en el viernes 2027-03-05 a las 10:00, Valeria rechaza la solicitud C con el mismo motivo.
        reloj.mover(date(2027, 3, 5), time(10, 0))
        _resolver(valeria, c, False, MOTIVO)
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj.mover(date(2027, 3, 10), time(15, 0))

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-02&hasta=2027-03-04`
            respuesta = client.get(_historial(desde="2027-03-02", hasta="2027-03-04"))
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#B`.
            assert _registro(registros, b) is not None, "El filtro por fechas deja fuera una resolución del rango"
            # No muestra los registros `#A` ni `#C`.
            assert _registro(registros, a) is None and _registro(registros, c) is None, f"Registros filtrados: {sorted(registros)}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac3_002_resoluciones_en_los_extremos_del_rango(fases):
    """[AC3-002] Resoluciones en los extremos del rango."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 08:00.
        reloj = _Reloj(LUNES, time(8, 0))
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A, B, C y D de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08.
        a, b, c, d = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 4))
        # Con el reloj en el lunes 2027-03-01 a las 23:50, hora de Chile, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        reloj.mover(date(2027, 3, 1), time(23, 50))
        _resolver(valeria, a, False, MOTIVO)
        # Con el reloj en el martes 2027-03-02 a las 00:10, Valeria rechaza la solicitud B con el mismo motivo.
        reloj.mover(date(2027, 3, 2), time(0, 10))
        _resolver(valeria, b, False, MOTIVO)
        # Con el reloj en el miércoles 2027-03-03 a las 23:50, Valeria rechaza la solicitud C con el mismo motivo.
        reloj.mover(date(2027, 3, 3), time(23, 50))
        _resolver(valeria, c, False, MOTIVO)
        # Con el reloj en el jueves 2027-03-04 a las 00:10, Valeria rechaza la solicitud D con el mismo motivo.
        reloj.mover(date(2027, 3, 4), time(0, 10))
        _resolver(valeria, d, False, MOTIVO)
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj.mover(date(2027, 3, 10), time(15, 0))

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-02&hasta=2027-03-03`
            respuesta = client.get(_historial(desde="2027-03-02", hasta="2027-03-03"))
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra los registros `#B` y `#C`, resueltos el primer y el último día del rango.
            assert _registro(registros, b) is not None, "El rango no incluye el primer día completo"
            assert _registro(registros, c) is not None, "El rango no incluye el último día completo (hora de Chile)"
            # No muestra el registro `#A`, resuelto el día anterior,
            assert _registro(registros, a) is None, "El rango incluye una resolución del día anterior (¿fecha en UTC?)"
            # ni el `#D`, resuelto el día siguiente.
            assert _registro(registros, d) is None, "El rango incluye una resolución del día siguiente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac3_003_filtro_por_area_academica(fases):
    """[AC3-003] Filtro por área académica."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua Online")
        sofia = crear_usuario("sofia@uach.cl", areas=[decanatura, continua], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, del área `"Decanatura"`, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, decanatura, date(2027, 4, 5))
        # La solicitud B de Sofía, del área `"Educación Continua Online"`, en revisión, para el martes 2027-04-06.
        b = _solicitud(sofia, continua, date(2027, 4, 6))
        # Valeria rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        _resolver(valeria, b, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?area=<id>` con el área `"Decanatura"`
            respuesta = client.get(_historial(area=decanatura.pk))
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#A`.
            assert _registro(registros, a) is not None, "El filtro por área deja fuera una resolución del área"
            # No muestra el registro `#B`.
            assert _registro(registros, b) is None, "El filtro por área muestra una resolución de otra área"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[decanatura, continua])


def test_ac3_004_filtro_por_tipo_de_decision(fases):
    """[AC3-004] Filtro por tipo de decisión."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # Valeria aprueba la solicitud A
        _resolver(valeria, a, True)
        # y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, b, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada`
            rechazadas = client.get(_historial(decision="rechazada"))
            # y `GET` a `/validacion/historial/?decision=aprobada`.
            aprobadas = client.get(_historial(decision="aprobada"))
            # Leer los registros de las dos respuestas.
            de_rechazadas, de_aprobadas = _registros(rechazadas), _registros(aprobadas)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert rechazadas.status_code == 200 and aprobadas.status_code == 200
            # Con la decisión rechazada, el historial muestra el registro `#B`
            assert _registro(de_rechazadas, b) is not None
            # y no el `#A`.
            assert _registro(de_rechazadas, a) is None, "El filtro de rechazadas muestra una aprobada"
            # Con la decisión aprobada, muestra el registro `#A`
            assert _registro(de_aprobadas, a) is not None
            # y no el `#B`.
            assert _registro(de_aprobadas, b) is None, "El filtro de aprobadas muestra una rechazada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac3_005_filtro_por_validador(fases):
    """[AC3-005] Filtro por validador."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        victor = _validador("victor@uach.cl", "Víctor", "Lagos")
        client = cliente(valeria)
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Víctor rechaza la solicitud B con el mismo motivo.
        _resolver(victor, b, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?validador=<id>` con el validador Víctor Lagos
            respuesta = client.get(_historial(validador=victor.pk))
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#B`.
            assert _registro(registros, b) is not None, "El filtro por validador deja fuera una resolución del elegido"
            # No muestra el registro `#A`.
            assert _registro(registros, a) is None, "El filtro por validador muestra resoluciones de otro"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, victor], areas=[area])


def test_ac3_006_filtros_combinados(fases):
    """[AC3-006] Filtros combinados."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 08:00.
        reloj = _Reloj(LUNES, time(8, 0))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua Online")
        sofia = crear_usuario("sofia@uach.cl", areas=[decanatura, continua], nombre="Sofía", apellido="Solicitante")
        # Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        victor = _validador("victor@uach.cl", "Víctor", "Lagos")
        client = cliente(valeria)
        # Las solicitudes A, C y D de Sofía, del área `"Decanatura"`, en revisión, para el lunes 2027-04-05, el miércoles 2027-04-07 y el jueves 2027-04-08.
        a = _solicitud(sofia, decanatura, date(2027, 4, 5))
        c = _solicitud(sofia, decanatura, date(2027, 4, 7))
        d = _solicitud(sofia, decanatura, date(2027, 4, 8))
        # La solicitud B de Sofía, del área `"Educación Continua Online"`, en revisión, para el martes 2027-04-06.
        b = _solicitud(sofia, continua, date(2027, 4, 6))
        # La solicitud E de Sofía, del área `"Decanatura"`, en revisión, para el viernes 2027-04-09.
        e = _solicitud(sofia, decanatura, date(2027, 4, 9))
        # Con el reloj en el martes 2027-03-02 a las 10:00, Víctor rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`
        reloj.mover(date(2027, 3, 2), time(10, 0))
        _resolver(victor, a, False, MOTIVO)
        _resolver(victor, b, False, MOTIVO)
        # y aprueba la solicitud C.
        _resolver(victor, c, True)
        # Con el mismo reloj, Valeria rechaza la solicitud D con el mismo motivo.
        _resolver(valeria, d, False, MOTIVO)
        # Con el reloj en el jueves 2027-03-04 a las 10:00, Víctor rechaza la solicitud E con el mismo motivo.
        reloj.mover(date(2027, 3, 4), time(10, 0))
        _resolver(victor, e, False, MOTIVO)
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj.mover(date(2027, 3, 10), time(15, 0))

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-01&hasta=2027-03-03&area=<id>&decision=rechazada&validador=<id>`, con el área `"Decanatura"` y el validador Víctor Lagos
            respuesta = client.get(_historial(desde="2027-03-01", hasta="2027-03-03", area=decanatura.pk,
                                              decision="rechazada", validador=victor.pk))
            # y leer los registros del historial.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra el registro `#A`.
            assert _registro(registros, a) is not None, "Los filtros combinados dejan fuera la resolución que los cumple todos"
            # No muestra el registro `#B`, de otra área,
            assert _registro(registros, b) is None, "Combinado, el filtro por área no se aplica"
            # ni el `#C`, aprobado,
            assert _registro(registros, c) is None, "Combinado, el filtro por decisión no se aplica"
            # ni el `#D`, de otro validador,
            assert _registro(registros, d) is None, "Combinado, el filtro por validador no se aplica"
            # ni el `#E`, resuelto fuera del rango.
            assert _registro(registros, e) is None, "Combinado, el filtro por fechas no se aplica"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[sofia, valeria, victor], areas=[decanatura, continua])


def test_ac3_007_historial_filtrado_de_varias_paginas(fases):
    """[AC3-007] Historial filtrado con más de una página."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 08:00.
        reloj = _Reloj(LUNES, time(8, 0))
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes P1, P2 y P3 de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
        aprobadas = [_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 3)]
        # 25 solicitudes de Sofía, en revisión, una por día hábil desde el jueves 2027-04-08.
        rechazadas = [_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 8), 25)]
        # Con el reloj en el lunes 2027-03-01 a las 10:00, Valeria aprueba las solicitudes P1, P2 y P3.
        reloj.mover(date(2027, 3, 1), time(10, 0))
        for s in aprobadas:
            _resolver(valeria, s, True)
        # Con el reloj en el martes 2027-03-02 a las 10:00, Valeria rechaza las 25 con el motivo `"La sala está ocupada por otra actividad."`.
        reloj.mover(date(2027, 3, 2), time(10, 0))
        for s in rechazadas:
            _resolver(valeria, s, False, MOTIVO)
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj.mover(date(2027, 3, 10), time(15, 0))

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada`
            direccion = _historial(decision="rechazada")
            # y seguir el enlace a la página siguiente hasta la última.
            respuestas = _recorrer(client, direccion)
            # Juntar los números de solicitud de los registros de todas las páginas.
            numeros = [numero for r in respuestas for numero, _ in _filas(r)]

        with fases.verificacion():
            # Todas las respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * len(respuestas)
            # El historial filtrado ocupa más de una página.
            assert len(respuestas) > 1, "El historial filtrado de 25 resoluciones no tiene enlace a una página siguiente"
            # Cada una de las 25 solicitudes rechazadas aparece exactamente una vez.
            assert sorted(n for n in numeros if n in _numeros(rechazadas)) == _numeros(rechazadas), f"Registros recorridos: {sorted(numeros)}"
            # Ninguna página muestra las solicitudes aprobadas P1, P2 ni P3.
            assert not set(numeros) & set(_numeros(aprobadas)), "Al cambiar de página se pierde el filtro por decisión"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac3_008_campos_de_filtro(fases):
    """[AC3-008] Campos de filtro del historial."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua Online")
        sofia = crear_usuario("sofia@uach.cl", areas=[decanatura, continua], nombre="Sofía", apellido="Solicitante")
        # Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        victor = _validador("victor@uach.cl", "Víctor", "Lagos")
        client = cliente(valeria)
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a = _solicitud(sofia, decanatura, date(2027, 4, 5))
        b = _solicitud(sofia, continua, date(2027, 4, 6))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Víctor rechaza la solicitud B con el mismo motivo.
        _resolver(victor, b, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client.get(_historial())
            # y leer el formulario de filtros.
            raiz = dom(respuesta)
            controles = {t: control_de(raiz, t) for t in ("Resuelta desde", "Hasta", "Unidad", "Decisión", "Validador")}

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe un `<label>` con el texto `"Resuelta desde"`
            label, control = controles["Resuelta desde"]
            assert label is not None, "Falta la etiqueta del inicio del rango de fechas"
            # vinculado por su `for` a un `<input>` de fecha.
            assert control is not None and control.tag == "input" and control.attrs.get("type") == "date"
            # Existe un `<label>` con el texto `"Hasta"`
            label, control = controles["Hasta"]
            assert label is not None, "Falta la etiqueta del fin del rango de fechas"
            # vinculado por su `for` a un `<input>` de fecha.
            assert control is not None and control.tag == "input" and control.attrs.get("type") == "date"
            # Existe un `<label>` con el texto `"Unidad"`
            label, control = controles["Unidad"]
            assert label is not None, "Falta la etiqueta del filtro por área"
            # vinculado por su `for` a un `<select>`
            assert control is not None and control.tag == "select"
            # que ofrece las áreas `"Decanatura"` y `"Educación Continua Online"`.
            assert {"Decanatura", "Educación Continua Online"} <= set(_opciones(control))
            # Existe un `<label>` con el texto `"Decisión"`
            label, control = controles["Decisión"]
            assert label is not None, "Falta la etiqueta del filtro por decisión"
            # vinculado por su `for` a un `<select>`
            assert control is not None and control.tag == "select"
            # que ofrece las decisiones `"Aprobada"` y `"Rechazada"`.
            assert {"Aprobada", "Rechazada"} <= set(_opciones(control))
            # Existe un `<label>` con el texto `"Validador"`
            label, control = controles["Validador"]
            assert label is not None, "Falta la etiqueta del filtro por validador"
            # vinculado por su `for` a un `<select>`
            assert control is not None and control.tag == "select"
            # que ofrece a Valeria Vidal y a Víctor Lagos.
            assert {"Valeria Vidal", "Víctor Lagos"} <= set(_opciones(control))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[sofia, valeria, victor], areas=[decanatura, continua])


def test_ac3_009_filtros_con_valores_manipulados(fases):
    """[AC3-009] Filtros con valores manipulados en la dirección."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-13-45`,
            respuestas = [client.get(_historial(desde="2027-13-45"))]
            # a `/validacion/historial/?desde=2027-03-10&hasta=2027-03-01`, con el rango invertido,
            respuestas.append(client.get(_historial(desde="2027-03-10", hasta="2027-03-01")))
            # a `/validacion/historial/?area=<id>` con un área que no existe,
            respuestas.append(client.get(_historial(area=area.pk + 100000)))
            # a `/validacion/historial/?decision=borrada`, que no es una opción,
            respuestas.append(client.get(_historial(decision="borrada")))
            # y a `/validacion/historial/?validador=abc`, que no es un número.
            respuestas.append(client.get(_historial(validador="abc")))

        with fases.verificacion():
            # Ninguna de las cinco respuestas retorna un error del servidor (`5xx`).
            assert all(r.status_code < 500 for r in respuestas), f"Códigos: {[r.status_code for r in respuestas]}"
            # Las cinco respuestas muestran el formulario de filtros del historial.
            assert all(control_de(dom(r), "Resuelta desde")[1] is not None for r in respuestas), "Una respuesta no muestra los filtros"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac3_010_filtros_con_htmx(fases):
    """[AC3-010] Filtros con htmx."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # Valeria aprueba la solicitud A
        _resolver(valeria, a, True)
        # y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, b, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada` con la cabecera `HX-Request: true`
            respuesta = client.get(_historial(decision="rechazada"), HTTP_HX_REQUEST="true")
            # y leer la respuesta.
            registros = _registros(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con la tabla del historial y sin la página entera.
            assert registros, "La respuesta no trae la tabla del historial"
            assert dom(respuesta).primero("html") is None, "La respuesta trae la página entera"
            # La tabla muestra el registro `#B`
            assert _registro(registros, b) is not None
            # y no el `#A`.
            assert _registro(registros, a) is None, "El filtro de rechazadas muestra una aprobada"
            # La cabecera `Vary` de la respuesta incluye `HX-Request` y `HX-History-Restore-Request`.
            vary = {v.strip().lower() for v in respuesta.get("Vary", "").split(",")}
            assert {"hx-request", "hx-history-restore-request"} <= vary, f"Vary: {respuesta.get('Vary')}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Registros de solo lectura
# ---------------------------------------------------------------------------

def test_ac4_001_historial_y_detalle_sin_acciones_de_cambio(fases):
    """[AC4-001] Historial y detalle sin acciones de cambio (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            historial = client.get(_historial())
            # y `GET` al detalle de la solicitud `#A`, `/validacion/historial/<A>/`.
            detalle = client.get(_detalle(a))
            # Leer los formularios, los botones y los enlaces de las dos páginas.
            paginas = [dom(historial), dom(detalle)]
            formularios = [f for p in paginas for f in p.buscar("form")]
            elementos = [n for p in paginas for n in p.buscar()]
            acciones = [n.texto for p in paginas for n in p.buscar("button") + p.buscar("a")]

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert historial.status_code == 200 and detalle.status_code == 200
            # Fuera del de cerrar sesión, ninguna de las dos páginas tiene un formulario con método `POST`.
            de_escritura = [f.attrs.get("action") for f in formularios
                            if f.attrs.get("method", "get").lower() == "post" and f.attrs.get("action") != url("logout")]
            assert de_escritura == [], f"Formularios POST en el historial: {de_escritura}"
            # Ningún elemento de las dos páginas tiene los atributos `hx-post`, `hx-put`, `hx-patch` ni `hx-delete`.
            assert not [n.tag for n in elementos if {"hx-post", "hx-put", "hx-patch", "hx-delete"} & set(n.attrs)]
            # Ningún botón ni enlace de las dos páginas dice `"Editar"`, `"Eliminar"` ni `"Borrar"`, solo o dentro de un texto más largo.
            de_cambio = [t for t in acciones if any(palabra in t for palabra in ("Editar", "Eliminar", "Borrar"))]
            assert de_cambio == [], f"Acciones de cambio ofrecidas: {de_cambio}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac4_002_peticiones_de_escritura_al_historial(fases):
    """[AC4-002] Peticiones de escritura al historial y al detalle."""
    from solicitudes.models import Solicitud

    EstadoV = Solicitud.EstadoValidacion

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `POST` a `/validacion/historial/` con la decisión aprobada y el motivo `"Cambiado"`.
            datos = {"decision": "aprobada", "estado_validacion": EstadoV.ACEPTADA, "motivo": "Cambiado",
                     "motivo_resolucion": "Cambiado"}
            respuestas = [client.post(_historial(), datos)]
            # Realizar `POST`, `PUT` y `DELETE` a `/validacion/historial/<A>/` con los mismos datos.
            cuerpo = "&".join(f"{k}={v}" for k, v in datos.items())
            respuestas += [
                client.post(_detalle(a), datos),
                client.put(_detalle(a), cuerpo, content_type="application/x-www-form-urlencoded"),
                client.delete(_detalle(a), cuerpo, content_type="application/x-www-form-urlencoded"),
            ]

        with fases.verificacion():
            # Las cuatro respuestas retornan código HTTP `405 Method Not Allowed`.
            assert [r.status_code for r in respuestas] == [405] * 4, f"Códigos: {[r.status_code for r in respuestas]}"
            # En la base de datos, la solicitud `#A` sigue existiendo
            guardada = Solicitud.objects.filter(pk=a.pk).first()
            assert guardada is not None, "La resolución se eliminó desde el historial"
            # y sigue rechazada,
            assert guardada.estado_validacion == EstadoV.RECHAZADA
            # con el motivo `"La sala está ocupada por otra actividad."`,
            assert guardada.motivo_resolucion == MOTIVO
            # resuelta por Valeria el 01/03/2027 a las 10:00.
            assert guardada.resuelta_por_id == valeria.pk and _local(guardada.resuelta_en) == datetime(2027, 3, 1, 10, 0)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac4_003_edicion_en_la_administracion(fases):
    """[AC4-003] Edición de una solicitud resuelta en la administración de Django."""
    from solicitudes.models import Solicitud

    EstadoV = Solicitud.EstadoValidacion

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal y el validador Víctor Lagos.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        victor = _validador("victor@uach.cl", "Víctor", "Lagos")
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
        soporte = _soporte()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/admin/solicitudes/solicitud/<A>/change/`.
            pagina = client.get(f"/admin/solicitudes/solicitud/{a.pk}/change/")
            # Realizar `POST` a esa página con la decisión aprobada, el motivo `"Cambiado"`, el validador Víctor y la fecha de resolución 2027-03-02 a las 12:00.
            edicion = client.post(f"/admin/solicitudes/solicitud/{a.pk}/change/", {
                "estado_validacion": EstadoV.ACEPTADA, "motivo_resolucion": "Cambiado", "resuelta_por": victor.pk,
                "resuelta_en_0": "2027-03-02", "resuelta_en_1": "12:00:00",
            })

        with fases.verificacion():
            # El `GET` retorna código HTTP `200 OK`
            assert pagina.status_code == 200, "El administrador no puede ver la solicitud resuelta en /admin/"
            # y la página no tiene el botón `"Guardar"`.
            raiz = dom(pagina)
            botones = [n.attrs.get("value", n.texto) for n in raiz.buscar("input", type="submit") + raiz.buscar("button")]
            assert "Guardar" not in botones, "La administración ofrece guardar cambios en una resolución"
            # El `POST` retorna código HTTP `403 Forbidden`.
            assert edicion.status_code == 403, f"Código del POST: {edicion.status_code}"
            # En la base de datos, la solicitud `#A` sigue rechazada,
            a.refresh_from_db()
            assert a.estado_validacion == EstadoV.RECHAZADA
            # con el motivo `"La sala está ocupada por otra actividad."`,
            assert a.motivo_resolucion == MOTIVO
            # resuelta por Valeria el 01/03/2027 a las 10:00.
            assert a.resuelta_por_id == valeria.pk and _local(a.resuelta_en) == datetime(2027, 3, 1, 10, 0)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, victor, soporte], areas=[area])


def test_ac4_004_borrado_en_la_administracion(fases):
    """[AC4-004] Borrado de una solicitud resuelta en la administración de Django."""
    from solicitudes.models import Solicitud

    EstadoV = Solicitud.EstadoValidacion

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        # Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a, b = (_solicitud(sofia, area, f) for f in _dias_habiles(date(2027, 4, 5), 2))
        # Valeria rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        _resolver(valeria, b, False, MOTIVO)
        # Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
        soporte = _soporte()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/admin/solicitudes/solicitud/<A>/delete/`, confirmando el borrado.
            borrado = client.post(f"/admin/solicitudes/solicitud/{a.pk}/delete/", {"post": "yes"})
            # Realizar `POST` a `/admin/solicitudes/solicitud/` con la acción `delete_selected` sobre las solicitudes `#A` y `#B`, confirmando el borrado.
            client.post("/admin/solicitudes/solicitud/", {
                "action": "delete_selected", "_selected_action": [a.pk, b.pk], "post": "yes",
            })

        with fases.verificacion():
            # El borrado de la solicitud `#A` retorna código HTTP `403 Forbidden`.
            assert borrado.status_code == 403, f"Código del borrado: {borrado.status_code}"
            # En la base de datos siguen las solicitudes `#A`
            assert Solicitud.objects.filter(pk=a.pk).exists(), "Una resolución se eliminó desde /admin/"
            # y `#B`, las dos rechazadas.
            assert list(Solicitud.objects.filter(pk__in=[a.pk, b.pk]).values_list("estado_validacion", flat=True)) \
                == [EstadoV.RECHAZADA] * 2, "El borrado en lote eliminó una resolución"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, soporte], areas=[area])


def test_ac4_005_bloques_y_acompanantes_en_la_administracion(fases):
    """[AC4-005] Bloques y acompañantes de una solicitud resuelta en la administración de Django."""
    from solicitudes.models import Acompanante

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        horas = ("08:10", "09:40")
        segundo = _bloque(date(2027, 4, 5), "09:40")
        # La validadora Valeria Vidal.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05 con los dos bloques y la acompañante Carla Díaz.
        a = _solicitud(sofia, area, date(2027, 4, 5), horas=horas, personas=2)
        carla = Acompanante.objects.create(solicitud=a, nombre="Carla Díaz", correo="carla@uach.cl")
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
        soporte = _soporte()
        client = cliente(soporte)
        # La validadora Valeria Vidal con la sesión iniciada en un segundo cliente HTTP.
        client_v = cliente(valeria)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/admin/solicitudes/solicitudbloque/<id>/delete/` con el bloque de 08:10 a 09:40 de la solicitud `#A`, confirmando el borrado.
            primero = a.solicitudes_bloques.order_by("bloque__inicio").first()
            client.post(f"/admin/solicitudes/solicitudbloque/{primero.pk}/delete/", {"post": "yes"})
            # Realizar `POST` a `/admin/solicitudes/acompanante/<id>/change/` con la acompañante Carla Díaz y el nombre `"Otra Persona"`.
            client.post(f"/admin/solicitudes/acompanante/{carla.pk}/change/",
                        {"solicitud": a.pk, "nombre": "Otra Persona", "correo": "carla@uach.cl"})
            # Realizar `POST` a `/admin/solicitudes/acompanante/<id>/delete/` con la acompañante Carla Díaz, confirmando el borrado.
            client.post(f"/admin/solicitudes/acompanante/{carla.pk}/delete/", {"post": "yes"})
            # Realizar `POST` a `/admin/agenda/bloque/<id>/change/` con el bloque de 09:40 a 11:10 y el horario de 09:45 a 11:05.
            client.post(f"/admin/agenda/bloque/{segundo.pk}/change/", _datos_bloque(segundo, "09:45", "11:05"))
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            respuesta = client_v.get(_historial())
            # y leer el registro `#A`.
            registro = _registro(_registros(respuesta), a)

        with fases.verificacion():
            # En la base de datos, la solicitud `#A` sigue con sus dos bloques
            assert a.solicitudes_bloques.count() == 2, "Un bloque de una solicitud resuelta se borró desde /admin/"
            # y con la acompañante Carla Díaz, con su nombre.
            assert list(a.acompanantes.values_list("nombre", flat=True)) == ["Carla Díaz"], \
                "Una acompañante de una solicitud resuelta cambió o se borró desde /admin/"
            # El registro `#A` muestra los bloques `08:10–09:40`
            bloques = _bloques(registro) or []
            assert "08:10–09:40" in bloques, f"Bloques del registro: {bloques}"
            # y `09:40–11:10`.
            assert "09:40–11:10" in bloques, f"El registro cambió de horario al editar el bloque en /admin/: {bloques}"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_v)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria, soporte], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Solicitud original desde el registro
# ---------------------------------------------------------------------------

def test_ac5_001_apertura_de_la_solicitud_desde_su_registro(fases):
    """[AC5-001] Apertura de la solicitud desde su registro (Happy Path)."""
    from solicitudes.models import Acompanante

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área, con el correo `sofia@uach.cl`, y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        horas = ("08:10", "09:40")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, enviada con ese reloj, del área `"Decanatura"`, para el lunes 2027-04-05 con los dos bloques,
        datos = {"horas": horas}
        # con el motivo `"Grabación de cápsula para el curso"`,
        datos["motivo"] = "Grabación de cápsula para el curso"
        # las observaciones `"Necesitamos el micrófono de solapa"`,
        datos["observaciones"] = "Necesitamos el micrófono de solapa"
        # `2` personas en sala
        datos["personas"] = 2
        a = _solicitud(sofia, area, date(2027, 4, 5), **datos)
        # y la acompañante Carla Díaz, con el correo `carla@uach.cl`.
        Acompanante.objects.create(solicitud=a, nombre="Carla Díaz", correo="carla@uach.cl")
        # Con el reloj en el martes 2027-03-02 a las 10:00, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        reloj.mover(date(2027, 3, 2), time(10, 0))
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            historial = client.get(_historial())
            # y leer el enlace del registro `#A`.
            enlace = _enlace(_registro(_registros(historial), a))
            # Realizar `GET` a la dirección de ese enlace.
            respuesta = client.get(enlace) if enlace else None
            envio = _envio(dom(respuesta)) if respuesta is not None else {}

        with fases.verificacion():
            # El registro `#A` tiene un enlace a su solicitud.
            assert enlace is not None, "El registro no permite abrir la solicitud"
            # La página del enlace retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Muestra a la solicitante, Sofía Solicitante,
            assert "Sofía Solicitante" in envio.get("Solicitante", ""), f"Lo enviado: {envio}"
            # con su correo `sofia@uach.cl`.
            assert "sofia@uach.cl" in envio.get("Solicitante", "")
            # Muestra el área `"Decanatura"`.
            assert envio.get("Unidad") == "Decanatura"
            # Muestra la fecha de la reserva, `05/04/2027`.
            assert "05/04/2027" in envio.get("Fecha", "")
            # Muestra los dos bloques, `08:10–09:40`
            assert "08:10–09:40" in envio.get("Bloques", "")
            # y `09:40–11:10`.
            assert "09:40–11:10" in envio.get("Bloques", ""), "El detalle no muestra todos los bloques pedidos"
            # Muestra el motivo `"Grabación de cápsula para el curso"`.
            assert envio.get("Motivo") == "Grabación de cápsula para el curso"
            # Muestra las observaciones `"Necesitamos el micrófono de solapa"`.
            assert envio.get("Observaciones") == "Necesitamos el micrófono de solapa"
            # Muestra las `2` personas en sala.
            assert envio.get("Personas en sala") == "2"
            # Muestra a la acompañante Carla Díaz,
            assert "Carla Díaz" in envio.get("Acompañantes", "")
            # con su correo `carla@uach.cl`.
            assert "carla@uach.cl" in envio.get("Acompañantes", "")
            # Muestra la fecha y hora de envío, `01/03/2027 10:00`.
            assert "01/03/2027 10:00" in respuesta.content.decode("utf-8"), "El detalle no muestra cuándo se envió la solicitud"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac5_002_enlaces_de_la_aprobada_y_de_la_que_perdio_el_bloque(fases):
    """[AC5-002] Enlaces de una solicitud aprobada y de la que perdió el bloque."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, los solicitantes Sofía Solicitante y Tomás Torres de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        tomas = crear_usuario("tomas@uach.cl", areas=[area], nombre="Tomás", apellido="Torres")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, con el motivo `"Grabación de cápsula para el curso"`, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5), motivo="Grabación de cápsula para el curso")
        # La solicitud B de Tomás, con el motivo `"Entrevista para el podcast de la facultad"`, en revisión, para la misma fecha y el mismo bloque.
        b = _solicitud(tomas, area, date(2027, 4, 5), motivo="Entrevista para el podcast de la facultad")
        # Valeria aprueba la solicitud A y rechaza la solicitud B, que pedía el mismo bloque, con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, True, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/`
            historial = client.get(_historial())
            # y leer el enlace de los registros `#A` y `#B`.
            registros = _registros(historial)
            enlaces = {s.pk: _enlace(_registro(registros, s)) for s in (a, b)}
            # Realizar `GET` a la dirección de cada enlace.
            paginas = {pk: client.get(e) if e else None for pk, e in enlaces.items()}

        with fases.verificacion():
            # Las dos páginas retornan código HTTP `200 OK`.
            assert all(p is not None and p.status_code == 200 for p in paginas.values()), f"Enlaces: {enlaces}"
            # La página abierta desde el registro `#A` es la de la solicitud `#A`,
            raiz_a = dom(paginas[a.pk])
            assert raiz_a.primero("h2") is not None and raiz_a.primero("h2").texto == f"Solicitud #{a.pk}"
            # con el motivo `"Grabación de cápsula para el curso"`.
            assert _envio(raiz_a).get("Motivo") == "Grabación de cápsula para el curso"
            # La página abierta desde el registro `#B` es la de la solicitud `#B`,
            raiz_b = dom(paginas[b.pk])
            assert raiz_b.primero("h2") is not None and raiz_b.primero("h2").texto == f"Solicitud #{b.pk}", \
                "El registro de la que perdió el bloque abre otra solicitud"
            # con el motivo `"Entrevista para el podcast de la facultad"`.
            assert _envio(raiz_b).get("Motivo") == "Entrevista para el podcast de la facultad"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, tomas, valeria], areas=[area])


def test_ac5_003_detalle_sin_sesion_o_sin_rol(fases):
    """[AC5-003] Detalle sin sesión o con una cuenta que no valida."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, los solicitantes Sofía Solicitante y Tomás Torres de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        tomas = crear_usuario("tomas@uach.cl", areas=[area], nombre="Tomás", apellido="Torres")
        # La validadora Valeria Vidal y el personal de apoyo Pablo Apoyo.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        pablo = _con_rol("pablo@uach.cl", "APOYO", "Pablo", "Apoyo")
        # La solicitud A de Sofía, con el motivo `"Grabación de cápsula para el curso"`, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5), motivo="Grabación de cápsula para el curso")
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Un cliente HTTP sin sesión, otro con la sesión de Tomás y otro con la de Pablo.
        clientes = [cliente(), cliente(tomas), cliente(pablo)]

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validacion/historial/<A>/` con cada uno de los tres clientes.
            respuestas = [c.get(_detalle(a)) for c in clientes]

        with fases.verificacion():
            # Ninguna de las tres respuestas retorna código HTTP `200 OK`.
            assert [r.status_code for r in respuestas].count(200) == 0, f"Códigos: {[r.status_code for r in respuestas]}"
            # Ninguna de las tres respuestas muestra el motivo `"Grabación de cápsula para el curso"`.
            assert not any("Grabación de cápsula para el curso" in r.content.decode("utf-8") for r in respuestas), \
                "Una cuenta sin rol de validación ve la solicitud completa"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(*clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, tomas, valeria, pablo], areas=[area])


def test_ac5_004_numero_de_solicitud_inexistente(fases):
    """[AC5-004] Número de una solicitud que no existe."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
        a = _solicitud(sofia, area, date(2027, 4, 5))
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)
        # Un número de solicitud que no existe, mayor que el de `#A`.
        numero = a.pk + 100000

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/<número>/` con ese número.
            respuesta = client.get(_detalle(numero))

        with fases.verificacion():
            # La respuesta retorna código HTTP `404 Not Found`.
            assert respuesta.status_code == 404, f"Código: {respuesta.status_code}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])


def test_ac5_005_datos_enviados_con_codigo_html(fases):
    """[AC5-005] Datos enviados con código HTML o JavaScript."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj()
        # Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
        area = crear_area("Decanatura")
        sofia = crear_usuario("sofia@uach.cl", areas=[area], nombre="Sofía", apellido="Solicitante")
        # La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
        valeria = _validador("valeria@uach.cl", "Valeria", "Vidal")
        client = cliente(valeria)
        # La solicitud A de Sofía, en revisión, para el lunes 2027-04-05, con el motivo `"<b>Grabación</b> de cápsula"`
        datos = {"motivo": "<b>Grabación</b> de cápsula"}
        # y las observaciones `"<script>alert('x')</script> micrófono"`.
        datos["observaciones"] = "<script>alert('x')</script> micrófono"
        a = _solicitud(sofia, area, date(2027, 4, 5), **datos)
        # Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
        _resolver(valeria, a, False, MOTIVO)

    try:
        with fases.ejecucion():
            # Como Valeria, realizar `GET` a `/validacion/historial/<A>/`.
            respuesta = client.get(_detalle(a))
            html = respuesta.content.decode("utf-8")
            envio = _envio(dom(respuesta))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El HTML no contiene la etiqueta `<b>Grabación</b>`
            assert "<b>Grabación</b>" not in html, "El motivo de la solicitud se inserta como HTML"
            # ni la etiqueta `<script>alert('x')</script>`.
            assert "<script>alert('x')</script>" not in html, "Las observaciones se insertan como HTML"
            # La página muestra como texto el motivo `<b>Grabación</b> de cápsula`
            assert envio.get("Motivo") == "<b>Grabación</b> de cápsula"
            # y las observaciones `<script>alert('x')</script> micrófono`.
            assert envio.get("Observaciones") == "<script>alert('x')</script> micrófono"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[sofia, valeria], areas=[area])
