"""US-20: Modificar el formulario de check-out."""

import io
import json
import shutil
from datetime import date, datetime, time
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.utils import timezone

from utiles_pruebas import (
    avisos, cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, jornada_semanal, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us20]

# Los modelos de `uso.checkout` y `personas` se importan dentro de cada ayuda: la
# herramienta QA ejecuta estas pruebas sobre commits de `main` anteriores al
# check-out, y un import fallido aquí haría fallar la colección del archivo.

REGISTRADO = "Check-out registrado con sus respuestas y evidencias."
REVISAR = "Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."
OBLIGATORIO = "Este campo es obligatorio."
OBSERVACION = "La sala quedó ordenada y sin novedades."

BASURA = ("basura", "¿La sala está sin basura ni objetos personales?")
MICROFONOS = ("microfonos", "¿Los micrófonos quedaron guardados?")
MICROFONOS_EDITADO = ("microfonos", "¿Los micrófonos y sus cables quedaron guardados?")
CONSOLA = ("consola", "¿La consola quedó apagada?")
CAMARA = ("camara", "¿La cámara nueva quedó en su estuche?")
AIRE = ("aire", "¿Se apagó el aire acondicionado?")
SALA = "Revisión de la sala"

# El miércoles 2027-03-10 a las 15:00, y el bloque del martes anterior, que ya terminó.
AHORA = datetime(2027, 3, 10, 15, 0)
FECHA_RESERVA = date(2027, 3, 9)


# ---------------------------------------------------------------------------
# Ayudas de esta historia
# ---------------------------------------------------------------------------

def _secciones(*items, titulo=SALA):
    """Un listado de una sección con los ítems `(id, texto)` indicados."""
    return [{"id": "revision", "titulo": titulo, "preguntas": [{"id": i, "texto": t} for i, t in items]}]


def _textos(secciones):
    return [p["texto"] for s in secciones for p in s["preguntas"]]


def _formulario():
    from uso.checkout.models import FormularioCheckout

    return FormularioCheckout.cargar()


def _copia_del_formulario():
    """Lo necesario para devolver el formulario a su estado al empezar el test."""
    formulario = _formulario()
    return {"secciones": formulario.secciones, "revision": formulario.revision,
            "actualizado_por_id": formulario.actualizado_por_id}


def _restaurar(copia):
    from uso.checkout.models import FormularioCheckout

    FormularioCheckout.objects.update_or_create(pk=1, defaults=copia)


def _publicar(secciones, admin=None):
    """Deja `secciones` como formulario vigente, como lo hace el editor al publicar: otra revisión y su autor."""
    formulario = _formulario()
    formulario.secciones = secciones
    formulario.revision += 1
    formulario.actualizado_por = admin
    formulario.save()
    return formulario


def _datos_editor(secciones, revision):
    """El POST del editor: el listado en JSON y la revisión sobre la que se editó."""
    return {"revision": str(revision), "secciones": json.dumps(secciones, ensure_ascii=False)}


def _revision_abierta(response):
    """La revisión que la página entrega en su campo oculto `revision`."""
    campo = dom(response).primero("input", name="revision")
    return campo.attrs.get("value") if campo is not None else None


def _rol(nombre):
    from personas.models import Rol

    return getattr(Rol, nombre)


def _admin(correo="admin@uach.cl"):
    return crear_usuario(correo, roles=[_rol("ADMINISTRADOR")], nombre="Ana", apellido="Admin")


def _reloj():
    """Fija la hora del servidor el miércoles 2027-03-10 a las 15:00, hora de Santiago."""
    reloj = mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(AHORA))
    reloj.start()
    return reloj


def _escenario():
    """Área `"Decanatura"`, solicitante `"Rosa Pérez"` y un personal de apoyo con su sesión."""
    area = crear_area("Decanatura")
    rosa = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Pérez")
    apoyo = crear_usuario("apoyo@uach.cl", roles=[_rol("APOYO")], nombre="Pedro", apellido="Apoyo")
    return area, rosa, apoyo, cliente(apoyo)


def _reserva(solicitante, area):
    """Reserva confirmada del martes 2027-03-09 a las 08:10. El bloque se agrega con
    `bulk_create`, sin las reglas del modelo, para fijarla en una fecha ya pasada."""
    from agenda.models import Bloque
    from solicitudes.models import Solicitud, SolicitudBloque

    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=FECHA_RESERVA, motivo="Grabación")
    SolicitudBloque.objects.bulk_create([SolicitudBloque(solicitud=solicitud, bloque=Bloque.objects.get(
        activo=True, dia=FECHA_RESERVA.weekday(), inicio=time(8, 10), **jornada_semanal(Bloque)))])
    Solicitud.objects.filter(pk=solicitud.pk).update(
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
    )
    solicitud.refresh_from_db()
    return solicitud


def _codigo(solicitud):
    return solicitud.solicitudes_bloques.first().ticket


def _imagen(nombre="final.png"):
    """Una imagen PNG en memoria, lista para enviarse en un formulario."""
    from PIL import Image

    datos = io.BytesIO()
    Image.new("RGB", (16, 16), (200, 120, 40)).save(datos, format="PNG")
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type="image/png")


def _envio(revision, respuestas, **extra):
    """El check-out completo con asistencia: `respuestas` por id de ítem, hora, observaciones y foto final.
    Un valor `None` en `extra` quita ese campo del envío."""
    datos = {"asistencia": "si", "revision": str(revision), "hora_salida": "09:45",
             "observaciones": OBSERVACION, "foto_final": _imagen()}
    datos.update({f"respuesta_{clave}": valor for clave, valor in respuestas.items()})
    datos.update(extra)
    return {k: v for k, v in datos.items() if v is not None}


def _checkout(reserva):
    from uso.checkout.models import Checkout

    return Checkout.objects.filter(ticket__solicitud=reserva).first()


def _errores(nodo):
    """Los textos de los errores de formulario dentro de `nodo`."""
    return [li.texto for lista in nodo.buscar("ul", clase="errorlist") for li in lista.buscar("li")]


def _errores_de(raiz, campo):
    """Los errores que la página muestra junto al campo `campo`, en el elemento que lo contiene."""
    nodo = next((n for n in raiz.buscar() if n.attrs.get("name") == campo and n.tag in ("input", "textarea")), None)
    return _errores(nodo.padre) if nodo is not None else None


def _pregunta(raiz, texto):
    """El `<fieldset>` del ítem con ese texto en el listado del check-out."""
    return next((fs for fs in raiz.buscar("fieldset", clase="checkout-pregunta")
                 if fs.primero("legend") is not None and fs.primero("legend").texto == texto), None)


def _limpiar(usuarios, areas, carpeta=None):
    """Borra los check-outs de las reservas de prueba, luego lo demás y los archivos subidos."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=[u for u in usuarios if u]).delete()
    eliminar(usuarios=usuarios, areas=areas)
    if carpeta is not None:
        shutil.rmtree(carpeta, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC1 — Sección de gestión del formulario de check-out
# ---------------------------------------------------------------------------

def test_ac1_001_modificar_formulario_vigente(fases):
    """[AC1-001] Modificación del formulario vigente añadiendo, editando y eliminando ítems (Happy Path)."""
    with fases.setup():
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, MICROFONOS, CONSOLA))
        datos = _datos_editor(_secciones(BASURA, MICROFONOS_EDITADO, CAMARA), vigente.revision)

    try:
        with fases.ejecucion():
            # Guardar desde `/configuracion/checkout/` el formulario con `"¿La sala está sin basura ni objetos personales?"` sin cambios, `"¿Los micrófonos quedaron guardados?"` cambiado a `"¿Los micrófonos y sus cables quedaron guardados?"`, sin `"¿La consola quedó apagada?"` y con el ítem nuevo `"¿La cámara nueva quedó en su estuche?"`.
            respuesta = client.post(url("panel_checkout"), datos)

        with fases.verificacion():
            # La respuesta redirige a la sección de gestión de check-out.
            assert respuesta.status_code == 302, "El guardado del formulario no se aceptó"
            assert respuesta["Location"] == "/configuracion/checkout/"
            # El formulario vigente tiene exactamente los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`, en ese orden.
            guardado = _formulario()
            assert _textos(guardado.secciones) == [
                "¿La sala está sin basura ni objetos personales?",
                "¿Los micrófonos y sus cables quedaron guardados?",
                "¿La cámara nueva quedó en su estuche?",
            ]
            # Ya no tiene `"¿Los micrófonos quedaron guardados?"` ni `"¿La consola quedó apagada?"`.
            assert "¿Los micrófonos quedaron guardados?" not in _textos(guardado.secciones)
            assert "¿La consola quedó apagada?" not in _textos(guardado.secciones)
            # El formulario vigente registra al administrador que lo guardó.
            assert guardado.actualizado_por_id == admin.pk
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el formulario original y eliminar el usuario de prueba.
            _restaurar(copia)
            eliminar(usuarios=[admin])


def test_ac1_002_seccion_en_la_navegacion_del_panel(fases):
    """[AC1-002] Sección de gestión de check-out en la navegación del panel de administración."""
    with fases.setup():
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(BASURA, MICROFONOS))
        # El administrador abrió el panel de administración en `/configuracion/` y localizó el enlace `"Check-out"` de su navegación.
        panel = dom(client.get("/configuracion/", follow=True))
        nav = panel.primero("nav", clase="pestanas")
        enlace = next((a for a in nav.buscar("a") if a.texto == "Check-out"), None) if nav else None

    try:
        with fases.ejecucion():
            # Seguir el enlace `"Check-out"` de la navegación del panel.
            seccion = client.get(enlace.attrs["href"]) if enlace else None

        with fases.verificacion():
            # La navegación del panel tiene un enlace `"Check-out"` a `/configuracion/checkout/`.
            assert enlace is not None, "La navegación del panel no tiene el enlace Check-out"
            assert enlace.attrs.get("href") == "/configuracion/checkout/"
            # La sección responde `200 OK`.
            assert seccion.status_code == 200
            # La sección entrega en el campo `secciones` del editor la sección `"Revisión de la sala"`
            campo = dom(seccion).primero("textarea", name="secciones")
            assert campo is not None, "La sección no entrega el formulario para editarlo"
            entregado = json.loads(campo.texto)
            assert [s["titulo"] for s in entregado] == ["Revisión de la sala"]
            # con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
            assert _textos(entregado) == [
                "¿La sala está sin basura ni objetos personales?", "¿Los micrófonos quedaron guardados?",
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el formulario original y eliminar el usuario de prueba.
            _restaurar(copia)
            eliminar(usuarios=[admin])


def test_ac1_003_crear_formulario_sin_uno_establecido(fases):
    """[AC1-003] Creación del formulario cuando no hay uno establecido."""
    with fases.setup():
        from uso.checkout.models import FormularioCheckout

        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Ningún formulario de check-out guardado.
        copia = _copia_del_formulario()
        FormularioCheckout.objects.all().delete()

    try:
        with fases.ejecucion():
            # Abrir `/configuracion/checkout/`.
            abierta = client.get(url("panel_checkout"))
            # Guardar un formulario con la sección `"Revisión de la sala"` y el único ítem `"¿La cámara nueva quedó en su estuche?"`.
            guardado = client.post(url("panel_checkout"), _datos_editor(
                _secciones(CAMARA), _revision_abierta(abierta) or "1"))

        with fases.verificacion():
            # La sección responde `200 OK`.
            assert abierta.status_code == 200, "La sección no se abre sin un formulario guardado"
            # El guardado redirige a la sección de gestión de check-out.
            assert guardado.status_code == 302, "El primer formulario no se guardó"
            assert guardado["Location"] == "/configuracion/checkout/"
            # Hay un formulario vigente guardado, con la sección `"Revisión de la sala"` y el único ítem `"¿La cámara nueva quedó en su estuche?"`.
            creados = list(FormularioCheckout.objects.all())
            assert len(creados) == 1
            assert [s["titulo"] for s in creados[0].secciones] == ["Revisión de la sala"]
            assert _textos(creados[0].secciones) == ["¿La cámara nueva quedó en su estuche?"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el formulario original y eliminar el usuario de prueba.
            _restaurar(copia)
            eliminar(usuarios=[admin])


def test_ac1_004_formulario_incompleto(fases):
    """[AC1-004] Formulario sin ítems, con un ítem sin texto o con identificadores repetidos."""
    with fases.setup():
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, MICROFONOS, CONSOLA))
        sin_items = _datos_editor(_secciones(), vigente.revision)
        sin_texto = _datos_editor(_secciones(("vacio", "")), vigente.revision)
        espacios = _datos_editor(_secciones(("vacio", "   ")), vigente.revision)
        repetidos = _datos_editor(_secciones(BASURA, ("basura", MICROFONOS[1])), vigente.revision)

    try:
        with fases.ejecucion():
            # Guardar desde `/configuracion/checkout/` un formulario con la sección `"Revisión de la sala"` sin ningún ítem.
            primero = client.post(url("panel_checkout"), sin_items)
            # Guardar un formulario con la sección `"Revisión de la sala"` y un único ítem con el texto vacío.
            segundo = client.post(url("panel_checkout"), sin_texto)
            # Guardar un formulario con la sección `"Revisión de la sala"` y un único ítem con el texto `"   "`, solo espacios.
            tercero = client.post(url("panel_checkout"), espacios)
            # Guardar un formulario con dos ítems que comparten el mismo identificador.
            cuarto = client.post(url("panel_checkout"), repetidos)

        with fases.verificacion():
            # El primer guardado no redirige: responde `200 OK` con el error `"Cada sección debe tener entre 1 y 30 preguntas."`.
            assert primero.status_code == 200, "Se guardó un formulario sin ítems"
            assert "Cada sección debe tener entre 1 y 30 preguntas." in _errores(dom(primero))
            # El segundo guardado no redirige: responde `200 OK` con el error `"Completa los títulos y preguntas (máximo 500 caracteres)."`.
            assert segundo.status_code == 200, "Se guardó un ítem sin texto"
            assert "Completa los títulos y preguntas (máximo 500 caracteres)." in _errores(dom(segundo))
            # El tercer guardado no redirige: responde `200 OK` con el error `"Completa los títulos y preguntas (máximo 500 caracteres)."`.
            assert tercero.status_code == 200, "Se guardó un ítem con solo espacios"
            assert "Completa los títulos y preguntas (máximo 500 caracteres)." in _errores(dom(tercero))
            # El cuarto guardado no redirige: responde `200 OK` con el error `"Las secciones y preguntas deben tener identificadores únicos válidos."`.
            assert cuarto.status_code == 200, "Se guardaron dos ítems con el mismo identificador"
            assert "Las secciones y preguntas deben tener identificadores únicos válidos." in _errores(dom(cuarto))
            # El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
            assert _textos(_formulario().secciones) == [
                "¿La sala está sin basura ni objetos personales?",
                "¿Los micrófonos quedaron guardados?",
                "¿La consola quedó apagada?",
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el formulario original y eliminar el usuario de prueba.
            _restaurar(copia)
            eliminar(usuarios=[admin])


def test_ac1_005_gestion_sin_rol_administrador(fases):
    """[AC1-005] Gestión sin sesión o con una cuenta que no es administradora."""
    with fases.setup():
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # Un personal de apoyo con la sesión iniciada en otro cliente HTTP.
        apoyo = crear_usuario("apoyo@uach.cl", roles=[_rol("APOYO")])
        cliente_apoyo = cliente(apoyo)
        # Un solicitante con la sesión iniciada en un tercer cliente HTTP.
        solicitante = crear_usuario("rosa@uach.cl")
        cliente_solicitante = cliente(solicitante)
        # Un validador con la sesión iniciada en un cuarto cliente HTTP.
        validador = crear_usuario("validador@uach.cl", roles=[_rol("VALIDADOR")])
        cliente_validador = cliente(validador)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, MICROFONOS))
        datos = _datos_editor(_secciones(CAMARA), vigente.revision)
        clientes = {"sin sesión": anonimo, "apoyo": cliente_apoyo, "solicitante": cliente_solicitante,
                    "validador": cliente_validador}

    try:
        with fases.ejecucion():
            # Abrir `/configuracion/checkout/` con cada uno de los cuatro clientes.
            abiertas = {nombre: c.get(url("panel_checkout")) for nombre, c in clientes.items()}
            # Guardar desde cada uno de los cuatro clientes un formulario con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
            guardados = {nombre: c.post(url("panel_checkout"), datos) for nombre, c in clientes.items()}

        with fases.verificacion():
            # Sin sesión, las dos peticiones redirigen al ingreso de la administración `/configuracion/entrar/`.
            for respuesta in (abiertas["sin sesión"], guardados["sin sesión"]):
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/configuracion/entrar/")
            # Con el personal de apoyo, el solicitante y el validador, ninguna de las peticiones muestra la sección ni guarda el formulario.
            for nombre in ("apoyo", "solicitante", "validador"):
                for respuesta in (abiertas[nombre], guardados[nombre]):
                    assert respuesta.status_code != 200, f"La cuenta de {nombre} abrió la sección de gestión"
                    assert not (respuesta.status_code == 302 and respuesta["Location"] == "/configuracion/checkout/"), \
                        f"La cuenta de {nombre} guardó el formulario"
            # El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
            assert _textos(_formulario().secciones) == [
                "¿La sala está sin basura ni objetos personales?", "¿Los micrófonos quedaron guardados?",
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los cuatro clientes HTTP.
            cerrar(anonimo, cliente_apoyo, cliente_solicitante, cliente_validador)
            # Restaurar el formulario original y eliminar los usuarios de prueba.
            _restaurar(copia)
            eliminar(usuarios=[apoyo, solicitante, validador])


def test_ac1_006_guardado_sobre_version_que_cambio(fases):
    """[AC1-006] Guardado sobre una versión del formulario que ya cambió."""
    with fases.setup():
        # Dos administradores con la sesión iniciada, cada uno en su cliente HTTP.
        primero, segundo = _admin("ana@uach.cl"), _admin("bruno@uach.cl")
        cliente_primero, cliente_segundo = cliente(primero), cliente(segundo)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(BASURA, MICROFONOS))
        # Los dos administradores abrieron `/configuracion/checkout/` con esa versión.
        revision_primero = _revision_abierta(cliente_primero.get(url("panel_checkout")))
        revision_segundo = _revision_abierta(cliente_segundo.get(url("panel_checkout")))
        # El primer administrador guardó después el formulario con el ítem nuevo `"¿La cámara nueva quedó en su estuche?"`.
        cliente_primero.post(url("panel_checkout"), _datos_editor(_secciones(BASURA, MICROFONOS, CAMARA), revision_primero))
        datos = _datos_editor(_secciones(BASURA, MICROFONOS, AIRE), revision_segundo)

    try:
        with fases.ejecucion():
            # El segundo administrador guarda, con la versión que abrió, el formulario con el ítem nuevo `"¿Se apagó el aire acondicionado?"`.
            respuesta = cliente_segundo.post(url("panel_checkout"), datos)

        with fases.verificacion():
            # El guardado del segundo administrador no redirige: responde `200 OK` con el aviso `"Otro administrador modificó el listado. Recarga antes de publicar tus cambios."`.
            assert respuesta.status_code == 200, "El guardado sobre una versión anterior sobrescribió el formulario"
            assert ("Otro administrador modificó el listado. Recarga antes de publicar tus cambios."
                    in respuesta.content.decode("utf-8"))
            # El formulario vigente conserva `"¿La cámara nueva quedó en su estuche?"`
            vigente = _textos(_formulario().secciones)
            assert "¿La cámara nueva quedó en su estuche?" in vigente, "Se perdió el cambio del primer administrador"
            # y no tiene `"¿Se apagó el aire acondicionado?"`.
            assert "¿Se apagó el aire acondicionado?" not in vigente
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los dos clientes HTTP.
            cerrar(cliente_primero, cliente_segundo)
            # Restaurar el formulario original y eliminar los usuarios de prueba.
            _restaurar(copia)
            eliminar(usuarios=[primero, segundo])


def test_ac1_007_guardado_sin_token_csrf(fases):
    """[AC1-007] Guardado sin token CSRF."""
    with fases.setup():
        # Un administrador con la sesión iniciada en un cliente HTTP que exige el token CSRF.
        admin = _admin()
        client = Client(enforce_csrf_checks=True)
        client.handler.load_middleware()
        client.force_login(admin)
        # Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, MICROFONOS))
        datos = _datos_editor(_secciones(CAMARA), vigente.revision)

    try:
        with fases.ejecucion():
            # Guardar sin token CSRF, desde `/configuracion/checkout/`, un formulario con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
            respuesta = client.post(url("panel_checkout"), datos)

        with fases.verificacion():
            # La respuesta retorna código HTTP `403 Forbidden`.
            assert respuesta.status_code == 403
            # El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
            assert _textos(_formulario().secciones) == [
                "¿La sala está sin basura ni objetos personales?", "¿Los micrófonos quedaron guardados?",
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el formulario original y eliminar el usuario de prueba.
            _restaurar(copia)
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC2 — Confirmación antes de guardar
# ---------------------------------------------------------------------------

def test_ac2_001_popup_de_confirmacion(fases):
    """[AC2-001] Pop-up de confirmación en la sección de gestión (Happy Path)."""
    with fases.setup():
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir `/configuracion/checkout/` y leer su HTML.
            raiz = dom(client.get(url("panel_checkout")))

        with fases.verificacion():
            # La página tiene un pop-up con rol `alertdialog`
            popup = next((n for n in raiz.buscar() if n.attrs.get("role") == "alertdialog"), None)
            assert popup is not None, "La sección no entrega un pop-up de confirmación"
            # que está oculto al abrir la página (sin el atributo `open`).
            assert "open" not in popup.attrs
            # El pop-up pregunta `"¿Estás seguro de que deseas guardar y publicar los cambios del formulario de check-out?"`.
            assert ("¿Estás seguro de que deseas guardar y publicar los cambios del formulario de check-out?"
                    in [p.texto for p in popup.buscar("p")])
            # Tiene un botón `"Guardar y publicar"` para confirmar
            botones = [b.texto for b in popup.buscar("button")]
            assert "Guardar y publicar" in botones
            # y un botón `"Seguir editando"` para volver sin guardar.
            assert "Seguir editando" in botones
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el usuario de prueba.
            eliminar(usuarios=[admin])


def test_ac2_002_guardar_sujeto_a_la_confirmacion(fases):
    """[AC2-002] Botón de guardar sujeto a la confirmación."""
    with fases.setup():
        from django.contrib.staticfiles import finders

        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)

    try:
        with fases.ejecucion():
            # Abrir `/configuracion/checkout/` y leer su HTML.
            raiz = dom(client.get(url("panel_checkout")))

        with fases.verificacion():
            # Existe el botón `"Publicar listado"` (`id="publicar-listado"`) en el formulario de guardado `editor-checkout`.
            formulario = raiz.primero("form", id="editor-checkout")
            assert formulario is not None, "La sección no tiene el formulario de guardado"
            boton = formulario.primero("button", id="publicar-listado")
            assert boton is not None and boton.texto == "Publicar listado"
            # La página carga el script `uso/checkout/editor.js`.
            scripts = [s.attrs.get("src", "") for s in raiz.buscar("script")]
            assert any(src.endswith("uso/checkout/editor.js") for src in scripts), "La página no carga el script del pop-up"
            # El script detiene el envío del formulario (`preventDefault`) y abre el pop-up `confirmar-publicacion` (`showModal`).
            ruta = finders.find("uso/checkout/editor.js")
            script = open(ruta, encoding="utf-8").read() if ruta else ""
            assert "preventDefault" in script and "showModal" in script, "El envío no espera la confirmación"
            assert '"confirmar-publicacion"' in script
            # El botón `"Guardar y publicar"` del pop-up envía el formulario con `"Publicar listado"` (`requestSubmit`).
            assert '"aceptar-publicacion"' in script and "requestSubmit" in script
            assert raiz.primero("button", id="aceptar-publicacion").texto == "Guardar y publicar"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el usuario de prueba.
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC3 — Versión vigente y campos obligatorios en el check-out
# ---------------------------------------------------------------------------

def test_ac3_001_checkout_con_version_recien_guardada(fases):
    """[AC3-001] Check-out con la versión recién guardada del formulario (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        codigo = _codigo(_reserva(rosa, area))
        # Un formulario anterior con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(BASURA, MICROFONOS, CONSOLA))
        # Un formulario vigente guardado después por el administrador con `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
        _publicar(_secciones(BASURA, MICROFONOS_EDITADO, CAMARA))

    try:
        with fases.ejecucion():
            # Abrir el check-out del bloque en `/apoyo/checkout/{codigo}/`.
            client.get(url("checkout_apoyo", codigo))
            # Indicar que el solicitante asistió y continuar al listado (`asistencia=si`, `accion=asistencia`).
            respuesta = client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"})
            preguntas = [fs.primero("legend").texto for fs in dom(respuesta).buscar("fieldset", clase="checkout-pregunta")]

        with fases.verificacion():
            # El listado responde `200 OK`.
            assert respuesta.status_code == 200
            # Muestra los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
            for texto in ("¿La sala está sin basura ni objetos personales?",
                          "¿Los micrófonos y sus cables quedaron guardados?",
                          "¿La cámara nueva quedó en su estuche?"):
                assert texto in preguntas, f"El check-out no muestra el ítem vigente {texto}"
            # No muestra `"¿Los micrófonos quedaron guardados?"` ni `"¿La consola quedó apagada?"`.
            assert "¿Los micrófonos quedaron guardados?" not in preguntas
            assert "¿La consola quedó apagada?" not in preguntas
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area])


def test_ac3_002_envio_completo_con_formulario_modificado(fases, settings, tmp_path):
    """[AC3-002] Envío completo con el formulario modificado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario anterior con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(BASURA, MICROFONOS, CONSOLA))
        # Un formulario vigente guardado después por el administrador con `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
        vigente = _publicar(_secciones(BASURA, MICROFONOS_EDITADO, CAMARA))
        datos = _envio(vigente.revision, {"basura": "si", "microfonos": "si", "camara": "si"})

    try:
        with fases.ejecucion():
            # Enviar el check-out con asistencia, `"si"` en los tres ítems vigentes, la hora de salida, las observaciones finales y la foto final, sin respuesta para `"¿La consola quedó apagada?"`.
            respuesta = client.post(url("checkout_apoyo", codigo), datos, follow=True)

        with fases.verificacion():
            # Vuelve a los bloques con el aviso `"Check-out registrado con sus respuestas y evidencias."`.
            assert REGISTRADO in avisos(dom(respuesta)), "El check-out con el formulario modificado no se registró"
            # Queda un check-out del bloque con una respuesta por cada ítem vigente
            registro = _checkout(reserva)
            assert registro is not None
            assert sorted(registro.respuestas) == ["basura", "camara", "microfonos"]
            # y ninguna para `"¿La consola quedó apagada?"`.
            assert "consola" not in registro.respuestas
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac3_003_envio_sin_campo_obligatorio(fases, settings, tmp_path):
    """[AC3-003] Envío sin la respuesta del ítem añadido o sin la hora de salida."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con `"¿La sala está sin basura ni objetos personales?"` y el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, CAMARA))
        sin_camara = _envio(vigente.revision, {"basura": "si"})
        sin_hora = _envio(vigente.revision, {"basura": "si", "camara": "si"}, hora_salida=None)

    try:
        with fases.ejecucion():
            # Enviar el check-out completo salvo la respuesta de `"¿La cámara nueva quedó en su estuche?"`.
            primero = client.post(url("checkout_apoyo", codigo), sin_camara)
            # Enviarlo de nuevo completo salvo la hora de salida.
            segundo = client.post(url("checkout_apoyo", codigo), sin_hora)

        with fases.verificacion():
            # Los dos envíos responden `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
            raiz_primero, raiz_segundo = dom(primero), dom(segundo)
            assert primero.status_code == 200 and REVISAR in avisos(raiz_primero)
            assert segundo.status_code == 200 and REVISAR in avisos(raiz_segundo)
            # En el primero, `"¿La cámara nueva quedó en su estuche?"` muestra el error `"Este campo es obligatorio."`.
            camara = _pregunta(raiz_primero, "¿La cámara nueva quedó en su estuche?")
            assert camara is not None, "El check-out no muestra el ítem añadido"
            assert OBLIGATORIO in _errores(camara)
            # En el segundo, la hora de salida (`hora_salida`) muestra el error `"Este campo es obligatorio."`.
            assert OBLIGATORIO in (_errores_de(raiz_segundo, "hora_salida") or [])
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac3_004_no_en_item_anadido_sin_evidencia(fases, settings, tmp_path):
    """[AC3-004] Respuesta «No» en el ítem añadido sin observación ni foto."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con `"¿La sala está sin basura ni objetos personales?"` y el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(BASURA, CAMARA))
        datos = _envio(vigente.revision, {"basura": "si", "camara": "no"})

    try:
        with fases.ejecucion():
            # Enviar el check-out completo con `"no"` en `"¿La cámara nueva quedó en su estuche?"`, sin su observación ni su foto.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
            raiz = dom(respuesta)
            assert respuesta.status_code == 200 and REVISAR in avisos(raiz), "Se aceptó un «No» sin antecedentes"
            # El ítem añadido muestra en su observación el error `"Describe el incumplimiento con al menos 10 caracteres."`
            assert "Describe el incumplimiento con al menos 10 caracteres." in (_errores_de(raiz, "observacion_camara") or [])
            # y en su foto el error `"Adjunta una foto de integridad para esta respuesta No."`.
            assert "Adjunta una foto de integridad para esta respuesta No." in (_errores_de(raiz, "foto_camara") or [])
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac3_005_envio_con_version_anterior(fases, settings, tmp_path):
    """[AC3-005] Envío armado con una versión anterior del formulario."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(BASURA, MICROFONOS))
        # El personal de apoyo abrió el check-out del bloque con esa versión.
        abierta = _revision_abierta(client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"}))
        # El administrador guardó después una versión con el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
        _publicar(_secciones(BASURA, MICROFONOS, CAMARA))
        datos = _envio(abierta, {"basura": "si", "microfonos": "si"})

    try:
        with fases.ejecucion():
            # Enviar el check-out completo con las respuestas y la versión del formulario que se abrió.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # La respuesta no redirige a los bloques: responde `200 OK` con el aviso `"El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."`.
            assert respuesta.status_code == 200, "Se aceptó un check-out armado con una versión anterior"
            assert ("El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."
                    in respuesta.content.decode("utf-8"))
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac3_006_item_con_codigo_html(fases, settings, tmp_path):
    """[AC3-006] Ítem con código HTML."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        codigo = _codigo(_reserva(rosa, area))
        # Un formulario vigente guardado por el administrador con la sección `"<script>alert('x')</script>Sala"` y el único ítem `"<script>alert('x')</script>¿Se apagó la luz?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(("luz", "<script>alert('x')</script>¿Se apagó la luz?"),
                                       titulo="<script>alert('x')</script>Sala"))
        datos = _envio(vigente.revision, {"luz": "si"})

    try:
        with fases.ejecucion():
            # Abrir el check-out del bloque e indicar que el solicitante asistió para ver el listado.
            listado = client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"}).content.decode("utf-8")
            # Enviar el check-out completo con `"si"` en el ítem y abrir su registro.
            client.post(url("checkout_apoyo", codigo), datos)
            registro = client.get(url("checkout_apoyo", codigo)).content.decode("utf-8")

        with fases.verificacion():
            # Ni el listado ni el registro contienen la etiqueta `<script>alert('x')</script>` sin escapar.
            for nombre, html in (("listado", listado), ("registro", registro)):
                assert "<script>alert('x')</script>" not in html, f"El {nombre} insertó un texto del formulario como HTML"
            # Los dos muestran escapados el título de la sección y el texto del ítem.
            for nombre, html in (("listado", listado), ("registro", registro)):
                for texto in ("Sala", "¿Se apagó la luz?"):
                    assert f"&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;{texto}" in html, f"{nombre}: {texto}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


# ---------------------------------------------------------------------------
# AC4 — Observaciones e imagen de integridad no modificables
# ---------------------------------------------------------------------------

def test_ac4_001_observaciones_e_imagen_con_formulario_reducido(fases, settings, tmp_path):
    """[AC4-001] Observaciones e imagen guardadas con un formulario reducido (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(CAMARA))
        datos = _envio(vigente.revision, {"camara": "si"}, observaciones="La sala quedó ordenada y sin novedades.",
                       foto_final=_imagen("sala.png"))

    try:
        with fases.ejecucion():
            # Enviar el check-out con asistencia, `"si"` en el ítem, la hora de salida, las observaciones `"La sala quedó ordenada y sin novedades."` y una foto de la sala.
            client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Queda un check-out del bloque.
            registro = _checkout(reserva)
            assert registro is not None, "El check-out con un formulario reducido no se registró"
            # El check-out guarda las observaciones `"La sala quedó ordenada y sin novedades."`.
            assert registro.observaciones == "La sala quedó ordenada y sin novedades."
            # El check-out guarda la foto de la sala.
            assert registro.foto_final and registro.foto_final.name.endswith(".png")
            assert registro.foto_final.storage.exists(registro.foto_final.name)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac4_002_campos_fijos_con_formulario_reducido(fases):
    """[AC4-002] Sección de observaciones y campo de imagen en un formulario reducido."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        codigo = _codigo(_reserva(rosa, area))
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(CAMARA))

    try:
        with fases.ejecucion():
            # Abrir el check-out del bloque e indicar que el solicitante asistió para ver el listado.
            raiz = dom(client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"}))

        with fases.verificacion():
            # Existe un `<label for>` con el texto `"Observaciones finales:"`
            label_obs, observaciones = control_de(raiz, "Observaciones finales:")
            assert label_obs is not None, "El check-out no ofrece el campo de observaciones"
            # vinculado a un `<textarea>` cuyo `id` coincide.
            assert observaciones is not None and observaciones.tag == "textarea"
            # Existe un `<label for>` con el texto `"Fotografía final del estado de la sala:"`
            label_foto, foto = control_de(raiz, "Fotografía final del estado de la sala:")
            assert label_foto is not None, "El check-out no ofrece el campo de la imagen de la sala"
            # vinculado a un `<input type="file">` cuyo `id` coincide
            assert foto is not None and foto.tag == "input" and foto.attrs.get("type") == "file"
            # que acepta `image/jpeg,image/png,image/webp`.
            assert foto.attrs.get("accept") == "image/jpeg,image/png,image/webp"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area])


def test_ac4_003_envio_sin_imagen_de_la_sala(fases):
    """[AC4-003] Envío sin la imagen de la sala."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(CAMARA))
        datos = _envio(vigente.revision, {"camara": "si"}, foto_final=None)

    try:
        with fases.ejecucion():
            # Enviar el check-out con asistencia, `"si"` en el ítem, la hora de salida y las observaciones, sin la foto de la sala.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
            raiz = dom(respuesta)
            assert respuesta.status_code == 200 and REVISAR in avisos(raiz), "Se aceptó un check-out sin la imagen de la sala"
            # La foto de la sala (`foto_final`) muestra el error `"Este campo es obligatorio."`.
            assert OBLIGATORIO in (_errores_de(raiz, "foto_final") or [])
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area])


@pytest.mark.vigilar_en_produccion
def test_ac4_004_item_con_identificador_de_la_foto_final(fases, settings, tmp_path):
    """[AC4-004] Ítem con el identificador de la foto final."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente con el ítem `"¿La cámara nueva quedó en su estuche?"` (identificador `camara`).
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(CAMARA))
        # El administrador envió después desde `/configuracion/checkout/` un formulario con el ítem `"¿Se apagó la luz?"` e identificador `final`.
        admin = _admin()
        cliente_admin = cliente(admin)
        cliente_admin.post(url("panel_checkout"), _datos_editor(_secciones(CAMARA, ("final", "¿Se apagó la luz?")), vigente.revision))
        # El personal de apoyo abrió el check-out del bloque.
        abierto = client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"})
        items = [p["id"] for s in _formulario().secciones for p in s["preguntas"]]
        datos = _envio(_revision_abierta(abierto), {i: "si" for i in items}, foto_final=None)

    try:
        with fases.ejecucion():
            # Enviar el check-out con asistencia, `"si"` en los ítems, la hora de salida y las observaciones, sin la foto de la sala.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Responde `200 OK`.
            assert respuesta.status_code == 200, "Se aceptó un check-out sin la imagen de la sala"
            # La foto de la sala (`foto_final`) muestra el error `"Este campo es obligatorio."`.
            assert OBLIGATORIO in (_errores_de(dom(respuesta), "foto_final") or [])
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los dos clientes HTTP.
            cerrar(client, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, si se registró, la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa, admin], [area], tmp_path)


# ---------------------------------------------------------------------------
# AC5 — Asistencia en todo check-out
# ---------------------------------------------------------------------------

def test_ac5_001_asistencia_con_formulario_sin_items_de_asistencia(fases, settings, tmp_path):
    """[AC5-001] Asistencia registrada con un formulario sin ítems de asistencia (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(CAMARA))
        datos = _envio(vigente.revision, {"camara": "si"})

    try:
        with fases.ejecucion():
            # Enviar el check-out con `"Sí, asistió"`, `"si"` en el ítem, la hora de salida, las observaciones finales y la foto final.
            client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Queda un check-out del bloque
            registro = _checkout(reserva)
            assert registro is not None, "El check-out con asistencia no se registró"
            # que registra que el solicitante asistió.
            assert registro.asistio is True
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)


def test_ac5_002_ausencia_con_formulario_sin_items_de_asistencia(fases):
    """[AC5-002] Ausencia registrada con un formulario sin ítems de asistencia."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        _publicar(_secciones(CAMARA))

    try:
        with fases.ejecucion():
            # Registrar la inasistencia del bloque con `"No, no asistió"` (`asistencia=no`).
            respuesta = client.post(url("checkout_apoyo", codigo), {"asistencia": "no"})

        with fases.verificacion():
            # Vuelve a los bloques.
            assert respuesta.status_code == 302, "La inasistencia no se registró"
            assert respuesta["Location"].startswith("/apoyo/")
            # Queda un check-out del bloque
            registro = _checkout(reserva)
            assert registro is not None
            # que registra que el solicitante no asistió.
            assert registro.asistio is False
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area])


def test_ac5_003_envio_sin_indicar_asistencia(fases, settings, tmp_path):
    """[AC5-003] Envío sin indicar la asistencia."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        area, rosa, apoyo, client = _escenario()
        # Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
        copia = _copia_del_formulario()
        vigente = _publicar(_secciones(CAMARA))
        datos = _envio(vigente.revision, {"camara": "si"}, asistencia=None)

    try:
        with fases.ejecucion():
            # Enviar el check-out con `"si"` en el ítem, la hora de salida, las observaciones finales y la foto final, sin indicar la asistencia.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # La respuesta no redirige a los bloques.
            assert respuesta.status_code == 200, "Se aceptó un check-out sin indicar la asistencia"
            # No se registra el check-out.
            assert _checkout(reserva) is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
            _restaurar(copia)
            _limpiar([apoyo, rosa], [area], tmp_path)
