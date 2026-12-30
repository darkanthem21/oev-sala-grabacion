"""US-08: Gestión de roles y usuarios."""

import re
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.contrib.auth.models import Group
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from django.utils import timezone
from django.utils.http import urlsafe_base64_decode

from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
from personas import services
from configuracion.models import Parametros
from personas.models import Rol, Sancion, Usuario
from solicitudes.models import Solicitud
from utiles_pruebas import (
    CLAVE, avisos, bloque, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, fecha_base,
    filas_de_tabla, solicitud_directa, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us08]

ULTIMO_ADMINISTRADOR = "Tiene que quedar al menos un administrador activo."
CORREO_EN_USO = "Ya hay una cuenta con ese correo."


def _admin(correo="admin@uach.cl", nombre="Ana", **extra):
    return crear_usuario(correo, roles=[Rol.ADMINISTRADOR], nombre=nombre, apellido="Admin", **extra)


def _superusuario(correo="soporte@uach.cl", roles=(Rol.ADMINISTRADOR,)):
    return crear_usuario(correo, roles=roles, nombre="Soporte", apellido="OEV", is_staff=True, is_superuser=True)


def _datos(nombre, correo, roles, areas=(), apellido="Prueba"):
    return {"accion": "guardar", "first_name": nombre, "last_name": apellido, "email": correo,
            "roles": list(roles), "areas": [a.pk for a in areas]}


def _errores_formulario(raiz):
    """Los errores del formulario de cuenta: los de cada campo y los generales."""
    return [n.texto for n in raiz.buscar(clase="error")]


def _errores_por_campo(raiz):
    """Los errores dentro de cada campo del formulario de cuenta, por el nombre del
    campo: los de cada dato en su etiqueta y los de cada grupo en su `fieldset`."""
    errores = {lb.texto.split(" ")[0]: [e.texto for e in lb.buscar("span", clase="error")]
               for lb in raiz.buscar("label", clase="campo")}
    for grupo in raiz.buscar("fieldset", clase="opciones"):
        errores[grupo.primero("legend").texto] = [e.texto for e in grupo.buscar("p", clase="error")]
    return errores


def _ingresar(client, ruta, correo, clave=CLAVE):
    return client.post(url(ruta), {"username": correo, "password": clave})


def _planilla(*filas, columnas=("correo", "nombre", "apellido", "roles", "unidades")):
    """Una planilla CSV con esas columnas y filas. Hasta `57e81d9` la columna de las
    unidades se llamaba «areas»: en esos commits se mide con ese nombre (qa-1, 8.5)."""
    from personas import carga

    if "unidades" not in carga.COLUMNAS:
        columnas = ["areas" if c == "unidades" else c for c in columnas]
    texto = "\n".join(";".join(fila) for fila in (columnas, *filas)) + "\n"
    return SimpleUploadedFile("cuentas.csv", texto.encode("utf-8"), content_type="text/csv")


def _revisar(client, planilla):
    return client.post(url("panel_usuarios_cargar"), {"accion": "revisar", "planilla": planilla})


def _confirmar(client):
    return client.post(url("panel_usuarios_cargar"), {"accion": "confirmar"}, follow=True)


def _vista_previa(respuesta):
    """El texto de cada fila de la vista previa de la carga, por su correo."""
    seccion = dom(respuesta).primero("section", aria_labelledby="vista-previa")
    filas = filas_de_tabla(seccion.primero("table")) if seccion is not None else []
    return {re.search(r"\S+@\S+", fila[1])[0]: fila[-1] for fila in filas}


def _cuentas(*correos):
    return list(Usuario.objects.filter(email__in=correos))


# ---------------------------------------------------------------------------
# AC1 — Creación de usuarios con uno o más roles
# ---------------------------------------------------------------------------

def test_ac1_001_presencia_y_semantica_del_formulario(fases):
    """[AC1-001] Presencia, semántica y accesibilidad del formulario de cuenta."""
    with fases.setup():
        # Superusuario de soporte con sesión iniciada en el cliente HTTP.
        soporte = _superusuario()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/usuarios/nueva/` y parsear el formulario.
            respuesta = client.get(url("panel_usuario_nuevo"))
            formulario = dom(respuesta).primero("form", clase="cuenta")
            etiquetas = {lb.texto.split(" ")[0]: lb for lb in formulario.buscar("label", clase="campo")}
            leyenda_roles = next((fs for fs in formulario.buscar("fieldset", clase="opciones")
                                  if fs.primero("legend").texto == "Roles"), None)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` con el título `"Nueva cuenta"`.
            assert respuesta.status_code == 200
            assert formulario.primero("h2").texto == "Nueva cuenta"
            # La etiqueta `"Nombre"` contiene el `<input name="first_name">` con atributo `required`.
            nombre = etiquetas["Nombre"].primero("input")
            assert nombre.attrs.get("name") == "first_name" and "required" in nombre.attrs
            # La etiqueta `"Correo"` contiene el `<input name="email">` con `type="email"` y atributo `required`.
            correo = etiquetas["Correo"].primero("input")
            assert correo.attrs.get("name") == "email" and correo.attrs.get("type") == "email"
            assert "required" in correo.attrs
            # El grupo `"Roles"` ofrece una casilla `name="roles"` por rol (`"Administrador"`, `"Validador"`, `"Personal de apoyo"` y `"Solicitante"`), cada una dentro de su etiqueta.
            casillas = [lb.primero("input", name="roles") for lb in leyenda_roles.buscar("label")]
            assert sorted(c.attrs["value"] for c in casillas) == ["Administrador", "Personal de apoyo", "Solicitante",
                                                              "Validador"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el superusuario creado en base de datos.
            eliminar(usuarios=[soporte])


def test_ac1_002_creacion_con_un_rol(fases):
    """[AC1-002] Creación de un usuario con un rol (Happy Path)."""
    with fases.setup():
        # Administrador (`admin@uach.cl`) con sesión iniciada y bandeja de correo vacía.
        admin = _admin()
        client = cliente(admin)
        mail.outbox.clear()

    cuenta = None
    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/usuarios/nueva/` con nombre `"Vera"`, correo `validador@uach.cl` y el rol Validador.
            respuesta = client.post(url("panel_usuario_nuevo"),
                                    _datos("Vera", "validador@uach.cl", [Rol.VALIDADOR]), follow=True)

        with fases.verificacion():
            # La respuesta final retorna `200 OK` con el aviso `"Creaste la cuenta de Vera Prueba. Le llegará un correo a validador@uach.cl para crear su contraseña."`.
            assert respuesta.status_code == 200
            assert ("Creaste la cuenta de Vera Prueba. Le llegará un correo a validador@uach.cl para crear su contraseña."
                    in avisos(dom(respuesta)))
            # La cuenta queda activa, con nombre `"Vera"` y solo el rol Validador.
            cuenta = Usuario.objects.filter(email="validador@uach.cl").first()
            assert cuenta is not None and cuenta.is_active and cuenta.first_name == "Vera"
            assert list(cuenta.groups.values_list("name", flat=True)) == [Rol.VALIDADOR]
            # Sale un correo a `validador@uach.cl` para crear la contraseña.
            assert [m.to for m in mail.outbox] == [["validador@uach.cl"]]
            # El correo trae el enlace `/clave/<uid>/<token>/` de esa cuenta, con un token válido.
            enlace = re.search(r"/clave/([^/\s]+)/([^/\s]+)/", mail.outbox[0].body)
            assert enlace is not None, "El correo no trae el enlace para crear la contraseña"
            assert urlsafe_base64_decode(enlace.group(1)).decode() == str(cuenta.pk)
            assert default_token_generator.check_token(cuenta, enlace.group(2)), "El token del enlace no es válido"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta])


def test_ac1_003_creacion_con_varios_roles(fases):
    """[AC1-003] Creación de un usuario con varios roles."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")

    cuenta = None
    try:
        with fases.ejecucion():
            # Enviar la creación de una cuenta con los roles Validador y Solicitante y el área `"Decanatura"`.
            client.post(url("panel_usuario_nuevo"),
                        _datos("Rosa", "doble@uach.cl", [Rol.VALIDADOR, Rol.SOLICITANTE], [area]))
            cuenta = Usuario.objects.get(email="doble@uach.cl")
            # Con la sesión de la cuenta nueva, realizar `GET` a `/validador/` y a `/solicitar/`.
            cliente_cuenta = cliente(cuenta)
            validador = cliente_cuenta.get(url("panel_validador"))
            solicitar = cliente_cuenta.get(url("solicitar"))

        with fases.verificacion():
            # La cuenta tiene exactamente los roles Validador y Solicitante.
            assert set(cuenta.groups.values_list("name", flat=True)) == {Rol.VALIDADOR, Rol.SOLICITANTE}
            # Ambas pantallas responden `200 OK`.
            assert validador.status_code == 200 and solicitar.status_code == 200
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_cuenta if cuenta else None)
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=[admin, cuenta], areas=[area])


def test_ac1_004_creacion_con_datos_faltantes(fases):
    """[AC1-004] Creación sin nombre, sin correo válido o sin rol."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        cuentas_antes = Usuario.objects.count()

    try:
        with fases.ejecucion():
            # Enviar la creación sin nombre, con el correo `"no-es-correo"` y sin roles, y parsear la respuesta.
            sin_datos = client.post(url("panel_usuario_nuevo"), _datos("", "no-es-correo", []))
            errores = _errores_por_campo(dom(sin_datos))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el formulario.
            assert sin_datos.status_code == 200
            # Indica cada error junto a su campo: `"Escribe el nombre."` en el nombre, `"Ese correo no es válido."` en el correo y `"Elige al menos un rol."` en los roles.
            assert errores["Nombre"] == ["Escribe el nombre."]
            assert errores["Correo"] == ["Ese correo no es válido."]
            assert errores["Roles"] == ["Elige al menos un rol."]
            # No se creó ninguna cuenta.
            assert Usuario.objects.count() == cuentas_antes
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac1_005_rol_inexistente_o_reservado(fases):
    """[AC1-005] Rol inexistente o reservado en un envío manipulado."""
    with fases.setup():
        # Administrador sin superusuario, con sesión iniciada.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Enviar la creación con el rol `"Dueño"` (inexistente).
            inexistente = client.post(url("panel_usuario_nuevo"), _datos("Rosa", "rol@uach.cl", ["Dueño"]))
            # Enviar la creación con el rol Administrador.
            reservado = client.post(url("panel_usuario_nuevo"), _datos("Rosa", "jefa@uach.cl", [Rol.ADMINISTRADOR]))

        with fases.verificacion():
            # Ambos envíos retornan `200 OK` con el formulario y, en el grupo de roles, `"Escoja una opción válida. Dueño no es una de las opciones disponibles."` y `"Escoja una opción válida. Administrador no es una de las opciones disponibles."`.
            assert inexistente.status_code == 200 and reservado.status_code == 200
            assert _errores_por_campo(dom(inexistente))["Roles"] == [
                "Escoja una opción válida. Dueño no es una de las opciones disponibles."]
            assert _errores_por_campo(dom(reservado))["Roles"] == [
                "Escoja una opción válida. Administrador no es una de las opciones disponibles."]
            # No se creó ninguna de las dos cuentas.
            assert not Usuario.objects.filter(email__in=["rol@uach.cl", "jefa@uach.cl"]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador creado en base de datos.
            eliminar(usuarios=[admin])


def test_ac1_006_gestion_restringida_al_administrador(fases):
    """[AC1-006] Gestión de cuentas restringida al administrador."""
    with fases.setup():
        # Área activa `"Decanatura"`, un cliente sin sesión y, con sesión iniciada, un solicitante, una validadora `"Vera"`, un personal de apoyo y una cuenta técnica (`is_staff` sin roles).
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR], nombre="Vera")
        apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])
        tecnica = crear_usuario("tecnica@uach.cl", roles=[], is_staff=True)
        clientes = {"anónimo": cliente(), "solicitante": cliente(solicitante), "validador": cliente(validador),
                    "apoyo": cliente(apoyo), "técnica": cliente(tecnica)}

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/usuarios/`, a `/configuracion/usuarios/nueva/` y a la cuenta de la validadora `/configuracion/usuarios/<id>/` con cada cliente.
            listados = {k: c.get(url("panel_usuarios")) for k, c in clientes.items()}
            formularios = {k: c.get(url("panel_usuario_nuevo")) for k, c in clientes.items()}
            fichas = {k: c.get(url("panel_usuario", validador.pk)) for k, c in clientes.items()}
            # Enviar con cada cliente la creación de una cuenta y la edición de la validadora con el nombre `"Intrusa"`.
            creaciones = {k: c.post(url("panel_usuario_nuevo"), _datos("Intrusa", f"intrusa{i}@uach.cl",
                                                                      [Rol.VALIDADOR]))
                          for i, (k, c) in enumerate(clientes.items())}
            ediciones = {k: c.post(url("panel_usuario", validador.pk),
                                   _datos("Intrusa", "validador@uach.cl", [Rol.VALIDADOR]))
                         for k, c in clientes.items()}

        with fases.verificacion():
            for nombre in clientes:
                # Cada petición redirige con `302` al ingreso de administración `/configuracion/entrar/`.
                for respuesta in (listados[nombre], formularios[nombre], fichas[nombre], creaciones[nombre],
                                  ediciones[nombre]):
                    assert respuesta.status_code == 302, nombre
                    assert respuesta["Location"].startswith("/configuracion/entrar/"), nombre
            # No se creó ninguna cuenta y la validadora conserva su nombre `"Vera"`.
            assert not Usuario.objects.filter(email__startswith="intrusa").exists()
            validador.refresh_from_db()
            assert validador.first_name == "Vera"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[solicitante, validador, apoyo, tecnica], areas=[area])


# ---------------------------------------------------------------------------
# AC2 — Correo único en el sistema
# ---------------------------------------------------------------------------

def test_ac2_001_correo_ya_registrado(fases):
    """[AC2-001] Correo ya registrado."""
    with fases.setup():
        # Administrador con sesión iniciada y una cuenta existente `validador@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        existente = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR], nombre="Vera")

    try:
        with fases.ejecucion():
            # Enviar la creación de otra cuenta con el correo `validador@uach.cl`.
            respuesta = client.post(url("panel_usuario_nuevo"), _datos("Otra", "validador@uach.cl", [Rol.APOYO]))
            errores = _errores_formulario(dom(respuesta))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
            assert respuesta.status_code == 200
            assert CORREO_EN_USO in errores
            # Sigue existiendo una sola cuenta con ese correo, sin cambios.
            assert Usuario.objects.filter(email="validador@uach.cl").count() == 1
            existente.refresh_from_db()
            assert existente.first_name == "Vera"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, existente])


def test_ac2_002_correo_con_mayusculas_o_espacios(fases):
    """[AC2-002] Correo repetido con otra capitalización o con espacios."""
    with fases.setup():
        # Administrador con sesión iniciada y una cuenta existente `validador@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        existente = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])

    try:
        with fases.ejecucion():
            # Enviar la creación con `"VALIDADOR@UACH.CL"` y con `"  validador@uach.cl  "`.
            mayusculas = client.post(url("panel_usuario_nuevo"), _datos("Otra", "VALIDADOR@UACH.CL", [Rol.APOYO]))
            espacios = client.post(url("panel_usuario_nuevo"), _datos("Otra", "  validador@uach.cl  ", [Rol.APOYO]))

        with fases.verificacion():
            # Ambos envíos retornan `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
            assert mayusculas.status_code == 200 and espacios.status_code == 200
            assert CORREO_EN_USO in _errores_formulario(dom(mayusculas))
            assert CORREO_EN_USO in _errores_formulario(dom(espacios))
            # Sigue existiendo una sola cuenta para esa dirección.
            assert Usuario.objects.filter(email__iexact="validador@uach.cl").count() == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, existente])


def test_ac2_003_correo_de_una_cuenta_desactivada(fases):
    """[AC2-003] Correo de una cuenta desactivada."""
    with fases.setup():
        # Administrador con sesión iniciada y una cuenta desactivada `antigua@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        desactivada = crear_usuario("antigua@uach.cl", roles=[Rol.VALIDADOR], is_active=False)

    try:
        with fases.ejecucion():
            # Enviar la creación de una cuenta con el correo `antigua@uach.cl`.
            respuesta = client.post(url("panel_usuario_nuevo"), _datos("Nueva", "antigua@uach.cl", [Rol.APOYO]))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
            assert respuesta.status_code == 200
            assert CORREO_EN_USO in _errores_formulario(dom(respuesta))
            # La cuenta desactivada sigue siendo la única con ese correo.
            assert list(Usuario.objects.filter(email="antigua@uach.cl")) == [desactivada]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, desactivada])


def test_ac2_004_creaciones_simultaneas(fases):
    """[AC2-004] Creaciones simultáneas con el mismo correo."""
    from personas.forms import UsuarioForm

    with fases.setup():
        # Administrador y formulario válido para `nueva@uach.cl` (ya pasó la revisión de correo único).
        admin = _admin()
        formulario = UsuarioForm(_datos("Nueva", "nueva@uach.cl", [Rol.VALIDADOR]), instance=Usuario())
        assert formulario.is_valid()

    primera = None
    try:
        with fases.ejecucion():
            # Registrar la cuenta `nueva@uach.cl` como lo haría el otro envío que ganó la carrera.
            primera = crear_usuario("nueva@uach.cl", roles=[Rol.VALIDADOR], nombre="Primera")
            # Guardar el formulario validado con el servicio de cuentas.
            try:
                services.guardar_usuario(formulario, admin)
                error = None
            except ValidationError as e:
                error = e

        with fases.verificacion():
            # El segundo guardado se rechaza con `"Ya hay una cuenta con ese correo."` en el correo.
            assert error is not None
            assert error.message_dict.get("email") == [CORREO_EN_USO]
            # Queda una sola cuenta con ese correo: la del primer envío.
            assert list(Usuario.objects.filter(email="nueva@uach.cl")) == [primera]
    finally:
        with fases.teardown():
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, primera])


# ---------------------------------------------------------------------------
# AC3 — Edición de usuarios
# ---------------------------------------------------------------------------

def test_ac3_001_edicion_de_nombre_correo_y_roles(fases):
    """[AC3-001] Edición de nombre, correo y roles (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro"`).
        admin = _admin()
        client = cliente(admin)
        cuenta = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Prueba")

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/usuarios/<id>/` con nombre `"Pablo"`, correo `pablo@uach.cl` y el rol Validador.
            respuesta = client.post(url("panel_usuario", cuenta.pk),
                                    _datos("Pablo", "pablo@uach.cl", [Rol.VALIDADOR]), follow=True)

        with fases.verificacion():
            # Se muestra el aviso `"Guardaste la cuenta de Pablo Prueba."`.
            assert "Guardaste la cuenta de Pablo Prueba." in avisos(dom(respuesta))
            # La cuenta queda con el nombre, el correo y el rol nuevos.
            cuenta.refresh_from_db()
            assert (cuenta.first_name, cuenta.email) == ("Pablo", "pablo@uach.cl")
            assert list(cuenta.groups.values_list("name", flat=True)) == [Rol.VALIDADOR]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta])


def test_ac3_002_edicion_con_datos_invalidos(fases):
    """[AC3-002] Edición con datos inválidos."""
    with fases.setup():
        # Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro"`).
        admin = _admin()
        client = cliente(admin)
        cuenta = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Prueba")

    try:
        with fases.ejecucion():
            # Enviar la edición sin nombre, con el correo `"no-es-correo"` y sin roles, y parsear la respuesta.
            respuesta = client.post(url("panel_usuario", cuenta.pk), _datos("", "no-es-correo", []))
            errores = _errores_por_campo(dom(respuesta))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con cada error junto a su campo: `"Escribe el nombre."` en el nombre, `"Ese correo no es válido."` en el correo y `"Elige al menos un rol."` en los roles.
            assert respuesta.status_code == 200
            assert errores["Nombre"] == ["Escribe el nombre."]
            assert errores["Correo"] == ["Ese correo no es válido."]
            assert errores["Roles"] == ["Elige al menos un rol."]
            # La cuenta conserva su nombre, su correo y su rol.
            cuenta.refresh_from_db()
            assert (cuenta.first_name, cuenta.email) == ("Pedro", "apoyo@uach.cl")
            assert list(cuenta.groups.values_list("name", flat=True)) == [Rol.APOYO]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta])


def test_ac3_003_cambio_a_un_correo_en_uso(fases):
    """[AC3-003] Cambio de correo a uno ya en uso."""
    with fases.setup():
        # Administrador con sesión iniciada y cuentas `apoyo@uach.cl` y `validador@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        cuenta = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Prueba")
        otra = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])

    try:
        with fases.ejecucion():
            # Enviar la edición de `apoyo@uach.cl` con el correo `VALIDADOR@uach.cl`.
            en_uso = client.post(url("panel_usuario", cuenta.pk), _datos("Pedro", "VALIDADOR@uach.cl", [Rol.APOYO]))
            # Enviar la edición de `apoyo@uach.cl` conservando su correo y cambiando el apellido.
            propio = client.post(url("panel_usuario", cuenta.pk),
                                 _datos("Pedro", "apoyo@uach.cl", [Rol.APOYO], apellido="Soto"))

        with fases.verificacion():
            # El correo en uso retorna `200 OK` con `"Ya hay una cuenta con ese correo."`.
            assert en_uso.status_code == 200
            assert CORREO_EN_USO in _errores_formulario(dom(en_uso))
            # Conservar el propio correo no es duplicado: redirige con `302` y guarda el apellido.
            assert propio.status_code == 302
            cuenta.refresh_from_db()
            assert (cuenta.email, cuenta.last_name) == ("apoyo@uach.cl", "Soto")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta, otra])


def test_ac3_004_cambio_de_roles_y_acceso(fases):
    """[AC3-004] Cambio de roles y acceso resultante."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        # Validador `pedro@uach.cl` con sesión iniciada en su propio cliente HTTP.
        cuenta = crear_usuario("pedro@uach.cl", roles=[Rol.VALIDADOR], nombre="Pedro", apellido="Prueba")
        cliente_cuenta = cliente(cuenta)
        # Parámetros del sistema con valores por defecto.
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` como Pedro antes del cambio.
            antes = cliente_cuenta.get(url("panel_validador"))
            # Cambiar su rol de Validador a Personal de apoyo desde el panel.
            client.post(url("panel_usuario", cuenta.pk), _datos("Pedro", "pedro@uach.cl", [Rol.APOYO]))
            # Realizar de nuevo `GET` a `/validador/` y `GET` a `/apoyo/` con la misma sesión.
            validador = cliente_cuenta.get(url("panel_validador"))
            apoyo = cliente_cuenta.get(url("panel_apoyo"))

        with fases.verificacion():
            # Antes del cambio `/validador/` responde `200 OK`.
            assert antes.status_code == 200
            # Después, `/validador/` redirige con `302` a `/validacion/entrar/`.
            assert validador.status_code == 302
            assert validador["Location"].startswith("/validacion/entrar/")
            # Y `/apoyo/` responde `200 OK`.
            assert apoyo.status_code == 200
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_cuenta)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta])


def test_ac3_005_guardado_sin_cambios(fases):
    """[AC3-005] Guardado sin cambios."""
    from personas.models import CambioUsuario

    with fases.setup():
        # Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro Prueba"`).
        admin = _admin()
        client = cliente(admin)
        cuenta = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Prueba")
        cambios_antes = CambioUsuario.objects.filter(usuario=cuenta).count()

    try:
        with fases.ejecucion():
            # Enviar la edición con los mismos datos de la cuenta.
            respuesta = client.post(url("panel_usuario", cuenta.pk),
                                    _datos("Pedro", "apoyo@uach.cl", [Rol.APOYO]), follow=True)

        with fases.verificacion():
            # Se muestra el aviso `"No había nada que cambiar."`.
            assert "No había nada que cambiar." in avisos(dom(respuesta))
            # La cuenta conserva su nombre, su correo y su rol.
            cuenta.refresh_from_db()
            assert (cuenta.first_name, cuenta.last_name, cuenta.email) == ("Pedro", "Prueba", "apoyo@uach.cl")
            assert list(cuenta.groups.values_list("name", flat=True)) == [Rol.APOYO]
            # No se agregó ningún registro de cambio para la cuenta.
            assert CambioUsuario.objects.filter(usuario=cuenta).count() == cambios_antes
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, cuenta])


# ---------------------------------------------------------------------------
# AC4 — Desactivación de cuentas sin pérdida de historial
# ---------------------------------------------------------------------------

def test_ac4_001_desactivacion_y_reactivacion(fases):
    """[AC4-001] Desactivación y reactivación de una cuenta (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante `rosa@uach.cl` (`"Rosa Prueba"`) con esa área.
        cuenta = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Prueba")

    try:
        with fases.ejecucion():
            # Enviar `accion=desactivar` a `/configuracion/usuarios/<id>/`.
            desactivar = client.post(url("panel_usuario", cuenta.pk), {"accion": "desactivar"}, follow=True)
            cuenta.refresh_from_db()
            activa_tras_desactivar = cuenta.is_active
            # Enviar `accion=reactivar` e intentar ingresar con su clave por `/solicitante/entrar/`.
            reactivar = client.post(url("panel_usuario", cuenta.pk), {"accion": "reactivar"}, follow=True)
            ingreso = _ingresar(cliente(), "login_solicitante", "rosa@uach.cl")

        with fases.verificacion():
            # Desactivar avisa `"Desactivaste la cuenta de Rosa Prueba. Ya no puede entrar; su historial se conserva."`.
            assert ("Desactivaste la cuenta de Rosa Prueba. Ya no puede entrar; su historial se conserva."
                    in avisos(dom(desactivar)))
            # La cuenta sigue existiendo, desactivada.
            assert activa_tras_desactivar is False
            # Reactivar avisa `"Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña."`.
            assert ("Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña."
                    in avisos(dom(reactivar)))
            # La cuenta reactivada conserva su rol y su área, y entra con su clave (`204` con `HX-Redirect`).
            cuenta.refresh_from_db()
            assert list(cuenta.groups.values_list("name", flat=True)) == [Rol.SOLICITANTE]
            assert list(cuenta.areas.all()) == [area]
            assert ingreso.status_code == 204 and ingreso.has_header("HX-Redirect")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=[admin, cuenta], areas=[area])


def test_ac4_002_ingreso_con_cuenta_desactivada(fases):
    """[AC4-002] Ingreso con una cuenta desactivada."""
    with fases.setup():
        # Área activa `"Decanatura"` y solicitante desactivado `rosa@uach.cl` con validador desactivado `vera@uach.cl`.
        area = crear_area("Decanatura")
        rosa = crear_usuario("rosa@uach.cl", areas=[area], is_active=False)
        vera = crear_usuario("vera@uach.cl", roles=[Rol.VALIDADOR], is_active=False)
        client = cliente()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Enviar sus credenciales correctas a `/solicitante/entrar/` y a `/validacion/entrar/`.
            solicitante = _ingresar(client, "login_solicitante", "rosa@uach.cl")
            validador = _ingresar(client, "login_validacion", "vera@uach.cl")

        with fases.verificacion():
            for respuesta in (solicitante, validador):
                # La puerta responde `200 OK` sin crear sesión.
                assert respuesta.status_code == 200
                assert "_auth_user_id" not in client.session
                # El mensaje es el genérico `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."`, sin mencionar la desactivación.
                error = dom(respuesta).primero("p", clase="error")
                assert error is not None
                assert error.texto == "Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."
                assert "desactivada" not in respuesta.content.decode("utf-8").lower()
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=[rosa, vera], areas=[area])


def test_ac4_003_perdida_del_acceso_con_sesion_abierta(fases):
    """[AC4-003] Pérdida del acceso con sesión abierta."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        cliente_admin = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante `rosa@uach.cl` con sesión abierta en su propio cliente HTTP.
        cuenta = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa")
        client = cliente(cuenta)
        # Parámetros del sistema con valores por defecto.
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` con la sesión abierta.
            antes = client.get(url("mis_solicitudes"))
            # Desactivar la cuenta desde el panel y repetir la misma petición.
            cliente_admin.post(url("panel_usuario", cuenta.pk), {"accion": "desactivar"})
            despues = client.get(url("mis_solicitudes"))

        with fases.verificacion():
            # Antes de desactivarla, la página responde `200 OK`.
            assert antes.status_code == 200
            # En la acción siguiente redirige con `302` a `/solicitante/entrar/`.
            assert despues.status_code == 302
            assert despues["Location"].startswith("/solicitante/entrar/")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_admin, client)
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=[admin, cuenta], areas=[area])


def test_ac4_004_conservacion_de_reservas_e_historial(fases):
    """[AC4-004] Conservación de reservas e historial."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante `rosa@uach.cl` con una reserva pasada: una solicitud aceptada por el administrador con fecha de hace 7 días.
        cuenta = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Prueba")
        fecha = fecha_base()
        pasada = timezone.localdate() - timedelta(days=7)
        solicitud = solicitud_directa(cuenta, area, fecha, [bloque(fecha, "08:10")])
        Solicitud.objects.filter(pk=solicitud.pk).update(
            estado_validacion=Solicitud.EstadoValidacion.ACEPTADA, fecha=pasada,
            resuelta_por=admin, resuelta_en=solicitud.creado_en,
        )
        # Una sanción de la cuenta con el motivo `"No se presentó a su reserva."`, puesta por el administrador.
        Sancion.objects.create(usuario=cuenta, motivo="No se presentó a su reserva.",
                               termino=timezone.localdate(), creada_por=admin)

    try:
        with fases.ejecucion():
            # Desactivar la cuenta desde el panel.
            client.post(url("panel_usuario", cuenta.pk), {"accion": "desactivar"})
            # Realizar `GET` al historial de validación y a las sanciones de la cuenta.
            historial = client.get(url("historial_validacion")).content.decode("utf-8")
            sanciones = client.get(url("sanciones_de", cuenta.pk))

        with fases.verificacion():
            # La reserva sigue registrada con su estado y su fecha, sin cambios.
            solicitud.refresh_from_db()
            assert solicitud.solicitante_id == cuenta.pk
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA
            assert solicitud.fecha == pasada
            # El historial de validación la sigue mostrando con el nombre de su solicitante.
            assert f"#{solicitud.pk}" in [a.texto for a in dom(historial).buscar("a")]
            assert "Rosa Prueba" in historial
            # La ficha de sanciones de la cuenta responde `200 OK` y sigue mostrando la sanción con su motivo.
            assert sanciones.status_code == 200
            textos = [p.texto for li in dom(sanciones).buscar("li", clase="sancion") for p in li.buscar("p")]
            assert "No se presentó a su reserva." in textos, "La ficha de sanciones no muestra la sanción"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la solicitud, la sanción, las cuentas y el área de prueba.
            eliminar(usuarios=[admin, cuenta], areas=[area])


def test_ac4_005_imposibilidad_de_eliminar_una_cuenta(fases):
    """[AC4-005] Imposibilidad de eliminar una cuenta."""
    with fases.setup():
        # Superusuario con sesión iniciada y cuenta de apoyo `apoyo@uach.cl`.
        soporte = _superusuario()
        client = cliente(soporte)
        cuenta = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])

    try:
        with fases.ejecucion():
            # Realizar `GET` y `POST` a `/admin/personas/usuario/<id>/delete/`.
            ver_borrado = client.get(f"/admin/personas/usuario/{cuenta.pk}/delete/")
            borrar = client.post(f"/admin/personas/usuario/{cuenta.pk}/delete/", {"post": "yes"})
            # Enviar `accion=eliminar` a `/configuracion/usuarios/<id>/`.
            desde_panel = client.post(url("panel_usuario", cuenta.pk), {"accion": "eliminar"})

        with fases.verificacion():
            # La administración de Django responde `403 Forbidden` al borrado.
            assert ver_borrado.status_code == 403 and borrar.status_code == 403
            # El panel responde `400 Bad Request`.
            assert desde_panel.status_code == 400
            # La cuenta sigue existiendo.
            assert Usuario.objects.filter(pk=cuenta.pk).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[soporte, cuenta])


@pytest.mark.vigilar_en_produccion
def test_ac4_006_reactivacion_tras_intentos_con_la_cuenta_desactivada(fases):
    """[AC4-006] Reactivación tras intentos de ingreso con la cuenta desactivada."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Solicitante desactivado `rosa@uach.cl` (`"Rosa Prueba"`) con esa área.
        cuenta = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Prueba", is_active=False)
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Cinco intentos de ingreso con su clave correcta por `/solicitante/entrar/` mientras está desactivada.
        puerta = cliente()
        for _ in range(5):
            _ingresar(puerta, "login_solicitante", "rosa@uach.cl")

    try:
        with fases.ejecucion():
            # Enviar `accion=reactivar` a `/configuracion/usuarios/<id>/` e intentar ingresar con su clave por `/solicitante/entrar/`.
            client.post(url("panel_usuario", cuenta.pk), {"accion": "reactivar"})
            ingreso = _ingresar(puerta, "login_solicitante", "rosa@uach.cl")

        with fases.verificacion():
            # La cuenta reactivada entra con su clave (`204` con `HX-Redirect`).
            assert ingreso.status_code == 204 and ingreso.has_header("HX-Redirect"), (
                "La cuenta reactivada no entra: conserva el bloqueo acumulado mientras estaba desactivada")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, puerta)
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=[admin, cuenta], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Acceso a pantallas según el rol
# ---------------------------------------------------------------------------

PUERTAS = {
    Rol.SOLICITANTE: "/solicitante/entrar/",
    Rol.VALIDADOR: "/validacion/entrar/",
    Rol.APOYO: "/apoyo/entrar/",
    Rol.ADMINISTRADOR: "/configuracion/entrar/",
}

PANTALLAS = {
    Rol.SOLICITANTE: ["solicitar", "mis_solicitudes"],
    Rol.VALIDADOR: ["panel_validador", "historial_validacion"],
    Rol.APOYO: ["panel_apoyo"],
    Rol.ADMINISTRADOR: ["panel_bloques", "panel_usuarios", "panel_reglas"],
}


def test_ac5_001_acceso_a_las_pantallas_de_cada_rol(fases):
    """[AC5-001] Acceso a las pantallas de cada rol (Happy Path)."""
    with fases.setup():
        # Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
        area = crear_area("Decanatura")
        cuentas = {
            Rol.SOLICITANTE: crear_usuario("solicitante@uach.cl", areas=[area]),
            Rol.VALIDADOR: crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR]),
            Rol.APOYO: crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO]),
            Rol.ADMINISTRADOR: _admin(),
        }
        clientes = {rol: cliente(c) for rol, c in cuentas.items()}

    try:
        with fases.ejecucion():
            # Realizar `GET` a las pantallas de su rol con cada cuenta y, con la del administrador, también al historial de validación.
            respuestas = {(rol, nombre): clientes[rol].get(url(nombre))
                          for rol, nombres in PANTALLAS.items() for nombre in nombres}
            respuestas[(Rol.ADMINISTRADOR, "historial_validacion")] = clientes[Rol.ADMINISTRADOR].get(
                url("historial_validacion"))

        with fases.verificacion():
            # Cada pantalla de su rol, y el historial de validación para el administrador, responde `200 OK`.
            for (rol, nombre), respuesta in respuestas.items():
                assert respuesta.status_code == 200, (rol, nombre)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=list(cuentas.values()), areas=[area])


def test_ac5_002_bloqueo_de_pantallas_ajenas(fases):
    """[AC5-002] Bloqueo de pantallas ajenas al rol."""
    with fases.setup():
        # Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
        area = crear_area("Decanatura")
        cuentas = {
            Rol.SOLICITANTE: crear_usuario("solicitante@uach.cl", areas=[area]),
            Rol.VALIDADOR: crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR]),
            Rol.APOYO: crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO]),
            Rol.ADMINISTRADOR: _admin(),
        }
        clientes = {rol: cliente(c) for rol, c in cuentas.items()}

    try:
        with fases.ejecucion():
            # Realizar `GET` a las pantallas de los otros roles con cada cuenta, salvo el historial de validación para el administrador, que también es suyo.
            respuestas = {(rol, otro, nombre): clientes[rol].get(url(nombre))
                          for rol in cuentas for otro, nombres in PANTALLAS.items() if otro != rol
                          for nombre in nombres
                          if not (rol == Rol.ADMINISTRADOR and nombre == "historial_validacion")}

        with fases.verificacion():
            for (rol, otro, nombre), respuesta in respuestas.items():
                # Cada pantalla ajena redirige con `302` a la puerta del rol al que pertenece (`/solicitante/entrar/`, `/validacion/entrar/`, `/apoyo/entrar/` o `/configuracion/entrar/`), sin mostrar datos.
                assert respuesta.status_code == 302, (rol, nombre)
                assert respuesta["Location"].startswith(PUERTAS[otro]), (rol, nombre, respuesta["Location"])
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar las cuentas y el área de prueba.
            eliminar(usuarios=list(cuentas.values()), areas=[area])


def test_ac5_003_usuario_con_varios_roles(fases):
    """[AC5-003] Usuario con varios roles."""
    with fases.setup():
        # Área activa `"Decanatura"` y cuenta con los roles Validador y Solicitante, con sesión iniciada.
        area = crear_area("Decanatura")
        cuenta = crear_usuario("doble@uach.cl", roles=[Rol.VALIDADOR, Rol.SOLICITANTE], areas=[area])
        client = cliente(cuenta)

    try:
        with fases.ejecucion():
            # Realizar `GET` a las pantallas de todos los roles.
            respuestas = {nombre: client.get(url(nombre)) for nombres in PANTALLAS.values() for nombre in nombres}

        with fases.verificacion():
            # Las pantallas de Validador y de Solicitante responden `200 OK`.
            for nombre in PANTALLAS[Rol.VALIDADOR] + PANTALLAS[Rol.SOLICITANTE]:
                assert respuestas[nombre].status_code == 200, nombre
            # Las de Personal de apoyo y de Administrador redirigen con `302` a `/apoyo/entrar/` y a `/configuracion/entrar/`.
            for rol in (Rol.APOYO, Rol.ADMINISTRADOR):
                for nombre in PANTALLAS[rol]:
                    assert respuestas[nombre].status_code == 302, nombre
                    assert respuestas[nombre]["Location"].startswith(PUERTAS[rol]), nombre
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta y el área de prueba.
            eliminar(usuarios=[cuenta], areas=[area])


def test_ac5_004_acciones_protegidas_por_rol(fases):
    """[AC5-004] Acciones protegidas por rol."""
    with fases.setup():
        # Área activa `"Decanatura"` y solicitante con una solicitud pendiente.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        fecha = fecha_base()
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        # Cuentas de Solicitante y de Personal de apoyo con sesión iniciada.
        apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO])
        cliente_solicitante, cliente_apoyo = cliente(solicitante), cliente(apoyo)
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`).
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Enviar la aprobación de la solicitud como solicitante y como personal de apoyo.
            aprobaciones = [c.post(url("resolver_solicitud"), {"accion": "aprobar", "solicitud": solicitud.pk})
                            for c in (cliente_solicitante, cliente_apoyo)]
            # Enviar un cambio de parámetros a `/configuracion/reglas/` como personal de apoyo.
            reglas = cliente_apoyo.post(url("panel_reglas"), {"intentos_maximos": "3"})
            # Enviar un check-out como solicitante.
            checkout = cliente_solicitante.post(url("checkout_apoyo", "codigo-falso"), {"asistio": "si"})

        with fases.verificacion():
            # Las aprobaciones redirigen con `302` a `/validacion/entrar/`, el cambio de parámetros a `/configuracion/entrar/` y el check-out a `/apoyo/entrar/`.
            for respuesta, puerta in ((aprobaciones[0], PUERTAS[Rol.VALIDADOR]), (aprobaciones[1], PUERTAS[Rol.VALIDADOR]),
                                      (reglas, PUERTAS[Rol.ADMINISTRADOR]), (checkout, PUERTAS[Rol.APOYO])):
                assert respuesta.status_code == 302, puerta
                assert respuesta["Location"].startswith(puerta), respuesta["Location"]
            # La solicitud sigue pendiente.
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            # Los parámetros siguen con `intentos_maximos=5`.
            assert Parametros.cargar().intentos_maximos == 5
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_solicitante, cliente_apoyo)
            # Eliminar la solicitud, las cuentas y el área de prueba.
            eliminar(usuarios=[solicitante, apoyo], areas=[area])


def test_ac5_005_ingreso_por_la_puerta_de_otro_rol(fases):
    """[AC5-005] Ingreso por la puerta de un rol que no se tiene."""
    with fases.setup():
        # Área activa `"Decanatura"`, solicitante `rosa@uach.cl` y un cliente sin sesión.
        area = crear_area("Decanatura")
        cuenta = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente()

    try:
        with fases.ejecucion():
            # Enviar sus credenciales correctas a `/validacion/entrar/`, `/apoyo/entrar/` y `/configuracion/entrar/`.
            respuestas = [_ingresar(client, ruta, "rosa@uach.cl")
                          for ruta in ("login_validacion", "login_apoyo", "login_gestion")]

        with fases.verificacion():
            for respuesta in respuestas:
                # Cada puerta responde `200 OK` con el mensaje genérico de credenciales y sin cabecera `HX-Redirect`.
                assert respuesta.status_code == 200
                assert not respuesta.has_header("HX-Redirect")
                assert dom(respuesta).primero("p", clase="error").texto.startswith("Correo o contraseña incorrectos.")
            # No se crea sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta y el área de prueba.
            eliminar(usuarios=[cuenta], areas=[area])


def test_ac5_006_cuenta_tecnica_sin_rol(fases):
    """[AC5-006] Cuenta técnica sin rol."""
    with fases.setup():
        # Cuenta técnica `tecnica@uach.cl` con `is_staff` y sin roles, con sesión iniciada.
        tecnica = crear_usuario("tecnica@uach.cl", roles=[], is_staff=True)
        client = cliente(tecnica)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/admin/` y a la pantalla principal de cada rol.
            administracion = client.get("/admin/")
            pantallas = {rol: client.get(url(nombres[0])) for rol, nombres in PANTALLAS.items()}

        with fases.verificacion():
            # La administración de Django responde `200 OK`.
            assert administracion.status_code == 200
            # Ninguna pantalla de rol la deja pasar: cada una redirige con `302` a la puerta de su rol.
            for rol, respuesta in pantallas.items():
                assert respuesta.status_code == 302, rol
                assert respuesta["Location"].startswith(PUERTAS[rol]), rol
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la cuenta técnica.
            eliminar(usuarios=[tecnica])


def test_ac5_007_puerta_y_raiz_con_varios_roles(fases):
    """[AC5-007] Puerta de ingreso y raíz de una cuenta con varios roles."""
    with fases.setup():
        # Área activa `"Decanatura"` y cuenta con los roles Validador y Solicitante, sin sesión.
        area = crear_area("Decanatura")
        cuenta = crear_usuario("doble@uach.cl", roles=[Rol.VALIDADOR, Rol.SOLICITANTE], areas=[area])
        por_validacion, por_solicitante = cliente(), cliente()

    try:
        with fases.ejecucion():
            # Ingresar por `/validacion/entrar/` y realizar `GET` a `/`.
            ingreso_validacion = _ingresar(por_validacion, "login_validacion", "doble@uach.cl")
            raiz_validacion = por_validacion.get("/")
            # Con otro cliente HTTP, ingresar por `/solicitante/entrar/` y realizar `GET` a `/`.
            ingreso_solicitante = _ingresar(por_solicitante, "login_solicitante", "doble@uach.cl")
            raiz_solicitante = por_solicitante.get("/")

        with fases.verificacion():
            # El ingreso por `/validacion/entrar/` retorna `204` con `HX-Redirect: /validador/`.
            assert (ingreso_validacion.status_code, ingreso_validacion.get("HX-Redirect")) == (204, "/validador/")
            # El ingreso por `/solicitante/entrar/` retorna `204` con `HX-Redirect: /solicitar/`.
            assert (ingreso_solicitante.status_code, ingreso_solicitante.get("HX-Redirect")) == (204, "/solicitar/")
            # En los dos clientes, `GET` a `/` redirige con `302` a `/validador/`.
            for raiz in (raiz_validacion, raiz_solicitante):
                assert (raiz.status_code, raiz["Location"]) == (302, "/validador/")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(por_validacion, por_solicitante)
            # Eliminar la cuenta y el área de prueba.
            eliminar(usuarios=[cuenta], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Al menos un administrador activo
# ---------------------------------------------------------------------------

def test_ac6_001_desactivacion_del_ultimo_administrador(fases):
    """[AC6-001] Desactivación del último administrador."""
    with fases.setup():
        # Único administrador activo `admin@uach.cl` y superusuario de soporte sin el rol.
        admin = _admin()
        soporte = _superusuario(roles=())

    try:
        with fases.ejecucion():
            # Desactivar al administrador con el servicio de cuentas, a nombre del superusuario.
            try:
                with transaction.atomic():
                    services.cambiar_estado_de_cuenta(admin, False, soporte)
                error_servicio = None
            except ValidationError as error:
                error_servicio = error
            # Desactivarlo guardando la cuenta directamente, como lo haría la administración de Django.
            try:
                with transaction.atomic():
                    admin.is_active = False
                    admin.save()
                error_directo = None
            except ValidationError as error:
                error_directo = error

        with fases.verificacion():
            # Ambos caminos se rechazan con `"Tiene que quedar al menos un administrador activo."`.
            assert error_servicio is not None and error_servicio.messages == [ULTIMO_ADMINISTRADOR]
            assert error_directo is not None and error_directo.messages == [ULTIMO_ADMINISTRADOR]
            # El administrador sigue activo.
            admin.refresh_from_db()
            assert admin.is_active is True
    finally:
        with fases.teardown():
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, soporte])


@pytest.mark.vigilar_en_produccion
def test_ac6_002_retiro_del_rol_al_ultimo_administrador(fases):
    """[AC6-002] Retiro del rol al último administrador."""
    with fases.setup():
        # Único administrador activo `admin@uach.cl` y el grupo Administrador.
        admin = _admin()
        grupo = Group.objects.get(name=Rol.ADMINISTRADOR)
        # Superusuario de soporte sin el rol, con sesión iniciada en la administración de Django.
        soporte = _superusuario(roles=())
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            errores = []
            # Quitarle el grupo desde la cuenta, vaciar sus grupos y sacarlo desde el grupo, como la administración de Django.
            for quitar in (lambda: admin.groups.remove(grupo), lambda: admin.groups.clear(),
                           lambda: grupo.user_set.remove(admin)):
                try:
                    with transaction.atomic():
                        quitar()
                    errores.append(None)
                except ValidationError as error:
                    errores.append(error.messages)
            # Como superusuario, renombrar el grupo a `"Jefatura"` por `/admin/auth/group/<id>/change/`.
            client.post(f"/admin/auth/group/{grupo.pk}/change/", {"name": "Jefatura", "permissions": []})
            nombre_tras_renombrar = Group.objects.filter(pk=grupo.pk).values_list("name", flat=True).first()
            # Borrar el grupo por `/admin/auth/group/<id>/delete/`.
            client.post(f"/admin/auth/group/{grupo.pk}/delete/", {"post": "yes"})

        with fases.verificacion():
            # Los tres caminos se rechazan con `"Tiene que quedar al menos un administrador activo."`.
            assert errores == [[ULTIMO_ADMINISTRADOR]] * 3
            # El grupo no se pudo renombrar ni borrar: sigue existiendo como `"Administrador"`.
            assert nombre_tras_renombrar == "Administrador", "Se pudo renombrar el grupo Administrador"
            assert Group.objects.filter(pk=grupo.pk, name="Administrador").exists(), "Se pudo borrar el grupo Administrador"
            # La cuenta conserva el rol de administrador.
            assert admin.tiene_rol(Rol.ADMINISTRADOR)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Devolver al grupo su nombre `"Administrador"`, o crearlo de nuevo si se borró.
            if not Group.objects.filter(pk=grupo.pk).update(name=Rol.ADMINISTRADOR):
                Group.objects.create(pk=grupo.pk, name=Rol.ADMINISTRADOR)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, soporte])


def test_ac6_003_desactivacion_con_otro_administrador(fases):
    """[AC6-003] Desactivación de un administrador cuando queda otro activo."""
    with fases.setup():
        # Administrador `admin2@uach.cl` (`"Berta Admin"`) y superusuario administrador con sesión iniciada.
        segundo = _admin("admin2@uach.cl", nombre="Berta")
        soporte = _superusuario()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Enviar `accion=desactivar` para `admin2@uach.cl` desde el panel.
            respuesta = client.post(url("panel_usuario", segundo.pk), {"accion": "desactivar"}, follow=True)

        with fases.verificacion():
            # Se muestra el aviso `"Desactivaste la cuenta de Berta Admin. Ya no puede entrar; su historial se conserva."`.
            assert ("Desactivaste la cuenta de Berta Admin. Ya no puede entrar; su historial se conserva."
                    in avisos(dom(respuesta)))
            # `admin2@uach.cl` queda desactivado y el superusuario sigue activo como administrador.
            segundo.refresh_from_db()
            assert segundo.is_active is False
            assert Usuario.objects.get(pk=soporte.pk).es_administrador
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[segundo, soporte])


def test_ac6_004_bajas_simultaneas_de_administradores(fases):
    """[AC6-004] Bajas simultáneas de administradores."""
    with fases.setup():
        # Únicos administradores activos: los superusuarios `soporte@uach.cl` y `soporte2@uach.cl`.
        uno = _superusuario()
        dos = _superusuario("soporte2@uach.cl")

    try:
        with fases.ejecucion():
            # `soporte@uach.cl` desactiva a `soporte2@uach.cl` con el servicio de cuentas.
            primera = services.cambiar_estado_de_cuenta(dos, False, uno)
            # `soporte2@uach.cl`, con la vista que tenía antes, desactiva a `soporte@uach.cl`.
            try:
                with transaction.atomic():
                    services.cambiar_estado_de_cuenta(uno, False, dos)
                error = None
            except ValidationError as e:
                error = e

        with fases.verificacion():
            # La primera baja se aplica.
            assert primera is True
            # La segunda se rechaza con `"Tiene que quedar al menos un administrador activo."`.
            assert error is not None and error.messages == [ULTIMO_ADMINISTRADOR]
            # Queda exactamente un administrador activo.
            activos = list(Usuario.objects.filter(is_active=True, groups__name=Rol.ADMINISTRADOR))
            assert activos == [uno]
    finally:
        with fases.teardown():
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[uno, dos])


def test_ac6_005_autodesactivacion_y_retiro_del_propio_rol(fases):
    """[AC6-005] Autodesactivación y retiro del propio rol."""
    with fases.setup():
        # Superusuario con el rol de administrador (`soporte@uach.cl`) y otro administrador activo, con sesión iniciada.
        soporte = _superusuario()
        otro = _admin()
        client = cliente(soporte)

    try:
        with fases.ejecucion():
            # Enviar `accion=desactivar` para su propia cuenta.
            desactivar = client.post(url("panel_usuario", soporte.pk), {"accion": "desactivar"}, follow=True)
            # Enviar la edición de su propia cuenta sin el rol Administrador.
            quitar_rol = client.post(url("panel_usuario", soporte.pk),
                                     _datos("Soporte", "soporte@uach.cl", [Rol.VALIDADOR], apellido="OEV"))

        with fases.verificacion():
            # Desactivarse avisa `"No puedes desactivar tu propia cuenta."`.
            assert "No puedes desactivar tu propia cuenta." in avisos(dom(desactivar))
            # Quitarse el rol retorna `200 OK` con `"No puedes quitarte a ti mismo el rol de administrador."`.
            assert quitar_rol.status_code == 200
            assert "No puedes quitarte a ti mismo el rol de administrador." in _errores_formulario(dom(quitar_rol))
            # La cuenta sigue activa y con el rol de administrador.
            soporte.refresh_from_db()
            assert soporte.is_active and soporte.tiene_rol(Rol.ADMINISTRADOR)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[soporte, otro])


def test_ac6_006_asignacion_del_rol_de_administrador(fases):
    """[AC6-006] Asignación y retiro del rol de administrador."""
    with fases.setup():
        # Administrador sin superusuario (`admin@uach.cl`), otro administrador (`admin2@uach.cl`) y un superusuario, cada uno con su sesión.
        admin = _admin()
        segundo = _admin("admin2@uach.cl", nombre="Berta")
        soporte = _superusuario()
        cliente_admin, cliente_soporte = cliente(admin), cliente(soporte)

    nueva = None
    try:
        with fases.ejecucion():
            # Como `admin@uach.cl`, leer las casillas de rol del formulario de cuenta nueva.
            roles_ofrecidos = [c.attrs["value"] for c in
                               dom(cliente_admin.get(url("panel_usuario_nuevo"))).buscar("input", name="roles")]
            # Como `admin@uach.cl`, enviar la edición de la cuenta de `admin2@uach.cl`.
            ajena = cliente_admin.post(url("panel_usuario", segundo.pk),
                                       _datos("Berta", "otra@uach.cl", [Rol.VALIDADOR], apellido="Admin"))
            # Como `admin@uach.cl`, enviar `accion=desactivar` para `admin2@uach.cl`.
            desactivar_ajena = cliente_admin.post(url("panel_usuario", segundo.pk), {"accion": "desactivar"},
                                                  follow=True)
            # Como superusuario, crear la cuenta `jefa@uach.cl` con el rol Administrador.
            cliente_soporte.post(url("panel_usuario_nuevo"), _datos("Jefa", "jefa@uach.cl", [Rol.ADMINISTRADOR]))
            # Como superusuario, enviar la edición de `admin2@uach.cl` con solo el rol Validador.
            retiro = cliente_soporte.post(url("panel_usuario", segundo.pk),
                                          _datos("Berta", "admin2@uach.cl", [Rol.VALIDADOR], apellido="Admin"),
                                          follow=True)

        with fases.verificacion():
            # Al administrador que no es superusuario no se le ofrece el rol Administrador.
            assert Rol.ADMINISTRADOR not in roles_ofrecidos
            # La cuenta de otro administrador no cambia y el formulario lo explica con `"Solo el superusuario cambia la cuenta de otro administrador."`.
            assert ajena.status_code == 200
            assert "Solo el superusuario cambia la cuenta de otro administrador." in _errores_formulario(dom(ajena))
            # Desactivar a otro administrador también se rechaza con el aviso `"Solo el superusuario cambia la cuenta de otro administrador."`.
            assert "Solo el superusuario cambia la cuenta de otro administrador." in avisos(dom(desactivar_ajena))
            # El superusuario sí crea una cuenta con el rol Administrador.
            nueva = Usuario.objects.filter(email="jefa@uach.cl").first()
            assert nueva is not None and nueva.tiene_rol(Rol.ADMINISTRADOR)
            # El superusuario sí le quita el rol: avisa `"Guardaste la cuenta de Berta Admin."` y `admin2@uach.cl` sigue activo, con su correo y solo con el rol Validador.
            assert "Guardaste la cuenta de Berta Admin." in avisos(dom(retiro))
            segundo.refresh_from_db()
            assert segundo.is_active and segundo.email == "admin2@uach.cl"
            assert list(segundo.groups.values_list("name", flat=True)) == [Rol.VALIDADOR]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_admin, cliente_soporte)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, segundo, soporte, nueva])


# ---------------------------------------------------------------------------
# AC8 — Carga de cuentas en lote desde una planilla
# ---------------------------------------------------------------------------

def test_ac8_001_carga_revisada_y_confirmada(fases):
    """[AC8-001] Carga de una planilla con una cuenta nueva y una existente (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada, unidad activa `"Decanatura"` y la cuenta existente de la validadora `vera@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        vera = crear_usuario("vera@uach.cl", roles=[Rol.VALIDADOR], nombre="Vera", apellido="Prueba")
        # Planilla con la cuenta nueva `nico@uach.cl`, solicitante de `"Decanatura"`, y el rol Personal de apoyo para `vera@uach.cl`.
        planilla = _planilla(("nico@uach.cl", "Nico", "Prueba", "Solicitante", "Decanatura"),
                             ("vera@uach.cl", "", "", "Personal de apoyo", ""))

    try:
        with fases.ejecucion():
            # Subir la planilla a `/configuracion/usuarios/cargar/` con `accion=revisar`.
            revision = _revisar(client, planilla)
            guardadas_al_revisar = len(_cuentas("nico@uach.cl"))
            # Confirmar la carga con `accion=confirmar`.
            confirmacion = _confirmar(client)

        with fases.verificacion():
            # La vista previa dice `"Se crea"` en la fila de `nico@uach.cl` y `"Se le suma"` en la de `vera@uach.cl`.
            assert revision.status_code == 200
            previa = _vista_previa(revision)
            assert previa["nico@uach.cl"].startswith("Se crea") and previa["vera@uach.cl"].startswith("Se le suma")
            # Al revisar todavía no se crea ninguna cuenta.
            assert guardadas_al_revisar == 0
            # Al confirmar se muestra el aviso `"Creaste 1 cuenta y actualizaste 1."`.
            assert "Creaste 1 cuenta y actualizaste 1." in avisos(dom(confirmacion))
            # `nico@uach.cl` queda activo, con el nombre `"Nico"`, solo el rol Solicitante y la unidad `"Decanatura"`.
            nico = Usuario.objects.get(email="nico@uach.cl")
            assert nico.is_active and nico.first_name == "Nico"
            assert list(nico.groups.values_list("name", flat=True)) == [Rol.SOLICITANTE]
            assert list(nico.areas.all()) == [area]
            # `vera@uach.cl` queda con los roles Validador y Personal de apoyo.
            assert set(vera.groups.values_list("name", flat=True)) == {Rol.VALIDADOR, Rol.APOYO}
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y la unidad creadas en base de datos.
            eliminar(usuarios=[admin, vera, *_cuentas("nico@uach.cl")], areas=[area])


def test_ac8_002_planilla_con_filas_con_errores(fases):
    """[AC8-002] Planilla con filas con errores."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        # Planilla con una fila válida (`nico@uach.cl`), una sin nombre (`sin.nombre@uach.cl`) y una con un rol que no existe (`rol.malo@uach.cl`).
        planilla = _planilla(("nico@uach.cl", "Nico", "Prueba", "Validador", ""),
                             ("sin.nombre@uach.cl", "", "Prueba", "Validador", ""),
                             ("rol.malo@uach.cl", "Rita", "Prueba", "Dueño", ""))

    correos = ("nico@uach.cl", "sin.nombre@uach.cl", "rol.malo@uach.cl")
    try:
        with fases.ejecucion():
            # Subir la planilla con `accion=revisar`.
            revision = _revisar(client, planilla)
            # Enviar `accion=confirmar` directamente, sin el botón.
            confirmacion = _confirmar(client)

        with fases.verificacion():
            # La fila sin nombre muestra `"Falta el nombre."` y la del rol inexistente, `"No existe el rol «Dueño»."`.
            previa = _vista_previa(revision)
            assert "Falta el nombre." in previa["sin.nombre@uach.cl"]
            assert "No existe el rol «Dueño»." in previa["rol.malo@uach.cl"]
            # La página dice `"2 filas con errores. Corrige la planilla y vuelve a subirla: no se guardó nada."` y no ofrece el botón para confirmar.
            pagina = dom(revision)
            assert "2 filas con errores. Corrige la planilla y vuelve a subirla: no se guardó nada." in pagina.texto
            assert not pagina.buscar("button", value="confirmar")
            # La confirmación directa se rechaza con el aviso `"Vuelve a subir la planilla: la vista previa ya no está."`.
            assert "Vuelve a subir la planilla: la vista previa ya no está." in avisos(dom(confirmacion))
            # No se crea ninguna cuenta, tampoco la de la fila válida.
            assert _cuentas(*correos) == []
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, *_cuentas(*correos)])


def test_ac8_003_archivo_que_no_se_puede_leer(fases):
    """[AC8-003] Archivo ausente, sin una columna o sin filas."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        # Una planilla sin la columna `roles` y otra que solo tiene la cabecera.
        sin_columna = _planilla(("nico@uach.cl", "Nico", "Prueba", ""),
                                columnas=("correo", "nombre", "apellido", "unidades"))
        sin_filas = _planilla()

    try:
        with fases.ejecucion():
            # Enviar `accion=revisar` sin archivo, con la planilla sin la columna y con la planilla sin filas.
            sin_archivo = client.post(url("panel_usuarios_cargar"), {"accion": "revisar"})
            respuestas = [sin_archivo, _revisar(client, sin_columna), _revisar(client, sin_filas)]

        with fases.verificacion():
            errores = [" ".join(_errores_formulario(dom(r))) for r in respuestas]
            # Sin archivo se muestra `"Elige el archivo de la planilla."`.
            assert errores[0] == "Elige el archivo de la planilla."
            # Sin la columna, un error que empieza con `"Faltan columnas: roles."`.
            assert errores[1].startswith("Faltan columnas: roles.")
            # Sin filas, `"La planilla no tiene filas con cuentas."`.
            assert errores[2] == "La planilla no tiene filas con cuentas."
            # Ninguna respuesta muestra la vista previa ni crea cuentas.
            assert [_vista_previa(r) for r in respuestas] == [{}, {}, {}]
            assert _cuentas("nico@uach.cl") == []
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, *_cuentas("nico@uach.cl")])


def test_ac8_004_carga_restringida_al_administrador(fases):
    """[AC8-004] Carga restringida al administrador."""
    with fases.setup():
        # Un cliente sin sesión y, con sesión iniciada, un validador y una cuenta técnica (`is_staff` sin roles).
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        tecnica = crear_usuario("tecnica@uach.cl", roles=[], is_staff=True)
        clientes = {"anónimo": cliente(), "validador": cliente(validador), "técnica": cliente(tecnica)}

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/usuarios/cargar/` con cada cliente.
            paginas = {k: c.get(url("panel_usuarios_cargar")) for k, c in clientes.items()}
            # Subir con cada cliente una planilla con la cuenta `intrusa@uach.cl` y enviar la confirmación.
            revisiones = {k: _revisar(c, _planilla(("intrusa@uach.cl", "Intrusa", "Prueba", "Validador", "")))
                          for k, c in clientes.items()}
            confirmaciones = {k: c.post(url("panel_usuarios_cargar"), {"accion": "confirmar"})
                              for k, c in clientes.items()}

        with fases.verificacion():
            # Cada petición redirige con `302` al ingreso de administración `/configuracion/entrar/`.
            for nombre in clientes:
                for respuesta in (paginas[nombre], revisiones[nombre], confirmaciones[nombre]):
                    assert respuesta.status_code == 302, nombre
                    assert respuesta["Location"].startswith("/configuracion/entrar/"), nombre
            # No se crea la cuenta `intrusa@uach.cl`.
            assert _cuentas("intrusa@uach.cl") == []
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[validador, tecnica, *_cuentas("intrusa@uach.cl")])


def test_ac8_005_rol_de_administrador_en_la_planilla(fases):
    """[AC8-005] Rol de administrador y cuenta de otro administrador en la planilla."""
    with fases.setup():
        # Administrador sin superusuario (`admin@uach.cl`) con sesión iniciada y otro administrador (`admin2@uach.cl`).
        admin = _admin()
        client = cliente(admin)
        segundo = _admin("admin2@uach.cl", nombre="Berta")
        # Planilla con la cuenta nueva `jefa@uach.cl` con el rol Administrador y el rol Validador para `admin2@uach.cl`.
        planilla = _planilla(("jefa@uach.cl", "Jefa", "Prueba", "Administrador", ""),
                             ("admin2@uach.cl", "", "", "Validador", ""))

    try:
        with fases.ejecucion():
            # Subir la planilla con `accion=revisar` y enviar `accion=confirmar`.
            revision = _revisar(client, planilla)
            _confirmar(client)

        with fases.verificacion():
            # La fila de `jefa@uach.cl` muestra `"Solo el superusuario da el rol de administrador."`.
            previa = _vista_previa(revision)
            assert "Solo el superusuario da el rol de administrador." in previa["jefa@uach.cl"]
            # La fila de `admin2@uach.cl` muestra `"Es la cuenta de otro administrador: solo el superusuario la cambia."`.
            assert "Es la cuenta de otro administrador: solo el superusuario la cambia." in previa["admin2@uach.cl"]
            # No se crea `jefa@uach.cl` y `admin2@uach.cl` sigue solo con el rol Administrador.
            assert _cuentas("jefa@uach.cl") == []
            assert list(segundo.groups.values_list("name", flat=True)) == [Rol.ADMINISTRADOR]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, segundo, *_cuentas("jefa@uach.cl")])


def test_ac8_006_cambio_entre_la_revision_y_la_confirmacion(fases):
    """[AC8-006] Cambio en el sistema entre la revisión y la confirmación."""
    with fases.setup():
        # Administrador con sesión iniciada y unidad activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        # Planilla con el validador `nico@uach.cl` y la solicitante de `"Decanatura"` `rosa@uach.cl`, ya revisada sin errores.
        revision = _revisar(client, _planilla(("nico@uach.cl", "Nico", "Prueba", "Validador", ""),
                                              ("rosa@uach.cl", "Rosa", "Prueba", "Solicitante", "Decanatura")))
        assert dom(revision).buscar("button", value="confirmar"), "La preparación no llegó a la confirmación"
        # La unidad `"Decanatura"` se desactiva después de la revisión.
        area.activa = False
        area.save()

    try:
        with fases.ejecucion():
            # Enviar `accion=confirmar`.
            confirmacion = _confirmar(client)

        with fases.verificacion():
            # Se muestra el aviso `"La planilla tiene filas con errores. Corrígela y vuelve a subirla."`.
            assert "La planilla tiene filas con errores. Corrígela y vuelve a subirla." in avisos(dom(confirmacion))
            # No se crea ninguna de las dos cuentas.
            assert _cuentas("nico@uach.cl", "rosa@uach.cl") == []
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y la unidad creadas en base de datos.
            eliminar(usuarios=[admin, *_cuentas("nico@uach.cl", "rosa@uach.cl")], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac8_007_cargas_simultaneas_de_la_misma_cuenta(fases):
    """[AC8-007] Cargas simultáneas de la misma cuenta."""
    from personas import carga
    from personas.views import SESION_CARGA

    with fases.setup():
        # Administrador con sesión iniciada; su cliente HTTP entrega un error interno como respuesta `500`.
        admin = _admin()
        client = cliente(admin)
        client.raise_request_exception = False
        # Planilla con la cuenta nueva `nico@uach.cl`, ya revisada sin errores.
        revision = _revisar(client, _planilla(("nico@uach.cl", "Nico", "Prueba", "Validador", "")))
        assert dom(revision).buscar("button", value="confirmar"), "La preparación no llegó a la confirmación"
        # Resultado de la revisión que hace la confirmación, tomado antes de que exista la cuenta.
        filas = carga.revisar(client.session[SESION_CARGA], admin)

    primera = None
    try:
        with fases.ejecucion():
            # Registrar la cuenta `nico@uach.cl` como lo haría la otra carga que ganó la carrera.
            primera = crear_usuario("nico@uach.cl", roles=[Rol.VALIDADOR], nombre="Primera")
            # Enviar `accion=confirmar`, con su revisión hecha antes de ese registro.
            with patch("personas.carga.revisar", return_value=filas):
                confirmacion = _confirmar(client)

        with fases.verificacion():
            # La respuesta no es `500`.
            assert confirmacion.status_code != 500, "La segunda carga de la misma cuenta responde 500"
            # Se muestra un aviso, y no es el de cuenta creada.
            textos = avisos(dom(confirmacion))
            assert textos and not any("Creaste" in texto for texto in textos)
            # Queda una sola cuenta con ese correo: la de la otra carga.
            assert _cuentas("nico@uach.cl") == [primera]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, *_cuentas("nico@uach.cl")])


# ---------------------------------------------------------------------------
# AC9 — Cuentas nuevas y existentes de la planilla
# ---------------------------------------------------------------------------

def test_ac9_001_correo_a_las_cuentas_nuevas(fases):
    """[AC9-001] Correo para crear la contraseña a cada cuenta nueva."""
    with fases.setup():
        # Administrador con sesión iniciada y la cuenta existente de la validadora `vera@uach.cl`.
        admin = _admin()
        client = cliente(admin)
        vera = crear_usuario("vera@uach.cl", roles=[Rol.VALIDADOR], nombre="Vera", apellido="Prueba")
        # Planilla con las cuentas nuevas `nico@uach.cl` y `rosa@uach.cl` y un rol más para `vera@uach.cl`, ya revisada, y bandeja de correo vacía.
        _revisar(client, _planilla(("nico@uach.cl", "Nico", "Prueba", "Validador", ""),
                                   ("rosa@uach.cl", "Rosa", "Prueba", "Personal de apoyo", ""),
                                   ("vera@uach.cl", "", "", "Personal de apoyo", "")))
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Enviar `accion=confirmar`.
            _confirmar(client)

        with fases.verificacion():
            # Sale un correo a cada cuenta nueva y ninguno a `vera@uach.cl`.
            assert sorted(m.to for m in mail.outbox) == [["nico@uach.cl"], ["rosa@uach.cl"]]
            # Cada correo trae el enlace para crear la contraseña de su propia cuenta.
            for mensaje in mail.outbox:
                cuenta = Usuario.objects.get(email=mensaje.to[0])
                enlace = re.search(r"/clave/([^/\s]+)/([^/\s]+)/", mensaje.body)
                assert enlace is not None, "El correo no trae el enlace para crear la contraseña"
                assert urlsafe_base64_decode(enlace.group(1)).decode() == str(cuenta.pk)
                assert default_token_generator.check_token(cuenta, enlace.group(2)), "El token del enlace no es válido"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas creadas en base de datos.
            eliminar(usuarios=[admin, vera, *_cuentas("nico@uach.cl", "rosa@uach.cl")])


def test_ac9_002_cuenta_existente_solo_suma(fases):
    """[AC9-002] Cuenta existente: solo suma roles y unidades."""
    with fases.setup():
        # Administrador con sesión iniciada y unidades activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = cliente(admin)
        decanatura, continua = crear_area("Decanatura"), crear_area("Educación Continua")
        # `rosa@uach.cl`, solicitante de `"Decanatura"` y validadora, y `luis@uach.cl`, solo validador.
        rosa = crear_usuario("rosa@uach.cl", roles=[Rol.SOLICITANTE, Rol.VALIDADOR], areas=[decanatura],
                             nombre="Rosa", apellido="Prueba")
        luis = crear_usuario("luis@uach.cl", roles=[Rol.VALIDADOR], nombre="Luis", apellido="Prueba")
        # Planilla con otro nombre (`"Otra"`), el rol Personal de apoyo y la unidad `"Educación Continua"` para `rosa@uach.cl`, y lo que `luis@uach.cl` ya tiene.
        planilla = _planilla(("rosa@uach.cl", "Otra", "Persona", "Personal de apoyo", "Educación Continua"),
                             ("luis@uach.cl", "Luis", "Prueba", "Validador", ""))

    try:
        with fases.ejecucion():
            # Subir la planilla con `accion=revisar` y enviar `accion=confirmar`.
            revision = _revisar(client, planilla)
            _confirmar(client)

        with fases.verificacion():
            # `rosa@uach.cl` conserva sus dos roles y suma Personal de apoyo.
            rosa.refresh_from_db()
            assert set(rosa.groups.values_list("name", flat=True)) == {Rol.SOLICITANTE, Rol.VALIDADOR, Rol.APOYO}
            # Conserva `"Decanatura"` y suma `"Educación Continua"`.
            assert set(rosa.areas.all()) == {decanatura, continua}
            # Su nombre sigue siendo `"Rosa Prueba"`.
            assert (rosa.first_name, rosa.last_name) == ("Rosa", "Prueba")
            # La fila de `luis@uach.cl` dice `"Sin cambios: ya tiene todo"` y su cuenta sigue solo con el rol Validador.
            assert _vista_previa(revision)["luis@uach.cl"] == "Sin cambios: ya tiene todo"
            assert list(luis.groups.values_list("name", flat=True)) == [Rol.VALIDADOR]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y las unidades creadas en base de datos.
            eliminar(usuarios=[admin, rosa, luis], areas=[decanatura, continua])


@pytest.mark.django_db(transaction=True)
def test_ac9_003_carga_planilla_de_120_cuentas(fases, servidor):
    """[AC9-003] Planilla de 120 cuentas confirmada de una vez."""
    with fases.setup():
        # Administrador con sesión iniciada en un cliente HTTP del servidor simulado y unidades activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = servidor.cliente(admin)
        unidades = [crear_area("Decanatura"), crear_area("Educación Continua")]
        # 20 validadores que ya existen (`antigua01@uach.cl` a `antigua20@uach.cl`), con nombre `"Antigua 01"` a `"Antigua 20"`.
        antiguas = [crear_usuario(f"antigua{n:02d}@uach.cl", roles=[Rol.VALIDADOR], nombre=f"Antigua {n:02d}",
                                  apellido="Prueba") for n in range(1, 21)]
        # Planilla de 120 filas: 100 solicitantes nuevos (`docente001@uach.cl` a `docente100@uach.cl`), 50 de cada unidad, y otro nombre (`"Otra"`) y el rol Personal de apoyo para las 20 cuentas que ya existen.
        nuevas = {f"docente{n:03d}@uach.cl": (f"Docente {n:03d}", ("Decanatura", "Educación Continua")[n % 2])
                  for n in range(1, 101)}
        planilla = _planilla(
            *[(correo, nombre, "Prueba", "Solicitante", unidad) for correo, (nombre, unidad) in nuevas.items()],
            *[(u.email, "Otra", "Persona", "Personal de apoyo", "") for u in antiguas])
        # Planilla ya revisada, sin errores, y bandeja de correo vacía.
        revision = _revisar(client, planilla)
        assert dom(revision).buscar("button", value="confirmar"), "La preparación no llegó a la confirmación"
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Enviar `accion=confirmar`.
            carga, = servidor.atender([lambda: _confirmar(client)])

        with fases.verificacion():
            # La carga termina con `200 OK`, sin fallar ni responder `500`.
            assert carga.estado == 200, f"La confirmación de 120 filas terminó así: {carga}"
            # Se crean las 100 cuentas nuevas, cada una activa, con su nombre, solo el rol Solicitante y su unidad.
            cuentas = {u.email: u for u in _cuentas(*nuevas)}
            creadas = {correo: (u.is_active, u.first_name, list(u.groups.values_list("name", flat=True)),
                                list(u.areas.values_list("nombre", flat=True))) for correo, u in cuentas.items()}
            malas = [(correo, creadas.get(correo)) for correo, (nombre, unidad) in nuevas.items()
                     if creadas.get(correo) != (True, nombre, ["Solicitante"], [unidad])]
            assert not malas, f"{len(malas)} de 100 cuentas nuevas faltan o tienen otros datos: {malas[:3]}"
            # Las 20 cuentas que ya existían conservan su nombre y el rol Validador, y suman Personal de apoyo.
            cambiadas = []
            for antigua in antiguas:
                actual = Usuario.objects.get(pk=antigua.pk)
                roles = sorted(actual.groups.values_list("name", flat=True))
                if actual.first_name != antigua.first_name or roles != ["Personal de apoyo", "Validador"]:
                    cambiadas.append((actual.email, actual.first_name, roles))
            assert not cambiadas, f"{len(cambiadas)} de 20 cuentas existentes con otro nombre u otros roles: {cambiadas[:3]}"
            # Salen exactamente 100 correos: uno a cada cuenta nueva y ninguno a las que ya existían.
            destinos = sorted(m.to for m in mail.outbox)
            assert destinos == sorted([correo] for correo in nuevas), (
                f"Salieron {len(destinos)} correos a {len({tuple(d) for d in destinos})} destinatarios, no uno a cada una de las 100 cuentas nuevas")
            # Cada correo trae el enlace para crear la contraseña de su propia cuenta.
            ajenos = []
            for mensaje in mail.outbox:
                cuenta = cuentas[mensaje.to[0]]
                enlace = re.search(r"/clave/([^/\s]+)/([^/\s]+)/", mensaje.body)
                if (enlace is None or urlsafe_base64_decode(enlace.group(1)).decode() != str(cuenta.pk)
                        or not default_token_generator.check_token(cuenta, enlace.group(2))):
                    ajenos.append(cuenta.email)
            assert not ajenos, f"{len(ajenos)} correos sin un enlace válido para su propia cuenta: {ajenos[:5]}"
            # La carga termina en menos de `5` segundos.
            assert carga.segundos < 5, f"Confirmar la planilla de 120 filas tardó {carga.segundos:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las cuentas y las unidades creadas en base de datos.
            eliminar(usuarios=[admin, *antiguas, *_cuentas(*nuevas)], areas=unidades)
