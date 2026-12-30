"""US-09: Historial de Solicitudes (para el solicitante)."""

import re
from datetime import date, datetime, time, timedelta
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.test import Client
from django.utils import timezone

from oev.tests.servidor_simulado import base_restaurada, clave_de_produccion, servidor  # noqa: F401
from personas.models import Rol
from solicitudes.models import Solicitud
from utiles_pruebas import (
    avisos, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, elegir_area, solicitud_directa, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us09]

EstadoV, EstadoC = Solicitud.EstadoValidacion, Solicitud.EstadoConfirmacion

# Miércoles: los casos fijan "hoy" en este día para que las fechas no dependan
# del día de ejecución y caigan siempre de lunes a viernes.
HOY = date(2027, 3, 10)


def _reloj(hora=time(15, 0), dia=HOY):
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. Se inicia
    antes de crear los clientes, para que la sesión caduque según ese reloj.
    Devuelve la hora en UTC, como `timezone.now()`: así una fecha tomada de
    `now()` sin pasar a la hora local se nota a las 22:30 (AC5-002)."""
    momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
    reloj = mock.patch("django.utils.timezone.now", return_value=momento)
    reloj.start()
    return reloj


def _en_fecha(fecha, *horas):
    """Los bloques de la jornada que empiezan a esas horas el día de la semana de `fecha`."""
    return [_bloque(fecha, h) for h in horas]


def _solicitud(solicitante, area, fecha, estado=None, confirmacion=None, horas=("08:10",), **extra):
    """Una solicitud con los bloques de esas horas, registrada en la base (ver `solicitud_directa`)."""
    return solicitud_directa(solicitante, area, fecha, _en_fecha(fecha, *horas), estado=estado,
                             confirmacion=confirmacion, **extra)


def _validador(correo="vera@uach.cl"):
    return crear_usuario(correo, roles=[Rol.VALIDADOR], nombre="Vera", apellido="Valida")


def _resolver(client, solicitud, accion, motivo=""):
    """Aprueba o rechaza desde el panel del validador (US-07), la vía del sistema."""
    respuesta = client.post(url("resolver_solicitud"), {"accion": accion, "solicitud": solicitud.pk, "motivo": motivo})
    assert respuesta.status_code == 200, f"El panel no pudo {accion} la solicitud #{solicitud.pk}: {respuesta.content!r}"
    return respuesta


def _filas(respuesta):
    """Las filas del historial por número de solicitud (`"#12"`)."""
    tabla = dom(respuesta).primero("table", clase="historial")
    if tabla is None or tabla.primero("tbody") is None:
        return {}
    filas = {}
    for tr in tabla.primero("tbody").buscar("tr"):
        numero = tr.primero("td", data_titulo="N.º")
        if numero is not None:
            filas[numero.texto] = tr
    return filas


def _fila(filas, solicitud):
    return filas.get(f"#{solicitud.pk}")


def _celda(tr, titulo):
    return tr.primero("td", data_titulo=titulo) if tr is not None else None


def _estado(tr):
    """El nombre del estado de la fila, o None."""
    span = tr.primero("span", clase="estado") if tr is not None else None
    return span.texto if span is not None else None


def _fecha(tr):
    celda = _celda(tr, "Fecha")
    return celda.texto if celda is not None else None


def _bloques(tr):
    celda = _celda(tr, "Bloque")
    return [li.texto for li in celda.buscar("li")] if celda is not None else None


def _motivo(tr):
    """El motivo del rechazo que muestra la fila, o None."""
    p = tr.primero("p", clase="motivo-rechazo") if tr is not None else None
    return p.texto if p is not None else None


def _retiro(tr):
    """La dirección del formulario cuyo botón dice `"Retirar"`, o None."""
    if tr is None:
        return None
    for form in tr.buscar("form"):
        if any(b.texto == "Retirar" for b in form.buscar("button")):
            return form.attrs.get("action")
    return None


def _tarjeta(respuesta, inicio):
    """La tarjeta del bloque que empieza a `inicio` en los bloques del día del paso 1, o None."""
    for label in dom(respuesta).buscar("label", clase="tarjeta-bloque"):
        if label.attrs.get("data-hora", "").startswith(inicio):
            return label
    return None


def _insignias(tarjeta):
    return [s.texto for s in tarjeta.buscar("span", clase="badge")] if tarjeta is not None else []


# ---------------------------------------------------------------------------
# AC1 — Listado de mis solicitudes con bloque, fecha y estado
# ---------------------------------------------------------------------------

def test_ac1_001_listado_con_fecha_bloques_y_estado(fases):
    """[AC1-001] Listado de las solicitudes propias con su fecha, sus bloques y su estado (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        horas = ("08:10", "09:40")
        # La solicitud A, en revisión, para el lunes 2027-04-05 con los dos bloques.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=horas)
        # La solicitud B, en revisión, para el martes 2027-04-06 con el bloque de 08:10 a 09:40.
        b = _solicitud(solicitante, area, date(2027, 4, 6), horas=horas[:1])
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            # y leer las filas del historial.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial tiene una fila por cada solicitud: `#A` y `#B`.
            assert sorted(filas) == sorted([f"#{a.pk}", f"#{b.pk}"]), f"Filas del historial: {sorted(filas)}"
            # La fila `#A` muestra la fecha `"Lunes 05/04/2027"`
            assert _fecha(_fila(filas, a)) == "Lunes 05/04/2027"
            # y los dos bloques, `08:10 – 09:40` y `09:40 – 11:10`.
            assert _bloques(_fila(filas, a)) == ["08:10 – 09:40", "09:40 – 11:10"], "La fila no muestra todos los bloques de la solicitud"
            # La fila `#B` muestra la fecha `"Martes 06/04/2027"`
            assert _fecha(_fila(filas, b)) == "Martes 06/04/2027"
            # y solo el bloque `08:10 – 09:40`.
            assert _bloques(_fila(filas, b)) == ["08:10 – 09:40"]
            # Las dos filas dicen `"En revisión por la Oficina"`.
            assert [_estado(_fila(filas, s)) for s in (a, b)] == ["En revisión por la Oficina"] * 2
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_002_solicitudes_de_otros_solicitantes(fases):
    """[AC1-002] Solicitudes de otros solicitantes."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y dos solicitantes de esa área, Ana y Beto; Ana con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana")
        beto = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto")
        client = cliente(ana)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A de Ana, en revisión, para el lunes 2027-04-05.
        a = _solicitud(ana, area, date(2027, 4, 5), horas=(hora,))
        # La solicitud E de Ana, aceptada y confirmada, del martes 2027-03-02.
        e = _solicitud(ana, area, date(2027, 3, 2), EstadoV.ACEPTADA, EstadoC.CONFIRMADA, horas=(hora,))
        # La solicitud C de Beto, en revisión, para el martes 2027-04-06.
        c = _solicitud(beto, area, date(2027, 4, 6), horas=(hora,))
        # La solicitud D de Beto, aceptada y confirmada, del lunes 2027-03-01.
        d = _solicitud(beto, area, date(2027, 3, 1), EstadoV.ACEPTADA, EstadoC.CONFIRMADA, horas=(hora,))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Como Ana, realizar `GET` a `/solicitar/mis-solicitudes/?vista=proximas`
            proximas = client.get(url("mis_solicitudes", vista="proximas"))
            # y `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`.
            anteriores = client.get(url("mis_solicitudes", vista="anteriores"))
            # Leer las filas de las dos pestañas.
            filas_proximas, filas_anteriores = _filas(proximas), _filas(anteriores)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert proximas.status_code == 200 and anteriores.status_code == 200
            # Próximas muestra la fila `#A`
            assert _fila(filas_proximas, a) is not None
            # y Anteriores, la fila `#E`.
            assert _fila(filas_anteriores, e) is not None
            # Ninguna de las dos pestañas muestra las filas `#C` ni `#D`.
            ajenas = {f"#{c.pk}", f"#{d.pk}"}
            assert not ajenas & (set(filas_proximas) | set(filas_anteriores)), "El historial muestra solicitudes de otro solicitante"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, beto], areas=[area])


def test_ac1_003_solicitudes_de_todas_las_areas(fases):
    """[AC1-003] Solicitudes de distintas áreas del mismo solicitante."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Dos áreas activas, X e Y, y un solicitante de las dos, con la sesión iniciada en un cliente HTTP.
        area_x, area_y = crear_area("Decanatura"), crear_area("Educación Continua Online")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area_x, area_y])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, en revisión, del área X para el lunes 2027-04-05.
        a = _solicitud(solicitante, area_x, date(2027, 4, 5), horas=(hora,))
        # La solicitud B, en revisión, del área Y para el martes 2027-04-06.
        b = _solicitud(solicitante, area_y, date(2027, 4, 6), horas=(hora,))
        # El solicitante elige el área X al empezar una solicitud nueva.
        elegir_area(client, area_x)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            # y leer las filas del historial.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El historial muestra la fila `#A`
            assert _fila(filas, a) is not None
            # y la fila `#B`.
            assert _fila(filas, b) is not None, "El historial omite la solicitud del área que no se eligió al solicitar"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y las áreas de prueba.
            eliminar(usuarios=[solicitante], areas=[area_x, area_y])


def test_ac1_004_estado_actual_de_cada_solicitud(fases):
    """[AC1-004] Estado actual de cada solicitud próxima."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # Solicitudes próximas del solicitante, una por estado:
        nueva = lambda fecha, *estados, **extra: _solicitud(solicitante, area, fecha, *estados, horas=(hora,), **extra)  # noqa: E731
        # `A` en revisión, para el lunes 2027-04-05;
        a = nueva(date(2027, 4, 5))
        # `B` aceptada sin confirmar, para el martes 2027-04-06;
        b = nueva(date(2027, 4, 6), EstadoV.ACEPTADA)
        # `C` aceptada con el recordatorio de confirmación enviado, para el viernes 2027-03-12;
        c = nueva(date(2027, 3, 12), EstadoV.ACEPTADA, EstadoC.PENDIENTE, recordatorio_enviado_en=timezone.now())
        # `D` aceptada y confirmada, para el miércoles 2027-04-07;
        d = nueva(date(2027, 4, 7), EstadoV.ACEPTADA, EstadoC.CONFIRMADA)
        # `E` rechazada, para el jueves 2027-04-08;
        e = nueva(date(2027, 4, 8), EstadoV.RECHAZADA, motivo_resolucion="La sala está ocupada.", resuelta_en=timezone.now())
        # `F` aceptada y cancelada por el solicitante el 2027-03-10, para el viernes 2027-04-09;
        f = nueva(date(2027, 4, 9), EstadoV.ACEPTADA, EstadoC.CANCELADA, cancelada_en=timezone.now())
        # `G` retirada por el solicitante, para el lunes 2027-04-12.
        g = nueva(date(2027, 4, 12), EstadoV.RETIRADA)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            # y leer las filas del historial.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila `#A` dice `"En revisión por la Oficina"`.
            assert _estado(_fila(filas, a)) == "En revisión por la Oficina"
            # La fila `#B` dice `"Aceptada"`.
            assert _estado(_fila(filas, b)) == "Aceptada"
            # La fila `#C` dice `"Pendiente de confirmación"`.
            assert _estado(_fila(filas, c)) == "Pendiente de confirmación"
            # La fila `#D` dice `"Confirmada"`.
            assert _estado(_fila(filas, d)) == "Confirmada"
            # La fila `#E` dice `"Rechazada"`.
            assert _estado(_fila(filas, e)) == "Rechazada"
            # La fila `#F` dice `"Cancelada"`.
            assert _estado(_fila(filas, f)) == "Cancelada"
            # La fila `#G` dice `"Retirada"`.
            assert _estado(_fila(filas, g)) == "Retirada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_005_historial_de_varias_paginas(fases):
    """[AC1-005] Historial con más solicitudes de las que caben en una página."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # 21 solicitudes en revisión del solicitante, una por día hábil desde el lunes 2027-04-05.
        dias = [date(2027, 4, 5) + timedelta(days=n) for n in range(40)]
        dias = [d for d in dias if d.weekday() < 5][:21]
        solicitudes = [_solicitud(solicitante, area, d, horas=(hora,)) for d in dias]
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a la primera página del historial
            primera = client.get(url("mis_solicitudes", vista="proximas", pagina=1))
            # y `GET` a la segunda página.
            segunda = client.get(url("mis_solicitudes", vista="proximas", pagina=2))
            # Leer los números de solicitud de las filas de las dos páginas.
            numeros_1, numeros_2 = list(_filas(primera)), list(_filas(segunda))

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert primera.status_code == 200 and segunda.status_code == 200
            # La primera página ofrece el enlace `"Siguiente"`.
            siguiente = next((a for a in dom(primera).buscar("a") if a.texto == "Siguiente"), None)
            assert siguiente is not None, "La primera página no ofrece cómo llegar a las demás solicitudes"
            # Entre las dos páginas aparecen las 21 solicitudes.
            assert set(numeros_1) | set(numeros_2) == {f"#{s.pk}" for s in solicitudes}
            # Ninguna solicitud aparece en las dos páginas.
            assert not set(numeros_1) & set(numeros_2), "Una solicitud aparece repetida en las dos páginas"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac1_006_pestana_o_pagina_manipuladas(fases):
    """[AC1-006] Pestaña o página manipuladas en la dirección."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, en revisión, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` al historial con `vista=xyz`,
            respuestas = [client.get(url("mis_solicitudes", vista="xyz"))]
            # con `pagina=abc`,
            respuestas.append(client.get(url("mis_solicitudes", pagina="abc")))
            # con `pagina=9999`
            respuestas.append(client.get(url("mis_solicitudes", pagina=9999)))
            # y con `pagina=-1`.
            respuestas.append(client.get(url("mis_solicitudes", pagina=-1)))
            # Leer las filas de cada respuesta.
            filas = [_filas(r) for r in respuestas]

        with fases.verificacion():
            # Las cuatro respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * 4
            # Las cuatro muestran la fila `#A`.
            assert all(_fila(f, a) is not None for f in filas)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac1_007_carga_historiales_mientras_otros_ingresan(fases, servidor, request):
    """[AC1-007] Historial consultado por doce solicitantes mientras otros cuatro ingresan."""
    from configuracion.models import Parametros

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        Parametros.cargar()
        # Un área activa y 12 solicitantes de esa área, cada uno con la sesión iniciada en un cliente HTTP del servidor simulado.
        area = crear_area("Decanatura")
        solicitantes = [crear_usuario(f"solicitante{n:02d}@uach.cl", areas=[area]) for n in range(1, 13)]
        clientes = [servidor.cliente(s) for s in solicitantes]
        # 10 solicitudes por solicitante, 120 en total, una por día hábil desde el lunes 2027-04-05: cinco en revisión y cinco rechazadas.
        dias = [d for d in (date(2027, 4, 5) + timedelta(days=n) for n in range(12)) if d.weekday() < 5]
        nombres = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")
        horarios = (("08:10", "08:10 – 09:40"), ("09:40", "09:40 – 11:10"), ("11:10", "11:10 – 12:40"),
                    ("14:10", "14:10 – 15:40"), ("15:40", "15:40 – 17:10"), ("17:10", "17:10 – 18:40"))
        esperados = []
        for i, solicitante in enumerate(solicitantes):
            hora, horario = horarios[i % 6]
            suyas = {}
            for n, dia in enumerate(dias):
                if n % 2:
                    s = _solicitud(solicitante, area, dia, EstadoV.RECHAZADA, horas=(hora,),
                                   motivo_resolucion="La sala está ocupada.", resuelta_en=timezone.now())
                else:
                    s = _solicitud(solicitante, area, dia, horas=(hora,))
                suyas[f"#{s.pk}"] = (f"{nombres[dia.weekday()]} {dia:%d/%m/%Y}", [horario],
                                     "Rechazada" if n % 2 else "En revisión por la Oficina")
            esperados.append(suyas)
        # Otros 4 solicitantes (`ingreso1@uach.cl` a `ingreso4@uach.cl`, clave `"ClaveValida123"`), cuya contraseña se calcula como en producción (`clave_de_produccion`).
        request.getfixturevalue("clave_de_produccion")  # recién aquí, para que las 12 cuentas anteriores no paguen ese cálculo
        ingresantes = [crear_usuario(f"ingreso{n}@uach.cl", areas=[area], clave="ClaveValida123") for n in range(1, 5)]
        # Un cliente HTTP del servidor simulado, sin sesión, para cada uno de los 4.
        puertas = [servidor.cliente() for _ in ingresantes]

    try:
        with fases.ejecucion():
            # Enviar juntos los 4 `POST` a `/solicitante/entrar/` y, detrás de ellos, los 12 `GET` a `/solicitar/mis-solicitudes/`.
            atenciones = servidor.atender([
                *[lambda c=c, correo=u.email: c.post(url("login_solicitante"), {"username": correo, "password": "ClaveValida123"})
                  for c, u in zip(puertas, ingresantes)],
                *[lambda c=c: c.get(url("mis_solicitudes")) for c in clientes],
            ])
            ingresos, consultas = atenciones[:4], atenciones[4:]

        with fases.verificacion():
            # Los 12 historiales retornan `200 OK`; ninguno falla ni responde `500`.
            distintos = [a for a in consultas if a.estado != 200]
            assert len(consultas) == 12 and not distintos, f"{len(distintos)} de 12 historiales no respondieron 200: {distintos}"
            historiales = [_filas(a.respuesta) for a in consultas]
            # Cada historial tiene exactamente las 10 solicitudes de su dueño.
            ajenos = [(s.email, sorted(filas)) for s, filas, suyas in zip(solicitantes, historiales, esperados)
                      if set(filas) != set(suyas)]
            assert not ajenos, f"{len(ajenos)} de 12 historiales no muestran justo las solicitudes de su dueño: {ajenos[:2]}"
            # Cada fila muestra la fecha, el bloque y el estado de esa solicitud.
            malas = [(numero, suyas[numero], (_fecha(tr), _bloques(tr), _estado(tr)))
                     for filas, suyas in zip(historiales, esperados) for numero, tr in filas.items()
                     if (_fecha(tr), _bloques(tr), _estado(tr)) != suyas[numero]]
            assert not malas, f"{len(malas)} de 120 filas con otros datos (número, esperado, mostrado): {malas[:2]}"
            # Los 4 ingresos retornan `204 No Content` y cada uno abre la sesión de su propia persona.
            assert [a.estado for a in ingresos] == [204] * 4, f"Ingresos: {ingresos}"
            cruzadas = [u.email for c, u in zip(puertas, ingresantes) if c.session.get("_auth_user_id") != str(u.pk)]
            assert not cruzadas, f"Quedaron sin sesión o con la de otra persona: {cruzadas}"
            # Cada petición termina en menos de `5` segundos, contando la espera.
            demora_ingreso, demora_consulta = max(a.segundos for a in ingresos), max(a.segundos for a in consultas)
            assert max(demora_ingreso, demora_consulta) < 5, (
                f"El ingreso más lento tardó {demora_ingreso:.2f} s y el historial más lento, {demora_consulta:.2f} s")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los 16 clientes HTTP.
            cerrar(*clientes, *puertas)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[*solicitantes, *ingresantes], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Motivo de una solicitud rechazada
# ---------------------------------------------------------------------------

def test_ac2_001_motivo_de_la_solicitud_rechazada(fases):
    """[AC2-001] Motivo de una solicitud rechazada por el validador (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
        area = crear_area("Decanatura")
        solicitante, validador = crear_usuario("rosa@uach.cl", areas=[area]), _validador()
        client, client_v = cliente(solicitante), cliente(validador)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A del solicitante, en revisión, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        # El validador rechaza la solicitud A desde su panel con el motivo `"La sala estará en mantención ese día."`
        _resolver(client_v, a, "rechazar", "La sala estará en mantención ese día.")
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Como el solicitante, realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            # y leer la fila `#A`.
            fila = _fila(_filas(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila `#A` dice `"Rechazada"`
            assert _estado(fila) == "Rechazada"
            # y muestra el motivo `"La sala estará en mantención ese día."`
            assert _motivo(fila) == "La sala estará en mantención ese día.", "El historial no muestra el motivo que dejó el validador"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_v)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])


def test_ac2_002_motivo_solo_en_su_solicitud(fases):
    """[AC2-002] Motivos de varias solicitudes con distinto resultado."""
    motivo_a, motivo_b = "Motivo de A: la sala está ocupada.", "Motivo de B: falta equipamiento."
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, rechazada con el motivo `"Motivo de A: la sala está ocupada."`, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), EstadoV.RECHAZADA, horas=(hora,),
                       motivo_resolucion=motivo_a, resuelta_en=timezone.now())
        # La solicitud B, rechazada con el motivo `"Motivo de B: falta equipamiento."`, para el martes 2027-04-06.
        b = _solicitud(solicitante, area, date(2027, 4, 6), EstadoV.RECHAZADA, horas=(hora,),
                       motivo_resolucion=motivo_b, resuelta_en=timezone.now())
        # La solicitud C, aceptada, para el miércoles 2027-04-07.
        c = _solicitud(solicitante, area, date(2027, 4, 7), EstadoV.ACEPTADA, horas=(hora,))
        # La solicitud D, en revisión, para el jueves 2027-04-08.
        d = _solicitud(solicitante, area, date(2027, 4, 8), horas=(hora,))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            # y leer las filas del historial.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila `#A` muestra el motivo de A
            texto_a = _fila(filas, a).texto if _fila(filas, a) is not None else ""
            assert motivo_a in texto_a
            # y no el de B.
            assert motivo_b not in texto_a
            # La fila `#B` muestra el motivo de B
            texto_b = _fila(filas, b).texto if _fila(filas, b) is not None else ""
            assert motivo_b in texto_b
            # y no el de A.
            assert motivo_a not in texto_b
            # Las filas `#C` y `#D` no muestran ninguno de los dos motivos.
            for otra in (c, d):
                texto = _fila(filas, otra).texto if _fila(filas, otra) is not None else ""
                assert motivo_a not in texto and motivo_b not in texto, f"La fila #{otra.pk} muestra un motivo de rechazo"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac2_003_motivo_con_html_o_javascript(fases):
    """[AC2-003] Motivo con código HTML o JavaScript."""
    motivo = '<script>alert("x")</script> <b>Sala ocupada</b> & cerrada'
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, rechazada con el motivo `<script>alert("x")</script> <b>Sala ocupada</b> & cerrada`, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), EstadoV.RECHAZADA, horas=(hora,),
                       motivo_resolucion=motivo, resuelta_en=timezone.now())
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            respuesta = client.get(url("mis_solicitudes"))
            html = respuesta.content.decode("utf-8")
            # y leer la fila `#A`.
            fila = _fila(_filas(respuesta), a)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El HTML de la respuesta no contiene la etiqueta `<script>alert("x")</script>` sin escapar
            assert '<script>alert("x")</script>' not in html, "El motivo se inserta como HTML: el script queda en la página"
            # ni la etiqueta `<b>Sala ocupada</b>`.
            assert "<b>Sala ocupada</b>" not in html
            # El texto visible de la fila `#A` contiene el motivo tal como se escribió.
            assert fila is not None and motivo in fila.texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Cancelación de una solicitud propia antes de su aceptación
# ---------------------------------------------------------------------------

def test_ac3_001_retiro_de_solicitud_en_revision(fases):
    """[AC3-001] Retiro de una solicitud propia en revisión (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, en revisión, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        # La solicitud B, en revisión, para el martes 2027-04-06.
        b = _solicitud(solicitante, area, date(2027, 4, 6), horas=(hora,))
        # Abrir `/solicitar/mis-solicitudes/` y tomar la dirección del botón `"Retirar"` de la fila `#A`.
        retiro_a = _retiro(_fila(_filas(client.get(url("mis_solicitudes"))), a))

    try:
        with fases.ejecucion():
            # Enviar `POST` a la dirección del botón `"Retirar"` de `#A` siguiendo la redirección
            respuesta = client.post(retiro_a or url("retirar_solicitud", a.pk), follow=True)
            # y leer las filas del historial al que vuelve.
            filas = _filas(respuesta)

        with fases.verificacion():
            # Antes del retiro, la fila `#A` ofrecía el botón `"Retirar"`.
            assert retiro_a is not None, "La fila de la solicitud en revisión no ofrece el botón Retirar"
            # La respuesta final retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con el aviso `"Retiraste la solicitud #A. Su horario queda libre."`.
            assert f"Retiraste la solicitud #{a.pk}. Su horario queda libre." in avisos(dom(respuesta))
            # La fila `#A` dice `"Retirada"`.
            assert _estado(_fila(filas, a)) == "Retirada"
            # La fila `#B` sigue diciendo `"En revisión por la Oficina"`.
            assert _estado(_fila(filas, b)) == "En revisión por la Oficina"
            # En la base de datos, la solicitud A sigue existiendo, con estado retirada,
            assert Solicitud.objects.filter(pk=a.pk, estado_validacion=EstadoV.RETIRADA).exists()
            # y la solicitud B sigue en revisión.
            b.refresh_from_db()
            assert b.estado_validacion == EstadoV.PENDIENTE
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_002_solicitud_ya_aceptada(fases):
    """[AC3-002] Solicitud ya aceptada por el validador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
        area = crear_area("Decanatura")
        solicitante, validador = crear_usuario("rosa@uach.cl", areas=[area]), _validador()
        client, client_v = cliente(solicitante), cliente(validador)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # Las solicitudes A y B del solicitante, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        b = _solicitud(solicitante, area, date(2027, 4, 6), horas=(hora,))
        # Abrir `/solicitar/mis-solicitudes/` y tomar las direcciones de los botones `"Retirar"` de las filas `#A` y `#B`.
        filas_antes = _filas(client.get(url("mis_solicitudes")))
        retiro_a = _retiro(_fila(filas_antes, a)) or url("retirar_solicitud", a.pk)
        retiro_b = _retiro(_fila(filas_antes, b)) or url("retirar_solicitud", b.pk)
        # El validador acepta las solicitudes A y B desde su panel.
        _resolver(client_v, a, "aprobar")
        _resolver(client_v, b, "aprobar")
        # El solicitante confirma la asistencia a la reserva B.
        client.post(url("confirmar_solicitud", b.pk))

    try:
        with fases.ejecucion():
            # Enviar `POST` a la dirección de retiro de `#A` siguiendo la redirección
            respuesta_a = client.post(retiro_a, follow=True)
            # y `POST` a la de `#B`.
            respuesta_b = client.post(retiro_b, follow=True)
            # Leer las filas del historial de la última respuesta.
            filas = _filas(respuesta_b)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert respuesta_a.status_code == 200 and respuesta_b.status_code == 200
            # Cada respuesta trae el aviso `"No se pudo retirar la solicitud #N: ya no está en revisión."`, con su número.
            assert f"No se pudo retirar la solicitud #{a.pk}: ya no está en revisión." in avisos(dom(respuesta_a))
            assert f"No se pudo retirar la solicitud #{b.pk}: ya no está en revisión." in avisos(dom(respuesta_b))
            # La fila `#A` sigue diciendo `"Aceptada"`
            assert _estado(_fila(filas, a)) == "Aceptada"
            # y la fila `#B`, `"Confirmada"`.
            assert _estado(_fila(filas, b)) == "Confirmada"
            # Ninguna de las dos filas ofrece el botón `"Retirar"`.
            assert _retiro(_fila(filas, a)) is None and _retiro(_fila(filas, b)) is None
            # En la base de datos, A sigue aceptada
            a.refresh_from_db()
            assert a.estado_validacion == EstadoV.ACEPTADA, "Se retiró una solicitud ya aceptada por el validador"
            # y B sigue confirmada.
            b.refresh_from_db()
            assert (b.estado_validacion, b.estado_confirmacion) == (EstadoV.ACEPTADA, EstadoC.CONFIRMADA)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_v)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])


def test_ac3_003_solicitud_ya_rechazada_o_retirada(fases):
    """[AC3-003] Solicitud ya rechazada o ya retirada."""
    motivo = "La sala está reservada para una actividad oficial."
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
        area = crear_area("Decanatura")
        solicitante, validador = crear_usuario("rosa@uach.cl", areas=[area]), _validador()
        client, client_v = cliente(solicitante), cliente(validador)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # Las solicitudes A y B del solicitante, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        b = _solicitud(solicitante, area, date(2027, 4, 6), horas=(hora,))
        # Abrir `/solicitar/mis-solicitudes/` y tomar las direcciones de los botones `"Retirar"` de las filas `#A` y `#B`.
        filas_antes = _filas(client.get(url("mis_solicitudes")))
        retiro_a = _retiro(_fila(filas_antes, a)) or url("retirar_solicitud", a.pk)
        retiro_b = _retiro(_fila(filas_antes, b)) or url("retirar_solicitud", b.pk)
        # El validador rechaza la solicitud A desde su panel con el motivo `"La sala está reservada para una actividad oficial."`
        _resolver(client_v, a, "rechazar", motivo)
        # El solicitante retira la solicitud B.
        client.post(retiro_b)

    try:
        with fases.ejecucion():
            # Enviar `POST` a la dirección de retiro de `#A` siguiendo la redirección
            respuesta_a = client.post(retiro_a, follow=True)
            # y otra vez `POST` a la de `#B`.
            respuesta_b = client.post(retiro_b, follow=True)
            # Leer las filas del historial de la última respuesta.
            filas = _filas(respuesta_b)

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert respuesta_a.status_code == 200 and respuesta_b.status_code == 200
            # Cada respuesta trae el aviso `"No se pudo retirar la solicitud #N: ya no está en revisión."`, con su número.
            assert f"No se pudo retirar la solicitud #{a.pk}: ya no está en revisión." in avisos(dom(respuesta_a))
            assert f"No se pudo retirar la solicitud #{b.pk}: ya no está en revisión." in avisos(dom(respuesta_b))
            # La fila `#A` sigue diciendo `"Rechazada"`
            assert _estado(_fila(filas, a)) == "Rechazada", "Se retiró una solicitud ya rechazada"
            # con el motivo `"La sala está reservada para una actividad oficial."`.
            assert _motivo(_fila(filas, a)) == motivo
            # La fila `#B` sigue diciendo `"Retirada"`.
            assert _estado(_fila(filas, b)) == "Retirada"
            # En la base de datos, A sigue rechazada
            a.refresh_from_db()
            assert a.estado_validacion == EstadoV.RECHAZADA
            # y B sigue retirada.
            b.refresh_from_db()
            assert b.estado_validacion == EstadoV.RETIRADA
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, client_v)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador], areas=[area])


def test_ac3_004_solicitud_ajena_inexistente_o_sin_sesion(fases):
    """[AC3-004] Solicitud ajena, inexistente o sin sesión."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y dos solicitantes de esa área, Ana y Beto; Beto con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana")
        beto = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto")
        client = cliente(beto)
        # Un segundo cliente HTTP sin sesión.
        anonimo = cliente()
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A de Ana, en revisión, para el lunes 2027-04-05.
        a = _solicitud(ana, area, date(2027, 4, 5), horas=(hora,))
        # Un número de solicitud que no existe.
        inexistente = a.pk + 1000
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Como Beto, enviar `POST` al retiro de la solicitud A siguiendo la redirección.
            ajena = client.post(url("retirar_solicitud", a.pk), follow=True)
            # Como Beto, enviar `POST` al retiro de la solicitud inexistente siguiendo la redirección.
            no_existe = client.post(url("retirar_solicitud", inexistente), follow=True)
            # Sin sesión, enviar `POST` al retiro de la solicitud A.
            sin_sesion = anonimo.post(url("retirar_solicitud", a.pk))

        with fases.verificacion():
            # Las dos respuestas de Beto retornan el mismo código HTTP,
            assert ajena.status_code == no_existe.status_code, f"Ajena: {ajena.status_code}; inexistente: {no_existe.status_code}"
            # que no es un error del servidor.
            assert ajena.status_code < 500
            # Las dos traen el mismo aviso, salvo el número de la solicitud.
            sin_numero = lambda respuesta, n: [t.replace(f"#{n}", "#N") for t in avisos(dom(respuesta))]  # noqa: E731
            assert sin_numero(ajena, a.pk) == sin_numero(no_existe, inexistente), "El aviso distingue una solicitud ajena de una inexistente"
            # La respuesta sin sesión redirige (`302 Found`) a `/solicitante/entrar/`.
            assert sin_sesion.status_code == 302 and sin_sesion["Location"].startswith("/solicitante/entrar/")
            # En la base de datos, la solicitud A sigue en revisión.
            a.refresh_from_db()
            assert a.estado_validacion == EstadoV.PENDIENTE, "Se retiró la solicitud de otra persona"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(client, anonimo)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[ana, beto], areas=[area])


def test_ac3_005_retiro_por_get_o_sin_csrf(fases):
    """[AC3-005] Retiro por `GET` o sin token CSRF."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # Un cliente HTTP que exige el token CSRF, con la sesión del solicitante iniciada.
        client = Client(enforce_csrf_checks=True)
        client.handler.load_middleware()
        client.force_login(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, en revisión, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))

    try:
        with fases.ejecucion():
            # Realizar `GET` a la dirección de retiro de la solicitud A.
            client.get(url("retirar_solicitud", a.pk))
            # Enviar `POST` a la dirección de retiro de la solicitud A sin el token CSRF.
            sin_token = client.post(url("retirar_solicitud", a.pk))

        with fases.verificacion():
            # La respuesta al `POST` sin token retorna código HTTP `403 Forbidden`.
            assert sin_token.status_code == 403
            # En la base de datos, la solicitud A sigue en revisión.
            a.refresh_from_db()
            assert a.estado_validacion == EstadoV.PENDIENTE, "Un GET o un POST sin token retiró la solicitud"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_006_bloque_de_la_solicitud_retirada(fases):
    """[AC3-006] Bloque de la solicitud retirada."""
    lunes = date(2027, 4, 5)
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        horas = ("08:10", "09:40")
        # La solicitud A, en revisión, para el lunes 2027-04-05 con el bloque de 08:10 a 09:40.
        a = _solicitud(solicitante, area, lunes, horas=horas[:1])
        # Abrir los bloques del lunes 2027-04-05 en el paso 1 (`/solicitar/bloques/?fecha=2027-04-05&paso=1`).
        antes = _tarjeta(client.get(url("bloques_dia", fecha=lunes.isoformat(), paso=1)), "08:10")

    try:
        with fases.ejecucion():
            # Enviar `POST` al retiro de la solicitud A.
            client.post(url("retirar_solicitud", a.pk))
            # Abrir otra vez los bloques del lunes 2027-04-05 en el paso 1 (`/solicitar/bloques/?fecha=2027-04-05&paso=1`).
            despues = _tarjeta(client.get(url("bloques_dia", fecha=lunes.isoformat(), paso=1)), "08:10")

        with fases.verificacion():
            # Antes del retiro, el bloque de 08:10 a 09:40 no aparecía como `"Disponible"`
            assert antes is not None, "El paso 1 no muestra el bloque de las 08:10"
            assert "Disponible" not in _insignias(antes)
            # y no se podía marcar.
            casilla_antes = antes.primero("input", type="checkbox")
            assert casilla_antes is None or "disabled" in casilla_antes.attrs
            # Después del retiro, el bloque de 08:10 a 09:40 aparece como `"Disponible"`
            assert "Disponible" in _insignias(despues), "El bloque de la solicitud retirada sigue retenido"
            # y se puede marcar.
            casilla = despues.primero("input", type="checkbox") if despues is not None else None
            assert casilla is not None and "disabled" not in casilla.attrs
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_007_retiro_desde_la_tabla_con_htmx(fases):
    """[AC3-007] Retiro desde la tabla con htmx."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, en revisión, para el lunes 2027-04-05.
        a = _solicitud(solicitante, area, date(2027, 4, 5), horas=(hora,))
        # La solicitud B, en revisión, para el martes 2027-04-06.
        b = _solicitud(solicitante, area, date(2027, 4, 6), horas=(hora,))
        # Abrir `/solicitar/mis-solicitudes/` y tomar la dirección del botón `"Retirar"` de la fila `#A`.
        retiro_a = _retiro(_fila(_filas(client.get(url("mis_solicitudes"))), a))

    try:
        with fases.ejecucion():
            # Enviar `POST` a la dirección del botón `"Retirar"` de `#A` con la cabecera `HX-Request: true`
            respuesta = client.post(retiro_a or url("retirar_solicitud", a.pk), HTTP_HX_REQUEST="true")
            # y leer las filas de la tabla que responde.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con la tabla del historial y sin la página entera.
            assert filas, "La respuesta no trae la tabla del historial"
            assert dom(respuesta).primero("html") is None, "La respuesta trae la página entera"
            # Trae el aviso `"Retiraste la solicitud #A. Su horario queda libre."`.
            assert f"Retiraste la solicitud #{a.pk}. Su horario queda libre." in avisos(dom(respuesta))
            # La fila `#A` dice `"Retirada"`
            assert _estado(_fila(filas, a)) == "Retirada"
            # y la fila `#B` sigue diciendo `"En revisión por la Oficina"`.
            assert _estado(_fila(filas, b)) == "En revisión por la Oficina"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Consulta de mis solicitudes pasadas
# ---------------------------------------------------------------------------

def test_ac5_001_solicitudes_pasadas_en_anteriores(fases):
    """[AC5-001] Consulta de las solicitudes pasadas en la pestaña Anteriores (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
        horas = ("08:10", "09:40")
        # La solicitud A, aceptada y confirmada, del lunes 2027-03-01 con los dos bloques.
        a = _solicitud(solicitante, area, date(2027, 3, 1), EstadoV.ACEPTADA, EstadoC.CONFIRMADA, horas=horas)
        # La solicitud B, rechazada, del lunes 2027-02-15 con el bloque de 08:10 a 09:40.
        b = _solicitud(solicitante, area, date(2027, 2, 15), EstadoV.RECHAZADA, horas=horas[:1],
                       motivo_resolucion="La sala está ocupada.", resuelta_en=timezone.now())
        # La solicitud C, en revisión, para el lunes 2027-04-05.
        c = _solicitud(solicitante, area, date(2027, 4, 5), horas=horas[:1])
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`
            historial = client.get(url("mis_solicitudes"))
            # y tomar el enlace de la pestaña `"Anteriores"`.
            pestana = next((enlace for enlace in dom(historial).buscar("a")
                            if enlace.texto.startswith("Anteriores")), None)
            # Realizar `GET` a la dirección de ese enlace
            respuesta = client.get(pestana.attrs["href"]) if pestana is not None else None
            # y leer las filas.
            filas = _filas(respuesta) if respuesta is not None else {}

        with fases.verificacion():
            # El historial ofrece la pestaña `"Anteriores"`.
            assert pestana is not None, "El historial no ofrece cómo consultar las solicitudes pasadas"
            # La respuesta de Anteriores retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Muestra las filas `#A` y `#B`
            assert _fila(filas, a) is not None and _fila(filas, b) is not None
            # y no la fila `#C`.
            assert _fila(filas, c) is None
            # La fila `#A` muestra la fecha `"Lunes 01/03/2027"`,
            assert _fecha(_fila(filas, a)) == "Lunes 01/03/2027"
            # los dos bloques, `08:10 – 09:40` y `09:40 – 11:10`,
            assert _bloques(_fila(filas, a)) == ["08:10 – 09:40", "09:40 – 11:10"]
            # y el estado `"Confirmada"`.
            assert _estado(_fila(filas, a)) == "Confirmada"
            # La fila `#B` muestra la fecha `"Lunes 15/02/2027"`,
            assert _fecha(_fila(filas, b)) == "Lunes 15/02/2027"
            # el bloque `08:10 – 09:40`
            assert _bloques(_fila(filas, b)) == ["08:10 – 09:40"]
            # y el estado `"Rechazada"`.
            assert _estado(_fila(filas, b)) == "Rechazada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac5_002_limite_entre_pasadas_y_proximas(fases):
    """[AC5-002] Solicitudes de ayer, de hoy y de mañana."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 22:30 de Chile, que en UTC ya es el jueves 2027-03-11.
        reloj = _reloj(time(22, 30))
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # La solicitud A, aceptada y confirmada, del martes 2027-03-09 (ayer).
        confirmada = lambda fecha: _solicitud(solicitante, area, fecha, EstadoV.ACEPTADA, EstadoC.CONFIRMADA, horas=(hora,))  # noqa: E731
        a = confirmada(date(2027, 3, 9))
        # La solicitud B, aceptada y confirmada, del miércoles 2027-03-10 (hoy), cuyo bloque ya terminó.
        b = confirmada(date(2027, 3, 10))
        # La solicitud C, aceptada y confirmada, del jueves 2027-03-11 (mañana).
        c = confirmada(date(2027, 3, 11))
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/?vista=proximas`
            proximas = client.get(url("mis_solicitudes", vista="proximas"))
            # y `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`.
            anteriores = client.get(url("mis_solicitudes", vista="anteriores"))
            # Leer las filas de las dos pestañas.
            en_proximas, en_anteriores = _filas(proximas), _filas(anteriores)

        with fases.verificacion():
            # Anteriores muestra la fila `#A`
            assert _fila(en_anteriores, a) is not None
            # y Próximas no.
            assert _fila(en_proximas, a) is None
            # Próximas muestra la fila `#B`
            assert _fila(en_proximas, b) is not None, "La solicitud de hoy no aparece en Próximas"
            # y Anteriores no.
            assert _fila(en_anteriores, b) is None
            # Próximas muestra la fila `#C`
            assert _fila(en_proximas, c) is not None
            # y Anteriores no.
            assert _fila(en_anteriores, c) is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac5_003_solicitudes_pasadas_en_cualquier_estado(fases):
    """[AC5-003] Solicitudes pasadas en cualquier estado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # El bloque de la jornada de 08:10 a 09:40.
        hora = "08:10"
        # Solicitudes pasadas del solicitante, una por estado:
        pasada = lambda fecha, *estados, **extra: _solicitud(solicitante, area, fecha, *estados, horas=(hora,), **extra)  # noqa: E731
        en_chile = lambda dia, h: timezone.make_aware(datetime.combine(dia, h))  # noqa: E731
        # `A` rechazada, del viernes 2027-02-26;
        a = pasada(date(2027, 2, 26), EstadoV.RECHAZADA, motivo_resolucion="La sala está ocupada.",
                   resuelta_en=en_chile(date(2027, 2, 20), time(10, 0)))
        # `B` retirada por el solicitante, del jueves 2027-02-25;
        b = pasada(date(2027, 2, 25), EstadoV.RETIRADA)
        # `C` aceptada y cancelada por el solicitante el viernes 2027-02-19, antes de su semana, del jueves 2027-03-04;
        c = pasada(date(2027, 3, 4), EstadoV.ACEPTADA, EstadoC.CANCELADA,
                   cancelada_en=en_chile(date(2027, 2, 19), time(10, 0)))
        # `D` aceptada y cancelada por el solicitante el lunes 2027-03-01, en su semana, del viernes 2027-03-05;
        d = pasada(date(2027, 3, 5), EstadoV.ACEPTADA, EstadoC.CANCELADA,
                   cancelada_en=en_chile(date(2027, 3, 1), time(10, 0)))
        # `E` aceptada sin confirmar, del martes 2027-03-02;
        e = pasada(date(2027, 3, 2), EstadoV.ACEPTADA)
        # `F` aceptada y confirmada, del miércoles 2027-03-03.
        f = pasada(date(2027, 3, 3), EstadoV.ACEPTADA, EstadoC.CONFIRMADA)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`
            respuesta = client.get(url("mis_solicitudes", vista="anteriores"))
            # y leer las filas.
            filas = _filas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La fila `#A` dice `"Rechazada"`.
            assert _estado(_fila(filas, a)) == "Rechazada"
            # La fila `#B` dice `"Retirada"`.
            assert _estado(_fila(filas, b)) == "Retirada"
            # La fila `#C` dice `"Cancelada"`
            assert _estado(_fila(filas, c)) == "Cancelada"
            # y no menciona la inasistencia.
            estado_c = _celda(_fila(filas, c), "Estado")
            assert estado_c is not None and not re.search("inasistencia", estado_c.texto, re.I)
            # La fila `#D` dice `"Cancelada"`
            assert _estado(_fila(filas, d)) == "Cancelada"
            # y su nota dice `"Cuenta como inasistencia: se canceló en la semana de la reserva."`.
            estado_d = _celda(_fila(filas, d), "Estado")
            notas_d = [n.texto for n in estado_d.buscar("span", clase="pista")] if estado_d is not None else []
            assert "Cuenta como inasistencia: se canceló en la semana de la reserva." in notas_d, f"Notas de la cancelada en su semana: {notas_d}"
            # La fila `#E` dice `"No confirmada (inasistencia)"`.
            assert _estado(_fila(filas, e)) == "No confirmada (inasistencia)"
            # La fila `#F` dice `"Confirmada"`.
            assert _estado(_fila(filas, f)) == "Confirmada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, el usuario y el área de prueba.
            eliminar(usuarios=[solicitante], areas=[area])
