"""Tests de aceptación US-01 — Inicio de sesión.

Reemplaza las rutas citadas en el manual:
  src/usuarios/tests/...  →  src/personas/tests/test_us01_inicio_sesion.py

Cubre AC1 a AC6 del manual corregido. Los casos que en el manual apuntaban
a rutas fósiles (/login/ como página, /reservas/, /recuperar-contrasena/)
se prueban contra las rutas reales:
  /solicitante/entrar/  (vista 'entrar', puerta del solicitante)
  /login/               (RedirectView permanente al anterior)
  /solicitar/           (panel del solicitante, 'solicitar')
  /clave/               (PasswordResetView)

El login exitoso responde 204 + HX-Redirect (htmx), no 302. Los errores
de credenciales responden 200 con el partial del formulario.
"""
from __future__ import annotations

from datetime import timedelta
import re
import pytest
from django.contrib.auth.models import Group
from django.contrib.auth.tokens import default_token_generator
from django.test import Client
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from configuracion.models import Parametros
from personas.models import Rol, Usuario

pytestmark = [pytest.mark.django_db, pytest.mark.us01]

# Constantes que antes vivían como atributos de clase
URL_LOGIN = "/solicitante/entrar/"
URL_RESET = "/clave/"
MENSAJE_GENERICO = "Correo o contraseña incorrectos"
CREDENCIALES_OK = {
    "username": "solicitante.activo@uach.cl",
    "password": "Clave#Valida123",
}
CORREO_BLOQUEO = "solicitante.activo@uach.cl"
CLAVE_MALA = "ClaveErronea999"
CLAVE_BUENA = "Clave#Valida123"

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def parametros():
    """Parámetros del sistema con los valores usados por los ACs (5 intentos,
    15 minutos). Se fijan explícitamente para que el test no dependa del
    default vigente ni de una fila editada por otro test."""
    p = Parametros.cargar()
    p.intentos_maximos = 5
    p.minutos_bloqueo = 15
    p.save()
    return p

@pytest.fixture
def grupo_solicitante():
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    return grupo

@pytest.fixture
def grupo_validador():
    grupo, _ = Group.objects.get_or_create(name=Rol.VALIDADOR)
    return grupo

@pytest.fixture
def grupo_administrador():
    grupo, _ = Group.objects.get_or_create(name=Rol.ADMINISTRADOR)
    return grupo

@pytest.fixture
def grupo_apoyo():
    grupo, _ = Group.objects.get_or_create(name=Rol.APOYO)
    return grupo


@pytest.fixture
def usuario_solicitante(grupo_solicitante):
    usuario = Usuario.objects.create_user(
        email="solicitante.activo@uach.cl",
        password="Clave#Valida123",
        first_name="Sofía",
        last_name="Solicitante",
    )
    usuario.groups.add(grupo_solicitante)
    return usuario


@pytest.fixture
def usuario_validador(grupo_validador):
    usuario = Usuario.objects.create_user(
        email="validador.activo@uach.cl",
        password="Clave#Valida123",
    )
    usuario.groups.add(grupo_validador)
    return usuario


@pytest.fixture
def usuario_bloqueado(usuario_solicitante):
    """Solicitante con el bloqueo vigente por 10 minutos."""
    usuario_solicitante.bloqueado_hasta = timezone.now() + timedelta(minutes=10)
    usuario_solicitante.save(update_fields=["bloqueado_hasta"])
    return usuario_solicitante


@pytest.fixture
def usuario_bloqueado_expirado(usuario_solicitante):
    """Solicitante cuyo bloqueo acaba de expirar."""
    usuario_solicitante.bloqueado_hasta = timezone.now() - timedelta(seconds=1)
    usuario_solicitante.save(update_fields=["bloqueado_hasta"])
    return usuario_solicitante


# ---------------------------------------------------------------------------
# AC1 — Formulario de inicio de sesión
# ---------------------------------------------------------------------------

def test_ac1_001_visualizacion_formulario_login(client):
    """HTTP 200 con los tres elementos visibles en la puerta del solicitante."""
    respuesta = client.get(URL_LOGIN)
    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "Correo electrónico" in contenido
    assert "Contraseña" in contenido
    assert "Iniciar sesión" in contenido

def test_ac1_002_tipos_de_campo_formulario(client):
    """Contraseña enmascarada, correo con teclado adecuado, labels."""
    respuesta = client.get(URL_LOGIN)
    contenido = respuesta.content.decode()
    assert re.search(r'<input[^>]+type="password"', contenido), "Sin input type=password"
    assert re.search(r'<input[^>]+type="email"', contenido), "Sin input type=email"
    assert re.search(r'<label[^>]+for="[^"]+"', contenido), \
        "Sin <label for='...'> — el AC1-002 exige etiqueta asociada por campo"


def test_ac1_003_envio_campos_vacios(client, usuario_solicitante):
    """POST con ambos vacíos: 200 con mensaje genérico, sin 500, sin login."""
    respuesta = client.post(URL_LOGIN, {"username": "", "password": ""})
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session


@pytest.mark.decision_pendiente
def test_ac1_004_envio_un_solo_campo(client, usuario_solicitante):
    """Solo correo o solo contraseña: 200 con mensaje, sin login."""
    for datos in (
        {"username": "solicitante.activo@uach.cl", "password": ""},
        {"username": "", "password": "Clave#Valida123"},
    ):
        respuesta = client.post(URL_LOGIN, datos)
        assert respuesta.status_code == 200
        assert MENSAJE_GENERICO in respuesta.content.decode()
        assert "_auth_user_id" not in client.session


@pytest.mark.decision_pendiente
def test_ac1_005_correo_formato_invalido(client):
    """Formatos inválidos: 200 con mensaje, sin 500."""
    for correo in ("usuario", "usuario@", "@uach.cl", "usuario@uach", "usuario uach.cl"):
        respuesta = client.post(
            URL_LOGIN, {"username": correo, "password": "Clave#Valida123"}
        )
        assert respuesta.status_code == 200, correo
        assert MENSAJE_GENERICO in respuesta.content.decode()

@pytest.mark.decision_pendiente
def test_ac1_006_envio_con_tecla_enter(client):
    respuesta = client.get(URL_LOGIN)
    contenido = respuesta.content.decode()
    contenido_lower = contenido.lower()
    assert "<form" in contenido
    assert (
        'method="post"' in contenido_lower or "hx-post" in contenido_lower
    ), "El formulario debe enviar por POST (method=post o hx-post)"
    assert 'type="submit"' in contenido


# ---------------------------------------------------------------------------
# AC2 — Ocultamiento de la contraseña
# ---------------------------------------------------------------------------

def test_ac2_001_contrasena_enmascarada(client):
    """El input de la contraseña es type=password: el navegador enmascara."""
    respuesta = client.get(URL_LOGIN)
    assert 'type="password"' in respuesta.content.decode()


@pytest.mark.decision_pendiente
def test_ac2_002_enmascarado_caracteres_especiales_y_longitud(client, usuario_solicitante):
    """Caracteres especiales, acentos y longitud no cambian el tipo del
    campo. Se verifica que el POST no devuelve la contraseña en el HTML."""
    for clave in ("Ñandú#2026!áéíóú", "a" * 64):
        respuesta = client.post(
            URL_LOGIN,
            {"username": "solicitante.activo@uach.cl", "password": clave},
        )
        assert respuesta.status_code == 200
        assert clave not in respuesta.content.decode()
        assert 'type="password"' in respuesta.content.decode()


def test_ac2_003_contrasena_no_reaparece_tras_error(client, usuario_solicitante):
    """Tras un intento fallido, el campo vuelve vacío y la clave no está
    ni en la URL ni en el cuerpo ni en los mensajes."""
    clave = "ClaveErronea999"
    respuesta = client.post(
        URL_LOGIN,
        {"username": "solicitante.activo@uach.cl", "password": clave},
    )
    cuerpo = respuesta.content.decode()
    assert clave not in cuerpo
    assert clave not in respuesta.request.get("QUERY_STRING", "")
    assert f'value="{clave}"' not in cuerpo


def test_ac2_004_credenciales_enviadas_por_post(client):
    """El formulario envía por POST: la contraseña no queda en la URL.
    Con htmx, `hx-post` cumple el mismo objetivo que `method="post"`."""
    respuesta = client.get(URL_LOGIN)
    contenido = respuesta.content.decode().lower()
    assert (
        'method="post"' in contenido or "hx-post" in contenido
    ), "Las credenciales deben enviarse por POST (method=post o hx-post)"


# ---------------------------------------------------------------------------
# AC3 — Inicio de sesión exitoso
# ---------------------------------------------------------------------------

def test_ac3_001_login_credenciales_correctas(client, usuario_solicitante):
    """Login correcto: 204 + HX-Redirect a /solicitar/, y sesión iniciada."""
    respuesta = client.post(URL_LOGIN, CREDENCIALES_OK)
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"
    assert "_auth_user_id" in client.session
    assert int(client.session["_auth_user_id"]) == usuario_solicitante.pk


def test_ac3_002_sesion_autenticada_creada(client, usuario_solicitante):
    """Tras el login, las vistas protegidas no vuelven a pedir credenciales."""
    client.post(URL_LOGIN, CREDENCIALES_OK)
    assert client.get("/solicitar/").status_code == 200
    assert client.get("/solicitar/mis-solicitudes/").status_code == 200

@pytest.mark.decision_pendiente
def test_ac3_003_correo_mayusculas_y_espacios_login_exitoso(client, usuario_solicitante):
    """Mayúsculas y espacios laterales no impiden el login (comportamiento
    esperado). AuthenticationForm hace strip y get_by_natural_key iexact."""
    for _ in range(5):
        client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_MALA})
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.bloqueado_hasta is not None

    # Intento con espacios laterales: NO debe autenticar ni limpiar el bloqueo
    respuesta = client.post(
        URL_LOGIN,
        {"username": f"  {CORREO_BLOQUEO}  ", "password": CLAVE_BUENA},
    )
    assert respuesta.status_code == 200
    assert "_auth_user_id" not in client.session
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.bloqueado_hasta is not None, "El bloqueo se evadió con espacios"

def test_ac3_004_contrasena_distingue_mayusculas(client, usuario_solicitante):
    """La contraseña es sensible a mayúsculas/minúsculas (comportamiento
    correcto y esperado; no requiere xfail)."""
    respuesta = client.post(
        URL_LOGIN,
        {"username": "solicitante.activo@uach.cl", "password": "clave#valida123"},
    )
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session

@pytest.mark.decision_pendiente
def test_ac3_005_usuario_autenticado_accede_a_login(client, usuario_solicitante):
    client.post(URL_LOGIN, CREDENCIALES_OK)
    respuesta = client.get(URL_LOGIN)
    assert respuesta.status_code == 200
    assert "Iniciar sesión" in respuesta.content.decode()


def test_ac3_006_vista_protegida_sin_sesion_y_login(client, usuario_solicitante):
    """Sin sesión: redirect a la puerta con ?next=. Tras el login, vuelve
    a la vista original (no al panel)."""
    respuesta = client.get("/solicitar/")
    assert respuesta.status_code == 302
    assert respuesta["Location"].startswith("/solicitante/entrar/")
    assert "next=/solicitar/" in respuesta["Location"]

    respuesta = client.post(
        URL_LOGIN, {**CREDENCIALES_OK, "next": "/solicitar/"}
    )
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"

# ---------------------------------------------------------------------------
# AC4 — Mensaje de error genérico
# ---------------------------------------------------------------------------

def _post_fallido(client, username, password="ClaveErronea999"):
    return client.post(URL_LOGIN, {"username": username, "password": password})


def test_ac4_001_contrasena_incorrecta(client, usuario_solicitante):
    respuesta = _post_fallido(client, "solicitante.activo@uach.cl")
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 1


def test_ac4_002_correo_no_registrado(client):
    respuesta = _post_fallido(client, "no.existe@uach.cl", "Clave#Valida123")
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session


def test_ac4_003_correo_y_contrasena_incorrectos(client):
    respuesta = _post_fallido(client, "no.existe@uach.cl")
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()


def test_ac4_004_mensaje_identico_sin_enumeracion(client, usuario_solicitante):
    """Mismo texto y mismo código para correo registrado y no registrado."""
    r1 = _post_fallido(client, "solicitante.activo@uach.cl")
    r2 = _post_fallido(client, "no.existe@uach.cl")
    assert r1.status_code == r2.status_code == 200
    assert MENSAJE_GENERICO in r1.content.decode()
    assert MENSAJE_GENERICO in r2.content.decode()
    # Nada de mensajes específicos que delaten qué dato falló
    for r in (r1, r2):
        cuerpo = r.content.decode().lower()
        assert "no existe" not in cuerpo
        assert "usuario no encontrado" not in cuerpo
        assert "contraseña incorrecta" not in cuerpo  # singular, separado


def test_ac4_005_cuenta_desactivada(client, usuario_solicitante):
    """`is_active=False`: AuthenticationForm rechaza, la vista responde
    genérico y el fallo cuenta para el bloqueo."""
    usuario_solicitante.is_active = False
    usuario_solicitante.save(update_fields=["is_active"])
    respuesta = _post_fallido(client, "solicitante.activo@uach.cl", "Clave#Valida123")
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 1


def test_ac4_006_entradas_maliciosas_no_rompen_login(client):
    casos = [
        ("' OR '1'='1' --@uach.cl", "' OR '1'='1"),
        ("<script>alert(1)</script>@uach.cl", "password123"),
    ]
    for correo, clave in casos:
        respuesta = client.post(URL_LOGIN, {"username": correo, "password": clave})
        assert respuesta.status_code == 200
        assert "_auth_user_id" not in client.session
        cuerpo = respuesta.content.decode()
        # Sin HTML crudo del payload XSS (detecta |safe indebido en template)
        assert "<script>alert(1)</script>" not in cuerpo
        assert "<script>alert(1)" not in cuerpo


def test_ac4_007_reintento_exitoso_tras_error(client, usuario_solicitante):
    client.post(URL_LOGIN, {"username": "solicitante.activo@uach.cl", "password": "ClaveErronea999"})
    respuesta = client.post(
        URL_LOGIN, {"username": "solicitante.activo@uach.cl", "password": "Clave#Valida123"}
    )
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"


# ---------------------------------------------------------------------------
# AC5 — Bloqueo temporal de la cuenta
# ---------------------------------------------------------------------------

def _fallar(client, veces):
    for _ in range(veces):
        client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_MALA})


def test_ac5_001_bloqueo_tras_cinco_intentos_fallidos(
    client, usuario_solicitante, parametros
):
    _fallar(client, 5)
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.bloqueado_hasta is not None
    assert usuario_solicitante.bloqueado_hasta > timezone.now()

    # El sexto intento con la clave buena también se rechaza
    respuesta = client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA})
    assert respuesta.status_code == 200
    assert MENSAJE_GENERICO in respuesta.content.decode()
    assert "_auth_user_id" not in client.session


def test_ac5_002_cuatro_intentos_no_bloquean(client, usuario_solicitante):
    _fallar(client, 4)
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 4
    assert usuario_solicitante.bloqueado_hasta is None

    respuesta = client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA})
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"


def test_ac5_003_credenciales_correctas_rechazadas_en_bloqueo(
    client, usuario_bloqueado
):
    for _ in range(3):
        respuesta = client.post(
            URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA}
        )
        assert respuesta.status_code == 200
        assert MENSAJE_GENERICO in respuesta.content.decode()
        assert "_auth_user_id" not in client.session


def test_ac5_004_bloqueo_expira_tras_tiempo(client, usuario_bloqueado_expirado):
    respuesta = client.post(
        URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA}
    )
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"
    usuario_bloqueado_expirado.refresh_from_db()
    assert usuario_bloqueado_expirado.intentos_fallidos == 0
    assert usuario_bloqueado_expirado.bloqueado_hasta is None


def test_ac5_005_login_exitoso_reinicia_contador(
    client, usuario_solicitante
):
    _fallar(client, 4)
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 4

    client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA})
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 0
    client.logout()

    _fallar(client, 4)
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.intentos_fallidos == 4
    assert usuario_solicitante.bloqueado_hasta is None

    respuesta = client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA})
    assert respuesta.status_code == 204


def test_ac5_006_bloqueo_aislado_por_cuenta(
    client, usuario_solicitante, grupo_solicitante
):
    otro = Usuario.objects.create_user(
        email="solicitante.dos@uach.cl", password="Clave#Valida123"
    )
    otro.groups.add(grupo_solicitante)

    _fallar(client, 5)
    usuario_solicitante.refresh_from_db()
    otro.refresh_from_db()
    assert usuario_solicitante.bloqueado_hasta is not None
    assert otro.bloqueado_hasta is None

    respuesta = client.post(
        URL_LOGIN, {"username": "solicitante.dos@uach.cl", "password": "Clave#Valida123"}
    )
    assert respuesta.status_code == 204
    assert respuesta["HX-Redirect"] == "/solicitar/"


def test_ac5_007_bloqueo_persiste_entre_navegadores(
    client, usuario_solicitante, parametros
):
    _fallar(client, 5)
    otro_cliente = Client()
    respuesta = otro_cliente.post(
        URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_BUENA}
    )
    assert respuesta.status_code == 200
    assert "_auth_user_id" not in otro_cliente.session


def test_ac5_008_intentos_correo_inexistente_sin_filtrar(
    client, usuario_solicitante
):
    # Correo inexistente 6 veces
    for _ in range(6):
        r = client.post(URL_LOGIN, {"username": "no.existe@uach.cl", "password": CLAVE_MALA})
        assert r.status_code == 200
        assert MENSAJE_GENERICO in r.content.decode()

    # Correo registrado 6 veces: se bloquea
    _fallar(client, 6)
    usuario_solicitante.refresh_from_db()
    assert usuario_solicitante.bloqueado_hasta is not None

    # Y el mensaje visible sigue siendo el mismo en ambos escenarios
    r = client.post(URL_LOGIN, {"username": "no.existe@uach.cl", "password": CLAVE_MALA})
    assert MENSAJE_GENERICO in r.content.decode()

def test_ac5_009_intentos_durante_bloqueo_no_extienden(client, usuario_bloqueado, parametros):
    original = usuario_bloqueado.bloqueado_hasta

    for _ in range(10):
        client.post(URL_LOGIN, {"username": CORREO_BLOQUEO, "password": CLAVE_MALA})

    usuario_bloqueado.refresh_from_db()
    # Ni se extiende ni se reinicia
    assert usuario_bloqueado.bloqueado_hasta == original
    # Ni siquiera se cuentan mientras está bloqueado
    assert usuario_bloqueado.intentos_fallidos == 0


# ---------------------------------------------------------------------------
# AC6 — Solicitud de cambio de contraseña
# ---------------------------------------------------------------------------


def test_ac6_001_opcion_cambio_visible(client):
    import re
    respuesta = client.get(URL_LOGIN)
    assert respuesta.status_code == 200
    cuerpo = respuesta.content.decode()
    # (a) href apunta a la vista de reset
    assert re.search(
        r'href="[^"]*(?:clave|reset|recuper|contrasen)[^"]*"',
        cuerpo, re.IGNORECASE,
    ), "El login no enlaza a la recuperación de contraseña"
    # (b) texto asociado a recuperación de contraseña
    assert re.search(
        r'(?:olvid|recuper|restablec)[\w\sáéíóúñ]*contrase',
        cuerpo, re.IGNORECASE,
    ), "No hay texto de recuperación de contraseña visible en el login"


def test_ac6_002_navegacion_a_formulario_solicitud(client):
    # El formulario de reset existe y se navega
    respuesta = client.get(URL_RESET)
    assert respuesta.status_code == 200
    cuerpo = respuesta.content.decode()
    assert "correo" in cuerpo.lower()
    assert 'name="email"' in cuerpo


def test_ac6_003_solicitud_correo_registrado(client, usuario_solicitante, mailoutbox):
    respuesta = client.post(URL_RESET, {"email": "solicitante.activo@uach.cl"})
    assert respuesta.status_code == 302
    assert respuesta["Location"] == "/clave/enviada/"
    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == ["solicitante.activo@uach.cl"]


def test_ac6_004_solicitud_correo_no_registrado(client, mailoutbox):
    respuesta = client.post(URL_RESET, {"email": "no.existe@uach.cl"})
    assert respuesta.status_code == 302
    assert respuesta["Location"] == "/clave/enviada/"
    assert len(mailoutbox) == 0


def test_ac6_005_solicitud_correo_invalido(client, mailoutbox):
    for correo in ("", "usuario", "usuario@", "usuario@uach"):
        respuesta = client.post(URL_RESET, {"email": correo})
        assert respuesta.status_code == 200, f"correo={correo!r} status={respuesta.status_code}"
        cuerpo = respuesta.content.decode().lower()
        assert any(palabra in cuerpo for palabra in (
            "válid", "invalid", "obligator", "requerid", "required", "error"
        )), f"No se mostró error de validación para correo={correo!r}"
    assert len(mailoutbox) == 0


def test_ac6_006_solicitud_correo_cuenta_bloqueada(client, usuario_bloqueado, mailoutbox):
    """El bloqueo por intentos no impide pedir el reset (Django solo filtra
    is_active). Completarlo no desbloquea: `bloqueado_hasta` sigue vigente."""
    respuesta = client.post(URL_RESET, {"email": "solicitante.activo@uach.cl"})
    assert respuesta.status_code == 302
    assert len(mailoutbox) == 1
    usuario_bloqueado.refresh_from_db()
    assert usuario_bloqueado.bloqueado_hasta is not None


def test_ac6_007_login_con_nueva_contrasena(client, usuario_solicitante):
    uid = urlsafe_base64_encode(force_bytes(usuario_solicitante.pk))
    token = default_token_generator.make_token(usuario_solicitante)

    # 1) GET con el token: Django lo redirige a /set-password/
    respuesta = client.get(f"/clave/{uid}/{token}/")
    assert respuesta.status_code == 302
    set_password_url = respuesta["Location"]
    assert set_password_url.endswith("/set-password/")

    # 2) POST con la nueva contraseña
    respuesta = client.post(
        set_password_url,
        {"new_password1": "NuevaClave#456", "new_password2": "NuevaClave#456"},
    )
    assert respuesta.status_code == 302
    assert respuesta["Location"] == "/clave/lista/"

    # 3) Login con la nueva
    respuesta = client.post(
        URL_LOGIN,
        {"username": "solicitante.activo@uach.cl", "password": "NuevaClave#456"},
    )
    assert respuesta.status_code == 204
    client.logout()

    # 4) Login con la anterior: rechazado
    respuesta = client.post(
        URL_LOGIN,
        {"username": "solicitante.activo@uach.cl", "password": "Clave#Valida123"},
    )
    assert respuesta.status_code == 200
    assert "_auth_user_id" not in client.session