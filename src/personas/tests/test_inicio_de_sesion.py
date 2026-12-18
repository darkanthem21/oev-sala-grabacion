"""US-01: Inicio de sesión."""

import re
from datetime import datetime, timedelta
from unittest import mock

import pytest
from django.conf import settings
from django.contrib.auth.models import Group
from django.contrib.auth.tokens import PasswordResetTokenGenerator, default_token_generator
from django.core import mail
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.html import escape
from django.utils.http import urlsafe_base64_encode

from configuracion.models import Parametros
from personas.models import Area, Rol, Usuario
from utiles_pruebas import crear_usuario

pytestmark = [pytest.mark.django_db, pytest.mark.us01]

RE_ATRIBUTO = re.compile(r'([:@a-zA-Z_][a-zA-Z0-9_.:-]*)(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+)))?')
RE_FORM = re.compile(r'<form\b([^>]*)>(.*?)</form>', re.DOTALL | re.IGNORECASE)
RE_PARRAFO = re.compile(r'<p\b([^>]*)>(.*?)</p>', re.DOTALL | re.IGNORECASE)
RE_LABEL = re.compile(r'<label\b([^>]*)>(.*?)</label>', re.DOTALL | re.IGNORECASE)
RE_INPUT = re.compile(r'<input\b([^>]*)/?>', re.IGNORECASE)
RE_BUTTON = re.compile(r'<button\b([^>]*)>(.*?)</button>', re.DOTALL | re.IGNORECASE)
RE_ENLACE = re.compile(r'<a\b([^>]*)>(.*?)</a>', re.DOTALL | re.IGNORECASE)
RE_TITULO = re.compile(r'<h1\b([^>]*)>(.*?)</h1>', re.DOTALL | re.IGNORECASE)
RE_DIV = re.compile(r'<div\b([^>]*)>', re.IGNORECASE)
RE_ETIQUETA = re.compile(r'<[^>]+>')
RE_CSRF = re.compile(r'(name="csrfmiddlewaretoken" value=")[^"]*(")')
RE_VALOR_CORREO = re.compile(r'(id="username" name="username" type="email" value=")[^"]*(")')
RE_ENLACE_CLAVE = re.compile(r'/clave/[^/\s"]+/[^/\s"]+/')

# Texto literal del error genérico con los parámetros por defecto (5 intentos, 15 minutos).
MENSAJE_GENERICO = "Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."


def _extraer_estructura(html):

    def _limpiar_texto(texto):
        return " ".join(RE_ETIQUETA.sub(" ", texto).split())

    def _extraer_atributos(texto_attrs):
        attrs = {}
        for match in RE_ATRIBUTO.finditer(texto_attrs):
            nombre = match.group(1).lower()
            valor = next((v for v in match.groups()[1:] if v is not None), "")
            attrs[nombre] = valor
        return attrs

    parrafos = [
        {"attrs": _extraer_atributos(attrs), "texto": _limpiar_texto(texto)}
        for attrs, texto in RE_PARRAFO.findall(html)
    ]
    formularios = [
        {
            "attrs": _extraer_atributos(attrs_form),
            "labels": [
                {
                    "attrs": _extraer_atributos(attrs),
                    "texto": _limpiar_texto(texto),
                    "inputs": [_extraer_atributos(a) for a in RE_INPUT.findall(texto)],
                }
                for attrs, texto in RE_LABEL.findall(cuerpo)
            ],
            "inputs": [
                _extraer_atributos(attrs)
                for attrs in RE_INPUT.findall(cuerpo)
            ],
            "botones": [
                {"attrs": _extraer_atributos(attrs), "texto": _limpiar_texto(texto)}
                for attrs, texto in RE_BUTTON.findall(cuerpo)
            ],
            "divs": [_extraer_atributos(attrs) for attrs in RE_DIV.findall(cuerpo)],
        }
        for attrs_form, cuerpo in RE_FORM.findall(html)
    ]
    enlaces = [
        {"attrs": _extraer_atributos(attrs), "texto": _limpiar_texto(texto)}
        for attrs, texto in RE_ENLACE.findall(html)
    ]
    titulos = [
        {"attrs": _extraer_atributos(attrs), "texto": _limpiar_texto(texto)}
        for attrs, texto in RE_TITULO.findall(html)
    ]
    return {"parrafos": parrafos, "formularios": formularios, "enlaces": enlaces, "titulos": titulos}


def _formulario(estructura, id_formulario="ingreso"):
    return next((f for f in estructura["formularios"] if f["attrs"].get("id") == id_formulario), None)


def _mensaje_error(response):
    """Texto del `<p class="error">` de la respuesta, o None si no hay."""
    estructura = _extraer_estructura(response.content.decode("utf-8"))
    return next(
        (p["texto"] for p in estructura["parrafos"] if "error" in p["attrs"].get("class", "").split()),
        None,
    )


def _normalizar(html):
    """El HTML sin lo que cambia legítimamente entre respuestas: el token CSRF y el correo reflejado."""
    return RE_VALOR_CORREO.sub(r"\1-\2", RE_CSRF.sub(r"\1-\2", html))


# ---------------------------------------------------------------------------
# AC1 — Formulario de inicio de sesión
# ---------------------------------------------------------------------------

def test_ac1_001_visualizar_formulario(fases):
    """[AC1-001] Visualización, semántica y accesibilidad del formulario (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # No muestra ningún mensaje de error de autenticación al cargar la vista por primera vez.
            assert not any(
                "error" in p["attrs"].get("class", "").split()
                for p in estructura["parrafos"]
            ), "No debe mostrarse ningún mensaje de error en la carga inicial."

            # Existe el formulario de ingreso (`<form id="ingreso"...>`)
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None

            # Existe un botón de envío (`type="submit"` declarado o por omisión)
            botones_submit = [b for b in form["botones"] if b["attrs"].get("type", "submit") == "submit"]
            assert len(botones_submit) == 1
            # con texto `"Iniciar sesión"`.
            assert botones_submit[0]["texto"] == "Iniciar sesión"

            # Existe `<label for="username">`
            label_user = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "username"), None)
            assert label_user is not None
            # con texto `"Correo electrónico"`
            assert label_user["texto"] == "Correo electrónico"
            # vinculado al `<input id="username" name="username">`
            input_user = next((inp for inp in form["inputs"] if inp.get("id") == label_user["attrs"]["for"]), None)
            assert input_user is not None
            assert input_user.get("name") == "username"
            # el cual posee `type="email"`
            assert input_user.get("type") == "email"
            # atributo `required` y `autocomplete="username"`.
            assert "required" in input_user
            assert input_user.get("autocomplete") == "username"

            # Existe `<label for="password">`
            label_pass = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "password"), None)
            assert label_pass is not None
            # con texto `"Contraseña"`
            assert label_pass["texto"] == "Contraseña"
            # vinculado al `<input id="password" name="password">`
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == label_pass["attrs"]["for"]), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # el cual posee `type="password"`
            assert input_pass.get("type") == "password"
            # atributo `required` y `autocomplete="current-password"`.
            assert "required" in input_pass
            assert input_pass.get("autocomplete") == "current-password"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac1_002_contrato_envio_y_proteccion_csrf(fases):
    """[AC1-002] Contrato de envío del formulario y protección CSRF activa."""
    with fases.setup():
        # Cliente HTTP estándar (`client`)
        client = Client()
        # sin sesión autenticada para inspeccionar el formulario renderizado.
        client.cookies.clear()

        # Cliente HTTP con validación CSRF estricta activada (`Client(enforce_csrf_checks=True)`)
        cliente_csrf = Client(enforce_csrf_checks=True)
        # sin sesión autenticada.
        cliente_csrf.cookies.clear()
        # que ya abrió `/solicitante/entrar/` y tiene la cookie `csrftoken`, para que el token manipulado llegue a compararse.
        cliente_csrf.get(reverse("login_solicitante"))

        # Grupo de rol `Solicitante` disponible en base de datos.
        grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`)
        usuario = Usuario.objects.create_user(
            email="solicitante@uach.cl",
            password="ClaveValida123",
        )
        # con rol `Solicitante` asignado.
        usuario.groups.add(grupo)

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/` con `client`
            resp_get = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(resp_get.content.decode("utf-8"))

            # Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"` omitiendo el token CSRF.
            resp_sin_token = cliente_csrf.post(
                url,
                {"username": "solicitante@uach.cl", "password": "ClaveValida123"},
            )

            # Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con las mismas credenciales y un `csrfmiddlewaretoken` inválido/manipulado.
            resp_token_invalido = cliente_csrf.post(
                url,
                {
                    "username": "solicitante@uach.cl",
                    "password": "ClaveValida123",
                    "csrfmiddlewaretoken": "token-invalido-manipulado",
                },
            )

        with fases.verificacion():
            # La respuesta `GET` retorna código HTTP `200 OK`.
            assert resp_get.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None
            # El formulario envía por POST/HTMX hacia `/solicitante/entrar/` (`hx-post="/solicitante/entrar/"`).
            assert form["attrs"].get("hx-post") == "/solicitante/entrar/"
            # El objetivo HTMX apunta al propio formulario (`hx-target="#ingreso"`).
            assert form["attrs"].get("hx-target") == "#ingreso"
            # El modo de intercambio HTMX reemplaza el formulario completo (`hx-swap="outerHTML"`).
            assert form["attrs"].get("hx-swap") == "outerHTML"

            # Incluye `<input name="csrfmiddlewaretoken">` dentro del formulario
            input_csrf = next((inp for inp in form["inputs"] if inp.get("name") == "csrfmiddlewaretoken"), None)
            assert input_csrf is not None
            # con `type="hidden"`
            assert input_csrf.get("type") == "hidden"
            # y atributo `value` no vacío.
            assert bool(input_csrf.get("value"))

            # Existe un botón de envío (`type="submit"` declarado o por omisión) que habilita el envío con la tecla Enter
            botones_submit = [b for b in form["botones"] if b["attrs"].get("type", "submit") == "submit"]
            assert len(botones_submit) == 1
            # con texto `"Iniciar sesión"`.
            assert botones_submit[0]["texto"] == "Iniciar sesión"

            # El `POST` sin token CSRF es rechazado por el servidor con HTTP `403 Forbidden`.
            assert resp_sin_token.status_code == 403
            # El `POST` con token CSRF inválido/manipulado es rechazado por el servidor con HTTP `403 Forbidden`.
            assert resp_token_invalido.status_code == 403
            # En ninguno de los envíos rechazados se crea sesión autenticada (`"_auth_user_id"` ausente en la sesión del cliente).
            assert "_auth_user_id" not in cliente_csrf.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP estándar (`client.cookies.clear()`).
            client.cookies.clear()
            # Limpiar cookies del cliente HTTP con validación CSRF estricta (`cliente_csrf.cookies.clear()`).
            cliente_csrf.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac1_003_redireccion_login_heredado_con_next(fases):
    """[AC1-003] Acceso desde ruta heredada y preservación de destino."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

        # Ruta heredada de inicio de sesión `/login/`.
        url_login_heredado = "/login/"
        # Ruta de destino interna de prueba `/solicitar/mis-solicitudes/` resuelta dinámicamente.
        destino_next = reverse("mis_solicitudes")

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url_entrar = reverse("login_solicitante")
            # Realizar una petición `GET` a `/login/` sin seguir redirecciones.
            resp_login = client.get(url_login_heredado)

            # Realizar una petición `GET` directa a `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`
            resp_directo_next = client.get(f"{url_entrar}?next={destino_next}")
            # y parsear la estructura HTML del formulario directo.
            estructura_directo = _extraer_estructura(resp_directo_next.content.decode("utf-8"))

            # Realizar una petición `GET` a `/login/?next=/solicitar/mis-solicitudes/` siguiendo redirecciones (`follow=True`)
            resp_login_next = client.get(f"{url_login_heredado}?next={destino_next}", follow=True)
            # y parsear la estructura HTML del formulario redirigido.
            estructura_heredado = _extraer_estructura(resp_login_next.content.decode("utf-8"))

        with fases.verificacion():
            # `GET /login/` retorna redirección (`301` o `302`)
            assert resp_login.status_code in (301, 302)
            # cuya cabecera `Location` apunta a `/solicitante/entrar/`.
            assert resp_login["Location"] == "/solicitante/entrar/"

            # `GET /solicitante/entrar/?next=/solicitar/mis-solicitudes/` retorna código HTTP `200 OK`.
            assert resp_directo_next.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`) en la vista directa.
            form_directo = next(
                (f for f in estructura_directo["formularios"] if f["attrs"].get("id") == "ingreso"),
                None,
            )
            assert form_directo is not None
            # Incluye `<input name="next">` dentro del formulario directo
            input_next_directo = next(
                (inp for inp in form_directo["inputs"] if inp.get("name") == "next"),
                None,
            )
            assert input_next_directo is not None
            # con `type="hidden"` en el formulario directo
            assert input_next_directo.get("type") == "hidden"
            # y `value="/solicitar/mis-solicitudes/"` en el formulario directo.
            assert input_next_directo.get("value") == "/solicitar/mis-solicitudes/"

            # `GET /login/?next=/solicitar/mis-solicitudes/` retorna código HTTP `200 OK` tras seguir redirecciones.
            assert resp_login_next.status_code == 200
            # Existe una cadena de redirección desde `/login/` hacia `/solicitante/entrar/`.
            assert resp_login_next.redirect_chain, "Se esperaba redirección desde /login/."
            assert resp_login_next.redirect_chain[-1][0].startswith("/solicitante/entrar/")
            # Existe el formulario de ingreso (`<form id="ingreso"...>`) tras la redirección.
            form_heredado = next(
                (f for f in estructura_heredado["formularios"] if f["attrs"].get("id") == "ingreso"),
                None,
            )
            assert form_heredado is not None
            # Incluye `<input name="next">` preservado tras la redirección
            input_next_heredado = next(
                (inp for inp in form_heredado["inputs"] if inp.get("name") == "next"),
                None,
            )
            assert input_next_heredado is not None, "La redirección desde /login/ perdió el parámetro ?next=."
            # con `type="hidden"` en el formulario redirigido
            assert input_next_heredado.get("type") == "hidden"
            # y `value="/solicitar/mis-solicitudes/"` en el formulario redirigido.
            assert input_next_heredado.get("value") == "/solicitar/mis-solicitudes/"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac1_004_conservacion_correo_y_foco_tras_error(fases):
    """[AC1-004] Comportamiento visual del formulario tras un error."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

        # Grupo de rol `Solicitante` disponible en base de datos.
        grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
        # Usuario registrado activo (`solicitante@uach.cl`, clave válida `"ClaveSegura123"`)
        usuario = Usuario.objects.create_user(
            email="solicitante@uach.cl",
            password="ClaveSegura123",
        )
        # con rol `Solicitante` asignado.
        usuario.groups.add(grupo)
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta"`
            response = client.post(
                url,
                {"username": "solicitante@uach.cl", "password": "ClaveIncorrecta"},
            )
            # y parsear la estructura HTML del formulario re-renderizado.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # y muestra un bloque de error (`<p class="error">`) con texto no vacío.
            assert any(
                "error" in p["attrs"].get("class", "").split() and p["texto"]
                for p in estructura["parrafos"]
            ), "Se esperaba un mensaje de error al re-renderizar tras fallo."

            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None

            # Existe el campo `<input id="username" name="username">` en el formulario
            input_user = next((inp for inp in form["inputs"] if inp.get("id") == "username"), None)
            assert input_user is not None
            assert input_user.get("name") == "username"
            # conserva el valor ingresado (`value="solicitante@uach.cl"`)
            assert input_user.get("value") == "solicitante@uach.cl"
            # y ya no posee el atributo `autofocus`.
            assert "autofocus" not in input_user

            # Existe el campo `<input id="password" name="password">` en el formulario
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # y posee el atributo `autofocus` para trasladar el foco automáticamente tras el error.
            assert "autofocus" in input_pass
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac2_001_enmascaramiento_por_defecto_contrasena(fases):
    """[AC2-001] Enmascaramiento por defecto del campo de contraseña (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = _formulario(estructura)
            assert form is not None
            # Existe `<label for="password">`
            label_pass = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "password"), None)
            assert label_pass is not None
            # vinculado al `<input id="password" name="password">`
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == label_pass["attrs"]["for"]), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # el cual se renderiza con `type="password"` por defecto
            assert input_pass.get("type") == "password"
            # y sin atributo `value` precargado.
            assert input_pass.get("value", "") == ""
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac2_002_control_visibilidad_cliente_no_enviado(fases):
    """[AC2-002] Control opcional de visibilidad en cliente."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = _formulario(estructura)
            assert form is not None
            # Existe un contenedor reactivo con estado inicial oculto (`x-data="{ ver: false }"`).
            assert any(div.get("x-data") == "{ ver: false }" for div in form["divs"])
            # El `<input id="password">` enlaza su tipo al estado del cliente (`:type="ver ? 'text' : 'password'"`)
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
            assert input_pass is not None
            assert input_pass.get(":type") == "ver ? 'text' : 'password'"
            # manteniendo `type="password"` por defecto.
            assert input_pass.get("type") == "password"
            # Existe una etiqueta con texto `"Ver contraseña"`
            label_ver = next((lb for lb in form["labels"] if lb["texto"] == "Ver contraseña"), None)
            assert label_ver is not None
            # que contiene un `<input type="checkbox">`
            casilla = next((inp for inp in label_ver["inputs"] if inp.get("type") == "checkbox"), None)
            assert casilla is not None
            # enlazado al estado del cliente (`x-model="ver"`)
            assert casilla.get("x-model") == "ver"
            # sin atributo `checked` por defecto
            assert "checked" not in casilla
            # y sin atributo `name`, por lo que su estado nunca se envía al servidor.
            assert "name" not in casilla
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac2_003_no_exposicion_contrasena_tras_error(fases):
    """[AC2-003] No exposición de la contraseña tras un intento fallido."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Contraseñas erróneas de prueba: estándar, con acentos y símbolos, y extensa de 128 caracteres.
        claves = ["ClaveErronea#2026", "Ñandú$%&/()=¿?¡!@<>", ("ClaveExtensa#2026" * 8)[:128]]
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Por cada contraseña de prueba, enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y esa contraseña
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": clave}) for clave in claves]
            # y parsear la estructura HTML del formulario re-renderizado.
            formularios = [_formulario(_extraer_estructura(r.content.decode("utf-8"))) for r in respuestas]

        with fases.verificacion():
            for clave, response, form in zip(claves, respuestas, formularios):
                contenido = response.content.decode("utf-8")
                # La respuesta retorna código HTTP `200 OK`
                assert response.status_code == 200, clave
                # sin cabecera `HX-Redirect`.
                assert not response.has_header("HX-Redirect"), clave
                # El `<input id="password" name="password">` se renderiza con `type="password"`
                input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
                assert input_pass is not None
                assert input_pass.get("name") == "password"
                assert input_pass.get("type") == "password"
                # y sin atributo `value` con la clave enviada.
                assert input_pass.get("value", "") == ""
                # La contraseña no aparece en el cuerpo de la respuesta, ni cruda ni escapada en HTML.
                assert clave not in contenido
                assert escape(clave) not in contenido
                # La contraseña no aparece en las cabeceras de la respuesta.
                assert clave not in str(dict(response.headers))
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac2_004_proteccion_credenciales_envio_post(fases):
    """[AC2-004] Protección de credenciales en tránsito mediante envío POST."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveSegura123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveSegura123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `GET` a `/solicitante/entrar/?username=solicitante@uach.cl&password=ClaveSegura123`
            response = client.get(url, {"username": "solicitante@uach.cl", "password": "ClaveSegura123"})
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` mostrando el formulario de ingreso
            assert response.status_code == 200
            form = _formulario(estructura)
            assert form is not None
            # sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
            # La contraseña enviada por query string no se refleja en el HTML renderizado.
            assert "ClaveSegura123" not in response.content.decode("utf-8")
            # El formulario envía las credenciales por POST/HTMX (`hx-post="/solicitante/entrar/"`)
            assert form["attrs"].get("hx-post") == "/solicitante/entrar/"
            # y declara `method="post"`, para que sin JavaScript la contraseña no viaje en la URL.
            assert form["attrs"].get("method", "get").lower() == "post"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac3_001_inicio_sesion_exitoso_redireccion_panel(fases):
    """[AC3-001] Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveValida123"})
            # Realizar `GET` a la URL indicada en la cabecera `HX-Redirect`.
            response_panel = client.get(response.get("HX-Redirect", url))

        with fases.verificacion():
            # El `POST` retorna código HTTP `204 No Content`
            assert response.status_code == 204
            # con cabecera `HX-Redirect: /solicitar/`.
            assert response.get("HX-Redirect") == "/solicitar/"
            # Se crea la sesión autenticada del usuario (`_auth_user_id`).
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # El `GET` posterior a `/solicitar/` retorna código HTTP `200 OK`.
            assert response_panel.status_code == 200
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            usuario.delete()
            area.delete()


def test_ac3_002_persistencia_sesion_y_cierre_efectivo(fases):
    """[AC3-002] Creación, persistencia y cierre efectivo de la sesión."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveValida123"})
            # Navegar con `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` y `/solicitar/mis-sanciones/`.
            protegidas = [client.get(ruta) for ruta in ("/solicitar/", "/solicitar/mis-solicitudes/", "/solicitar/mis-sanciones/")]
            # Enviar `POST` a `/logout/`.
            response_logout = client.post("/logout/")
            # Intentar nuevamente `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/`.
            tras_logout = [client.get(ruta) for ruta in ("/solicitar/", "/solicitar/mis-solicitudes/")]

        with fases.verificacion():
            # Tras el login, las tres vistas protegidas del solicitante responden código HTTP `200 OK`.
            assert [r.status_code for r in protegidas] == [200, 200, 200]
            # `POST /logout/` retorna redirección `302`
            assert response_logout.status_code == 302
            # hacia `/solicitante/entrar/`
            assert response_logout["Location"] == "/solicitante/entrar/"
            # y elimina `"_auth_user_id"` de la sesión del cliente.
            assert "_auth_user_id" not in client.session
            # Después del cierre de sesión, los accesos protegidos son rechazados con redirección `302`
            assert [r.status_code for r in tras_logout] == [302, 302]
            # con destino a la puerta `/solicitante/entrar/`.
            assert all(r["Location"].startswith("/solicitante/entrar/") for r in tras_logout)
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            usuario.delete()
            area.delete()


def test_ac3_003_normalizacion_correo_al_autenticar(fases):
    """[AC3-003] Normalización del correo electrónico al autenticarse."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`docente.prueba@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = crear_usuario("docente.prueba@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE])
        # Variantes del correo: mayúsculas totales, capitalización mixta y espacios laterales.
        variantes = [
            "DOCENTE.PRUEBA@UACH.CL",
            "Docente.Prueba@Uach.Cl",
            "  docente.prueba@uach.cl  ",
            "  DOCENTE.PRUEBA@UACH.CL  ",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for variante in variantes:
                # Por cada variante, enviar `POST` a `/solicitante/entrar/` con `password="ClaveValida123"`
                response = client.post(url, {"username": variante, "password": "ClaveValida123"})
                # registrar el usuario autenticado en la sesión
                resultados.append((variante, response, client.session.get("_auth_user_id")))
                # y cerrar sesión antes de la siguiente variante.
                client.logout()

        with fases.verificacion():
            for variante, response, sesion in resultados:
                # Cada variante responde código HTTP `204 No Content`
                assert response.status_code == 204, variante
                # con cabecera `HX-Redirect: /solicitar/`
                assert response.get("HX-Redirect") == "/solicitar/", variante
                # y una sesión autenticada con el `pk` de `docente.prueba@uach.cl`.
                assert sesion == str(usuario.pk), variante
            # El contador `intentos_fallidos` del usuario permanece en `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac3_004_redireccion_post_login_con_next_valido(fases):
    """[AC3-004] Redirección post-login al destino original solicitado."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` sin sesión activa.
            response_protegida = client.get("/solicitar/mis-solicitudes/")
            # Seguir la URL de redirección hacia la puerta de ingreso
            response_puerta = client.get(response_protegida.get("Location", "/solicitante/entrar/"))
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response_puerta.content.decode("utf-8"))
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next="/solicitar/mis-solicitudes/"`.
            response_login = client.post(url, {
                "username": "solicitante@uach.cl",
                "password": "ClaveValida123",
                "next": "/solicitar/mis-solicitudes/",
            })
            # Acceder con `GET` a la URL de la cabecera `HX-Redirect`.
            response_destino = client.get(response_login.get("HX-Redirect", url))

        with fases.verificacion():
            # El `GET` inicial retorna redirección `302`
            assert response_protegida.status_code == 302
            # hacia `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.
            assert response_protegida["Location"] == "/solicitante/entrar/?next=/solicitar/mis-solicitudes/"
            # Existe el formulario de ingreso (`<form id="ingreso"...>`)
            form = _formulario(estructura)
            assert form is not None
            # con `<input type="hidden" name="next" value="/solicitar/mis-solicitudes/">`.
            input_next = next((inp for inp in form["inputs"] if inp.get("name") == "next"), None)
            assert input_next is not None
            assert input_next.get("type") == "hidden"
            assert input_next.get("value") == "/solicitar/mis-solicitudes/"
            # El `POST` de login responde código HTTP `204 No Content`
            assert response_login.status_code == 204
            # con cabecera `HX-Redirect: /solicitar/mis-solicitudes/`.
            assert response_login.get("HX-Redirect") == "/solicitar/mis-solicitudes/"
            # El destino responde código HTTP `200 OK` con la sesión creada.
            assert response_destino.status_code == 200
            assert client.session.get("_auth_user_id") == str(usuario.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac3_005_proteccion_contra_redireccion_abierta(fases):
    """[AC3-005] Protección contra redirección abierta."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE])
        # Valores maliciosos para `next`: URL externa https, URL externa http, URL relativa al protocolo y esquema `javascript:`.
        valores_maliciosos = [
            "https://sitio-malicioso.example/phishing",
            "http://evil.com",
            "//evil.com/steal",
            "javascript:alert(1)",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for valor in valores_maliciosos:
                # Por cada valor malicioso, enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next=<valor_malicioso>`
                resultados.append((valor, client.post(url, {
                    "username": "solicitante@uach.cl", "password": "ClaveValida123", "next": valor,
                })))
                # y cerrar sesión antes del siguiente valor.
                client.logout()

        with fases.verificacion():
            for valor, response in resultados:
                # El inicio de sesión se completa con código HTTP `204 No Content`
                assert response.status_code == 204, valor
                # y la cabecera `HX-Redirect` apunta al panel por defecto `/solicitar/`, descartando el destino externo.
                assert response.get("HX-Redirect") == "/solicitar/", valor
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac3_006_acceso_login_con_sesion_activa(fases):
    """[AC3-006] Acceso a la puerta de inicio de sesión con una sesión ya activa."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario A activo con rol `Solicitante` y el área activa (`solicitante@uach.cl`).
        usuario_a = crear_usuario("solicitante@uach.cl", clave="ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])
        # Usuario B activo solo con rol `Validador` (`validador@uach.cl`).
        usuario_b = crear_usuario("validador@uach.cl", clave="ClaveValida123", roles=[Rol.VALIDADOR])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Escenario 1: autenticar al Usuario A (`client.force_login(usuario_a)`)
            client.force_login(usuario_a)
            # y realizar `GET` a `/solicitante/entrar/`, `/` y `/solicitar/`.
            puerta_a = client.get(url)
            sesion_a = client.session.get("_auth_user_id")
            raiz_a = client.get("/")
            panel_a = client.get("/solicitar/")
            # Escenario 2: cerrar sesión y autenticar al Usuario B (`client.force_login(usuario_b)`)
            client.logout()
            client.force_login(usuario_b)
            # y realizar `GET` a `/solicitante/entrar/` y `/solicitar/`.
            puerta_b = client.get(url)
            estructura_b = _extraer_estructura(puerta_b.content.decode("utf-8"))
            panel_b = client.get("/solicitar/")

        with fases.verificacion():
            # Escenario 1: `GET /solicitante/entrar/` responde de forma controlada (`200` o `302`)
            assert puerta_a.status_code in (200, 302)
            # y la sesión del Usuario A permanece íntegra.
            assert sesion_a == str(usuario_a.pk)
            # Escenario 1: `GET /` redirige (`302`) a `/solicitar/`.
            assert raiz_a.status_code == 302
            assert raiz_a["Location"] == "/solicitar/"
            # Escenario 1: `GET /solicitar/` responde código HTTP `200 OK`.
            assert panel_a.status_code == 200
            # Escenario 2: `GET /solicitante/entrar/` responde código HTTP `200 OK` mostrando el formulario de ingreso.
            assert puerta_b.status_code == 200
            assert _formulario(estructura_b) is not None
            # Escenario 2: `GET /solicitar/` niega el acceso redirigiendo (`302`) a `/solicitante/entrar/`.
            assert panel_b.status_code == 302
            assert panel_b["Location"].startswith("/solicitante/entrar/")
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios y el área de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()
            area.delete()


def test_ac3_007_redireccion_coherente_multiples_roles(fases):
    """[AC3-007] Redirección coherente para usuarios con múltiples roles."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario multi-rol activo (`multirol@uach.cl`, clave `"ClaveValida123"`) con roles `Administrador`, `Validador` y `Solicitante`.
        multirol = crear_usuario(
            "multirol@uach.cl", clave="ClaveValida123", roles=[Rol.ADMINISTRADOR, Rol.VALIDADOR, Rol.SOLICITANTE],
        )
        # Usuario multi-rol activo (`val_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Validador` y `Solicitante`.
        val_sol = crear_usuario("val_sol@uach.cl", clave="ClaveValida123", roles=[Rol.VALIDADOR, Rol.SOLICITANTE])
        # Usuario multi-rol activo (`apoyo_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Personal de apoyo` y `Solicitante`.
        apoyo_sol = crear_usuario("apoyo_sol@uach.cl", clave="ClaveValida123", roles=[Rol.APOYO, Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for usuario in (multirol, val_sol, apoyo_sol):
                # Autenticar a cada usuario por `/solicitante/entrar/` mediante `POST`
                login = client.post(url, {"username": usuario.email, "password": "ClaveValida123"})
                # solicitar `GET /` con la sesión creada
                resultados.append((login, client.get("/")))
                # y cerrar sesión antes del siguiente usuario.
                client.logout()

        with fases.verificacion():
            # Los tres ingresos por `/solicitante/entrar/` responden `204` con `HX-Redirect: /solicitar/`.
            assert [login.status_code for login, _ in resultados] == [204, 204, 204]
            assert [login.get("HX-Redirect") for login, _ in resultados] == ["/solicitar/"] * 3
            # `multirol@uach.cl` es redirigido (`302`) desde `/` a `/configuracion/bloques/`.
            assert resultados[0][1].status_code == 302
            assert resultados[0][1]["Location"] == "/configuracion/bloques/"
            # `val_sol@uach.cl` es redirigido (`302`) desde `/` a `/validador/`.
            assert resultados[1][1].status_code == 302
            assert resultados[1][1]["Location"] == "/validador/"
            # `apoyo_sol@uach.cl` es redirigido (`302`) desde `/` a `/apoyo/`.
            assert resultados[2][1].status_code == 302
            assert resultados[2][1]["Location"] == "/apoyo/"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            multirol.delete()
            val_sol.delete()
            apoyo_sol.delete()


def test_ac4_001_contrasena_incorrecta_correo_registrado(fases):
    """[AC4-001] Contraseña incorrecta con correo registrado (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta999"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveIncorrecta999"})

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # Muestra en `<p class="error">` el texto `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."` (`MENSAJE_GENERICO`).
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
            # El campo `intentos_fallidos` del usuario se incrementa de `0` a `1`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 1
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_002_sensibilidad_mayusculas_contrasena(fases):
    """[AC4-002] Sensibilidad a mayúsculas y minúsculas en la contraseña."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveMixta2026"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveMixta2026", roles=[Rol.SOLICITANTE])
        # Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"` y `"cLAVEmIXTA2026"`.
        variantes = ["clavemixta2026", "CLAVEMIXTA2026", "cLAVEmIXTA2026"]
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y cada variante de contraseña.
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": v}) for v in variantes]

        with fases.verificacion():
            for variante, response in zip(variantes, respuestas):
                # Cada intento retorna código HTTP `200 OK` sin cabecera `HX-Redirect`.
                assert response.status_code == 200, variante
                assert not response.has_header("HX-Redirect"), variante
                # Cada intento muestra el mensaje de error genérico.
                assert _mensaje_error(response) == MENSAJE_GENERICO, variante
            # No se crea sesión autenticada en ninguno de los intentos.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_003_correo_no_registrado_y_ambos_incorrectos(fases):
    """[AC4-003] Correo no registrado y combinación de credenciales incorrectas."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Caso A: enviar `POST` a `/solicitante/entrar/` con `username="inexistente@uach.cl"` y `password="ClaveCorrecta123"`.
            caso_a = client.post(url, {"username": "inexistente@uach.cl", "password": "ClaveCorrecta123"})
            # Caso B: enviar `POST` a `/solicitante/entrar/` con `username="otro.inexistente@uach.cl"` y `password="CualquierClave123"`.
            caso_b = client.post(url, {"username": "otro.inexistente@uach.cl", "password": "CualquierClave123"})

        with fases.verificacion():
            for response in (caso_a, caso_b):
                # Ambos casos retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
                assert response.status_code == 200
                assert not response.has_header("HX-Redirect")
                # Ambos casos muestran el mensaje de error genérico, sin indicar que el correo no existe.
                assert _mensaje_error(response) == MENSAJE_GENERICO
            # No se crea sesión autenticada.
            assert "_auth_user_id" not in client.session
            # El contador `intentos_fallidos` del usuario existente permanece en `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_004_prevencion_enumeracion_usuarios(fases):
    """[AC4-004] Prevención de enumeración de usuarios."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`registrado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("registrado@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="registrado@uach.cl"` y `password="ClaveErronea"`.
            registrado = client.post(url, {"username": "registrado@uach.cl", "password": "ClaveErronea"})
            # Enviar `POST` a `/solicitante/entrar/` con `username="noexiste@uach.cl"` y `password="ClaveErronea"`.
            inexistente = client.post(url, {"username": "noexiste@uach.cl", "password": "ClaveErronea"})
            # Normalizar ambas respuestas reemplazando el token CSRF y el valor reflejado del campo `username`.
            html_registrado = _normalizar(registrado.content.decode("utf-8"))
            html_inexistente = _normalizar(inexistente.content.decode("utf-8"))

        with fases.verificacion():
            # Ambas respuestas tienen el mismo código HTTP `200`.
            assert registrado.status_code == inexistente.status_code == 200
            # Ambas respuestas usan la plantilla `personas/_formulario_ingreso.html`
            for response in (registrado, inexistente):
                assert "personas/_formulario_ingreso.html" in [t.name for t in response.templates]
                # y carecen de cabecera `HX-Redirect`.
                assert not response.has_header("HX-Redirect")
            # El mensaje de error es idéntico en ambas y corresponde al texto genérico.
            assert _mensaje_error(registrado) == _mensaje_error(inexistente) == MENSAJE_GENERICO
            # El HTML normalizado de ambas respuestas es idéntico.
            assert html_registrado == html_inexistente
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_005_envio_campos_vacios_o_incompletos(fases):
    """[AC4-005] Envío del formulario con campos vacíos o incompletos."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Combinaciones incompletas: ambos vacíos, solo correo, solo contraseña y solo espacios en blanco.
        combinaciones = [
            {"username": "", "password": ""},
            {"username": "solicitante@uach.cl", "password": ""},
            {"username": "", "password": "ClaveCorrecta123"},
            {"username": "   ", "password": "   "},
        ]
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con cada combinación, directo al servidor.
            respuestas = [client.post(url, datos) for datos in combinaciones]

        with fases.verificacion():
            for datos, response in zip(combinaciones, respuestas):
                # Cada petición retorna código HTTP `200 OK` (nunca `500` ni `204`).
                assert response.status_code == 200, datos
                # Cada petición muestra el mensaje de error genérico.
                assert _mensaje_error(response) == MENSAJE_GENERICO, datos
                # Ninguna petición genera cabecera `HX-Redirect` hacia el panel.
                assert not response.has_header("HX-Redirect"), datos
            # No se crea sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_006_envio_correo_formato_invalido(fases):
    """[AC4-006] Envío con correo electrónico de formato inválido."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Correos con formato inválido: sin arroba, sin usuario, sin dominio, doble arroba y dominio con espacios.
        correos_invalidos = [
            "usuario-sin-arroba",
            "@uach.cl",
            "usuario@",
            "usuario@@uach.cl",
            "usuario@dominio con espacios.cl",
        ]
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con cada correo inválido y `password="CualquierClave123"`.
            respuestas = [client.post(url, {"username": c, "password": "CualquierClave123"}) for c in correos_invalidos]

        with fases.verificacion():
            for correo, response in zip(correos_invalidos, respuestas):
                # Cada petición retorna código HTTP `200 OK` sin error de servidor.
                assert response.status_code == 200, correo
                # Cada petición muestra el mensaje de error genérico sin cabecera `HX-Redirect`.
                assert _mensaje_error(response) == MENSAJE_GENERICO, correo
                assert not response.has_header("HX-Redirect"), correo
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante(fases):
    """[AC4-007] Cuenta desactivada o sin rol Solicitante con credenciales correctas."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario A con rol `Solicitante` desactivado (`inactivo@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_a = crear_usuario("inactivo@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE], is_active=False)
        # Usuario B activo solo con rol `Validador` (`solo.validador@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_b = crear_usuario("solo.validador@uach.cl", clave="ClaveCorrecta123", roles=[Rol.VALIDADOR])
        # Usuario C activo sin roles (`sin.rol@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_c = crear_usuario("sin.rol@uach.cl", clave="ClaveCorrecta123", roles=())
        # Usuario D activo con rol `Solicitante` (`referencia@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_d = crear_usuario("referencia@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con la clave correcta de los usuarios A, B y C.
            respuestas = [
                client.post(url, {"username": u.email, "password": "ClaveCorrecta123"})
                for u in (usuario_a, usuario_b, usuario_c)
            ]
            # Enviar `POST` con `password="ClaveIncorrecta"` para el usuario D como referencia del mensaje.
            referencia = client.post(url, {"username": "referencia@uach.cl", "password": "ClaveIncorrecta"})

        with fases.verificacion():
            # Los intentos de A, B y C retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
            assert [r.status_code for r in respuestas] == [200, 200, 200]
            assert not any(r.has_header("HX-Redirect") for r in respuestas)
            # No se crea sesión autenticada para ninguno de los tres usuarios.
            assert "_auth_user_id" not in client.session
            # El mensaje de error es idéntico al genérico de referencia.
            assert _mensaje_error(referencia) == MENSAJE_GENERICO
            mensajes = [_mensaje_error(r) for r in respuestas]
            assert mensajes == [MENSAJE_GENERICO] * 3
            # El mensaje no menciona `"desactivada"`, `"inactiva"`, `"rol"`, `"permisos"` ni `"autorizado"`.
            for palabra in ("desactivada", "inactiva", "rol", "permisos", "autorizado"):
                assert all(palabra not in m.lower() for m in mensajes), palabra
            # Para los usuarios B y C, `intentos_fallidos` no se incrementa.
            usuario_b.refresh_from_db()
            usuario_c.refresh_from_db()
            assert usuario_b.intentos_fallidos == 0
            assert usuario_c.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            for usuario in (usuario_a, usuario_b, usuario_c, usuario_d):
                usuario.delete()


def test_ac4_008_robustez_entradas_maliciosas_sqli_xss(fases):
    """[AC4-008] Robustez ante entradas maliciosas o caracteres especiales."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Cargas maliciosas de SQL Injection y XSS.
        cargas = [
            "' OR '1'='1",
            "solicitante@uach.cl' --",
            "admin@uach.cl'; DROP TABLE personas_usuario; --",
            "<script>alert('xss')</script>@uach.cl",
            "\"><img src=x onerror=alert(1)>",
        ]
        # Cantidad inicial de usuarios registrados en base de datos.
        total_usuarios = Usuario.objects.count()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` con cada carga en el campo `username` y `password="ClaveCorrecta123"`.
            respuestas = [client.post(url, {"username": carga, "password": "ClaveCorrecta123"}) for carga in cargas]
            # Enviar `POST` con `username="solicitante@uach.cl"` y cada carga en el campo `password`.
            respuestas += [client.post(url, {"username": "solicitante@uach.cl", "password": carga}) for carga in cargas]

        with fases.verificacion():
            for response in respuestas:
                contenido = response.content.decode("utf-8")
                # Todas las respuestas retornan código HTTP `200 OK` (nunca `500` ni `204`).
                assert response.status_code == 200
                # Ningún payload XSS aparece sin escapar en el HTML de respuesta.
                assert "<script>alert('xss')</script>" not in contenido
                assert "<img src=x onerror=alert(1)>" not in contenido
            # No se autentica ninguna sesión.
            assert "_auth_user_id" not in client.session
            # La tabla `personas_usuario` y el usuario existente permanecen intactos.
            assert Usuario.objects.count() == total_usuarios
            assert Usuario.objects.filter(email="solicitante@uach.cl").exists()
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac4_009_reintento_exitoso_tras_intento_fallido(fases):
    """[AC4-009] Reintento exitoso tras un intento fallido."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`
            fallido = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar el estado de la sesión tras el error.
            sesion_tras_error = client.session.get("_auth_user_id")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.
            exitoso = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # El primer intento responde código HTTP `200 OK`
            assert fallido.status_code == 200
            # con el mensaje de error genérico
            assert _mensaje_error(fallido) == MENSAJE_GENERICO
            # y sin crear sesión.
            assert sesion_tras_error is None
            # El segundo intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert exitoso.status_code == 204
            assert exitoso.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada del usuario.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # El contador `intentos_fallidos` vuelve a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_001_bloqueo_temporal_tras_cinco_fallos(fases):
    """[AC5-001] Bloqueo temporal tras 5 intentos fallidos consecutivos (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        parche.start()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 5 peticiones `POST` consecutivas con `password="ClaveErronea"`.
            fallidos = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(5)]
            # Registrar el estado de bloqueo del usuario tras el 5.º fallo.
            usuario.refresh_from_db()
            # Enviar una 6.ª petición `POST` con la contraseña correcta `"ClaveCorrecta123"`.
            sexto = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Los 5 intentos fallidos retornan código HTTP `200 OK` con el mensaje genérico.
            assert [r.status_code for r in fallidos] == [200] * 5
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in fallidos)
            # Tras el 5.º fallo la cuenta queda bloqueada (`esta_bloqueado`)
            assert usuario.esta_bloqueado
            # hasta exactamente `t0 + 15 minutos`.
            assert usuario.bloqueado_hasta == t0 + timedelta(minutes=15)
            # El 6.º intento con la contraseña correcta retorna código HTTP `200 OK` con el mensaje genérico
            assert sexto.status_code == 200
            assert _mensaje_error(sexto) == MENSAJE_GENERICO
            # sin cabecera `HX-Redirect`
            assert not sexto.has_header("HX-Redirect")
            # y sin crear sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_002_cuatro_fallos_no_bloquean_cuenta(fases):
    """[AC5-002] Valor límite inferior de intentos antes del bloqueo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 4 peticiones `POST` consecutivas con `password="ClaveErronea"`.
            for _ in range(4):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # Registrar el estado del usuario tras el 4.º fallo.
            usuario.refresh_from_db()
            intentos_tras_fallos = usuario.intentos_fallidos
            bloqueo_tras_fallos = usuario.bloqueado_hasta
            bloqueado_tras_fallos = usuario.esta_bloqueado
            # Enviar una 5.ª petición `POST` con `password="ClaveCorrecta123"`.
            quinto = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Tras el 4.º fallo `intentos_fallidos` es `4`
            assert intentos_tras_fallos == 4
            # sin `bloqueado_hasta`
            assert bloqueo_tras_fallos is None
            # y la cuenta no está bloqueada.
            assert not bloqueado_tras_fallos
            # El 5.º intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert quinto.status_code == 204
            assert quinto.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada del usuario.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # Tras el ingreso exitoso `intentos_fallidos` vuelve a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo(fases):
    """[AC5-003] Rechazo de credenciales correctas durante la vigencia del bloqueo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).
        Usuario.objects.filter(pk=usuario.pk).update(bloqueado_hasta=timezone.now() + timedelta(minutes=10))
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` (nunca `204`, `302` ni `500`)
            assert response.status_code == 200
            # con el mensaje de error genérico
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # y sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
            # La cuenta continúa bloqueada.
            usuario.refresh_from_db()
            assert usuario.esta_bloqueado
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo(fases):
    """[AC5-004] Inmutabilidad del plazo ante intentos adicionales durante el bloqueo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()
        # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
        url = reverse("login_solicitante")
        # Bloquear la cuenta con 5 intentos fallidos en `t0`.
        for _ in range(5):
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
        # Registrar `bloqueado_hasta` e `intentos_fallidos` originales.
        usuario.refresh_from_db()
        bloqueado_hasta_original = usuario.bloqueado_hasta
        intentos_fallidos_original = usuario.intentos_fallidos

    try:
        with fases.ejecucion():
            # Avanzar el reloj simulado a `t0 + 5 minutos`.
            reloj.return_value = t0 + timedelta(minutes=5)
            # Enviar 2 intentos `POST` con `password="ClaveErronea"` y 1 con `password="ClaveCorrecta123"`.
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(2)]
            respuestas.append(client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"}))

        with fases.verificacion():
            # Los 3 intentos durante el bloqueo retornan código HTTP `200 OK` con el mensaje genérico
            assert [r.status_code for r in respuestas] == [200, 200, 200]
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in respuestas)
            # y sin crear sesión autenticada.
            assert "_auth_user_id" not in client.session
            # `bloqueado_hasta` no se extendió.
            usuario.refresh_from_db()
            assert usuario.bloqueado_hasta == bloqueado_hasta_original
            # `intentos_fallidos` permanece igual al original (`0`).
            assert usuario.intentos_fallidos == intentos_fallidos_original == 0
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso(fases):
    """[AC5-005] Expiración del bloqueo temporal y rehabilitación del acceso."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()
        # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
        url = reverse("login_solicitante")
        # Bloquear la cuenta con 5 intentos fallidos en `t0`.
        for _ in range(5):
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})

    try:
        with fases.ejecucion():
            # Avanzar el reloj simulado a `t0 + 14 minutos y 59 segundos`
            reloj.return_value = t0 + timedelta(minutes=14, seconds=59)
            # y enviar `POST` con las credenciales correctas antes de expirar el bloqueo.
            antes = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            # Registrar el estado de la sesión antes de expirar el bloqueo.
            sesion_antes = client.session.get("_auth_user_id")
            # Avanzar el reloj simulado a `t0 + 15 minutos y 1 segundo`
            reloj.return_value = t0 + timedelta(minutes=15, seconds=1)
            # y enviar `POST` con las credenciales correctas tras expirar el bloqueo.
            despues = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # En `t0 + 14m 59s` la petición es rechazada con código HTTP `200 OK` y el mensaje genérico
            assert antes.status_code == 200
            assert _mensaje_error(antes) == MENSAJE_GENERICO
            # y sin crear sesión.
            assert sesion_antes is None
            # En `t0 + 15m 01s` la petición responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert despues.status_code == 204
            assert despues.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # Tras el acceso, `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
            assert usuario.bloqueado_hasta is None
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_006_reinicio_contador_tras_login_exitoso(fases):
    """[AC5-006] Reinicio del contador de intentos fallidos tras un ingreso exitoso."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 3 intentos fallidos consecutivos
            for _ in range(3):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar `intentos_fallidos`.
            usuario.refresh_from_db()
            intentos_iniciales = usuario.intentos_fallidos
            # Enviar 1 intento exitoso con `"ClaveCorrecta123"`
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            # registrar el estado del usuario tras el ingreso
            usuario.refresh_from_db()
            intentos_tras_exito = usuario.intentos_fallidos
            bloqueo_tras_exito = usuario.bloqueado_hasta
            # y cerrar sesión con `POST /logout/`.
            client.post("/logout/")
            # Enviar 4 nuevos intentos fallidos consecutivos
            for _ in range(4):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar el estado del usuario tras los nuevos fallos.
            usuario.refresh_from_db()
            intentos_finales = usuario.intentos_fallidos
            bloqueado_final = usuario.esta_bloqueado
            # Enviar 1 intento exitoso final con `"ClaveCorrecta123"`.
            final = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Tras los primeros 3 fallos `intentos_fallidos` es `3`.
            assert intentos_iniciales == 3
            # Tras el primer ingreso exitoso `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
            assert intentos_tras_exito == 0
            assert bloqueo_tras_exito is None
            # Tras los 4 fallos siguientes la cuenta no está bloqueada y `intentos_fallidos` es `4`.
            assert not bloqueado_final
            assert intentos_finales == 4
            # El último ingreso responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert final.status_code == 204
            assert final.get("HX-Redirect") == "/solicitar/"
            # y reinicia `intentos_fallidos` a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_007_aislamiento_bloqueo_por_cuenta(fases):
    """[AC5-007] Aislamiento del bloqueo por cuenta."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario A activo con rol `Solicitante` (`usuario.a@uach.cl`, clave `"ClaveA123"`).
        usuario_a = crear_usuario("usuario.a@uach.cl", clave="ClaveA123", roles=[Rol.SOLICITANTE])
        # Usuario B activo con rol `Solicitante` (`usuario.b@uach.cl`, clave `"ClaveB123"`).
        usuario_b = crear_usuario("usuario.b@uach.cl", clave="ClaveB123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Ejecutar 5 intentos fallidos consecutivos contra `usuario.a@uach.cl`.
            for _ in range(5):
                client.post(url, {"username": "usuario.a@uach.cl", "password": "ClaveErronea"})
            # Con el mismo cliente HTTP, enviar `POST` con `username="usuario.b@uach.cl"` y `password="ClaveB123"`.
            login_b = client.post(url, {"username": "usuario.b@uach.cl", "password": "ClaveB123"})

        with fases.verificacion():
            # `usuario.a@uach.cl` queda bloqueado.
            usuario_a.refresh_from_db()
            assert usuario_a.esta_bloqueado
            # `usuario.b@uach.cl` no presenta bloqueo
            usuario_b.refresh_from_db()
            assert not usuario_b.esta_bloqueado
            # ni intentos fallidos.
            assert usuario_b.intentos_fallidos == 0
            # El login de B responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert login_b.status_code == 204
            assert login_b.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada de B.
            assert client.session.get("_auth_user_id") == str(usuario_b.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()


def test_ac5_008_persistencia_bloqueo_entre_sesiones(fases):
    """[AC5-008] Persistencia del bloqueo en servidor entre sesiones distintas."""
    with fases.setup():
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Dos clientes HTTP independientes (`cliente_navegador_1` y `cliente_navegador_2`) sin cookies compartidas.
        cliente_navegador_1 = Client()
        cliente_navegador_2 = Client()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Desde `cliente_navegador_1`, enviar 5 peticiones `POST` fallidas consecutivas.
            for _ in range(5):
                cliente_navegador_1.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # Desde `cliente_navegador_2`, enviar `POST` con la contraseña correcta `"ClaveCorrecta123"`.
            response = cliente_navegador_2.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # La petición desde `cliente_navegador_2` es rechazada con código HTTP `200 OK` y el mensaje genérico
            assert response.status_code == 200
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # `cliente_navegador_2` no obtiene sesión autenticada.
            assert "_auth_user_id" not in cliente_navegador_2.session
            # El bloqueo persiste en la base de datos del servidor.
            usuario.refresh_from_db()
            assert usuario.esta_bloqueado
    finally:
        with fases.teardown():
            # Limpiar cookies de ambos clientes HTTP.
            cliente_navegador_1.cookies.clear()
            cliente_navegador_2.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo(fases):
    """[AC5-009] Prevención de evasión del bloqueo mediante variaciones del correo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Cinco variantes del mismo correo con mayúsculas y espacios laterales.
        variantes = [
            "solicitante@uach.cl",
            "SOLICITANTE@UACH.CL",
            "Solicitante@Uach.Cl",
            "  solicitante@uach.cl  ",
            "  SOLICITANTE@uach.cl ",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar un intento fallido por cada una de las 5 variantes del correo.
            for variante in variantes:
                client.post(url, {"username": variante, "password": "ClaveErronea"})
            # Registrar el estado de bloqueo del usuario.
            usuario.refresh_from_db()
            bloqueado_tras_variantes = usuario.esta_bloqueado
            # Enviar intentos con `password="ClaveCorrecta123"` usando `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"` y `"  solicitante@uach.cl  "`.
            correctos = [
                client.post(url, {"username": correo, "password": "ClaveCorrecta123"})
                for correo in ("solicitante@uach.cl", "SOLICITANTE@UACH.CL", "  solicitante@uach.cl  ")
            ]

        with fases.verificacion():
            # Las 5 variantes acumulan fallos sobre el mismo usuario hasta bloquear la cuenta.
            assert bloqueado_tras_variantes
            # Los intentos con contraseña correcta retornan código HTTP `200 OK` con el mensaje genérico
            assert [r.status_code for r in correctos] == [200, 200, 200]
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in correctos)
            # y sin crear sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_010_no_filtracion_existencia_multiples_fallos(fases):
    """[AC5-010] No filtración de existencia de cuentas ante múltiples intentos fallidos."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`existente@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("existente@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 6 peticiones `POST` fallidas consecutivas para `existente@uach.cl`.
            existentes = [client.post(url, {"username": "existente@uach.cl", "password": "ClaveErronea"}) for _ in range(6)]
            # Enviar 6 peticiones `POST` fallidas consecutivas para `inexistente@uach.cl`
            inexistentes = [client.post(url, {"username": "inexistente@uach.cl", "password": "ClaveErronea"}) for _ in range(6)]
            # y normalizar las respuestas de los intentos 5 y 6 de ambos correos.
            html_existente = [_normalizar(r.content.decode("utf-8")) for r in existentes[4:]]
            html_inexistente = [_normalizar(r.content.decode("utf-8")) for r in inexistentes[4:]]

        with fases.verificacion():
            # En los intentos 5 y 6 ambos correos reciben el mismo código HTTP `200`.
            assert [r.status_code for r in existentes[4:]] == [r.status_code for r in inexistentes[4:]] == [200, 200]
            # En los intentos 5 y 6 ambos correos reciben el mensaje genérico.
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in existentes[4:] + inexistentes[4:])
            # En los intentos 5 y 6 el HTML normalizado es idéntico entre ambos correos.
            assert html_existente == html_inexistente
            # La respuesta no anuncia `"Cuenta bloqueada"` ni los intentos restantes.
            for contenido in html_existente:
                assert "cuenta bloqueada" not in contenido.lower()
                assert "restante" not in contenido.lower()
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac5_011_respeto_parametros_configurables_seguridad(fases):
    """[AC5-011] Respeto a parámetros configurables de seguridad."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Configurar `Parametros` con `intentos_maximos=3` y `minutos_bloqueo=7`.
        parametros = Parametros.cargar()
        parametros.intentos_maximos = 3
        parametros.minutos_bloqueo = 7
        parametros.save()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 3 intentos fallidos consecutivos en `t0`
            fallidos = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(3)]
            # y registrar el estado del usuario.
            usuario.refresh_from_db()
            # Avanzar el reloj simulado a `t0 + 6 minutos` e ingresar con la contraseña correcta.
            reloj.return_value = t0 + timedelta(minutes=6)
            bloqueado = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            sesion_bloqueado = client.session.get("_auth_user_id")
            # Avanzar el reloj simulado a `t0 + 7 minutos y 1 segundo` e ingresar con la contraseña correcta.
            reloj.return_value = t0 + timedelta(minutes=7, seconds=1)
            expirado = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # El bloqueo se activa en el 3.º fallo hasta `t0 + 7 minutos`.
            assert usuario.bloqueado_hasta == t0 + timedelta(minutes=7)
            # El mensaje de error refleja los parámetros vigentes (`"Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."`).
            assert _mensaje_error(fallidos[-1]) == "Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."
            # En `t0 + 6 minutos` el acceso con clave correcta es rechazado con código HTTP `200 OK` y sin sesión.
            assert bloqueado.status_code == 200
            assert sesion_bloqueado is None
            # En `t0 + 7 minutos y 1 segundo` el acceso responde `204` con `HX-Redirect: /solicitar/`.
            assert expirado.status_code == 204
            assert expirado.get("HX-Redirect") == "/solicitar/"
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Restaurar los parámetros por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
            parametros.intentos_maximos = 5
            parametros.minutos_bloqueo = 15
            parametros.save()
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac6_001_visibilidad_opcion_cambio_contrasena(fases):
    """[AC6-001] Visibilidad de la opción de cambio de contraseña (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML de la página.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe un enlace con texto `"¿Olvidaste tu contraseña?"`
            enlace = next((e for e in estructura["enlaces"] if e["texto"] == "¿Olvidaste tu contraseña?"), None)
            assert enlace is not None
            # que apunta a `/clave/` (`href="/clave/"`).
            assert enlace["attrs"].get("href") == "/clave/"
            # El acceso se ofrece sin sesión autenticada previa.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac6_002_navegacion_formulario_solicitud_clave(fases):
    """[AC6-002] Navegación y estructura del formulario de solicitud."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Realizar una petición `GET` a `/clave/`
            response = client.get(url)
            # y parsear la estructura HTML de la página.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` sin redirigir al login.
            assert response.status_code == 200
            # La página muestra el título `"Recuperar contraseña"`.
            assert any(t["texto"] == "Recuperar contraseña" for t in estructura["titulos"])
            # Existe un formulario con `method="post"`
            form = next((f for f in estructura["formularios"] if f["attrs"].get("method") == "post"), None)
            assert form is not None
            # que incluye el token CSRF (`<input name="csrfmiddlewaretoken">`).
            assert any(inp.get("name") == "csrfmiddlewaretoken" for inp in form["inputs"])
            # Existe `<label for="id_email">`
            label_email = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "id_email"), None)
            assert label_email is not None
            # con texto `"Correo electrónico"`
            assert label_email["texto"] == "Correo electrónico"
            # vinculado al `<input id="id_email" name="email">`
            input_email = next((inp for inp in form["inputs"] if inp.get("id") == label_email["attrs"]["for"]), None)
            assert input_email is not None
            assert input_email.get("name") == "email"
            # el cual posee `type="email"`.
            assert input_email.get("type") == "email"
            # Existe un botón de envío
            boton = next((b for b in form["botones"] if b["attrs"].get("type", "submit") == "submit"), None)
            assert boton is not None
            # con texto `"Enviar enlace"`.
            assert boton["texto"] == "Enviar enlace"
            # Existe un enlace de retorno con texto `"Volver a iniciar sesión"`
            volver = next((e for e in estructura["enlaces"] if e["texto"] == "Volver a iniciar sesión"), None)
            assert volver is not None
            # que apunta a `/solicitante/entrar/`.
            assert volver["attrs"].get("href") == "/solicitante/entrar/"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac6_003_solicitud_cambio_correo_registrado(fases):
    """[AC6-003] Solicitud de cambio con un correo registrado."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveAntigua123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveAntigua123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.
            response = client.post(url, {"email": "solicitante@uach.cl"})
            # Seguir la redirección hacia la confirmación
            confirmacion = client.get(response.get("Location", url))
            # y parsear su estructura HTML.
            estructura = _extraer_estructura(confirmacion.content.decode("utf-8"))

        with fases.verificacion():
            # El `POST` retorna redirección `302`
            assert response.status_code == 302
            # hacia `/clave/enviada/`.
            assert response["Location"] == "/clave/enviada/"
            # La confirmación responde código HTTP `200 OK`
            assert confirmacion.status_code == 200
            # con el título neutro `"Revisa tu correo"`.
            assert any(t["texto"] == "Revisa tu correo" for t in estructura["titulos"])
            # Se envía exactamente 1 correo
            assert len(mail.outbox) == 1
            # dirigido a `solicitante@uach.cl`
            assert mail.outbox[0].to == ["solicitante@uach.cl"]
            # cuyo cuerpo contiene un enlace con formato `/clave/<uidb64>/<token>/`.
            assert RE_ENLACE_CLAVE.search(mail.outbox[0].body) is not None
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac6_004_solicitud_cambio_correo_no_registrado(fases):
    """[AC6-004] Solicitud de cambio con un correo no registrado."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` con `email="desconocido@uach.cl"`.
            response = client.post(url, {"email": "desconocido@uach.cl"})
            # Seguir la redirección hacia la confirmación
            confirmacion = client.get(response.get("Location", url))
            # y parsear su estructura HTML.
            estructura = _extraer_estructura(confirmacion.content.decode("utf-8"))

        with fases.verificacion():
            # El `POST` retorna la misma redirección `302` hacia `/clave/enviada/`.
            assert response.status_code == 302
            assert response["Location"] == "/clave/enviada/"
            # La confirmación responde código HTTP `200 OK` con el mismo título neutro `"Revisa tu correo"`.
            assert confirmacion.status_code == 200
            assert any(t["texto"] == "Revisa tu correo" for t in estructura["titulos"])
            # No se envía ningún correo.
            assert len(mail.outbox) == 0
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion(fases):
    """[AC6-005] Validación de correo vacío o con formato inválido en la recuperación."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Entradas inválidas para `email`: vacía, solo espacios, sin arroba, sin dominio y sin usuario.
        entradas = ["", "   ", "no-es-correo", "usuario@", "@uach.cl"]
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` por cada entrada inválida.
            respuestas = [client.post(url, {"email": entrada}) for entrada in entradas]

        with fases.verificacion():
            for entrada, response in zip(entradas, respuestas):
                # Cada petición responde código HTTP `200 OK` permaneciendo en `/clave/` (sin redirección ni error `500`).
                assert response.status_code == 200, entrada
                # El formulario registra errores en el campo `email`.
                assert "email" in response.context["form"].errors, entrada
            # No se envía ningún correo.
            assert len(mail.outbox) == 0
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()


def test_ac6_006_flujo_completo_restablecimiento_e_ingreso(fases):
    """[AC6-006] Flujo completo de restablecimiento e inicio de sesión."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url_clave = reverse("password_reset")
            # Solicitar el restablecimiento mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
            client.post(url_clave, {"email": "solicitante@uach.cl"})
            # Extraer el enlace `/clave/<uidb64>/<token>/` del correo enviado.
            enlace = RE_ENLACE_CLAVE.search(mail.outbox[0].body).group(0)
            # Abrir el enlace siguiendo la redirección interna del token (`follow=True`).
            formulario_clave = client.get(enlace, follow=True)
            # Enviar `POST` al formulario con `new_password1` y `new_password2` iguales a `"NuevaClaveSegura456"`.
            cambio = client.post(formulario_clave.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # Seguir la redirección hacia la página final.
            lista = client.get(cambio.get("Location", url_clave))
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url_login = reverse("login_solicitante")
            # Intentar iniciar sesión con la contraseña anterior `"ClaveOriginal123"`.
            login_anterior = client.post(url_login, {"username": "solicitante@uach.cl", "password": "ClaveOriginal123"})
            # Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.
            login_nuevo = client.post(url_login, {"username": "solicitante@uach.cl", "password": "NuevaClaveSegura456"})

        with fases.verificacion():
            # El enlace muestra el formulario de nueva contraseña (`validlink` verdadero)
            assert formulario_clave.context["validlink"] is True
            # con los campos `new_password1` y `new_password2`.
            assert {"new_password1", "new_password2"} <= set(formulario_clave.context["form"].fields)
            # El cambio redirige (`302`) a `/clave/lista/`.
            assert cambio.status_code == 302
            assert cambio["Location"] == "/clave/lista/"
            # La página final responde código HTTP `200 OK` con el título `"Listo"`.
            assert lista.status_code == 200
            assert any(t["texto"] == "Listo" for t in _extraer_estructura(lista.content.decode("utf-8"))["titulos"])
            # El ingreso con la contraseña anterior es rechazado con código HTTP `200 OK`
            assert login_anterior.status_code == 200
            # y el mensaje genérico.
            assert _mensaje_error(login_anterior) == MENSAJE_GENERICO
            # El ingreso con la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`
            assert login_nuevo.status_code == 204
            assert login_nuevo.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac6_007_validacion_nueva_clave_e_integridad_enlace(fases):
    """[AC6-007] Validación de nueva contraseña e integridad del enlace de recuperación."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # `uidb64` válido codificado para el usuario.
        uidb64 = urlsafe_base64_encode(force_bytes(usuario.pk))
        # Token válido generado con `default_token_generator`.
        token = default_token_generator.make_token(usuario)

    try:
        with fases.ejecucion():
            # Subcaso A: abrir el enlace válido siguiendo la redirección del token
            abierto = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # enviar `POST` con contraseñas que no coinciden
            no_coinciden = client.post(abierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "OtraClaveDistinta789",
            })
            # y registrar si la contraseña original se conserva.
            conserva_original = Usuario.objects.get(pk=usuario.pk).check_password("ClaveOriginal123")
            # Subcaso B: realizar `GET` a un enlace con token manipulado
            manipulado = client.get(f"/clave/{uidb64}/token-invalido-manipulado/")
            # y a un enlace con `uidb64` y token inválidos.
            uid_invalido = client.get("/clave/uid-invalido/token-invalido/")
            # Subcaso C: abrir el enlace válido con el reloj del generador de tokens adelantado más allá de `PASSWORD_RESET_TIMEOUT`.
            futuro = datetime.now() + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT + 1)
            with mock.patch.object(PasswordResetTokenGenerator, "_now", return_value=futuro):
                vencido = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # Subcaso D: abrir nuevamente el enlace válido
            reabierto = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # completar el cambio con contraseñas coincidentes
            completado = client.post(reabierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # y reutilizar el mismo enlace original.
            reutilizado = client.get(f"/clave/{uidb64}/{token}/", follow=True)

        with fases.verificacion():
            # Subcaso A: responde código HTTP `200 OK` con error de validación en `new_password2`
            assert no_coinciden.status_code == 200
            assert "new_password2" in no_coinciden.context["form"].errors
            # y la contraseña original se conserva.
            assert conserva_original
            for response in (manipulado, uid_invalido):
                contenido = response.content.decode("utf-8")
                estructura = _extraer_estructura(contenido)
                # Subcaso B: ambos enlaces inválidos responden código HTTP `200 OK` con `validlink` falso
                assert response.status_code == 200
                assert response.context["validlink"] is False
                # con el mensaje `"El enlace ya no sirve: se usó o venció. Pide uno nuevo."`
                assert _mensaje_error(response) == "El enlace ya no sirve: se usó o venció. Pide uno nuevo."
                # con el enlace `"Pedir otro enlace"` hacia `/clave/`
                pedir = next((e for e in estructura["enlaces"] if e["texto"] == "Pedir otro enlace"), None)
                assert pedir is not None
                assert pedir["attrs"].get("href") == "/clave/"
                # y sin campos de contraseña.
                assert 'name="new_password1"' not in contenido
            # Subcaso C: el enlace vencido responde código HTTP `200 OK` con `validlink` falso.
            assert vencido.status_code == 200
            assert vencido.context["validlink"] is False
            # Subcaso D: el cambio con el enlace válido redirige (`302`) a `/clave/lista/`
            assert completado.status_code == 302
            assert completado["Location"] == "/clave/lista/"
            # y al reutilizar el enlace consumido responde código HTTP `200 OK` con `validlink` falso.
            assert reutilizado.status_code == 200
            assert reutilizado.context["validlink"] is False
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac6_008_cambio_contrasena_cuentas_estado_especial(fases):
    """[AC6-008] Cambio de contraseña en cuentas con estado especial."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario A con rol `Solicitante` y bloqueo temporal activo de 15 minutos (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`).
        ahora = timezone.now()
        usuario_a = crear_usuario("bloqueado@uach.cl", clave="ClaveAntigua123", roles=[Rol.SOLICITANTE])
        Usuario.objects.filter(pk=usuario_a.pk).update(bloqueado_hasta=ahora + timedelta(minutes=15))
        # Usuario B con rol `Solicitante` y cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`).
        usuario_b = crear_usuario("desactivado@uach.cl", clave="ClaveAntigua123", roles=[Rol.SOLICITANTE], is_active=False)
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url_clave = reverse("password_reset")
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url_login = reverse("login_solicitante")
            # Escenario 1: enviar `POST` a `/clave/` con `email="bloqueado@uach.cl"`
            pedido_a = client.post(url_clave, {"email": "bloqueado@uach.cl"})
            # y registrar los correos enviados.
            correos_a = len(mail.outbox)
            # Escenario 1: abrir el enlace del correo y completar el cambio a `"NuevaClaveSegura456"`.
            enlace = RE_ENLACE_CLAVE.search(mail.outbox[0].body).group(0)
            abierto = client.get(enlace, follow=True)
            cambio = client.post(abierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # Escenario 1: durante el bloqueo, intentar ingresar con la contraseña nueva.
            durante = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "NuevaClaveSegura456"})
            # Escenario 1: simular la expiración del bloqueo adelantando el reloj 15 minutos y 1 segundo
            with mock.patch("django.utils.timezone.now", return_value=ahora + timedelta(minutes=15, seconds=1)):
                # e intentar ingresar con la contraseña anterior
                anterior = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "ClaveAntigua123"})
                # y con la contraseña nueva.
                nueva = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "NuevaClaveSegura456"})
            # Escenario 1: cerrar sesión del cliente HTTP.
            client.logout()
            # Escenario 2: vaciar la bandeja y enviar `POST` a `/clave/` con `email="desactivado@uach.cl"`
            mail.outbox.clear()
            pedido_b = client.post(url_clave, {"email": "desactivado@uach.cl"})
            # e intentar ingresar con la contraseña de la cuenta desactivada.
            login_b = client.post(url_login, {"username": "desactivado@uach.cl", "password": "ClaveAntigua123"})

        with fases.verificacion():
            # Escenario 1: la solicitud redirige (`302`) a `/clave/enviada/`
            assert pedido_a.status_code == 302
            assert pedido_a["Location"] == "/clave/enviada/"
            # y envía exactamente 1 correo.
            assert correos_a == 1
            # Escenario 1: el cambio redirige a `/clave/lista/`
            assert cambio.status_code == 302
            assert cambio["Location"] == "/clave/lista/"
            # y actualiza la contraseña en base de datos.
            usuario_a.refresh_from_db()
            assert usuario_a.check_password("NuevaClaveSegura456")
            # Escenario 1: durante el bloqueo, el ingreso con la contraseña nueva es rechazado con código HTTP `200 OK`.
            assert durante.status_code == 200
            assert not durante.has_header("HX-Redirect")
            # Escenario 1: tras expirar el bloqueo, la contraseña anterior es rechazada con código HTTP `200 OK`
            assert anterior.status_code == 200
            assert _mensaje_error(anterior) == MENSAJE_GENERICO
            # y la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
            assert nueva.status_code == 204
            assert nueva.get("HX-Redirect") == "/solicitar/"
            # Escenario 2: la solicitud redirige (`302`) a la misma confirmación neutra `/clave/enviada/`
            assert pedido_b.status_code == 302
            assert pedido_b["Location"] == "/clave/enviada/"
            # sin enviar correo de recuperación.
            assert len(mail.outbox) == 0
            # Escenario 2: la cuenta sigue desactivada
            usuario_b.refresh_from_db()
            assert not usuario_b.is_active
            # y el ingreso es rechazado con código HTTP `200 OK` sin sesión.
            assert login_b.status_code == 200
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()


def test_ac7_001_cambio_de_contrasena_con_codigo_vigente(fases):
    """[AC7-001] Cambio de contraseña con un código vigente (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Enviar el código con la nueva contraseña `"NuevaClaveSegura456"` en el formulario de cambio con código.
            # Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.

        with fases.verificacion():
            # Se envía un solo correo, dirigido a `solicitante@uach.cl`, con un código de 6 dígitos.
            # El cambio con el código se acepta.
            # El ingreso con la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_002_formato_del_codigo(fases):
    """[AC7-002] Formato del código."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir 20 códigos seguidos mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
            pytest.skip("Pendiente de implementación")
            # Extraer el código de cada correo enviado.

        with fases.verificacion():
            # Se envían 20 correos, uno por pedido.
            # Cada código tiene exactamente 6 caracteres y todos son dígitos (`^\d{6}$`).
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_003_vencimiento_a_los_diez_minutos(fases):
    """[AC7-003] Vencimiento a los 10 minutos."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Con el reloj adelantado 10 minutos y 1 segundo desde la emisión, enviar ese código con la nueva contraseña `"NuevaClaveSegura456"`.
            # Pedir un código nuevo y extraerlo del correo.
            # Con el reloj adelantado 9 minutos y 59 segundos desde su emisión, enviar ese código con la nueva contraseña `"NuevaClaveSegura456"`.

        with fases.verificacion():
            # El código usado después de 10 minutos se rechaza y la contraseña sigue siendo `"ClaveOriginal123"`.
            # El código usado antes de cumplir 10 minutos se acepta y la contraseña pasa a ser `"NuevaClaveSegura456"`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_004_codigo_de_un_solo_uso(fases):
    """[AC7-004] Código de un solo uso."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Enviar el código con la nueva contraseña `"NuevaClaveSegura456"`.
            # Enviar el mismo código otra vez con la contraseña `"OtraClave789"`.

        with fases.verificacion():
            # El primer envío se acepta.
            # El segundo envío se rechaza y la contraseña sigue siendo `"NuevaClaveSegura456"`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_005_codigo_nuevo_anula_el_anterior(fases):
    """[AC7-005] Código nuevo anula el anterior."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir un primer código mediante `POST` a `/clave/` y extraerlo del correo.
            pytest.skip("Pendiente de implementación")
            # Pedir un segundo código de la misma forma y extraerlo del nuevo correo.
            # Enviar el primer código con la nueva contraseña `"NuevaClaveSegura456"`.
            # Enviar el segundo código con la nueva contraseña `"NuevaClaveSegura456"`.

        with fases.verificacion():
            # El primer código se rechaza sin cambiar la contraseña.
            # El segundo código se acepta y la contraseña pasa a ser `"NuevaClaveSegura456"`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_006_codigo_incorrecto_o_mal_formado(fases):
    """[AC7-006] Código incorrecto o mal formado."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Enviar con la nueva contraseña `"NuevaClaveSegura456"` cada código inválido: uno de 6 dígitos distinto del recibido, `""`, `"12a456"`, `"12345"` y `"1234567"`.

        with fases.verificacion():
            # Todos los envíos se rechazan sin error interno (código HTTP distinto de `500`).
            # La contraseña sigue siendo `"ClaveOriginal123"`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()


def test_ac7_007_codigo_ligado_a_su_cuenta(fases):
    """[AC7-007] Código ligado a su cuenta."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Segundo usuario registrado activo (`otro@uach.cl`, clave `"ClaveDeOtro123"`) con rol `Solicitante`.
        otro = crear_usuario("otro@uach.cl", clave="ClaveDeOtro123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Enviar ese código indicando la cuenta `otro@uach.cl` con la nueva contraseña `"NuevaClaveSegura456"`.

        with fases.verificacion():
            # El envío se rechaza.
            # Ninguna de las dos contraseñas cambia.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            usuario.delete()
            otro.delete()


def test_ac7_008_intentos_fallidos_sobre_el_codigo(fases):
    """[AC7-008] Intentos fallidos sobre el código."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = crear_usuario("solicitante@uach.cl", clave="ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Pedir el código mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraerlo del correo enviado.
            pytest.skip("Pendiente de implementación")
            # Enviar 5 códigos de 6 dígitos incorrectos seguidos.
            # Enviar el código correcto con la nueva contraseña `"NuevaClaveSegura456"`.

        with fases.verificacion():
            # El código correcto ya no se acepta: quedó anulado tras los intentos fallidos.
            # La contraseña sigue siendo `"ClaveOriginal123"`.
            pass
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
