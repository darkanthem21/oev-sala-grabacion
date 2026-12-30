"""US-02: Solicitud de reserva."""

import calendar
import threading
from datetime import date, time, timedelta
from datetime import datetime
from datetime import timezone as zona
from http.cookies import SimpleCookie
from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.db import DatabaseError, connection
from django.urls import reverse

from agenda.models import Bloque, primera_fecha_pedible
from configuracion.models import Parametros
from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
from personas.models import Rol
from solicitudes.models import Acompanante, Solicitud, SolicitudBloque
from solicitudes.wizard import obtener_limites_reserva
# Las ayudas compartidas conservan aquí el nombre privado que tenían en este archivo:
# las pruebas usan variables locales `bloque`, `celdas`, `ficha` y `url`.
from utiles_pruebas import datos_json
from utiles_pruebas import bloque as _bloque
from utiles_pruebas import bloques_del_dia as _bloques_del_dia
from utiles_pruebas import celdas as _celdas
from utiles_pruebas import cerrar as _cerrar
from utiles_pruebas import cliente as _cliente
from utiles_pruebas import control_de as _control_de
from utiles_pruebas import crear_area as _crear_area
from utiles_pruebas import crear_usuario as _crear_usuario
from utiles_pruebas import dom as _dom
from utiles_pruebas import elegir_area as _elegir_area
from utiles_pruebas import eliminar as _eliminar
from utiles_pruebas import fecha_base as _fecha_base
from utiles_pruebas import jornada_semanal as _jornada_semanal
from utiles_pruebas import ficha as _ficha
from utiles_pruebas import marcar_bloques as _marcar_bloques
from utiles_pruebas import post_confirmacion as _post_confirmacion
from utiles_pruebas import post_datos as _post_datos
from utiles_pruebas import post_horario as _post_horario
from utiles_pruebas import preparar_confirmacion as _preparar_confirmacion
from utiles_pruebas import seleccionable as _seleccionable
from utiles_pruebas import solicitud_directa as _solicitud_directa
from utiles_pruebas import titulo as _titulo
from utiles_pruebas import url as _url

pytestmark = [pytest.mark.django_db, pytest.mark.us02]

# Nombres de días y meses como los escribe la interfaz en español.
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")
MESES_TITULO = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
                "Septiembre", "Octubre", "Noviembre", "Diciembre")


# ---------------------------------------------------------------------------
# Ayudas propias de US-02 (las comunes están en `src/utiles_pruebas.py`)
# ---------------------------------------------------------------------------

def _errores(raiz):
    """Los mensajes de error visibles: avisos `role="alert"`, errores de campo y avisos flotantes."""
    mensajes = []
    for div in raiz.buscar("div", clase="error"):
        if div.attrs.get("role") == "alert":
            mensajes.extend(p.texto for p in div.buscar("p"))
            mensajes.extend(s.texto for s in div.buscar("span", clase="texto"))
    mensajes.extend(p.texto for p in raiz.buscar("p", clase="campo-error"))
    return mensajes


def _tarjetas_bloques(raiz):
    """Las casillas de bloques del panel del día, por su texto de horario."""
    tarjetas = {}
    for label in raiz.buscar("label", clase="tarjeta-bloque"):
        casilla = label.primero("input", type="checkbox", name="bloques")
        hora = label.primero("strong")
        tarjetas[hora.texto if hora else ""] = {"label": label, "casilla": casilla}
    return tarjetas


def _fecha_larga(fecha):
    """La fecha como la escribe el resumen: «Lunes 05 de enero de 2027»."""
    return f"{DIAS[fecha.weekday()]} {fecha.day:02d} de {MESES[fecha.month - 1]} de {fecha.year}"


def _control_con(raiz, fragmento):
    """El `<label>` cuyo texto incluye `fragmento` y el control cuyo `id` coincide con su `for`."""
    label = next((lb for lb in raiz.buscar("label") if fragmento in lb.texto.lower()), None)
    if label is None or not label.attrs.get("for"):
        return label, None
    control = next((n for n in raiz.buscar() if n.attrs.get("id") == label.attrs["for"]), None)
    return label, control


# ---------------------------------------------------------------------------
# AC1 — Identificación de áreas o programas del solicitante
# ---------------------------------------------------------------------------

def test_ac1_001_solicitante_con_una_sola_area(fases):
    """[AC1-001] Solicitante con una sola área activa (Happy Path)."""
    with fases.setup():
        # Área académica activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        # Solicitante (`solicitante@uach.cl`) asociado solo a esa área
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # con sesión iniciada en el cliente HTTP (`client`).
        client = _cliente(usuario)
        # Fecha pedible (lunes de la primera semana permitida) y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
            paso1 = _post_horario(client, fecha, [bloque])
            # Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.
            paso2 = client.get(_url("solicitar", paso=2))
            raiz_inicio, raiz_paso2 = _dom(inicio), _dom(paso2)

        with fases.verificacion():
            # El `GET` inicial retorna código HTTP `200 OK` sin redirigir a la selección de área.
            assert inicio.status_code == 200
            # Muestra directamente el título `"Paso 1: Selecciona fecha y horario"`.
            assert _titulo(raiz_inicio) == "Paso 1: Selecciona fecha y horario"
            # No ofrece el enlace para cambiar de área (`/solicitar/area/?cambiar=1`).
            assert raiz_inicio.primero("a", href="/solicitar/area/?cambiar=1") is None
            # El paso 1 avanza con redirección `302` a `/solicitar/?paso=2`.
            assert paso1.status_code == 302
            assert paso1["Location"] == "/solicitar/?paso=2"
            # La ficha del solicitante muestra `"Unidad académica"` = `"Comunicación Audiovisual"`.
            assert _ficha(raiz_paso2).get("Unidad académica") == "Comunicación Audiovisual"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac1_002_solicitante_con_multiples_areas(fases):
    """[AC1-002] Solicitante con múltiples áreas activas."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` asociadas al solicitante.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Área desactivada `"Programa de Música"` también asociada al solicitante.
        area_inactiva = _crear_area("Programa de Música", activa=False)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        area_ajena = _crear_area("Ingeniería Civil")
        # Solicitante (`multiarea@uach.cl`) con sesión iniciada en el cliente HTTP (`client`).
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b, area_inactiva])
        client = _cliente(usuario)
        # Fila de parámetros del sistema creada con sus valores por defecto (`Parametros.cargar()`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/` y parsear su HTML.
            response = client.get(reverse("solicitar_area"))
            raiz = _dom(response)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe `<label>` con texto `"Unidad académica"` vinculado a un `<select name="area">`.
            label, selector = _control_de(raiz, "Unidad académica")
            assert label is not None and selector is not None
            assert selector.tag == "select" and selector.attrs.get("name") == "area"
            opciones = selector.buscar("option")
            # La opción vacía dice `"Selecciona una unidad académica"`.
            assert [o.texto for o in opciones if not o.attrs.get("value")] == ["Selecciona una unidad académica"]
            # Las opciones elegibles son exactamente `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
            elegibles = {o.attrs["value"]: o.texto for o in opciones if o.attrs.get("value")}
            assert sorted(elegibles.values()) == ["Comunicación Audiovisual", "Magíster en Educación"]
            assert set(elegibles) == {str(area_a.id), str(area_b.id)}
            # No se ofrecen `"Programa de Música"` (desactivada) ni `"Ingeniería Civil"` (ajena).
            assert "Programa de Música" not in elegibles.values()
            assert "Ingeniería Civil" not in elegibles.values()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b, area_inactiva, area_ajena])


def test_ac1_003_solicitante_sin_areas_activas(fases):
    """[AC1-003] Solicitante sin áreas activas."""
    with fases.setup():
        # Solicitante sin áreas (`sin.area@uach.cl`) con sesión iniciada (`client_sin_area`).
        sin_area = _crear_usuario("sin.area@uach.cl")
        client_sin_area = _cliente(sin_area)
        # Área desactivada `"Programa de Música"`.
        area_inactiva = _crear_area("Programa de Música", activa=False)
        # Solicitante solo con esa área desactivada (`area.inactiva@uach.cl`) con sesión iniciada (`client_inactiva`).
        con_inactiva = _crear_usuario("area.inactiva@uach.cl", areas=[area_inactiva])
        client_inactiva = _cliente(con_inactiva)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            respuestas = {}
            for nombre, client in (("sin_area", client_sin_area), ("inactiva", client_inactiva)):
                # Con cada cliente, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
                respuestas[nombre] = {
                    "solicitar": client.get(reverse("solicitar")),
                    "area": client.get(reverse("solicitar_area")),
                    # Con cada cliente, enviar el paso 1 con una fecha y bloque válidos
                    "paso1": _post_horario(client, fecha, [bloque]),
                    # y luego el paso 3 con `acepta_terminos=1`.
                    "paso3": _post_confirmacion(client),
                }

        with fases.verificacion():
            for nombre, r in respuestas.items():
                for clave in ("solicitar", "area", "paso1", "paso3"):
                    # Todas las respuestas retornan `200 OK` con el título `"No puedes solicitar todavía"`.
                    assert r[clave].status_code == 200, f"{nombre}/{clave}"
                    raiz = _dom(r[clave])
                    assert _titulo(raiz) == "No puedes solicitar todavía", f"{nombre}/{clave}"
                    # Ninguna muestra el formulario del paso 1 (`<form id="form-paso1">`).
                    assert raiz.primero("form", id="form-paso1") is None, f"{nombre}/{clave}"
            # No se registra ninguna solicitud de ninguno de los dos usuarios.
            assert not Solicitud.objects.filter(solicitante__in=[sin_area, con_inactiva]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_sin_area, client_inactiva):
                client.logout()
                client.cookies.clear()
            # Eliminar los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[sin_area, con_inactiva], areas=[area_inactiva])


def test_ac1_004_cambio_en_areas_durante_el_flujo(fases):
    """[AC1-004] Cambio en las áreas del usuario durante el flujo."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"`, `"Magíster en Educación"` y `"Programa de Música"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        area_c = _crear_area("Programa de Música")
        fecha = _fecha_base()
        # Solicitante 1 (`uno@uach.cl`) con las tres áreas, que eligió `"Comunicación Audiovisual"`
        uno = _crear_usuario("uno@uach.cl", areas=[area_a, area_b, area_c])
        client_uno = _cliente(uno)
        _elegir_area(client_uno, area_a)
        # y dejó el asistente en el paso 3 con el bloque de las 08:10.
        _preparar_confirmacion(client_uno, fecha, [_bloque(fecha, "08:10")])
        # Solicitante 2 (`dos@uach.cl`) con `"Magíster en Educación"` y `"Programa de Música"`, que eligió `"Magíster en Educación"`
        dos = _crear_usuario("dos@uach.cl", areas=[area_b, area_c])
        client_dos = _cliente(dos)
        _elegir_area(client_dos, area_b)
        # y dejó el asistente en el paso 3 con el bloque de las 09:40.
        _preparar_confirmacion(client_dos, fecha, [_bloque(fecha, "09:40")])
        # La administración desactiva `"Comunicación Audiovisual"`
        area_a.activa = False
        area_a.save()
        # y le retira `"Magíster en Educación"` al solicitante 2.
        dos.areas.remove(area_b)

    try:
        with fases.ejecucion():
            # Cada solicitante envía el paso 3 con `acepta_terminos=1`
            envio_uno = _post_confirmacion(client_uno)
            envio_dos = _post_confirmacion(client_dos)
            # y luego realiza `GET` a `/solicitar/?paso=3`.
            retorno_uno = client_uno.get(_url("solicitar", paso=3))
            retorno_dos = client_dos.get(_url("solicitar", paso=3))

        with fases.verificacion():
            # No se registra ninguna solicitud con el área desactivada `"Comunicación Audiovisual"`.
            assert not Solicitud.objects.filter(area=area_a).exists()
            # No se registra ninguna solicitud con el área retirada `"Magíster en Educación"`.
            assert not Solicitud.objects.filter(area=area_b).exists()
            # Ninguno de los envíos registra una solicitud.
            assert envio_uno.status_code != 302 or "/solicitar/enviada/" not in envio_uno["Location"]
            assert envio_dos.status_code != 302 or "/solicitar/enviada/" not in envio_dos["Location"]
            assert not Solicitud.objects.filter(solicitante__in=[uno, dos]).exists()
            # Al solicitante 1 se le pide volver a elegir área (`302` a `/solicitar/area/?cambiar=1`).
            assert retorno_uno.status_code == 302
            assert retorno_uno["Location"] == "/solicitar/area/?cambiar=1"
            # Al solicitante 2 se le fija su única área vigente y vuelve al paso 1 (`302` a `/solicitar/?paso=1`).
            assert retorno_dos.status_code == 302
            assert retorno_dos["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_uno, client_dos):
                client.logout()
                client.cookies.clear()
            # Eliminar los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[uno, dos], areas=[area_a, area_b, area_c])


def test_ac1_005_acceso_restringido_a_solicitantes(fases):
    """[AC1-005] Acceso restringido a solicitantes autenticados."""
    with fases.setup():
        # Cliente HTTP sin sesión autenticada (`anonimo`).
        anonimo = _cliente()
        # Área activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        # Usuario con rol `Validador` y sin rol `Solicitante` (`validador@uach.cl`), asociado al área, con sesión iniciada.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR], areas=[area])
        client_validador = _cliente(validador)

    try:
        with fases.ejecucion():
            # Sin sesión, realizar `GET` a `/solicitar/` y a `/solicitar/area/`
            anon_solicitar = anonimo.get(reverse("solicitar"))
            anon_area = anonimo.get(reverse("solicitar_area"))
            # y enviar el paso 3 con `acepta_terminos=1`.
            anon_envio = _post_confirmacion(anonimo)
            # Con el usuario validador, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
            val_solicitar = client_validador.get(reverse("solicitar"))
            val_area = client_validador.get(reverse("solicitar_area"))

        with fases.verificacion():
            # Sin sesión, `/solicitar/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/`.
            assert anon_solicitar.status_code == 302
            assert anon_solicitar["Location"] == "/solicitante/entrar/?next=/solicitar/"
            # Sin sesión, `/solicitar/area/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/area/`.
            assert anon_area.status_code == 302
            assert anon_area["Location"] == "/solicitante/entrar/?next=/solicitar/area/"
            # El envío sin sesión redirige con `302` al ingreso de solicitantes.
            assert anon_envio.status_code == 302
            assert anon_envio["Location"].startswith("/solicitante/entrar/")
            # El validador sin rol `Solicitante` es redirigido con `302` al ingreso de solicitantes en ambas rutas.
            for respuesta in (val_solicitar, val_area):
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/solicitante/entrar/")
            # No se registra ninguna solicitud.
            assert Solicitud.objects.count() == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            client_validador.logout()
            for client in (anonimo, client_validador):
                client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[validador], areas=[area])


# ---------------------------------------------------------------------------
# AC3 — Contenido de la solicitud de reserva
# ---------------------------------------------------------------------------

def test_ac3_001_presencia_y_semantica_de_los_campos(fases):
    """[AC3-001] Presencia, semántica y accesibilidad de los campos exigidos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.
            response = client.get(_url("solicitar", paso=2))
            raiz = _dom(response)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` con el título `"Paso 2: Datos de la actividad"`.
            assert response.status_code == 200
            assert _titulo(raiz) == "Paso 2: Datos de la actividad"
            # Bloques solicitados: el resumen del horario muestra `"Bloques: 08:10 - 09:40"`.
            resumen = raiz.primero("div", clase="tarjeta-resumen-horario")
            assert resumen is not None and "Bloques: 08:10 - 09:40" in resumen.texto
            # Área académica: la ficha muestra `"Unidad académica"` = `"Comunicación Audiovisual"`.
            assert _ficha(raiz).get("Unidad académica") == "Comunicación Audiovisual"
            # Motivo: existe `<label>` con texto `"Motivo de la solicitud"`
            label, motivo = _control_de(raiz, "Motivo de la solicitud")
            assert label is not None
            # vinculado a un `<textarea name="motivo">` con atributo `required`.
            assert motivo is not None and motivo.tag == "textarea"
            assert motivo.attrs.get("name") == "motivo" and "required" in motivo.attrs
            # Requerimientos: existe un `<label>` cuyo texto incluye `"requerimientos"`
            label, requerimientos = _control_con(raiz, "requerimientos")
            assert label is not None, "El formulario no ofrece un campo de requerimientos."
            # vinculado a un `<textarea name="observaciones">`.
            assert requerimientos is not None and requerimientos.tag == "textarea"
            assert requerimientos.attrs.get("name") == "observaciones"
            # Cantidad de personas: existe `<label>` con texto `"Cantidad de personas en sala (máximo 5)"`
            label, personas = _control_de(raiz, "Cantidad de personas en sala (máximo 5)")
            assert label is not None
            # vinculado a un `<input name="personas" type="number">` con `min="1"` y `max="5"`.
            assert personas is not None and personas.attrs.get("name") == "personas"
            assert personas.attrs.get("type") == "number"
            assert personas.attrs.get("min") == "1" and personas.attrs.get("max") == "5"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_002_registro_integro_de_solicitud_completa(fases):
    """[AC3-002] Registro íntegro de una solicitud completa (Happy Path)."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con la fecha pedible, los bloques de las 08:10 y 09:40,
        fecha = _fecha_base()
        bloques = [_bloque(fecha, "08:10"), _bloque(fecha, "09:40")]
        # motivo `"Grabación de cápsula para el módulo de Bases de Datos"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
        _preparar_confirmacion(
            client, fecha, bloques,
            motivo="Grabación de cápsula para el módulo de Bases de Datos",
            observaciones="Micrófono de solapa", personas=2,
            acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")],
        )

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            response = _post_confirmacion(client)

        with fases.verificacion():
            # Se registra exactamente una solicitud del usuario.
            solicitudes = list(Solicitud.objects.filter(solicitante=usuario))
            assert len(solicitudes) == 1
            solicitud = solicitudes[0]
            # La respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
            assert response.status_code == 302
            assert response["Location"] == f"/solicitar/enviada/{solicitud.id}/"
            # Bloques: la solicitud tiene la fecha pedible y los bloques de las 08:10 y 09:40.
            assert solicitud.fecha == fecha
            assert set(solicitud.bloques.all()) == set(bloques)
            # Motivo: `"Grabación de cápsula para el módulo de Bases de Datos"`.
            assert solicitud.motivo == "Grabación de cápsula para el módulo de Bases de Datos"
            # Requerimientos: `"Micrófono de solapa"`.
            assert solicitud.observaciones == "Micrófono de solapa"
            # Área académica: `"Comunicación Audiovisual"`.
            assert solicitud.area == area
            # Cantidad de personas: `2`, con el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
            assert solicitud.personas == 2
            assert list(solicitud.acompanantes.values_list("nombre", "correo")) == [("Camila Rojas", "camila.rojas@uach.cl")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_003_varios_bloques_en_una_misma_fecha(fases):
    """[AC3-003] Solicitud de varios bloques en una misma fecha."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Fecha pedible y sus bloques de las 08:10, 09:40 y 11:10.
        fecha = _fecha_base()
        bloques = [_bloque(fecha, "08:10"), _bloque(fecha, "09:40"), _bloque(fecha, "11:10")]

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con los tres bloques, repitiendo el de las 08:10.
            paso1 = _post_horario(client, fecha, bloques + [bloques[0]])
            # Enviar el paso 2 con un motivo válido y 1 persona.
            paso2 = _post_datos(client)
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Los tres pasos avanzan con redirección `302`.
            assert [paso1.status_code, paso2.status_code, paso3.status_code] == [302, 302, 302]
            # Se registra una sola solicitud del usuario
            solicitudes = list(Solicitud.objects.filter(solicitante=usuario))
            assert len(solicitudes) == 1
            # con exactamente tres bloques (`SolicitudBloque`), sin duplicar el de las 08:10,
            assert SolicitudBloque.objects.filter(solicitud=solicitudes[0]).count() == 3
            # que son los de las 08:10, 09:40 y 11:10 de la fecha pedible.
            assert set(solicitudes[0].bloques.all()) == set(bloques)
            assert solicitudes[0].fecha == fecha
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_004_envio_sin_bloques_seleccionados(fases):
    """[AC3-004] Envío sin bloques seleccionados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Fecha pedible.
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con la fecha pedible y sin ningún bloque.
            response = _post_horario(client, fecha, [])
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # La respuesta retorna `200 OK` sin avanzar.
            assert response.status_code == 200
            # Muestra el error `"Por favor, selecciona al menos un bloque de horario para continuar."`.
            assert "Por favor, selecciona al menos un bloque de horario para continuar." in _errores(_dom(response))
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_005_validacion_del_motivo(fases):
    """[AC3-005] Validación del motivo de la solicitud."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con motivo vacío,
            vacio = _post_datos(client, motivo="")
            # con motivo de solo espacios,
            espacios = _post_datos(client, motivo="     ")
            # con motivo de 301 caracteres
            largo = _post_datos(client, motivo="m" * 301)
            # y con motivo de 300 caracteres.
            limite = _post_datos(client, motivo="m" * 300)

        with fases.verificacion():
            # El motivo vacío retorna `200 OK` con el error `"El motivo es obligatorio."`.
            assert vacio.status_code == 200
            assert "El motivo es obligatorio." in _errores(_dom(vacio))
            # El motivo de solo espacios retorna `200 OK` con el error `"El motivo es obligatorio."`.
            assert espacios.status_code == 200
            assert "El motivo es obligatorio." in _errores(_dom(espacios))
            # El de 301 caracteres retorna `200 OK` con el error `"Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)."`.
            assert largo.status_code == 200
            assert "Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)." in _errores(_dom(largo))
            # El de 300 caracteres se acepta y redirige con `302` a `/solicitar/?paso=3`.
            assert limite.status_code == 302
            assert limite["Location"] == "/solicitar/?paso=3"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_006_validacion_de_los_requerimientos(fases):
    """[AC3-006] Validación de los requerimientos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con requerimientos de 501 caracteres,
            largo = _post_datos(client, observaciones="r" * 501)
            # con requerimientos de 500 caracteres
            limite = _post_datos(client, observaciones="r" * 500)
            # y sin requerimientos.
            vacio = _post_datos(client, observaciones="")
            # Enviar el paso 3 con `acepta_terminos=1`.
            envio = _post_confirmacion(client)

        with fases.verificacion():
            # Los requerimientos de 501 caracteres retornan `200 OK` sin avanzar
            assert largo.status_code == 200
            # con el error `"Asegúrese de que este valor tenga menos de 500 caracteres (tiene 501)."` visible.
            assert "Asegúrese de que este valor tenga menos de 500 caracteres (tiene 501)." in _errores(_dom(largo)), "El error de los requerimientos no es visible: el paso 2 no dibuja el campo."
            # Los de 500 caracteres y los vacíos se aceptan con `302` a `/solicitar/?paso=3`.
            assert limite.status_code == 302 and limite["Location"] == "/solicitar/?paso=3"
            assert vacio.status_code == 302 and vacio["Location"] == "/solicitar/?paso=3"
            # Sin requerimientos, la solicitud se registra con requerimientos vacíos.
            assert envio.status_code == 302
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.observaciones == ""
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_007_cantidad_de_personas_fuera_de_rango(fases):
    """[AC3-007] Cantidad de personas fuera de rango o mal formada."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Valores y error esperado: `"0"` y `"-1"` → `"Al menos tienes que entrar tú."`, `"6"` → `"Como máximo 5 personas en sala."`, `""` → `"Este campo es obligatorio."`, `"abc"` y `"2.5"` → `"Introduzca un número entero."`.
        casos = {
            "0": "Al menos tienes que entrar tú.",
            "-1": "Al menos tienes que entrar tú.",
            "6": "Como máximo 5 personas en sala.",
            "": "Este campo es obligatorio.",
            "abc": "Introduzca un número entero.",
            "2.5": "Introduzca un número entero.",
        }

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con cada valor de cantidad de personas.
            respuestas = {valor: _post_datos(client, personas=valor) for valor in casos}
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for valor, mensaje in casos.items():
                # Cada valor retorna `200 OK` sin avanzar
                assert respuestas[valor].status_code == 200, valor
                # y muestra su error esperado junto al campo.
                assert mensaje in _errores(_dom(respuestas[valor])), valor
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_008_bloques_invalidos_o_manipulados(fases):
    """[AC3-008] Bloques inválidos o manipulados en el envío."""
    from agenda.models import Bloqueo, Motivo

    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        valido = _bloque(fecha, "08:10")
        # Bloque de las 17:10 de la fecha pedible desactivado.
        desactivado = _bloque(fecha, "17:10")
        _marcar_bloques([desactivado], activo=False)
        # Bloque de las 08:10 del día siguiente (otro día de la semana).
        otro_dia = _bloque(fecha + timedelta(days=1), "08:10")
        # Bloque de las 11:10 bloqueado por mantención en la fecha pedible.
        bloqueado = _bloque(fecha, "11:10")
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=bloqueado, motivo=Motivo.MANTENCION)
        # Bloque de las 14:10 ya reservado (solicitud aceptada) por otro solicitante.
        otra_area = _crear_area("Magíster en Educación")
        otro = _crear_usuario("otro@uach.cl", areas=[otra_area])
        reservado = _bloque(fecha, "14:10")
        _solicitud_directa(otro, otra_area, fecha, [reservado], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # Envíos manipulados y error esperado: id inexistente, desactivado, de otro día, bloqueado, reservado y uno válido junto a uno reservado → `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`; id no numérico → `"Los bloques seleccionados no son válidos."`.
        ninguno = "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
        casos = [
            ([999999], ninguno),
            ([desactivado.id], ninguno),
            ([otro_dia.id], ninguno),
            ([bloqueado.id], ninguno),
            ([reservado.id], ninguno),
            (["abc"], "Los bloques seleccionados no son válidos."),
            ([valido.id, reservado.id], ninguno),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con la fecha pedible y cada selección manipulada.
            respuestas = [(_post_horario(client, fecha, ids), mensaje) for ids, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
            # El solicitante no tiene ninguna solicitud registrada.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar el bloque de las 17:10.
            _marcar_bloques([desactivado], activo=True)
            # Eliminar el bloqueo, las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area, otra_area], otros=[bloqueo])


def test_ac3_009_prioridad_de_la_solicitud(fases):
    """[AC3-009] Prioridad de la solicitud."""
    with fases.setup():
        # Área activa `"Educación Continua"` con prioridad `1`.
        area = _crear_area("Educación Continua", prioridad=1)
        # Solicitante asociado solo a esa área, con sesión iniciada, y el asistente en el paso 3 con el bloque de las 08:10.
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)
        # Paso 3 enviado por el solicitante con `acepta_terminos=1`.
        envio = _post_confirmacion(client)

    try:
        with fases.ejecucion():
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel (`datos-panel`).
            panel = client_validador.get(reverse("panel_validador"))
            datos = datos_json(panel, "datos-panel")

        with fases.verificacion():
            # La solicitud se registra asociada al área `"Educación Continua"`.
            assert envio.status_code == 302
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.area == area
            # El panel del validador responde `200 OK` e incluye la solicitud con esa área.
            assert panel.status_code == 200 and datos is not None
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None and entrada["area"] == area.id
            # El panel informa la prioridad `1` del área de la solicitud.
            area_panel = next((a for a in datos["areas"] if a["id"] == area.id), None)
            assert area_panel is not None and area_panel["prioridad"] == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])


def test_ac3_010_resumen_previo_coherente_con_lo_registrado(fases):
    """[AC3-010] Resumen previo al envío coherente con lo registrado."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con los bloques de las 08:10 y 09:40, motivo `"Grabación de cápsula"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
        fecha = _fecha_base()
        _preparar_confirmacion(
            client, fecha, [_bloque(fecha, "08:10"), _bloque(fecha, "09:40")],
            motivo="Grabación de cápsula", observaciones="Micrófono de solapa", personas=2,
            acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")],
        )

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3` y parsear el resumen.
            response = client.get(_url("solicitar", paso=3))
            raiz = _dom(response)
            seccion = raiz.primero("section", clase="resumen-confirmacion")
            # Enviar el paso 3 con `acepta_terminos=1`.
            _post_confirmacion(client)

        with fases.verificacion():
            ficha = _ficha(raiz, seccion)
            # El resumen muestra la fecha larga de la fecha pedible (`"<Día> DD de <mes> de AAAA"`).
            assert ficha.get("Fecha") == _fecha_larga(fecha)
            # Muestra el horario `"08:10 - 09:40, 09:40 - 11:10"`.
            assert ficha.get("Horario") == "08:10 - 09:40, 09:40 - 11:10"
            # Muestra el área `"Comunicación Audiovisual"`, el motivo `"Grabación de cápsula"` y `"2 personas"`.
            assert ficha.get("Unidad académica") == "Comunicación Audiovisual"
            assert ficha.get("Motivo") == "Grabación de cápsula"
            assert ficha.get("Personas en sala") == "2 personas"
            # Muestra el acompañante `"Camila Rojas · camila.rojas@uach.cl"`.
            assert "Camila Rojas · camila.rojas@uach.cl" in [li.texto for li in seccion.buscar("li")]
            # Muestra los requerimientos `"Micrófono de solapa"`.
            assert "Micrófono de solapa" in seccion.texto, "El resumen omite los requerimientos."
            # La solicitud registrada coincide con cada dato del resumen.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.fecha == fecha and solicitud.area == area
            assert solicitud.motivo == "Grabación de cápsula" and solicitud.personas == 2
            assert solicitud.observaciones == "Micrófono de solapa"
            assert [b.inicio.strftime("%H:%M") for b in solicitud.bloques.order_by("inicio")] == ["08:10", "09:40"]
            assert list(solicitud.acompanantes.values_list("nombre", "correo")) == [("Camila Rojas", "camila.rojas@uach.cl")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac3_011_vigencia_del_horario_al_enviar(fases):
    """[AC3-011] Vigencia del horario elegido al momento de enviar."""
    from agenda.models import Bloqueo, Motivo

    with fases.setup():
        # Área activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        fecha = _fecha_base()
        bloque_reservado, bloque_bloqueado = _bloque(fecha, "08:10"), _bloque(fecha, "09:40")
        # Solicitante 1 con el asistente en el paso 3 para el bloque de las 08:10.
        uno = _crear_usuario("uno@uach.cl", areas=[area])
        client_uno = _cliente(uno)
        _preparar_confirmacion(client_uno, fecha, [bloque_reservado])
        # Solicitante 2 con el asistente en el paso 3 para el bloque de las 09:40.
        dos = _crear_usuario("dos@uach.cl", areas=[area])
        client_dos = _cliente(dos)
        _preparar_confirmacion(client_dos, fecha, [bloque_bloqueado])
        # Mientras tanto, otro solicitante obtiene aceptada una reserva del bloque de las 08:10
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, fecha, [bloque_reservado], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # y la Oficina bloquea por mantención el bloque de las 09:40.
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=bloque_bloqueado, motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Cada solicitante envía el paso 3 con `acepta_terminos=1`
            envio_uno = _post_confirmacion(client_uno)
            envio_dos = _post_confirmacion(client_dos)
            # y sigue la redirección recibida.
            pagina_uno = client_uno.get(envio_uno["Location"]) if envio_uno.status_code == 302 else envio_uno
            pagina_dos = client_dos.get(envio_dos["Location"]) if envio_dos.status_code == 302 else envio_dos
            # Cada solicitante realiza `GET` a `/solicitar/?paso=2`.
            avances = [client.get(_url("solicitar", paso=2)) for client in (client_uno, client_dos)]

        with fases.verificacion():
            # Ninguno de los dos solicitantes registra una solicitud.
            assert not Solicitud.objects.filter(solicitante__in=[uno, dos]).exists()
            # Ambos envíos redirigen con `302` al paso 1 (`/solicitar/?year=...`).
            for envio in (envio_uno, envio_dos):
                assert envio.status_code == 302
                assert envio["Location"].startswith("/solicitar/?year=")
            # El solicitante 1 ve el error `"El bloque de las 08:10 ya está reservado. Elige otro horario."`.
            assert "El bloque de las 08:10 ya está reservado. Elige otro horario." in _errores(_dom(pagina_uno))
            # El solicitante 2 ve el error `"La sala está bloqueada a las 09:40 (Mantención). Elige otro horario."`.
            assert "La sala está bloqueada a las 09:40 (Mantención). Elige otro horario." in _errores(_dom(pagina_dos))
            # El horario descartado ya no está en el asistente: `/solicitar/?paso=2` redirige al paso 1.
            for avance in avances:
                assert avance.status_code == 302 and avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_uno, client_dos):
                client.logout()
                client.cookies.clear()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[uno, dos, otro], areas=[area], otros=[bloqueo])


def test_ac3_012_secuencia_obligatoria_de_los_pasos(fases):
    """[AC3-012] Secuencia obligatoria de los pasos del asistente."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada y sin datos en el asistente.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3` y a `/solicitar/?paso=2`.
            salto_3 = client.get(_url("solicitar", paso=3))
            salto_2 = client.get(_url("solicitar", paso=2))
            # Enviar el paso 3 con `acepta_terminos=1` sin haber completado los anteriores.
            envio = _post_confirmacion(client)
            # Realizar `GET` con pasos inexistentes (`?paso=99` y `?paso=abc`).
            paso_99 = client.get(_url("solicitar", paso=99))
            paso_abc = client.get(_url("solicitar", paso="abc"))
            # Enviar el paso 1 válido y realizar `GET` a `/solicitar/?paso=3`.
            _post_horario(client, fecha, [_bloque(fecha, "08:10")])
            salto_tras_paso1 = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            # Sin datos, `?paso=3` y `?paso=2` redirigen con `302` a `/solicitar/?paso=1`.
            for salto in (salto_3, salto_2):
                assert salto.status_code == 302 and salto["Location"] == "/solicitar/?paso=1"
            # El envío del paso 3 sin datos no registra ninguna solicitud.
            assert envio.status_code != 302 or "/solicitar/enviada/" not in envio["Location"]
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
            # Los pasos inexistentes muestran el paso 1 (`200 OK`, título `"Paso 1: Selecciona fecha y horario"`).
            for response in (paso_99, paso_abc):
                assert response.status_code == 200
                assert _titulo(_dom(response)) == "Paso 1: Selecciona fecha y horario"
            # Con solo el paso 1 completo, `?paso=3` redirige con `302` a `/solicitar/?paso=2`.
            assert salto_tras_paso1.status_code == 302
            assert salto_tras_paso1["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


# ---------------------------------------------------------------------------
# AC4 — Selección de área para usuarios con múltiples áreas
# ---------------------------------------------------------------------------

def test_ac4_001_seleccion_obligatoria_antes_del_calendario(fases):
    """[AC4-001] Selección obligatoria del área antes del calendario."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada y sin área elegida.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y a `/solicitar/?paso=1`.
            inicio = client.get(reverse("solicitar"))
            paso1 = client.get(_url("solicitar", paso=1))
            # Enviar el paso 1 con una fecha y un bloque válidos sin haber elegido área.
            envio = _post_horario(client, fecha, [bloque])
            # Realizar `GET` a `/solicitar/?paso=2`.
            paso2 = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # Todas las respuestas redirigen con `302` a `/solicitar/area/`.
            for response in (inicio, paso1, envio, paso2):
                assert response.status_code == 302
                assert response["Location"] == "/solicitar/area/"
            # No se registra ninguna solicitud del usuario.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])


def test_ac4_002_seleccion_valida_y_persistencia_del_area(fases):
    """[AC4-002] Selección válida y persistencia del área elegida."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Enviar el selector con el área `"Magíster en Educación"`.
            eleccion = _elegir_area(client, area_b)
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10, y leer el paso 2.
            _post_horario(client, fecha, [bloque])
            ficha_paso2 = _ficha(_dom(client.get(_url("solicitar", paso=2))))
            # Enviar el paso 2 con un motivo válido y leer el resumen del paso 3.
            _post_datos(client)
            raiz_paso3 = _dom(client.get(_url("solicitar", paso=3)))
            ficha_paso3 = _ficha(raiz_paso3, raiz_paso3.primero("section", clase="resumen-confirmacion"))
            # Enviar el paso 3 con `acepta_terminos=1`.
            envio = _post_confirmacion(client)

        with fases.verificacion():
            # La elección redirige con `302` a `/solicitar/`.
            assert eleccion.status_code == 302
            assert eleccion["Location"] == "/solicitar/"
            # El paso 2 muestra `"Unidad académica"` = `"Magíster en Educación"`.
            assert ficha_paso2.get("Unidad académica") == "Magíster en Educación"
            # El resumen del paso 3 muestra `"Unidad académica"` = `"Magíster en Educación"`.
            assert ficha_paso3.get("Unidad académica") == "Magíster en Educación"
            # La solicitud se registra con el área `"Magíster en Educación"` y no con `"Comunicación Audiovisual"`.
            assert envio.status_code == 302
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.area == area_b
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])


def test_ac4_003_envio_del_selector_sin_elegir_area(fases):
    """[AC4-003] Envío del selector sin elegir un área."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # Fila de parámetros del sistema creada con sus valores por defecto (`Parametros.cargar()`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Enviar el selector con el área vacía (`area=""`).
            response = client.post(reverse("solicitar_area"), {"area": ""})
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el título `"Selecciona la unidad académica"`.
            assert response.status_code == 200
            assert _titulo(_dom(response)) == "Selecciona la unidad académica"
            # Muestra el error `"Por favor, selecciona una unidad académica para continuar."`.
            assert "Por favor, selecciona una unidad académica para continuar." in _errores(_dom(response))
            # El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
            assert inicio.status_code == 302
            assert inicio["Location"] == "/solicitar/area/"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])


def test_ac4_004_seleccion_de_area_ajena_o_desactivada(fases):
    """[AC4-004] Selección de un área ajena o desactivada."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` del solicitante.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Área desactivada `"Programa de Música"` también asociada al solicitante.
        inactiva = _crear_area("Programa de Música", activa=False)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        ajena = _crear_area("Ingeniería Civil")
        # Solicitante (`multiarea@uach.cl`) con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b, inactiva])
        client = _cliente(usuario)
        # Valores manipulados: id del área ajena, id del área desactivada, id inexistente y texto no numérico.
        valores = [ajena.id, inactiva.id, 999999, "abc"]
        # Fila de parámetros del sistema creada con sus valores por defecto (`Parametros.cargar()`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Enviar el selector con cada valor manipulado.
            respuestas = {str(v): client.post(reverse("solicitar_area"), {"area": v}) for v in valores}
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))

        with fases.verificacion():
            for valor, response in respuestas.items():
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, valor
                # con el error `"Escoja una opción válida. Esa opción no está entre las disponibles."`.
                assert "Escoja una opción válida. Esa opción no está entre las disponibles." in _errores(_dom(response)), valor
            # El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
            assert inicio.status_code == 302
            assert inicio["Location"] == "/solicitar/area/"
            # No se registra ninguna solicitud con el área ajena ni con la desactivada.
            assert not Solicitud.objects.filter(area__in=[ajena, inactiva]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b, inactiva, ajena])


def test_ac4_005_cambio_de_area_durante_el_flujo(fases):
    """[AC4-005] Cambio de área durante el flujo."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada,
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # que eligió `"Comunicación Audiovisual"` y envió el paso 1 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _elegir_area(client, area_a)
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/?cambiar=1`.
            selector = client.get(_url("solicitar_area", cambiar=1))
            # Enviar el selector a `/solicitar/area/?cambiar=1` con `"Magíster en Educación"`.
            cambio = client.post(_url("solicitar_area", cambiar=1), {"area": area_b.id})
            # Realizar `GET` a `/solicitar/?paso=2` y a `/solicitar/`.
            paso2 = client.get(_url("solicitar", paso=2))
            paso1 = client.get(reverse("solicitar"))

        with fases.verificacion():
            # El selector de cambio responde `200 OK` con el título `"Selecciona la unidad académica"`.
            assert selector.status_code == 200
            assert _titulo(_dom(selector)) == "Selecciona la unidad académica"
            # El cambio redirige con `302` a `/solicitar/`.
            assert cambio.status_code == 302
            assert cambio["Location"] == "/solicitar/"
            # El horario elegido se descartó: `/solicitar/?paso=2` redirige con `302` a `/solicitar/?paso=1`.
            assert paso2.status_code == 302
            assert paso2["Location"] == "/solicitar/?paso=1"
            # El paso 1 no trae ninguna fecha elegida (`input#input-fecha-seleccionada` vacío) ni bloques marcados.
            raiz = _dom(paso1)
            assert raiz.primero("input", id="input-fecha-seleccionada").attrs.get("value") == ""
            assert not [c for c in raiz.buscar("input", name="bloques") if "checked" in c.attrs]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])


def test_ac4_006_sin_selector_para_usuarios_de_una_sola_area(fases):
    """[AC4-006] Ausencia del selector para usuarios con una sola área."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        ajena = _crear_area("Ingeniería Civil")
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/` y a `/solicitar/area/?cambiar=1`.
            selector = client.get(reverse("solicitar_area"))
            selector_cambio = client.get(_url("solicitar_area", cambiar=1))
            # Realizar `GET` a `/solicitar/?cambiar=1`.
            cambiar = client.get(_url("solicitar", cambiar=1))
            # Enviar el selector con el área ajena `"Ingeniería Civil"`.
            forzado = client.post(reverse("solicitar_area"), {"area": ajena.id})
            # Enviar el paso 1 válido y leer el paso 2.
            _post_horario(client, fecha, [bloque])
            paso2 = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # Los `GET` al selector redirigen con `302` a `/solicitar/`.
            for response in (selector, selector_cambio):
                assert response.status_code == 302
                assert response["Location"] == "/solicitar/"
            # `/solicitar/?cambiar=1` muestra el paso 1 (`200 OK`) sin el enlace `"Cambiar unidad"`.
            assert cambiar.status_code == 200
            assert _titulo(_dom(cambiar)) == "Paso 1: Selecciona fecha y horario"
            assert _dom(cambiar).primero("a", href="/solicitar/area/?cambiar=1") is None
            # El envío forzado del selector redirige con `302` a `/solicitar/` sin aplicar el área ajena.
            assert forzado.status_code == 302
            assert forzado["Location"] == "/solicitar/"
            # El paso 2 sigue mostrando `"Unidad académica"` = `"Comunicación Audiovisual"`.
            assert _ficha(_dom(paso2)).get("Unidad académica") == "Comunicación Audiovisual"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area, ajena])


def test_ac4_008_informacion_de_la_unidad_acotada_al_area(fases):
    """[AC4-008] Información de la unidad acotada al área elegida."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")
        # Colega `"Ximena Araya"` con solicitud pendiente del bloque de las 08:10 para `"Comunicación Audiovisual"`.
        ximena = _crear_usuario("ximena@uach.cl", areas=[area_a], nombre="Ximena", apellido="Araya")
        _solicitud_directa(ximena, area_a, fecha, [bloque])
        # Colega `"Yolanda Bravo"` con solicitud pendiente del mismo bloque para `"Magíster en Educación"`.
        yolanda = _crear_usuario("yolanda@uach.cl", areas=[area_b], nombre="Yolanda", apellido="Bravo")
        _solicitud_directa(yolanda, area_b, fecha, [bloque])
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada, que eligió `"Comunicación Audiovisual"`.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        _elegir_area(client, area_a)

    try:
        with fases.ejecucion():
            consulta = _url("bloques_dia", fecha=fecha.isoformat(), paso=1)
            # Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` con `"Comunicación Audiovisual"`.
            con_a = _dom(client.get(consulta))
            # Cambiar a `"Magíster en Educación"` y repetir la consulta.
            client.post(_url("solicitar_area", cambiar=1), {"area": area_b.id})
            con_b = _dom(client.get(consulta))
            # Consultar los bloques fuera del asistente (`/solicitar/bloques/?fecha=<fecha>`).
            publico = _dom(client.get(_url("bloques_dia", fecha=fecha.isoformat())))

        with fases.verificacion():
            # Con `"Comunicación Audiovisual"`, el aviso dice `"De Comunicación Audiovisual, también solicitan el bloque:"`
            aviso_a = con_a.primero("div", id=f"unidad-{bloque.id}")
            assert aviso_a is not None
            assert aviso_a.primero("p").texto == "De Comunicación Audiovisual, también solicitan el bloque:"
            # y nombra solo a `"Ximena Araya"`.
            assert [li.texto for li in aviso_a.buscar("li")] == ["Ximena Araya"]
            # Con `"Magíster en Educación"`, el aviso dice `"De Magíster en Educación, también solicitan el bloque:"`
            aviso_b = con_b.primero("div", id=f"unidad-{bloque.id}")
            assert aviso_b is not None
            assert aviso_b.primero("p").texto == "De Magíster en Educación, también solicitan el bloque:"
            # y nombra solo a `"Yolanda Bravo"`.
            assert [li.texto for li in aviso_b.buscar("li")] == ["Yolanda Bravo"]
            # Fuera del asistente no se nombra a nadie.
            assert publico.primero("div", id=f"unidad-{bloque.id}") is None
            assert "Ximena Araya" not in publico.texto and "Yolanda Bravo" not in publico.texto
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, ximena, yolanda], areas=[area_a, area_b])


# ---------------------------------------------------------------------------
# AC5 — Registro con estado de validación pendiente
# ---------------------------------------------------------------------------

def test_ac5_001_registro_con_estado_pendiente(fases):
    """[AC5-001] Registro de la solicitud con estado de validación pendiente."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            response = _post_confirmacion(client)

        with fases.verificacion():
            # El envío redirige con `302` a la confirmación.
            assert response.status_code == 302
            # Se registra exactamente una solicitud del usuario
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # con estado de validación `PENDIENTE`
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            # y estado de confirmación `NO_HABILITADA`.
            assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.NO_HABILITADA
            # No tiene datos de resolución: sin validador, sin fecha, sin motivo y sin asignación.
            assert solicitud.resuelta_por is None
            assert solicitud.resuelta_en is None
            assert solicitud.motivo_resolucion == ""
            assert solicitud.asignada_a is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac5_002_confirmacion_del_envio_al_solicitante(fases):
    """[AC5-002] Confirmación del envío al solicitante."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Otro solicitante (`otro@uach.cl`) con sesión iniciada en otro cliente HTTP.
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        client_otro = _cliente(otro)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
            envio = _post_confirmacion(client)
            confirmacion = client.get(envio["Location"])
            # Con el otro solicitante, realizar `GET` a la misma dirección de confirmación.
            ajena = client_otro.get(envio["Location"])

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # El envío redirige con `302` a `/solicitar/enviada/<id>/`.
            assert envio.status_code == 302
            assert envio["Location"] == f"/solicitar/enviada/{solicitud.id}/"
            # La confirmación responde `200 OK` con el título `"Solicitud completa"`
            assert confirmacion.status_code == 200
            raiz = _dom(confirmacion)
            assert _titulo(raiz) == "Solicitud completa"
            # y el aviso `"Tu solicitud #<id> ha sido registrada con éxito y se encuentra en revisión."`.
            aviso = raiz.primero("div", clase="aviso", role="status")
            assert aviso is not None
            assert aviso.texto == f"Tu solicitud #{solicitud.id} ha sido registrada con éxito y se encuentra en revisión."
            # Para el otro solicitante la confirmación responde `404 Not Found`.
            assert ajena.status_code == 404
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_otro):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area])


def test_ac5_003_estado_pendiente_visible_para_solicitante_y_validador(fases):
    """[AC5-003] Visibilidad del estado pendiente para el solicitante y el validador."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")
        _preparar_confirmacion(client, fecha, [bloque])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)
        # Paso 3 enviado por el solicitante con `acepta_terminos=1`.
        _post_confirmacion(client)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/`.
            historial = client.get(reverse("mis_solicitudes"))
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
            datos = datos_json(client_validador.get(reverse("panel_validador")), "datos-panel")

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # En Mis solicitudes hay una fila con `"#<id>"`
            filas = [tr for tr in _dom(historial).buscar("tr") if tr.primero("td") is not None
                     and tr.primero("td").texto == f"#{solicitud.id}"]
            assert len(filas) == 1
            # cuyo estado es `"En revisión por la Oficina"` (`span.estado.estado-revision`).
            estado = filas[0].primero("span", clase="estado")
            assert estado is not None and "estado-revision" in estado.clases
            assert estado.texto == "En revisión por la Oficina"
            # La bandeja del validador incluye la solicitud entre las pendientes, con su fecha y su bloque.
            assert datos is not None
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None
            assert entrada["fecha"] == fecha.isoformat()
            assert [b["bloque"] for b in entrada["bloques"]] == [bloque.id]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])


def test_ac5_004_atomicidad_del_registro_ante_un_error(fases):
    """[AC5-004] Atomicidad del registro ante un error."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.
        client = _cliente(usuario)
        client.raise_request_exception = False
        # Asistente en el paso 3 con los bloques de las 08:10 y 09:40, 2 personas y el acompañante `"Camila Rojas"`.
        fecha = _fecha_base()
        _preparar_confirmacion(
            client, fecha, [_bloque(fecha, "08:10"), _bloque(fecha, "09:40")], personas=2,
            acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")],
        )
        # La base de datos falla al guardar el acompañante (último paso del registro).
        falla = mock.patch.object(Acompanante.objects, "create", side_effect=DatabaseError("Falla simulada"))

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` mientras la base de datos falla.
            with falla:
                response = _post_confirmacion(client)

        with fases.verificacion():
            # La respuesta no confirma el envío (sin redirección a `/solicitar/enviada/`).
            assert response.status_code != 302 or "/solicitar/enviada/" not in response["Location"]
            # No queda ninguna solicitud del usuario,
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
            # ningún bloque solicitado
            assert not SolicitudBloque.objects.filter(solicitud__solicitante=usuario).exists()
            # ni ningún acompañante.
            assert not Acompanante.objects.filter(correo="camila.rojas@uach.cl").exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac5_005_sin_duplicados_por_reenvio(fases):
    """[AC5-005] Prevención de registros duplicados por reenvío."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` dos veces seguidas (doble clic).
            primero = _post_confirmacion(client)
            segundo = _post_confirmacion(client)
            # Recargar la página de confirmación.
            recarga = client.get(primero["Location"])
            # Reenviar una vez más el paso 3.
            tercero = _post_confirmacion(client)

        with fases.verificacion():
            # Solo el primer envío redirige a la confirmación.
            assert primero.status_code == 302 and "/solicitar/enviada/" in primero["Location"]
            for response in (segundo, tercero):
                assert response.status_code != 302 or "/solicitar/enviada/" not in response["Location"]
            # La recarga responde `200 OK`.
            assert recarga.status_code == 200
            # Existe exactamente una solicitud del usuario, con un solo bloque.
            assert Solicitud.objects.filter(solicitante=usuario).count() == 1
            assert SolicitudBloque.objects.filter(solicitud__solicitante=usuario).count() == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac5_006_solicitud_pendiente_propia_repetida(fases):
    """[AC5-006] Solicitud pendiente propia repetida para el mismo bloque."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        bloque_a, bloque_b = _bloque(fecha, "08:10"), _bloque(fecha, "09:40")
        # Asistente en el paso 3 con el bloque de las 09:40 de la fecha pedible.
        _preparar_confirmacion(client, fecha, [bloque_b])
        # El usuario ya tiene solicitudes pendientes para los bloques de las 08:10 y de las 09:40 de esa fecha.
        _solicitud_directa(usuario, area, fecha, [bloque_a])
        _solicitud_directa(usuario, area, fecha, [bloque_b])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
            envio = _post_confirmacion(client)
            pagina = client.get(envio["Location"]) if envio.status_code == 302 else envio
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
            paso1 = _post_horario(client, fecha, [bloque_a])

        with fases.verificacion():
            # El envío redirige con `302` al paso 1 (`/solicitar/?year=...`)
            assert envio.status_code == 302
            assert envio["Location"].startswith("/solicitar/?year=")
            # con el error `"Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario."`.
            assert "Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario." in _errores(_dom(pagina))
            # El paso 1 con el bloque de las 08:10 retorna `200 OK`
            assert paso1.status_code == 200
            # con el error `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.
            assert "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros." in _errores(_dom(paso1))
            # El usuario sigue teniendo solo sus dos solicitudes previas.
            assert Solicitud.objects.filter(solicitante=usuario).count() == 2
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


@pytest.mark.usefixtures("base_restaurada")
@pytest.mark.django_db(transaction=True)
def test_ac5_007_doble_envio_simultaneo(fases):
    """[AC5-007] Doble envío simultáneo."""
    with fases.setup():
        # Base de datos con transacciones reales, sin la transacción envolvente de cada test, para que los dos envíos se vean entre sí.
        if connection.vendor == "sqlite":
            pytest.skip("Requiere PostgreSQL: SQLite serializa las escrituras y no hay choque real.")
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Un segundo cliente HTTP con la misma sesión y una barrera para que los dos envíos partan a la vez.
        otro = _cliente()
        otro.cookies = SimpleCookie(client.cookies)
        for c in (client, otro):
            c.raise_request_exception = False
        barrera = threading.Barrier(2)
        respuestas = []

        def enviar(c):
            try:
                barrera.wait(timeout=10)
                respuestas.append(_post_confirmacion(c))
            finally:
                connection.close()

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` desde los dos clientes al mismo tiempo, cada uno en su propio hilo.
            hilos = [threading.Thread(target=enviar, args=(c,)) for c in (client, otro)]
            for hilo in hilos:
                hilo.start()
            for hilo in hilos:
                hilo.join(timeout=30)

        with fases.verificacion():
            # Ningún envío responde con error interno (`500`).
            assert len(respuestas) == 2, "Algún envío no terminó"
            assert all(r.status_code != 500 for r in respuestas), [r.status_code for r in respuestas]
            # Existe exactamente una solicitud del usuario, con un solo bloque.
            assert Solicitud.objects.filter(solicitante=usuario).count() == 1
            assert SolicitudBloque.objects.filter(solicitud__solicitante=usuario).count() == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los dos clientes HTTP.
            client.logout()
            client.cookies.clear()
            otro.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac5_008_carga_veinte_envios_a_la_vez(fases, servidor):
    """[AC5-008] Envío de veinte solicitudes a la vez."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y 20 solicitantes (`solicitante01@uach.cl` a `solicitante20@uach.cl`) asociados a ella.
        area = _crear_area("Comunicación Audiovisual")
        usuarios = [_crear_usuario(f"solicitante{n:02d}@uach.cl", areas=[area]) for n in range(1, 21)]
        # Un cliente HTTP del servidor simulado por solicitante, con sesión iniciada.
        clientes = [servidor.cliente(u) for u in usuarios]
        # Los 12 horarios de los dos primeros días pedibles, repartidos entre los 20 solicitantes: ocho horarios los piden dos personas.
        fecha = _fecha_base()
        horarios = [(dia, b) for dia in (fecha, fecha + timedelta(days=1)) for b in _bloques_del_dia(dia)]
        assert len(horarios) == 12, f"La jornada inicial tiene {len(horarios)} horarios en dos días, no 12"
        pedidos = [horarios[i % 12] for i in range(20)]
        # Cada asistente en el paso 3 con su horario, su propio motivo (`"Grabación de la clase 01"` a `"Grabación de la clase 20"`) y su propio acompañante.
        motivos = [f"Grabación de la clase {n:02d}" for n in range(1, 21)]
        acompanantes = [(f"Acompañante {n:02d}", f"acompanante{n:02d}@uach.cl") for n in range(1, 21)]
        for client, (dia, bloque), motivo, acompanante in zip(clientes, pedidos, motivos, acompanantes):
            _preparar_confirmacion(client, dia, [bloque], motivo=motivo, personas=2, acompanantes=[acompanante])

    try:
        with fases.ejecucion():
            # Enviar juntos los 20 pasos 3 con `acepta_terminos=1`.
            envios = servidor.atender([lambda c=c: _post_confirmacion(c) for c in clientes])

        with fases.verificacion():
            # Los 20 envíos redirigen con `302`; ninguno falla ni responde `500`.
            distintos = [a for a in envios if a.estado != 302]
            assert len(envios) == 20 and not distintos, f"{len(distintos)} de 20 envíos no respondieron 302: {distintos}"
            # Cada solicitante tiene exactamente una solicitud registrada.
            por_usuario = [list(Solicitud.objects.filter(solicitante=u)) for u in usuarios]
            cantidades = [len(s) for s in por_usuario]
            assert cantidades == [1] * 20, f"Solicitudes registradas por solicitante: {cantidades}"
            registradas = [s[0] for s in por_usuario]
            # Cada envío redirige a la confirmación de su propia solicitud (`/solicitar/enviada/<id>/`).
            ajenas = [(s.pk, a.respuesta["Location"]) for s, a in zip(registradas, envios)
                      if a.respuesta["Location"] != f"/solicitar/enviada/{s.pk}/"]
            assert not ajenas, f"Envíos que llevan a otra dirección (solicitud, destino): {ajenas}"
            # Todas quedan con estado de validación `PENDIENTE`.
            estados = {s.estado_validacion for s in registradas}
            assert estados == {Solicitud.EstadoValidacion.PENDIENTE}, f"Estados registrados: {estados}"
            # Cada solicitud guarda la fecha, el bloque, el motivo y el acompañante de su dueño.
            guardado = [(s.fecha, list(s.solicitudes_bloques.values_list("bloque_id", flat=True)), s.motivo,
                         list(s.acompanantes.values_list("nombre", "correo"))) for s in registradas]
            enviado = [(dia, [bloque.pk], motivo, [acompanante])
                       for (dia, bloque), motivo, acompanante in zip(pedidos, motivos, acompanantes)]
            cambiadas = [(e, g) for e, g in zip(enviado, guardado) if e != g]
            assert not cambiadas, f"{len(cambiadas)} solicitudes con datos distintos de los enviados (enviado, guardado): {cambiadas[:2]}"
            # Cada envío termina en menos de `5` segundos, contando la espera.
            demora = max(a.segundos for a in envios)
            assert demora < 5, f"El envío más lento tardó {demora:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los 20 clientes HTTP.
            _cerrar(*clientes)
            # Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=usuarios, areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Identificación de las personas en sala
# ---------------------------------------------------------------------------

def test_ac6_001_identificacion_completa_de_las_personas(fases):
    """[AC6-001] Identificación completa de las personas en sala."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 3 personas y los acompañantes `"Camila Rojas"` (`camila.rojas@uach.cl`) y `"Pedro Soto"` (`pedro.soto@uach.cl`).
            paso2 = _post_datos(client, personas=3, acompanantes=[
                ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
            ])
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Ambos pasos avanzan con `302`.
            assert paso2.status_code == 302 and paso3.status_code == 302
            # La solicitud se registra con 3 personas, a nombre del solicitante
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 3
            # y con los dos acompañantes con su nombre y correo.
            assert sorted(solicitud.acompanantes.values_list("nombre", "correo")) == [
                ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_002_solicitante_como_unica_persona(fases):
    """[AC6-002] Solicitante como única persona en sala."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 1 persona y las filas de acompañantes vacías.
            paso2 = _post_datos(client, personas=1)
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Ambos pasos avanzan con `302`.
            assert paso2.status_code == 302 and paso3.status_code == 302
            # La solicitud se registra con 1 persona y sin acompañantes.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 1
            assert solicitud.acompanantes.count() == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_003_discrepancia_entre_cantidad_e_identificados(fases):
    """[AC6-003] Discrepancia entre la cantidad declarada y las personas identificadas."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 3 personas y un solo acompañante (faltan).
            faltan = _post_datos(client, personas=3, acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")])
            # Enviar el paso 2 con 1 persona y un acompañante (sobra).
            sobra = _post_datos(client, personas=1, acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")])
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            # Con faltantes, retorna `200 OK` sin avanzar
            assert faltan.status_code == 200
            # con un error que informa que falta 1 acompañante por identificar.
            errores_faltan = _errores(_dom(faltan))
            assert any("falta" in e.lower() and "1 acompañante" in e for e in errores_faltan), errores_faltan
            # Con un acompañante de más, retorna `200 OK` sin avanzar
            assert sobra.status_code == 200
            # con un error que informa que sobran acompañantes.
            errores_sobra = _errores(_dom(sobra))
            assert any("sobra" in e.lower() for e in errores_sobra), errores_sobra
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_004_datos_de_acompanante_incompletos_o_invalidos(fases):
    """[AC6-004] Datos de acompañante incompletos o inválidos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Acompañante y error esperado: sin nombre → `"Falta el nombre de esta persona."`, sin correo → `"Falta el correo de esta persona."`, correo `"camila.rojas"` → `"Introduzca una dirección de correo electrónico válida."`.
        casos = [
            (("", "camila.rojas@uach.cl"), "Falta el nombre de esta persona."),
            (("Camila Rojas", ""), "Falta el correo de esta persona."),
            (("Camila Rojas", "camila.rojas"), "Introduzca una dirección de correo electrónico válida."),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 2 personas y cada acompañante incompleto o inválido.
            respuestas = [(_post_datos(client, personas=2, acompanantes=[fila]), mensaje) for fila, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado junto a la fila del acompañante.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_005_acompanantes_duplicados_o_coincidentes(fases):
    """[AC6-005] Acompañantes duplicados o coincidentes con el solicitante."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante (`solicitante@uach.cl`) asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        repetido = "Hay un correo repetido entre los acompañantes."
        # Acompañantes y error esperado: el mismo correo dos veces y el mismo correo con distinta capitalización → `"Hay un correo repetido entre los acompañantes."`; el correo del solicitante con otra capitalización → `"Tu propio correo ya está incluido: eres parte de la cuenta de personas."`.
        casos = [
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Camila R.", "camila.rojas@uach.cl")], repetido),
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Camila R.", "Camila.Rojas@UACH.cl")], repetido),
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Yo mismo", "Solicitante@UACH.cl")],
             "Tu propio correo ya está incluido: eres parte de la cuenta de personas."),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 3 personas y cada par de acompañantes.
            respuestas = [(_post_datos(client, personas=3, acompanantes=filas), mensaje) for filas, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_006_limite_maximo_de_personas_y_acompanantes(fases):
    """[AC6-006] Límite máximo de personas y acompañantes."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Cinco acompañantes distintos (`persona1@uach.cl` … `persona5@uach.cl`).
        cinco = [(f"Persona {i}", f"persona{i}@uach.cl") for i in range(1, 6)]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 6 personas y 5 acompañantes en 5 filas.
            seis = _post_datos(client, personas=6, acompanantes=cinco, total_filas=5)
            # Enviar el paso 2 con 5 personas y 5 acompañantes en 5 filas (formulario manipulado).
            filas_de_mas = _post_datos(client, personas=5, acompanantes=cinco, total_filas=5)
            # Enviar el paso 2 con 5 personas y 4 acompañantes (el máximo).
            maximo = _post_datos(client, personas=5, acompanantes=cinco[:4])
            # Enviar el paso 3 con `acepta_terminos=1`.
            _post_confirmacion(client)

        with fases.verificacion():
            # Con 6 personas retorna `200 OK` con el error `"Como máximo 5 personas en sala."`.
            assert seis.status_code == 200
            assert "Como máximo 5 personas en sala." in _errores(_dom(seis))
            # Con 5 filas de acompañantes retorna `200 OK` con el error `"Por favor, envíe 4 formularios como máximo."`.
            assert filas_de_mas.status_code == 200
            assert "Por favor, envíe 4 formularios como máximo." in _errores(_dom(filas_de_mas))
            # Con 5 personas y 4 acompañantes avanza con `302`.
            assert maximo.status_code == 302
            # La solicitud registrada tiene 5 personas y 4 acompañantes.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 5
            assert solicitud.acompanantes.count() == 4
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac6_007_identificacion_disponible_para_el_validador(fases):
    """[AC6-007] Identificación disponible para el validador."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante `"Ana Pérez"` asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area], nombre="Ana", apellido="Pérez")
        client = _cliente(usuario)
        # Asistente en el paso 3 con 3 personas y los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")], personas=3, acompanantes=[
            ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
        ])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)
        # Paso 3 enviado por el solicitante con `acepta_terminos=1`.
        _post_confirmacion(client)

    try:
        with fases.ejecucion():
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
            datos = datos_json(client_validador.get(reverse("panel_validador")), "datos-panel")

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None
            # El validador ve al encargado `"Ana Pérez"`,
            assert entrada["encargado"]["nombre"] == "Ana Pérez"
            # la cantidad de personas `3`
            assert entrada["personas"] == 3
            # y a los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
            assert sorted(a["nombre"] for a in entrada["acompanantes"]) == ["Camila Rojas", "Pedro Soto"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])


def test_ac6_008_robustez_ante_caracteres_maliciosos(fases):
    """[AC6-008] Robustez ante caracteres especiales o maliciosos en los datos de personas."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)
        # Cargas maliciosas: nombre `"<script>alert('x')</script>"` y motivo `"<img src=x onerror=alert(1)>"`.
        nombre_xss = "<script>alert('x')</script>"
        motivo_xss = "<img src=x onerror=alert(1)>"
        # Paso 1 y paso 2 enviados con esas cargas, 2 personas y el correo `camila.rojas@uach.cl`.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")], motivo=motivo_xss, personas=2,
                               acompanantes=[(nombre_xss, "camila.rojas@uach.cl")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3`.
            resumen = client.get(_url("solicitar", paso=3)).content.decode()
            # Enviar el paso 3 con `acepta_terminos=1` y leer la confirmación.
            envio = _post_confirmacion(client)
            confirmacion = client.get(envio["Location"]).content.decode()
            # Con el validador, realizar `GET` a `/validador/`.
            panel = client_validador.get(reverse("panel_validador")).content.decode()

        with fases.verificacion():
            # Ninguna página contiene las cargas sin escapar.
            for nombre, html in (("resumen", resumen), ("confirmación", confirmacion), ("panel", panel)):
                assert nombre_xss not in html, nombre
                assert motivo_xss not in html, nombre
            # El resumen y la confirmación muestran las cargas escapadas como texto.
            assert "&lt;script&gt;" in resumen and "&lt;script&gt;" in confirmacion
            # Los datos se guardan tal como se escribieron.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.motivo == motivo_xss
            assert solicitud.acompanantes.get().nombre == nombre_xss
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])


def _mes_siguiente(anio, mes):
    return (anio + 1, 1) if mes == 12 else (anio, mes + 1)


def _mes_anterior(anio, mes):
    return (anio - 1, 12) if mes == 1 else (anio, mes - 1)


def _mes_actual(raiz):
    """El texto del encabezado del mes que muestra el calendario."""
    h2 = raiz.primero("h2", clase="mes-actual")
    return h2.texto if h2 else None


def _calendario(client, fecha):
    """El paso 1 del asistente ubicado en el mes de `fecha`, como árbol de nodos."""
    return _dom(client.get(_url("solicitar", year=fecha.year, month=fecha.month)))


def _desactivar_dia(dia):
    """Desactiva los bloques de plantilla de ese día de la semana y los devuelve."""
    bloques = list(Bloque.objects.filter(activo=True, dia=dia, **_jornada_semanal(Bloque)))
    _marcar_bloques(bloques, activo=False)
    return bloques


def _reactivar(bloques):
    _marcar_bloques(bloques, activo=True)


def _limites():
    """La primera fecha pedible y el último día pedible."""
    return obtener_limites_reserva()


# ---------------------------------------------------------------------------
# AC7 — Calendario de lunes a viernes con vista mensual
# ---------------------------------------------------------------------------

def test_ac7_001_vista_mensual_por_defecto(fases):
    """[AC7-001] Vista mensual por defecto al iniciar la solicitud."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Primera fecha pedible (`fecha_minima`).
        fecha_minima = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y parsear el calendario.
            response = client.get(reverse("solicitar"))
            raiz = _dom(response)
            celdas = _celdas(raiz)

        with fases.verificacion():
            # La respuesta retorna `200 OK`.
            assert response.status_code == 200
            # El encabezado del calendario muestra `"<Mes> <año>"` de la primera fecha pedible.
            assert _mes_actual(raiz) == f"{MESES_TITULO[fecha_minima.month - 1]} {fecha_minima.year}"
            # La grilla contiene todos los días hábiles de ese mes y ningún día de otro mes.
            _, dias_mes = calendar.monthrange(fecha_minima.year, fecha_minima.month)
            dias = [date(fecha_minima.year, fecha_minima.month, d) for d in range(1, dias_mes + 1)]
            habiles = {d.isoformat() for d in dias if d.weekday() < 5}
            assert habiles <= set(celdas), sorted(habiles - set(celdas))
            assert all(date.fromisoformat(c).month == fecha_minima.month for c in celdas)
            # La primera fecha pedible es seleccionable.
            assert _seleccionable(celdas.get(fecha_minima.isoformat()))
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac7_002_calendario_restringido_a_dias_habiles(fases):
    """[AC7-002] Calendario restringido a días hábiles."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Primera fecha pedible.
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la primera fecha pedible y al del mes siguiente.
            mes_siguiente = (fecha.replace(day=1) + timedelta(days=32)).replace(day=1)
            raices = [_calendario(client, fecha), _calendario(client, mes_siguiente)]

        with fases.verificacion():
            # Ninguna celda de sábado o domingo es seleccionable.
            for raiz in raices:
                for texto, td in _celdas(raiz).items():
                    if date.fromisoformat(texto).weekday() >= 5:
                        assert not _seleccionable(td), f"Se puede elegir el {texto}, que es fin de semana"
            # Validar con las reglas del modelo un bloque de sábado (10:00 - 11:30):
            try:
                Bloque(dia=5, inicio=time(10, 0), termino=time(11, 30)).full_clean()
                rechazo_sabado = {}
            except ValidationError as error:
                rechazo_sabado = error.message_dict
            # el modelo lo rechaza porque el día no admite ese valor.
            assert "dia" in rechazo_sabado, "Se puede crear un bloque de sábado"
            # Los encabezados de columna son exactamente `"Lun"`, `"Mar"`, `"Mié"`, `"Jue"` y `"Vie"`.
            for raiz in raices:
                encabezados = [th.texto for th in raiz.primero("div", clase="calendario").buscar("th")
                               if "month" not in th.clases]
                assert encabezados == ["Lun", "Mar", "Mié", "Jue", "Vie"], f"El calendario muestra las columnas {encabezados}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac7_004_navegacion_entre_meses_dentro_de_limites(fases):
    """[AC7-004] Navegación entre meses dentro de los límites permitidos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.
        client = _cliente(usuario)
        client.raise_request_exception = False
        # Límites de reserva: primera fecha pedible (`minima`) y último día pedible (`maxima`).
        minima, maxima = _limites()
        siguiente = _mes_siguiente(minima.year, minima.month)
        antes_de_minima = _mes_anterior(minima.year, minima.month)
        despues_de_maxima = _mes_siguiente(maxima.year, maxima.month)

    try:
        with fases.ejecucion():
            # Realizar `GET` al paso 1 con el mes siguiente al de la primera fecha pedible.
            r_siguiente = client.get(_url("solicitar", year=siguiente[0], month=siguiente[1]))
            # Realizar `GET` con el mes anterior al de la primera fecha pedible y con el posterior al del máximo.
            r_antes = client.get(_url("solicitar", year=antes_de_minima[0], month=antes_de_minima[1]))
            r_despues = client.get(_url("solicitar", year=despues_de_maxima[0], month=despues_de_maxima[1]))
            # Realizar `GET` con parámetros inválidos: `month=13`, `month=0`, `month=abc` y `year=abc`.
            invalidos = {
                "month=13": client.get(_url("solicitar", year=minima.year, month=13)),
                "month=0": client.get(_url("solicitar", year=minima.year, month=0)),
                "month=abc": client.get(_url("solicitar", year=minima.year, month="abc")),
                "year=abc": client.get(_url("solicitar", year="abc", month=minima.month)),
            }
            # Realizar `GET` al calendario en el mes de la primera fecha pedible y en el del máximo.
            r_inicio = _calendario(client, minima)
            r_final = _calendario(client, maxima)

        with fases.verificacion():
            # El mes siguiente se muestra en vista mensual (`"<Mes> <año>"`).
            assert r_siguiente.status_code == 200
            assert _mes_actual(_dom(r_siguiente)) == f"{MESES_TITULO[siguiente[1] - 1]} {siguiente[0]}"
            # Un mes anterior al período muestra el mes de la primera fecha pedible.
            assert _mes_actual(_dom(r_antes)) == f"{MESES_TITULO[minima.month - 1]} {minima.year}"
            # Un mes posterior al máximo muestra el mes del máximo.
            assert _mes_actual(_dom(r_despues)) == f"{MESES_TITULO[maxima.month - 1]} {maxima.year}"
            # Ningún parámetro inválido provoca un error interno: todos responden `200 OK` con el calendario.
            con_error = [nombre for nombre, response in invalidos.items() if response.status_code != 200]
            assert not con_error, f"Responden con error interno: {', '.join(con_error)}"
            for nombre, response in invalidos.items():
                assert _mes_actual(_dom(response)) is not None, nombre
            # En el mes de la primera fecha pedible, `"Anterior"` está deshabilitado (`aria-disabled="true"`)
            assert r_inicio.primero("a", aria_label="Ir al mes anterior") is None
            assert r_inicio.primero("span", clase="deshabilitado", aria_disabled="true") is not None
            # y `"Siguiente"` es un enlace con `aria-label="Ir al mes siguiente"`.
            assert r_inicio.primero("a", aria_label="Ir al mes siguiente") is not None
            # En el mes del máximo, `"Siguiente"` está deshabilitado.
            assert r_final.primero("a", aria_label="Ir al mes siguiente") is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac7_005_bloques_del_dia_y_su_estado(fases):
    """[AC7-005] Bloques del día seleccionado y su estado."""
    from agenda.models import Bloqueo, Motivo

    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        # El solicitante ya tiene una solicitud pendiente para el bloque de las 08:10 de la fecha pedible.
        _solicitud_directa(usuario, area, fecha, [_bloque(fecha, "08:10")])
        # Otro solicitante tiene aceptada una reserva del bloque de las 09:40.
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, fecha, [_bloque(fecha, "09:40")], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # La Oficina bloqueó por mantención el bloque de las 11:10.
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=_bloque(fecha, "11:10"), motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` y parsear las tarjetas de bloques.
            raiz = _dom(client.get(_url("bloques_dia", fecha=fecha.isoformat(), paso=1)))
            tarjetas = _tarjetas_bloques(raiz)

        with fases.verificacion():
            # Se listan exactamente los bloques `"08:10 - 09:40"`, `"14:10 - 15:40"`, `"15:40 - 17:10"` y `"17:10 - 18:40"`.
            assert list(tarjetas) == ["08:10 - 09:40", "14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"]
            # El conteo dice `"4 bloques encontrados"`.
            assert raiz.primero("span", clase="total-bloques").texto == "4 bloques encontrados"
            # El bloque propio de las 08:10 no se puede elegir (casilla `disabled`) y dice `"Respuesta pendiente"`.
            propio = tarjetas["08:10 - 09:40"]
            assert "disabled" in propio["casilla"].attrs
            assert "Respuesta pendiente" in propio["label"].texto
            # Los demás se pueden elegir y dicen `"Disponible"`.
            for hora in ("14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"):
                assert "disabled" not in tarjetas[hora]["casilla"].attrs, hora
                assert "Disponible" in tarjetas[hora]["label"].texto, hora
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area], otros=[bloqueo])


def test_ac7_006_semantica_y_accesibilidad_del_calendario(fases):
    """[AC7-006] Semántica y accesibilidad del calendario."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y parsear su HTML.
            raiz = _dom(client.get(reverse("solicitar")))
            region = raiz.primero("div", role="region", aria_label="Calendario del mes")

        with fases.verificacion():
            # El calendario es una región con `aria-label="Calendario del mes"`
            assert region is not None
            # que contiene una tabla con encabezados de columna (`<th>`) para los días,
            tabla = region.primero("table")
            assert tabla is not None
            encabezados = [th for th in tabla.buscar("th") if "month" not in th.clases]
            assert encabezados and all(th.texto for th in encabezados)
            # uno por cada columna de las semanas: cada fila tiene tantas celdas como encabezados.
            semanas = [tr.buscar("td") for tr in tabla.buscar("tr") if tr.buscar("td")]
            assert semanas and all(len(tds) == len(encabezados) for tds in semanas)
            # El mes mostrado es un encabezado (`<h2 class="mes-actual">`).
            assert _mes_actual(raiz)
            # Los controles de mes y año tienen `<label>` vinculado: `"Seleccionar mes"` y `"Seleccionar año"`.
            for texto, nombre in (("Seleccionar mes", "month"), ("Seleccionar año", "year")):
                label, control = _control_de(raiz, texto)
                assert label is not None and control is not None, texto
                assert control.tag == "select" and control.attrs.get("name") == nombre, texto
            # Cada día seleccionable tiene su fecha (`data-date`) y un enlace enfocable con el número del día.
            seleccionables = [td for td in _celdas(raiz).values() if _seleccionable(td)]
            assert seleccionables
            for td in seleccionables:
                enlace = td.primero("a")
                assert enlace.attrs.get("href")
                assert enlace.texto == str(date.fromisoformat(td.attrs["data-date"]).day)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


# ---------------------------------------------------------------------------
# AC8 — Solicitud de un mismo horario en un rango de tiempo
# ---------------------------------------------------------------------------

def test_ac8_001_mismo_horario_en_rango_valido(fases):
    """[AC8-001] Solicitud de un mismo horario en un rango válido."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar el bloque de las 08:10 en un rango de lunes a viernes de la primera semana pedible.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # Se registran 5 solicitudes, una por cada día del rango, con el bloque de las 08:10.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_002_rango_invertido(fases):
    """[AC8-002] Rango con fecha de término anterior a la de inicio."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar el bloque de las 08:10 en un rango cuya fecha de término es anterior a la de inicio.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # El rango se rechaza con un error claro y no se registra ninguna solicitud.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_003_rango_fuera_del_periodo(fases):
    """[AC8-003] Rango fuera del período permitido."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar rangos que comienzan antes de la primera fecha pedible o terminan después del máximo.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # Cada rango se rechaza con un error claro y no se registra ninguna solicitud.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_004_rango_con_fechas_no_disponibles(fases):
    """[AC8-004] Rango con fechas en que el horario no está disponible."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # En el rango, una fecha con el bloque de las 08:10 aceptado para otra persona, otra con la sala bloqueada y otra sin ese bloque en su jornada.

    try:
        with fases.ejecucion():
            # Solicitar el bloque de las 08:10 en ese rango.
            pytest.skip("Pendiente de implementación")
            # Confirmar el registro de las fechas libres.

        with fases.verificacion():
            # Antes de confirmar, el sistema muestra las fechas libres y las tres que no se pueden pedir, cada una con su motivo, y no registra ninguna solicitud.
            # Al confirmar, se registra una solicitud por cada fecha libre y ninguna para las otras tres.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_005_rango_de_un_solo_dia(fases):
    """[AC8-005] Rango de un solo día."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar el bloque de las 08:10 en un rango cuyo inicio y término son la primera fecha pedible.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # Se registra una sola solicitud, igual a una solicitud simple de esa fecha.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_006_rango_de_varias_semanas_o_meses(fases):
    """[AC8-006] Rango que abarca varias semanas o meses."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar el bloque de las 08:10 en un rango que cruza fines de semana y un cambio de mes.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # Se registran solo las fechas hábiles del rango, sin sábados, domingos ni fechas repetidas.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_007_atomicidad_y_no_duplicidad_del_rango(fases):
    """[AC8-007] Atomicidad y no duplicidad de la solicitud por rango."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar un rango mientras falla el registro de una de sus fechas, y luego reenviar el rango dos veces.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # El fallo no deja solicitudes parciales y el reenvío no duplica las solicitudes del rango.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac8_008_datos_comunes_a_todo_el_rango(fases):
    """[AC8-008] Datos de la actividad comunes a todo el rango."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Solicitar un rango con motivo, requerimientos, 2 personas y un acompañante.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # Todas las solicitudes del rango tienen la misma área, motivo, requerimientos, personas y acompañante.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


# ---------------------------------------------------------------------------
# AC9 — Selección restringida a días con bloques disponibles
# ---------------------------------------------------------------------------

def test_ac9_001_dia_con_bloques_disponibles_seleccionable(fases):
    """[AC9-001] Día con bloques disponibles seleccionable."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Primera fecha pedible, con su jornada completa libre.
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la fecha y leer su celda.
            celda = _celdas(_calendario(client, fecha)).get(fecha.isoformat())
            # Realizar `GET` a la consulta de bloques que indica el enlace de la celda (`hx-get`).
            consulta = celda.primero("a").attrs.get("hx-get") if celda and celda.primero("a") else None
            tarjetas = _tarjetas_bloques(_dom(client.get(consulta))) if consulta else {}

        with fases.verificacion():
            # La celda es seleccionable y destacada (clases `dia-seleccionable` y `available`).
            assert _seleccionable(celda)
            assert "available" in celda.clases
            # Su enlace consulta `/solicitar/bloques/?fecha=<fecha>&paso=1`.
            assert consulta == f"/solicitar/bloques/?fecha={fecha.isoformat()}&paso=1"
            # La consulta lista los seis bloques de la jornada.
            assert list(tarjetas) == ["08:10 - 09:40", "09:40 - 11:10", "11:10 - 12:40",
                                      "14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac9_002_dia_sin_jornada_configurada(fases):
    """[AC9-002] Día sin jornada configurada."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
        fecha = _fecha_base()
        martes = fecha + timedelta(days=1)
        desactivados = _desactivar_dia(1)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes del primer martes pedible y al del mes del lunes anterior.
            celdas = _celdas(_calendario(client, martes))
            celdas_lunes = _celdas(_calendario(client, fecha))

        with fases.verificacion():
            # Ningún martes del mes es seleccionable.
            martes_del_mes = [td for texto, td in celdas.items() if date.fromisoformat(texto).weekday() == 1]
            assert martes_del_mes
            assert not any(_seleccionable(td) for td in martes_del_mes)
            # El primer martes pedible no es seleccionable, y el lunes anterior sí lo es.
            assert not _seleccionable(celdas.get(martes.isoformat()))
            assert _seleccionable(celdas_lunes.get(fecha.isoformat()))
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar los bloques del martes.
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac9_003_dia_con_todos_sus_bloques_reservados(fases):
    """[AC9-003] Día con todos sus bloques reservados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        miercoles, jueves = fecha + timedelta(days=2), fecha + timedelta(days=3)
        # Otro solicitante tiene aceptados los seis bloques del miércoles de la primera semana pedible
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, miercoles, _bloques_del_dia(miercoles), estado=Solicitud.EstadoValidacion.ACEPTADA)
        # y tiene solo pendientes los seis bloques del jueves.
        _solicitud_directa(otro, area, jueves, _bloques_del_dia(jueves))

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de cada uno de esos días.
            celda_miercoles = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            celda_jueves = _celdas(_calendario(client, jueves)).get(jueves.isoformat())

        with fases.verificacion():
            # El miércoles, con todo reservado, no es seleccionable.
            assert celda_miercoles is not None and not _seleccionable(celda_miercoles)
            # El jueves, con solo solicitudes pendientes de otro, sigue seleccionable.
            assert _seleccionable(celda_jueves)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area])


def test_ac9_004_dia_bloqueado_por_la_oficina(fases):
    """[AC9-004] Día bloqueado por la Oficina."""
    from agenda.models import Bloqueo, Motivo

    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        martes, miercoles = fecha + timedelta(days=1), fecha + timedelta(days=2)
        # El martes de la primera semana pedible está bloqueado completo por feriado.
        completo = Bloqueo.objects.create(desde=martes, hasta=martes, motivo=Motivo.FERIADO)
        # El miércoles solo tiene bloqueado por mantención el bloque de las 08:10.
        parcial = Bloqueo.objects.create(desde=miercoles, hasta=miercoles, bloque=_bloque(miercoles, "08:10"),
                                         motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de cada uno de esos días.
            celda_martes = _celdas(_calendario(client, martes)).get(martes.isoformat())
            celda_miercoles = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            # Consultar los bloques del miércoles.
            tarjetas = _tarjetas_bloques(_dom(client.get(_url("bloques_dia", fecha=miercoles.isoformat(), paso=1))))

        with fases.verificacion():
            # El martes bloqueado completo no es seleccionable.
            assert celda_martes is not None and not _seleccionable(celda_martes)
            # El miércoles con bloqueo parcial sigue seleccionable
            assert _seleccionable(celda_miercoles)
            # y ofrece sus bloques sin el de las 08:10.
            assert "08:10 - 09:40" not in tarjetas
            assert len(tarjetas) == 5
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar los bloqueos, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area], otros=[completo, parcial])


def test_ac9_005_dias_fuera_del_periodo_permitido(fases):
    """[AC9-005] Días fuera del período permitido."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Parámetros con el corte semanal el domingo a las 23:59 (aún no pasado), guardando los originales.
        parametros = Parametros.cargar()
        originales = (parametros.pedir_dia, parametros.pedir_hora)
        parametros.pedir_dia, parametros.pedir_hora = 6, time(23, 59)
        parametros.save()
        # Primera fecha pedible antes del corte (`antes_del_corte`) y último día pedible (`maxima`).
        antes_del_corte = primera_fecha_pedible()
        _, maxima = _limites()

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la primera fecha pedible y del mes del máximo.
            antes = _celdas(_calendario(client, antes_del_corte))
            final = _celdas(_calendario(client, maxima))
            # Mover el corte semanal al lunes a las 00:00 (ya pasado) y repetir la consulta del primer mes y la del mes del lunes siguiente.
            parametros.pedir_dia, parametros.pedir_hora = 0, time(0, 0)
            parametros.save()
            siguiente = antes_del_corte + timedelta(days=7)
            despues = _celdas(_calendario(client, antes_del_corte))
            despues_siguiente = _celdas(_calendario(client, siguiente))

        with fases.verificacion():
            # Antes del corte, la primera fecha pedible es seleccionable
            assert _seleccionable(antes.get(antes_del_corte.isoformat()))
            # y el lunes de la semana anterior no lo es.
            assert not _seleccionable(antes.get((antes_del_corte - timedelta(days=7)).isoformat()))
            # Pasado el corte, esa misma fecha deja de ser seleccionable y lo es la del lunes siguiente.
            assert not _seleccionable(despues.get(antes_del_corte.isoformat()))
            assert _seleccionable(despues_siguiente.get(siguiente.isoformat()))
            # Ninguna fecha posterior al máximo de anticipación es seleccionable.
            assert not any(_seleccionable(td) for texto, td in final.items() if date.fromisoformat(texto) > maxima)
            assert (maxima + timedelta(days=1)).isoformat() not in final
    finally:
        with fases.teardown():
            # Restaurar el corte semanal original de los parámetros.
            parametros.pedir_dia, parametros.pedir_hora = originales
            parametros.save()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac9_006_dia_con_bloques_libres_ya_pedidos_por_el_usuario(fases):
    """[AC9-006] Día cuyos bloques libres ya fueron pedidos por el mismo usuario."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # El solicitante ya tiene pendientes los seis bloques de la primera fecha pedible.
        fecha = _fecha_base()
        _solicitud_directa(usuario, area, fecha, _bloques_del_dia(fecha))

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la fecha y leer su celda.
            celda = _celdas(_calendario(client, fecha)).get(fecha.isoformat())
            # Consultar los bloques de esa fecha.
            tarjetas = _tarjetas_bloques(_dom(client.get(_url("bloques_dia", fecha=fecha.isoformat(), paso=1))))

        with fases.verificacion():
            # Todos los bloques del día aparecen sin poder elegirse (casillas `disabled`).
            assert len(tarjetas) == 6
            assert all("disabled" in t["casilla"].attrs for t in tarjetas.values())
            # La celda del día no es seleccionable.
            assert celda is not None, "El calendario no muestra la fecha."
            assert not _seleccionable(celda), "El día sigue seleccionable aunque el usuario ya pidió todos sus bloques."
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac9_007_cambios_de_jornada_reflejados(fases):
    """[AC9-007] Cambios de jornada reflejados en la selección."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        miercoles = fecha + timedelta(days=2)
        siguiente = miercoles + timedelta(days=7)
        # Bloques de plantilla del miércoles desactivados.
        desactivados = _desactivar_dia(2)
        # Bloque agregado solo para el miércoles de la primera semana pedible (10:00 - 11:30).
        extra = Bloque.objects.create(dia=2, inicio=time(10, 0), termino=time(11, 30), fecha=miercoles)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de ese miércoles y al del miércoles siguiente.
            celda_agregado = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            celda_siguiente = _celdas(_calendario(client, siguiente)).get(siguiente.isoformat())
            # Consultar los bloques del primer miércoles.
            tarjetas = _tarjetas_bloques(_dom(client.get(_url("bloques_dia", fecha=miercoles.isoformat(), paso=1))))

        with fases.verificacion():
            # El miércoles con su bloque agregado es seleccionable
            assert _seleccionable(celda_agregado)
            # y ofrece solo el bloque `"10:00 - 11:30"`.
            assert list(tarjetas) == ["10:00 - 11:30"]
            # El miércoles siguiente, con la plantilla desactivada y sin bloque agregado, no es seleccionable.
            assert celda_siguiente is not None and not _seleccionable(celda_siguiente)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el bloque agregado y reactivar los del miércoles.
            extra.delete()
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables(fases):
    """[AC9-008] Rechazo en servidor de fechas no seleccionables."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        _, maxima = _limites()
        lunes = _bloque(fecha, "08:10")
        # Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
        desactivados = _desactivar_dia(1)
        fuera = "La fecha seleccionada no está dentro del período permitido."
        no_disponible = "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
        # Fechas manipuladas y error esperado al enviarlas con el bloque de las 08:10 del lunes: sábado → bloques no disponibles; fecha pasada y posterior al máximo → `"La fecha seleccionada no está dentro del período permitido."`; martes sin jornada → bloques no disponibles; `"2026-13-45"` → `"Por favor, selecciona un día disponible en el calendario."`.
        casos = {
            "sábado": ((fecha + timedelta(days=5)).isoformat(), no_disponible),
            "pasada": ((fecha - timedelta(days=28)).isoformat(), fuera),
            "posterior al máximo": ((maxima + timedelta(days=3)).isoformat(), fuera),
            "sin jornada": ((fecha + timedelta(days=1)).isoformat(), no_disponible),
            "formato inválido": ("2026-13-45", "Por favor, selecciona un día disponible en el calendario."),
        }

    try:
        with fases.ejecucion():
            # Consultar `/solicitar/bloques/?fecha=<fecha>&paso=1` con cada fecha manipulada.
            consultas = {n: _dom(client.get(_url("bloques_dia", fecha=f, paso=1))) for n, (f, _) in casos.items()}
            # Enviar el paso 1 con cada fecha manipulada y el bloque de las 08:10 del lunes.
            envios = {n: _post_horario(client, f, [lunes]) for n, (f, _) in casos.items()}
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            for nombre, (_, mensaje) in casos.items():
                # Cada consulta no ofrece bloques y dice `"No hay bloques disponibles para esta fecha."`.
                assert not _tarjetas_bloques(consultas[nombre]), nombre
                assert "No hay bloques disponibles para esta fecha." in consultas[nombre].texto, nombre
                # Cada envío retorna `200 OK` con su error esperado.
                assert envios[nombre].status_code == 200, nombre
                assert mensaje in _errores(_dom(envios[nombre])), nombre
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar los bloques del martes.
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


@pytest.mark.django_db(transaction=True)
def test_ac9_009_carga_calendario_con_muchas_solicitudes(fases, servidor):
    """[AC9-009] Calendario consultado por muchas personas a la vez con muchas solicitudes registradas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = mock.patch("django.utils.timezone.now", return_value=datetime(2027, 3, 1, 13, 0, tzinfo=zona.utc))
        reloj.start()
        # Área activa `"Comunicación Audiovisual"` y 16 solicitantes (`solicitante01@uach.cl` a `solicitante16@uach.cl`) asociados a ella.
        area = _crear_area("Comunicación Audiovisual")
        usuarios = [_crear_usuario(f"solicitante{n:02d}@uach.cl", areas=[area]) for n in range(1, 17)]
        # Cada solicitante ya tiene pendientes los seis bloques de un día propio, uno por solicitud: 96 solicitudes entre el lunes 2027-04-05 y el lunes 2027-04-26.
        dias = [d for d in (date(2027, 4, 5) + timedelta(days=n) for n in range(22)) if d.weekday() < 5]
        for usuario, dia in zip(usuarios, dias, strict=True):
            for bloque in _bloques_del_dia(dia):
                _solicitud_directa(usuario, area, dia, [bloque])
        # Otro solicitante tiene aceptados los seis bloques del martes 2027-04-27, uno por solicitud.
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        reservado = date(2027, 4, 27)
        for bloque in _bloques_del_dia(reservado):
            _solicitud_directa(otro, area, reservado, [bloque], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # Un cliente HTTP del servidor simulado por cada uno de los 16 solicitantes, con sesión iniciada.
        clientes = [servidor.cliente(u) for u in usuarios]
        # Fila de parámetros del sistema creada con sus valores por defecto (`Parametros.cargar()`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar juntos los 16 `GET` al calendario de abril de 2027 (`/solicitar/?year=2027&month=4`).
            direccion = _url("solicitar", year=2027, month=4)
            consultas = servidor.atender([lambda c=c: c.get(direccion) for c in clientes])

        with fases.verificacion():
            # Los 16 calendarios retornan `200 OK`; ninguno falla ni responde `500`.
            distintos = [a for a in consultas if a.estado != 200]
            assert len(consultas) == 16 and not distintos, f"{len(distintos)} de 16 calendarios no respondieron 200: {distintos}"
            calendarios = [_celdas(_dom(a.respuesta)) for a in consultas]
            # En el calendario de cada solicitante, el día cuyos bloques ya pidió él no es seleccionable.
            propios = [celdas.get(dia.isoformat()) for celdas, dia in zip(calendarios, dias)]
            assert None not in propios, "Algún calendario de abril de 2027 no muestra el día que pidió su solicitante"
            mal = [u.email for u, celda in zip(usuarios, propios) if _seleccionable(celda)]
            assert not mal, f"{len(mal)} de 16 solicitantes ven seleccionable el día que ya pidieron completo: {mal}"
            # Los 15 días pedidos por los demás, con solo solicitudes pendientes, sí son seleccionables.
            faltan = [(u.email, d.isoformat()) for u, propio, celdas in zip(usuarios, dias, calendarios)
                      for d in dias if d != propio and not _seleccionable(celdas.get(d.isoformat()))]
            assert not faltan, f"{len(faltan)} días de otros no son seleccionables (solicitante, día): {faltan[:5]}"
            # El martes 2027-04-27, con todo reservado, no es seleccionable para nadie.
            ofrecen = [u.email for u, celdas in zip(usuarios, calendarios) if _seleccionable(celdas.get("2027-04-27"))]
            assert not ofrecen, f"Solicitantes a quienes se ofrece un día con todo reservado: {ofrecen}"
            # Cada calendario llega en menos de `5` segundos, contando la espera.
            demora = max(a.segundos for a in consultas)
            assert demora < 5, f"El calendario más lento tardó {demora:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los 16 clientes HTTP.
            _cerrar(*clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[*usuarios, otro], areas=[area])


# ---------------------------------------------------------------------------
# AC10 — Términos y condiciones de uso
# ---------------------------------------------------------------------------

def _region_terminos(raiz):
    return raiz.primero("div", clase="terminos", role="region", aria_label="Términos y condiciones")


def test_ac10_001_visualizacion_de_los_terminos(fases):
    """[AC10-001] Visualización de los términos y condiciones."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Términos vigentes configurados por la administración.
        terminos = Parametros.cargar().terminos

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3` y parsear su HTML.
            raiz = _dom(client.get(_url("solicitar", paso=3)))

        with fases.verificacion():
            # La región `"Términos y condiciones"` muestra el texto completo de los términos vigentes.
            region = _region_terminos(raiz)
            assert region is not None
            assert region.texto == " ".join(terminos.split())
            # La casilla `acepta_terminos` está vinculada a su `<label>`
            label, casilla = _control_de(raiz, "He leído y acepto los términos y condiciones de uso de la sala")
            assert label is not None and casilla is not None
            assert casilla.attrs.get("type") == "checkbox" and casilla.attrs.get("name") == "acepta_terminos"
            # y está desmarcada.
            assert "checked" not in casilla.attrs
            # El botón `"Confirmar y enviar solicitud"` queda deshabilitado mientras no se acepte (`:disabled="!acepta"`, `acepta: false`).
            boton = next(b for b in raiz.buscar("button") if b.texto == "Confirmar y enviar solicitud")
            assert boton.attrs.get(":disabled") == "!acepta"
            assert "acepta: false" in raiz.primero("main").attrs.get("x-data", "")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac10_002_envio_sin_aceptar_los_terminos(fases):
    """[AC10-002] Envío sin aceptar los términos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 sin el campo `acepta_terminos`.
            response = _post_confirmacion(client, acepta=None)

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el título `"Paso 3: Revisión y confirmación"`
            assert response.status_code == 200
            assert _titulo(_dom(response)) == "Paso 3: Revisión y confirmación"
            # y el error `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.
            assert "Tienes que aceptar los términos y condiciones para enviar la solicitud." in _errores(_dom(response))
            # No se registra ninguna solicitud del usuario.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac10_003_envio_con_los_terminos_aceptados(fases):
    """[AC10-003] Envío con los términos aceptados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` (el valor de la casilla).
            response = _post_confirmacion(client, acepta="1")

        with fases.verificacion():
            # Se registra exactamente una solicitud del usuario
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # y la respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
            assert response.status_code == 302
            assert response["Location"] == f"/solicitar/enviada/{solicitud.id}/"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac10_004_interpretacion_estricta_de_la_aceptacion(fases):
    """[AC10-004] Interpretación estricta de la aceptación."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # Valores manipulados de la casilla, cada uno con un bloque distinto de la fecha pedible: `""` (08:10), `"0"` (09:40) y `"false"` (11:10).
        fecha = _fecha_base()
        casos = {"": "08:10", "0": "09:40", "false": "11:10"}
        # Por cada valor, un cliente HTTP con la sesión del solicitante y el asistente en el paso 3 con el bloque del caso.
        clientes = {}
        for valor, hora in casos.items():
            clientes[valor] = _cliente(usuario)
            _preparar_confirmacion(clientes[valor], fecha, [_bloque(fecha, hora)])

    try:
        with fases.ejecucion():
            # Con el cliente de cada valor, enviar el paso 3 con `acepta_terminos=<valor>`.
            respuestas = {valor: _post_confirmacion(c, acepta=valor) for valor, c in clientes.items()}

        with fases.verificacion():
            for valor, response in respuestas.items():
                # Ningún valor redirige a la confirmación
                assert response.status_code == 200, f"acepta_terminos={valor!r} se tomó como aceptación"
                # y todos muestran `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.
                assert "Tienes que aceptar los términos y condiciones para enviar la solicitud." in _errores(_dom(response)), repr(valor)
            # No se registra ninguna solicitud del usuario.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            for c in clientes.values():
                c.logout()
                c.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac10_005_terminos_actualizados_por_administracion(fases):
    """[AC10-005] Términos actualizados por administración."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Términos originales guardados para restaurarlos.
        parametros = Parametros.cargar()
        originales = parametros.terminos
        # La administración cambia los términos a `"Términos de prueba, versión 2: la sala se entrega ordenada."`.
        parametros.terminos = "Términos de prueba, versión 2: la sala se entrega ordenada."
        parametros.save()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3`.
            region = _region_terminos(_dom(client.get(_url("solicitar", paso=3))))

        with fases.verificacion():
            # La región de términos muestra exactamente el texto nuevo.
            assert region is not None
            assert region.texto == "Términos de prueba, versión 2: la sala se entrega ordenada."
            # El texto anterior ya no aparece.
            assert " ".join(originales.split()) not in region.texto
    finally:
        with fases.teardown():
            # Restaurar los términos originales.
            parametros.terminos = originales
            parametros.save()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])


def test_ac10_007_evidencia_de_la_aceptacion(fases):
    """[AC10-007] Evidencia de la aceptación de los términos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`, aceptando los términos vigentes.
            pytest.skip("Pendiente de implementación")

        with fases.verificacion():
            # La solicitud registrada guarda que el solicitante aceptó los términos, cuándo y qué versión.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
