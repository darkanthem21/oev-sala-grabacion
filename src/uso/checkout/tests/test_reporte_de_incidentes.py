"""US-16: Generar reporte de incidentes (PA).

En el sistema, un incidente es cada pregunta del check-out respondida «No», con
su observación (la descripción) y su foto de integridad (la evidencia). La
administradora los ve en Configuración, Check-out, Incidencias.

Todavía no existen el tipo de incidente ni el aviso por correo. El respaldo en el
navegador (AC8) está a medias: desde `1d16fb9` la pestaña conserva lo escrito, pero no lo
borra al registrar el check-out. Las pruebas del tipo suponen un control llamado
`tipo_<pregunta>` con la etiqueta «Tipo de incidente», como `observacion_<pregunta>` y
`foto_<pregunta>`. Quien lo implemente lo cumple o cambia `_control_tipo`, no lo que
esperan los casos. Mientras no exista, `_reporte` arma el reporte sin tipo,
para que los demás casos midan lo suyo.
"""

import io
import os
import shutil
from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from uso.checkout.tests.navegador import Navegador
from utiles_pruebas import cerrar, cliente, crear_area, crear_usuario, dom, eliminar, ficha, solicitud_directa, url
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us16]

# Los modelos se importan dentro de las funciones: la herramienta QA colecciona
# este archivo en commits de `main` anteriores a ellos (qa-1, 8.5).

LUNES = date(2027, 4, 5)
PREGUNTAS = {
    "basura": "¿La sala está sin basura ni objetos personales?",
    "microfonos": "¿Los micrófonos quedaron guardados?",
    "consola": "¿La consola quedó apagada?",
}

# La revisión del último listado publicado. Cada envío la manda, y así no hay que
# leerla de la base dentro de la Ejecución.
_revision = None


# ---------------------------------------------------------------------------
# Ayudas de US-16: datos
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _sin_parches_pendientes():
    """Un reloj o un correo parchado porque el Setup falló no pasa a otro test."""
    yield
    mock.patch.stopall()


class _Reloj:
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. La sesión de un
    cliente caduca según este reloj: se inicia después de crearlo."""

    def __init__(self, hora, dia=LUNES):
        self._parche = None
        self.mover(hora, dia)

    def mover(self, hora, dia=LUNES):
        self.stop()
        momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
        self._parche = mock.patch("django.utils.timezone.now", return_value=momento)
        self._parche.start()

    def stop(self):
        if self._parche is not None:
            self._parche.stop()
            self._parche = None


def _persona(correo, nombre, apellido, rol="SOLICITANTE", areas=(), **extra):
    """Cuenta con el rol `rol` (nombre del atributo de `Rol`)."""
    from personas.models import Rol

    return crear_usuario(correo, roles=[getattr(Rol, rol)], areas=areas, nombre=nombre, apellido=apellido, **extra)


def _reserva(solicitante, area, *horas):
    """Una reserva confirmada para el lunes 2027-04-05, pedida el 2027-03-01.
    Devuelve sus bloques, en el orden de `horas`."""
    from solicitudes.models import Solicitud

    pedida = timezone.make_aware(datetime(2027, 3, 1, 10, 0))
    with mock.patch("django.utils.timezone.now", return_value=pedida):
        solicitud = solicitud_directa(
            solicitante, area, LUNES, [_bloque(LUNES, h) for h in horas], motivo="Grabación",
            estado=Solicitud.EstadoValidacion.ACEPTADA, confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA)
    return list(solicitud.solicitudes_bloques.order_by("bloque__inicio"))


def _publicar_listado(*claves):
    """Deja vigente un listado de una sección con esas preguntas. Devuelve las
    secciones que venían en la base, para `_restaurar_listado`."""
    global _revision
    from uso.checkout.models import FormularioCheckout

    listado = FormularioCheckout.cargar()
    anterior = listado.secciones
    listado.secciones = [{"id": "revision", "titulo": "Revisión de la sala",
                          "preguntas": [{"id": c, "texto": PREGUNTAS[c]} for c in claves]}]
    listado.save()
    _revision = listado.revision
    return anterior


def _restaurar_listado(secciones):
    from uso.checkout.models import FormularioCheckout

    FormularioCheckout.objects.filter(pk=1).update(secciones=secciones)


def _limpiar(usuarios, area):
    """Borra los check-outs de las reservas de prueba y luego lo demás."""
    from uso.checkout.models import Checkout

    Checkout.objects.filter(ticket__solicitud__solicitante__in=usuarios).delete()
    eliminar(usuarios=usuarios, areas=[area])


def _imagen(nombre="foto.png", formato="PNG", color=(200, 120, 40)):
    """Un archivo de imagen en memoria, listo para enviarse en un formulario."""
    from PIL import Image

    datos = io.BytesIO()
    Image.new("RGB", (16, 16), color).save(datos, format=formato)
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type=f"image/{formato.lower()}")


def _imagen_pesada(nombre):
    """Una imagen PNG válida de más de 5 MB: píxeles al azar, que no se comprimen."""
    from PIL import Image

    datos = io.BytesIO()
    Image.frombytes("RGB", (1400, 1400), os.urandom(1400 * 1400 * 3)).save(datos, format="PNG")
    assert datos.tell() > 5 * 1024 * 1024
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type="image/png")


def _bytes(archivo):
    archivo.seek(0)
    return archivo.read()


# ---------------------------------------------------------------------------
# Ayudas de US-16: formulario y envío
# ---------------------------------------------------------------------------

def _abrir_listado(client, ticket):
    """El listado del check-out, después de indicar que el solicitante asistió."""
    return client.post(url("checkout_apoyo", ticket.ticket), {"asistencia": "si", "accion": "asistencia"})


def _recuadro(respuesta, clave):
    """El recuadro de una pregunta del listado: sus respuestas y su reporte."""
    return next((f for f in dom(respuesta).buscar("fieldset") if f.primero("input", name=f"respuesta_{clave}")), None)


def _campo(recuadro, etiqueta):
    """El control vinculado por `for` al `<label>` con ese texto, sin mirar sus dos puntos finales."""
    label = next((lb for lb in recuadro.buscar("label") if lb.texto.rstrip(": ") == etiqueta), None)
    if label is None or not label.attrs.get("for"):
        return None
    return next((n for n in recuadro.buscar() if n.attrs.get("id") == label.attrs["for"]), None)


def _control_tipo(recuadro, clave):
    """El control del tipo de incidente de una pregunta, o None si no lo ofrece."""
    return next((n for n in recuadro.buscar() if n.attrs.get("name") == f"tipo_{clave}"), None)


def _tipos(recuadro, clave):
    """Los tipos que se pueden elegir: (valor, texto), de un `<select>` o de botones de opción."""
    control = _control_tipo(recuadro, clave)
    if control is None:
        return []
    if control.tag == "select":
        return [(o.attrs["value"], o.texto) for o in control.buscar("option") if o.attrs.get("value")]
    return [(n.attrs["value"], n.padre.texto) for n in recuadro.buscar("input", type="radio", name=f"tipo_{clave}")]


def _reporte(client, ticket, clave, descripcion, foto):
    """Los campos de un reporte completo, con el primer tipo que ofrezca el listado."""
    campos = {f"observacion_{clave}": descripcion, f"foto_{clave}": _imagen(foto, color=(20, 90, 160))}
    tipos = _tipos(_recuadro(_abrir_listado(client, ticket), clave), clave)
    if tipos:
        campos[f"tipo_{clave}"] = tipos[0][0]
    return campos


def _reporte_escrito(respuesta, clave, descripcion):
    """Las acciones del navegador que responden `"No"` y llenan el reporte, con el primer
    tipo si el listado de `respuesta` lo ofrece."""
    recuadro = _recuadro(respuesta, clave)
    tipos = _tipos(recuadro, clave) if recuadro is not None else []
    campos = [(f"respuesta_{clave}", "no"), (f"observacion_{clave}", descripcion)] + [(f"tipo_{clave}", v) for v, _ in tipos[:1]]
    return [("escribir", campo, valor) for campo, valor in campos]


def _llenar_sin_conexion(navegador, respuesta):
    """Corta la conexión y llena el listado, con un reporte de los micrófonos. Faltan solo las fotografías."""
    navegador.abrir(respuesta)
    navegador.hacer(
        ("cortar",), ("escribir", "respuesta_basura", "si"),
        *_reporte_escrito(respuesta, "microfonos", "Falta un micrófono de solapa"),
        ("escribir", "hora_salida", "09:45"),
        ("escribir", "observaciones", "La sala quedó cerrada y con las luces apagadas."))


def _reporte_a_la_vista(navegador, clave):
    """Si se ven la descripción y la evidencia del reporte de una pregunta."""
    return navegador.se_ve(f"observacion_{clave}"), navegador.se_ve(f"foto_{clave}")


def _sin(reporte, campo):
    """El mismo reporte sin uno de sus campos (`observacion`, `foto` o `tipo`)."""
    return {k: v for k, v in reporte.items() if not k.startswith(f"{campo}_")}


def _enviar(client, ticket, respuestas, *reportes, vista="checkout_apoyo"):
    """Envía el check-out con asistencia, esas respuestas, el cierre completo y los reportes.
    Sirve también para corregirlo: el check-out conserva la revisión con que se registró."""
    datos = {"asistencia": "si", "revision": _revision, "hora_salida": "09:45",
             "observaciones": "La sala quedó cerrada y con las luces apagadas.", "foto_final": _imagen("final.png")}
    datos.update({f"respuesta_{clave}": valor for clave, valor in respuestas.items()})
    for reporte in reportes:
        datos.update(reporte)
    for valor in datos.values():
        if hasattr(valor, "seek"):
            valor.seek(0)
    return client.post(url(vista, ticket.ticket), datos)


def _errores(respuesta, clave):
    """Los errores que la página muestra junto a cada campo del reporte de una pregunta:
    `{"observacion": [...], "foto": [...], "tipo": [...]}`, solo con los campos que tienen alguno."""
    recuadro = _recuadro(respuesta, clave)
    if recuadro is None:
        return {}
    errores = {}
    for campo in ("observacion", "foto", "tipo"):
        control = next((n for n in recuadro.buscar() if n.attrs.get("name") == f"{campo}_{clave}"), None)
        textos = [li.texto for ul in control.padre.buscar("ul", clase="errorlist") for li in ul.buscar("li")] if control else []
        if textos:
            errores[campo] = textos
    return errores


# ---------------------------------------------------------------------------
# Ayudas de US-16: lo guardado, lo que ve la administradora y los correos
# ---------------------------------------------------------------------------

def _checkout(ticket):
    from uso.checkout.models import Checkout

    return Checkout.objects.filter(ticket=ticket).first()


def _incidentes(ticket):
    """Los incidentes guardados del bloque: (pregunta, descripción), en el orden del listado."""
    from uso.checkout.models import RespuestaCheckout

    filas = RespuestaCheckout.objects.filter(checkout__ticket=ticket, cumple=False).order_by("pk")
    return [(r.pregunta, r.observacion) for r in filas]


def _evidencia(ticket, clave):
    """El contenido de la fotografía guardada en el incidente de una pregunta."""
    from uso.checkout.models import FotoIntegridad

    with FotoIntegridad.objects.get(checkout__ticket=ticket, pregunta=clave).archivo.open("rb") as archivo:
        return archivo.read()


def _detalles_admin(client):
    """Abre Configuración, Check-out, Incidencias y entra a cada una: las respuestas de sus detalles."""
    listado = dom(client.get(url("incidencias_checkout_admin")))
    return [client.get(a.attrs["href"]) for a in listado.buscar("a") if a.texto == "Ver incidencias"]


def _contenido(respuesta):
    """El cuerpo de una respuesta, también si es la descarga de un archivo."""
    return b"".join(respuesta.streaming_content) if respuesta.streaming else respuesta.content


def _correos_a(correo):
    return [m for m in mail.outbox if correo in m.to + m.cc + m.bcc]


def _correo_caido():
    """Hace fallar todos los envíos de correo. Devuelve los destinatarios que no lo
    recibieron y el parche, para detenerlo."""
    from django.core.mail.backends.locmem import EmailBackend

    sin_salir = []

    def fallar(_backend, mensajes):
        sin_salir.extend(correo for m in mensajes for correo in m.recipients())
        raise ConnectionRefusedError("Correo caído")

    parche = mock.patch.object(EmailBackend, "send_messages", fallar)
    parche.start()
    return sin_salir, parche


# ---------------------------------------------------------------------------
# AC1 — Apertura automática del reporte
# ---------------------------------------------------------------------------

def test_ac1_001_problema_abre_el_reporte(fases, settings, tmp_path):
    """[AC1-001] Pregunta del listado marcada como problema (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)

    try:
        with fases.ejecucion():
            # Como Pablo, abrir el check-out del bloque, indicar que Sofía asistió y continuar al listado
            respuesta = _abrir_listado(client, ticket)
            # y leer el recuadro de `"¿Los micrófonos quedaron guardados?"`.
            recuadro = _recuadro(respuesta, "microfonos")
            # Abrir la página en el navegador de Pablo, responder `"No"` en `"¿Los micrófonos quedaron guardados?"` y después `"Sí"`.
            navegador = Navegador(client)
            navegador.abrir(respuesta)
            a_la_vista = [_reporte_a_la_vista(navegador, "microfonos")]
            for valor in ("no", "si"):
                navegador.hacer(("escribir", "respuesta_microfonos", valor))
                a_la_vista.append(_reporte_a_la_vista(navegador, "microfonos"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El recuadro de la pregunta ofrece las respuestas `"Sí"` y `"No"`
            assert recuadro is not None, "El listado no muestra la pregunta"
            assert [n.attrs["value"] for n in recuadro.buscar("input", type="radio", name="respuesta_microfonos")] == ["si", "no"]
            # e incluye los campos de su reporte de incidente,
            assert recuadro.primero("textarea", name="observacion_microfonos") is not None, "La pregunta no trae la descripción del reporte"
            assert recuadro.primero("input", name="foto_microfonos") is not None, "La pregunta no trae la evidencia del reporte"
            # sin un botón ni un enlace que haya que pulsar para abrirlo.
            assert recuadro.buscar("button") + recuadro.buscar("a") == []
            # La descripción y la evidencia no se ven sin responder, se ven con `"No"` y se vuelven a ocultar con `"Sí"`.
            assert a_la_vista == [(False, False), (True, True), (False, False)], (
                f"Descripción y evidencia a la vista sin responder, con «No» y con «Sí»: {a_la_vista}")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac1_002_checklist_sin_problemas(fases, settings, tmp_path):
    """[AC1-002] Checklist sin ningún problema."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"Sí"` en las dos preguntas y sin ningún dato de incidente.
            _enviar(client, ticket, {"basura": "si", "microfonos": "si"})

        with fases.verificacion():
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac1_003_dos_preguntas_con_problema(fases, settings, tmp_path):
    """[AC1-003] Dos preguntas con problema y una sin problema."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
        listado = _publicar_listado("basura", "microfonos", "consola")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
        reporte_basura = _reporte(client, ticket, "basura", "Quedó basura en el piso", "piso.png")
        reporte_basura["foto_basura"] = _imagen("piso.png", color=(160, 60, 20))

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿La sala está sin basura ni objetos personales?"` y en `"¿Los micrófonos quedaron guardados?"`, `"Sí"` en `"¿La consola quedó apagada?"` y los dos reportes.
            _enviar(client, ticket, {"basura": "no", "microfonos": "no", "consola": "si"}, reporte_basura, reporte)

        with fases.verificacion():
            # El bloque tiene exactamente dos reportes de incidente.
            incidentes = _incidentes(ticket)
            assert len(incidentes) == 2
            # El de `"¿La sala está sin basura ni objetos personales?"` tiene la descripción `"Quedó basura en el piso"`
            assert ("basura", "Quedó basura en el piso") in incidentes
            # y una fotografía de contenido idéntico al de `piso.png`.
            assert _evidencia(ticket, "basura") == _bytes(reporte_basura["foto_basura"])
            # El de `"¿Los micrófonos quedaron guardados?"` tiene la descripción `"Falta un micrófono de solapa"`
            assert ("microfonos", "Falta un micrófono de solapa") in incidentes
            # y una fotografía de contenido idéntico al de `microfono.png`.
            assert _evidencia(ticket, "microfonos") == _bytes(reporte["foto_microfonos"])
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac1_004_problema_corregido_antes_de_enviar(fases, settings, tmp_path):
    """[AC1-004] Problema corregido antes de enviar el check-out."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"Sí"` en `"¿Los micrófonos quedaron guardados?"` y con los datos de ese reporte todavía escritos.
            _enviar(client, ticket, {"basura": "si", "microfonos": "si"}, reporte)

        with fases.verificacion():
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac1_005_inasistencia_sin_reporte(fases, settings, tmp_path):
    """[AC1-005] Inasistencia del solicitante."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)

    try:
        with fases.ejecucion():
            # Como Pablo, registrar en el check-out del bloque que Sofía no asistió.
            client.post(url("checkout_apoyo", ticket.ticket), {"asistencia": "no", "accion": "asistencia"})

        with fases.verificacion():
            # El check-out del bloque queda registrado como inasistencia.
            checkout = _checkout(ticket)
            assert checkout is not None and checkout.asistio is False
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC2 — Datos del reporte
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac2_001_reporte_con_tipo_descripcion_y_foto(fases, settings, tmp_path):
    """[AC2-001] Reporte enviado con tipo, descripción y fotografía (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # El tipo que ofrece el formulario en primer lugar.
        tipos = _tipos(_recuadro(_abrir_listado(client, ticket), "microfonos"), "microfonos")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
            # Abrir el reporte de incidentes del bloque en `/apoyo/checkout/<código>/integridad/`.
            respuesta = client.get(url("reporte_integridad", ticket.ticket))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe un reporte de incidente del bloque con la descripción `"Falta un micrófono de solapa"`,
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")]
            assert "Falta un micrófono de solapa" in dom(respuesta).primero("main").texto
            # con una fotografía de contenido idéntico al de `microfono.png`
            assert _evidencia(ticket, "microfonos") == _bytes(reporte["foto_microfonos"])
            # y con el tipo elegido.
            assert tipos, "El formulario no ofrece un tipo de incidente"
            assert tipos[0][1] in dom(respuesta).primero("main").texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac2_002_campos_del_reporte(fases, settings, tmp_path):
    """[AC2-002] Campos del formulario de reporte."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)

    try:
        with fases.ejecucion():
            # Como Pablo, abrir el listado del check-out del bloque
            respuesta = _abrir_listado(client, ticket)
            # y leer el recuadro de `"¿Los micrófonos quedaron guardados?"`.
            recuadro = _recuadro(respuesta, "microfonos")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El `<label>` `"Observación del incumplimiento"` está vinculado por su `for` a un campo de texto largo, la descripción.
            descripcion = _campo(recuadro, "Observación del incumplimiento")
            assert descripcion is not None and descripcion.tag == "textarea"
            # El `<label>` `"Foto de integridad"` está vinculado por su `for` a un campo de archivo que acepta imágenes, la evidencia fotográfica.
            evidencia = _campo(recuadro, "Foto de integridad")
            assert evidencia is not None and evidencia.attrs.get("type") == "file"
            assert "image/" in evidencia.attrs.get("accept", "")
            # El `<label>` `"Tipo de incidente"` está vinculado por su `for` a un campo.
            assert _campo(recuadro, "Tipo de incidente") is not None, "El reporte no pide el tipo de incidente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac2_003_evidencia_que_no_es_una_fotografia(fases, settings, tmp_path):
    """[AC2-003] Evidencia que no es una fotografía válida."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Tres evidencias no válidas: un texto llamado `microfono.png`, una imagen GIF y una imagen PNG de más de 5 MB.
        texto = SimpleUploadedFile("microfono.png", b"esto no es una imagen", content_type="image/png")
        gif = _imagen("microfono.gif", formato="GIF")
        pesada = _imagen_pesada("microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, con el texto como evidencia.
            con_texto = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, {"foto_microfonos": texto})
            # Enviarlo de nuevo con la imagen GIF como evidencia.
            con_gif = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, {"foto_microfonos": gif})
            # Enviarlo una tercera vez con la imagen de más de 5 MB como evidencia.
            con_pesada = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, {"foto_microfonos": pesada})

        with fases.verificacion():
            # La primera respuesta señala un error solo en la evidencia.
            assert list(_errores(con_texto, "microfonos")) == ["foto"]
            # La segunda y la tercera señalan en la evidencia `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."`.
            assert "Usa una imagen JPEG, PNG o WebP de hasta 5 MB." in _errores(con_gif, "microfonos").get("foto", [])
            assert "Usa una imagen JPEG, PNG o WebP de hasta 5 MB." in _errores(con_pesada, "microfonos").get("foto", [])
            # No se registra el check-out del bloque.
            assert _checkout(ticket) is None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC3 — Tipo de incidente predefinido
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac3_001_tipo_elegido_de_la_lista(fases, settings, tmp_path):
    """[AC3-001] Tipo elegido de la lista (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, abrir el listado del check-out del bloque y leer el tipo de incidente del reporte de `"¿Los micrófonos quedaron guardados?"`.
            recuadro = _recuadro(_abrir_listado(client, ticket), "microfonos")
            control, tipos = _control_tipo(recuadro, "microfonos"), _tipos(recuadro, "microfonos")
            # Enviar el check-out con ese reporte y el último tipo de la lista
            elegido = {"tipo_microfonos": tipos[-1][0]} if tipos else {}
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, elegido)
            # y abrir el reporte de incidentes del bloque en `/apoyo/checkout/<código>/integridad/`.
            respuesta = client.get(url("reporte_integridad", ticket.ticket))

        with fases.verificacion():
            # El tipo de incidente es una lista de opciones y no un campo de texto.
            assert control is not None, "El reporte no ofrece un tipo de incidente"
            assert control.tag == "select" or control.attrs.get("type") == "radio"
            # La lista ofrece al menos dos tipos distintos.
            assert len({texto for _valor, texto in tipos}) >= 2
            # El reporte de incidente muestra el último tipo de la lista.
            assert tipos[-1][1] in dom(respuesta).primero("main").texto
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac3_002_tipo_fuera_de_la_lista(fases, settings, tmp_path):
    """[AC3-002] Tipo que no está en la lista."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, pero con el tipo `"Cualquier cosa"`.
            respuesta = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, {"tipo_microfonos": "Cualquier cosa"})

        with fases.verificacion():
            # La respuesta señala un error solo en el tipo de incidente.
            assert list(_errores(respuesta, "microfonos")) == ["tipo"], "El servidor no revisa el tipo de incidente"
            # No se registra el check-out del bloque.
            assert _checkout(ticket) is None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC4 — Check-out sujeto al reporte completo
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac4_001_reporte_incompleto(fases, settings, tmp_path):
    """[AC4-001] Reporte al que le falta un dato (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte sin la descripción.
            sin_descripcion = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, _sin(reporte, "observacion"))
            # Enviarlo de nuevo con una descripción de solo espacios.
            con_espacios = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, {"observacion_microfonos": " " * 20})
            # Enviarlo una tercera vez con la descripción y sin la evidencia fotográfica.
            sin_foto = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, _sin(reporte, "foto"))
            # Enviarlo una cuarta vez con la descripción y la evidencia, y sin el tipo de incidente.
            sin_tipo = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, _sin(reporte, "tipo"))

        with fases.verificacion():
            # La primera y la segunda respuesta señalan solo en la descripción `"Describe el incumplimiento con al menos 10 caracteres."`.
            assert _errores(sin_descripcion, "microfonos") == {"observacion": ["Describe el incumplimiento con al menos 10 caracteres."]}
            assert _errores(con_espacios, "microfonos") == {"observacion": ["Describe el incumplimiento con al menos 10 caracteres."]}
            # La tercera señala solo en la evidencia `"Adjunta una foto de integridad para esta respuesta No."`.
            assert _errores(sin_foto, "microfonos") == {"foto": ["Adjunta una foto de integridad para esta respuesta No."]}
            # La cuarta señala un error solo en el tipo de incidente.
            assert list(_errores(sin_tipo, "microfonos")) == ["tipo"], "El check-out se cerró con un reporte sin tipo de incidente"
            # No se registra el check-out del bloque.
            assert _checkout(ticket) is None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac4_002_reporte_completado_tras_el_rechazo(fases, settings, tmp_path):
    """[AC4-002] Reporte completado después de un rechazo."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Un envío anterior de Pablo, rechazado porque ese reporte no tenía descripción.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, _sin(reporte, "observacion"))
        assert _checkout(ticket) is None, "El Setup esperaba un envío rechazado"

    try:
        with fases.ejecucion():
            # Como Pablo, enviar de nuevo el check-out con ese reporte completo.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)

        with fases.verificacion():
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # El bloque tiene exactamente un reporte de incidente.
            assert len(_incidentes(ticket)) == 1
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac4_003_un_reporte_completo_y_otro_incompleto(fases, settings, tmp_path):
    """[AC4-003] Dos problemas, uno con su reporte completo y otro incompleto."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
        reporte_basura = _reporte(client, ticket, "basura", "Quedó basura en el piso", "piso.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en las dos preguntas, el reporte de `"¿La sala está sin basura ni objetos personales?"` completo y el de `"¿Los micrófonos quedaron guardados?"` sin descripción.
            respuesta = _enviar(client, ticket, {"basura": "no", "microfonos": "no"}, reporte_basura, _sin(reporte, "observacion"))

        with fases.verificacion():
            # La respuesta señala un error solo en la descripción del reporte de `"¿Los micrófonos quedaron guardados?"`.
            assert list(_errores(respuesta, "microfonos")) == ["observacion"]
            assert _errores(respuesta, "basura") == {}
            # No se registra el check-out del bloque.
            assert _checkout(ticket) is None
            # No existe ningún reporte de incidente del bloque.
            assert _incidentes(ticket) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC5 — Reporte visible para el administrador
# ---------------------------------------------------------------------------

def test_ac5_001_reporte_visible_para_el_administrador(fases, settings, tmp_path):
    """[AC5-001] Reporte recién enviado, visto por la administradora (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        cliente_admin = cliente(andrea)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
            # Como Andrea, abrir `/configuracion/checkout/incidencias/`, entrar a la incidencia
            detalles = _detalles_admin(cliente_admin)
            raiz = dom(detalles[0]) if detalles else None
            # y descargar su foto de integridad.
            enlace = next((a for a in raiz.buscar("a") if a.texto == "Descargar foto de integridad"), None) if raiz else None
            foto = _contenido(cliente_admin.get(enlace.attrs["href"])) if enlace else None

        with fases.verificacion():
            # Andrea ve exactamente una incidencia.
            assert len(detalles) == 1
            # La incidencia muestra la pregunta `"¿Los micrófonos quedaron guardados?"`
            texto = raiz.primero("main").texto
            assert "¿Los micrófonos quedaron guardados?" in texto
            # y la descripción `"Falta un micrófono de solapa"`,
            assert "Falta un micrófono de solapa" in texto
            # con una fotografía de contenido idéntico al de `microfono.png`,
            assert foto == _bytes(reporte["foto_microfonos"])
            # asociada al bloque `"05/04/2027 · 08:10–09:40"`
            assert ficha(raiz)["Bloque"] == "05/04/2027 · 08:10–09:40"
            # y a la solicitante `"Sofía Solicitante"`.
            assert ficha(raiz)["Solicitante"] == "Sofía Solicitante"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac5_002_bloque_y_solicitante_exactos(fases, settings, tmp_path):
    """[AC5-002] Incidentes en el segundo bloque de una reserva de dos y en el de otro solicitante."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 14:00.
        reloj = _Reloj(time(14, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con los bloques de 08:10 a 09:40 y de 09:40 a 11:10, terminados y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [primero, segundo] = _reserva(sofia, area, "08:10", "09:40")
        # Una reserva confirmada de Bruno Díaz para el lunes 2027-04-05, con el bloque de 11:10 a 12:40, terminado y sin check-out.
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[area])
        [tercero] = _reserva(bruno, area, "11:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        cliente_admin = cliente(andrea)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, segundo, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
        reporte_basura = _reporte(client, tercero, "basura", "Quedó basura en el piso", "piso.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar sin problemas el check-out del bloque de las 08:10.
            _enviar(client, primero, {"basura": "si", "microfonos": "si"})
            # Enviar el del bloque de las 09:40 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte.
            _enviar(client, segundo, {"basura": "si", "microfonos": "no"}, reporte)
            # Enviar el del bloque de las 11:10 con `"No"` en `"¿La sala está sin basura ni objetos personales?"` y su reporte.
            _enviar(client, tercero, {"basura": "no", "microfonos": "si"}, reporte_basura)
            # Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a cada incidencia.
            incidencias = [dom(r) for r in _detalles_admin(cliente_admin)]

        with fases.verificacion():
            # Andrea ve exactamente dos incidencias: el bloque de las 08:10 no tiene ninguna.
            assert len(incidencias) == 2
            # La que dice `"Falta un micrófono de solapa"` es de `"Sofía Solicitante"` y del bloque `"05/04/2027 · 09:40–11:10"`.
            [microfono] = [i for i in incidencias if "Falta un micrófono de solapa" in i.texto]
            assert ficha(microfono)["Solicitante"] == "Sofía Solicitante"
            assert ficha(microfono)["Bloque"] == "05/04/2027 · 09:40–11:10"
            # La que dice `"Quedó basura en el piso"` es de `"Bruno Díaz"` y del bloque `"05/04/2027 · 11:10–12:40"`.
            [basura] = [i for i in incidencias if "Quedó basura en el piso" in i.texto]
            assert ficha(basura)["Solicitante"] == "Bruno Díaz"
            assert ficha(basura)["Bloque"] == "05/04/2027 · 11:10–12:40"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, las reservas, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, bruno, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac5_003_acceso_sin_permiso_al_reporte(fases, settings, tmp_path):
    """[AC5-003] Consulta sin sesión, como el solicitante responsable o como validador."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Las direcciones del reporte: la lista de incidencias, su detalle, el reporte del personal de apoyo y la fotografía.
        registro = _checkout(ticket)
        direcciones = [url("incidencias_checkout_admin"), url("detalle_incidencias_admin", registro.pk),
                       url("reporte_integridad", ticket.ticket), url("foto_integridad", registro.fotos.get().pk)]
        # Un cliente HTTP sin sesión, otro con la sesión de Sofía y otro con la de la validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        clientes = [cliente(), cliente(sofia), cliente(valeria)]

    try:
        with fases.ejecucion():
            # Con cada uno de los tres clientes, pedir cada una de esas direcciones.
            respuestas = [c.get(direccion) for c in clientes for direccion in direcciones]

        with fases.verificacion():
            # Ninguna de las respuestas retorna código HTTP `200 OK`.
            assert [r.status_code for r in respuestas if r.status_code == 200] == []
            # Ninguna de las respuestas contiene la descripción `"Falta un micrófono de solapa"`.
            assert not any("Falta un micrófono de solapa".encode() in _contenido(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, *clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, valeria], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac5_004_descripcion_con_codigo(fases, settings, tmp_path):
    """[AC5-004] Descripción con código HTML o JavaScript."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        cliente_admin = cliente(andrea)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"<script>alert(1)</script> Falta un micrófono"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "<script>alert(1)</script> Falta un micrófono", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"

    try:
        with fases.ejecucion():
            # Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a la incidencia.
            respuesta = _detalles_admin(cliente_admin)[0]
            html = respuesta.content.decode()

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página no contiene `<script>alert(1)</script>`.
            assert "<script>alert(1)</script>" not in html
            # La descripción aparece escapada, como `&lt;script&gt;alert(1)&lt;/script&gt; Falta un micrófono`.
            assert "&lt;script&gt;alert(1)&lt;/script&gt; Falta un micrófono" in html
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC6 — Autor, fecha y reporte no editable
# ---------------------------------------------------------------------------

def test_ac6_001_autor_fecha_y_hora_del_reporte(fases, settings, tmp_path):
    """[AC6-001] Autor, fecha y hora del reporte (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 21:30.
        reloj = _Reloj(time(21, 30))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        cliente_admin = cliente(andrea)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
            # Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a la incidencia.
            detalles = _detalles_admin(cliente_admin)

        with fases.verificacion():
            # El reporte guardado tiene a Pablo como autor
            registro = _checkout(ticket)
            assert registro is not None and registro.registrado_por == pablo
            # y la fecha y hora del lunes 2027-04-05 a las 21:30.
            assert registro.registrado_en == timezone.make_aware(datetime(2027, 4, 5, 21, 30))
            # La incidencia muestra `"Por pablo@uach.cl el 05/04/2027 21:30"`.
            assert ficha(dom(detalles[0]))["Registrado"] == "Por pablo@uach.cl el 05/04/2027 21:30"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac6_002_autor_y_hora_no_falsificables(fases, settings, tmp_path):
    """[AC6-002] Autor y hora enviados en la petición."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Otra cuenta de personal de apoyo, Paula Rivas.
        paula = _persona("paula@uach.cl", "Paula", "Rivas", rol="APOYO")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, agregando a la petición a Paula en `registrado_por` y `2027-01-01 08:00` en `registrado_en`.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte,
                    {"registrado_por": paula.pk, "registrado_en": "2027-01-01 08:00"})

        with fases.verificacion():
            # El reporte guardado tiene a Pablo como autor
            registro = _checkout(ticket)
            assert registro is not None and registro.registrado_por == pablo
            # y la fecha y hora del lunes 2027-04-05 a las 10:00.
            assert registro.registrado_en == timezone.make_aware(datetime(2027, 4, 5, 10, 0))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, paula, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac6_003_reporte_no_editable_por_su_autor(fases, settings, tmp_path):
    """[AC6-003] Intento del autor de cambiar el reporte recién enviado."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Reloj fijado en el lunes 2027-04-05 a las 10:05.
        reloj.mover(time(10, 5))

    try:
        with fases.ejecucion():
            # Como Pablo, modificar el check-out en `/apoyo/checkout/<código>/editar/` con la descripción `"No faltaba ningún micrófono"` y otra fotografía en el reporte.
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte,
                    {"observacion_microfonos": "No faltaba ningún micrófono", "foto_microfonos": _imagen("otra.png")},
                    vista="editar_checkout")

        with fases.verificacion():
            # El reporte conserva la descripción `"Falta un micrófono de solapa"`
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")], "El reporte cambió después del envío"
            # y la fotografía `microfono.png`.
            assert _evidencia(ticket, "microfonos") == _bytes(reporte["foto_microfonos"])
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac6_004_respuesta_corregida_tras_el_envio(fases, settings, tmp_path):
    """[AC6-004] Check-out corregido a «Sí» después de enviar el reporte."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Reloj fijado en el lunes 2027-04-05 a las 10:05.
        reloj.mover(time(10, 5))

    try:
        with fases.ejecucion():
            # Como Pablo, modificar el check-out en `/apoyo/checkout/<código>/editar/` con `"Sí"` en `"¿Los micrófonos quedaron guardados?"`.
            _enviar(client, ticket, {"basura": "si", "microfonos": "si"}, vista="editar_checkout")

        with fases.verificacion():
            # El bloque tiene exactamente un reporte de incidente, con la descripción `"Falta un micrófono de solapa"`.
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")], "El incidente desapareció después del envío"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac6_005_reporte_no_editable_por_otras_cuentas(fases, settings, tmp_path):
    """[AC6-005] Intento de otra cuenta de apoyo y de la administradora de cambiar el reporte."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Reloj fijado en el lunes 2027-04-05 a las 10:05.
        reloj.mover(time(10, 5))
        # Otra cuenta de personal de apoyo, Paula Rivas, y la administradora Andrea Muñoz, cada una con la sesión iniciada en su cliente HTTP.
        paula = _persona("paula@uach.cl", "Paula", "Rivas", rol="APOYO")
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        cliente_paula, cliente_admin = cliente(paula), cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Paula, enviar a `/apoyo/checkout/<código>/editar/` el check-out con la descripción `"No faltaba ningún micrófono"`
            cambio = {"observacion_microfonos": "No faltaba ningún micrófono"}
            de_paula = _enviar(cliente_paula, ticket, {"basura": "si", "microfonos": "no"}, reporte, cambio, vista="editar_checkout")
            # y enviar lo mismo como Andrea.
            de_andrea = _enviar(cliente_admin, ticket, {"basura": "si", "microfonos": "no"}, reporte, cambio, vista="editar_checkout")

        with fases.verificacion():
            # La petición de Paula retorna código HTTP `403 Forbidden`.
            assert de_paula.status_code == 403
            # La de Andrea la redirige a `/apoyo/entrar/`.
            assert de_andrea.status_code == 302 and de_andrea.url.startswith("/apoyo/entrar/")
            # El reporte conserva la descripción `"Falta un micrófono de solapa"`
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")]
            # y a Pablo como autor, sin edición.
            registro = _checkout(ticket)
            assert registro.registrado_por == pablo and registro.editado_por is None
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, cliente_paula, cliente_admin)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, paula, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac6_006_inasistencia_tras_el_envio(fases, settings, tmp_path):
    """[AC6-006] Check-out corregido a inasistencia después de enviar el reporte."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Reloj fijado en el lunes 2027-04-05 a las 10:05.
        reloj.mover(time(10, 5))

    try:
        with fases.ejecucion():
            # Como Pablo, abrir la edición del check-out y cambiar la asistencia a `"No, no asistió"`.
            client.post(url("editar_checkout", ticket.ticket), {"asistencia": "no"})

        with fases.verificacion():
            # El bloque conserva el incidente de `"¿Los micrófonos quedaron guardados?"` con la descripción `"Falta un micrófono de solapa"`.
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")], "El incidente desapareció después del envío"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC7 — Aviso al administrador
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac7_001_aviso_al_administrador(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC7-001] Aviso de un incidente recién generado (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz (`andrea@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
            # Leer los correos enviados a `andrea@uach.cl`.
            correos = _correos_a("andrea@uach.cl")

        with fases.verificacion():
            # Andrea recibe exactamente un correo.
            assert len(correos) == 1, f"La administradora recibió {len(correos)} avisos del incidente"
            # El correo nombra el bloque de las `08:10`
            assert "08:10" in correos[0].body
            # y a la solicitante `"Sofía Solicitante"`.
            assert "Sofía Solicitante" in correos[0].body
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac7_002_destinatarios_del_aviso(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC7-002] Varias cuentas de administración y de otros roles."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # Las administradoras activas Andrea Muñoz (`andrea@uach.cl`) y Olga Paz (`olga@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        olga = _persona("olga@uach.cl", "Olga", "Paz", rol="ADMINISTRADOR")
        # El administrador Beto Soto (`beto@uach.cl`), con la cuenta desactivada.
        beto = _persona("beto@uach.cl", "Beto", "Soto", rol="ADMINISTRADOR", is_active=False)
        # La validadora Valeria Vidal (`valeria@uach.cl`).
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
            # y leer los destinatarios de los correos enviados.
            destinatarios = sorted(correo for m in mail.outbox for correo in m.recipients())

        with fases.verificacion():
            # Los destinatarios son exactamente `andrea@uach.cl` y `olga@uach.cl`.
            assert destinatarios == ["andrea@uach.cl", "olga@uach.cl"]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea, olga, beto, valeria], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac7_003_aviso_solo_cuando_hay_incidente(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC7-003] Check-out rechazado, check-out sin problemas y check-out con un incidente."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 12:00.
        reloj = _Reloj(time(12, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con los bloques de 08:10 a 09:40 y de 09:40 a 11:10, terminados y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [primero, segundo] = _reserva(sofia, area, "08:10", "09:40")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz (`andrea@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, segundo, "microfonos", "Falta un micrófono de solapa", "microfono.png")

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out del bloque de las 08:10 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte sin descripción.
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, primero, {"basura": "si", "microfonos": "no"}, _sin(reporte, "observacion"))
            # Enviarlo de nuevo con `"Sí"` en las dos preguntas
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, primero, {"basura": "si", "microfonos": "si"})
            # y contar los correos a `andrea@uach.cl`.
            antes = len(_correos_a("andrea@uach.cl"))
            # Enviar el check-out del bloque de las 09:40 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, segundo, {"basura": "si", "microfonos": "no"}, reporte)
            # y volver a contarlos.
            despues = len(_correos_a("andrea@uach.cl"))

        with fases.verificacion():
            # El bloque de las 08:10 queda registrado sin incidentes y el de las 09:40 con uno.
            assert _checkout(primero) is not None and _incidentes(primero) == []
            assert len(_incidentes(segundo)) == 1
            # Los dos envíos del bloque de las 08:10 no avisan a Andrea.
            assert antes == 0
            # El del bloque de las 09:40 le envía un correo.
            assert despues == 1, "El incidente no generó un aviso"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac7_004_falla_del_correo(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC7-004] Falla del servidor de correo al avisar."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz (`andrea@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # El servidor de correo falla en cada envío.
        sin_salir, parche = _correo_caido()

    try:
        with fases.ejecucion():
            # Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)

        with fases.verificacion():
            # La respuesta redirige a los bloques del día, como en un envío normal.
            assert respuesta.status_code == 302 and respuesta.url.startswith("/apoyo/")
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # El bloque tiene exactamente un reporte de incidente.
            assert len(_incidentes(ticket)) == 1
            # El sistema intentó avisar a `andrea@uach.cl`.
            assert sin_salir == ["andrea@uach.cl"], "El sistema no intentó avisar del incidente"
    finally:
        with fases.teardown():
            # Restaurar el servidor de correo de las pruebas.
            parche.stop()
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac7_005_incidente_generado_por_una_correccion(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC7-005] Incidente generado al corregir una respuesta."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz (`andrea@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # El check-out del bloque, enviado por Pablo a las 10:00 con las dos preguntas en `"Sí"`.
        _enviar(client, ticket, {"basura": "si", "microfonos": "si"})
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        # Reloj adelantado a las 10:05.
        reloj.mover(time(10, 5))

    try:
        with fases.ejecucion():
            # Como Pablo, corregir la respuesta de `"¿Los micrófonos quedaron guardados?"` a `"No"`, con su reporte completo, y leer los correos de Andrea.
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte, vista="editar_checkout")
            correos = _correos_a("andrea@uach.cl")

        with fases.verificacion():
            # El bloque tiene un incidente.
            assert len(_incidentes(ticket)) == 1, "La corrección no generó el incidente"
            # Andrea recibió un solo aviso.
            assert len(correos) == 1, f"La administradora recibió {len(correos)} avisos del incidente"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC8 — Respaldo en el navegador ante cortes de internet
# ---------------------------------------------------------------------------

def test_ac8_001_reporte_conservado_sin_internet(fases, settings, tmp_path):
    """[AC8-001] Reporte a medio escribir cuando se corta internet (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # El listado del check-out del bloque abierto en el navegador de Pablo.
        navegador = Navegador(client)
        abierto = _abrir_listado(client, ticket)
        navegador.abrir(abierto)

    try:
        with fases.ejecucion():
            # Como Pablo, responder `"No"` en `"¿Los micrófonos quedaron guardados?"` y escribir en su reporte la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el tipo;
            escrito = _reporte_escrito(abierto, "microfonos", "Falta un micrófono de solapa")
            navegador.hacer(*escrito)
            # cortar la conexión y, cuando vuelve, recargar la página.
            navegador.hacer(("cortar",))
            navegador.abrir(_abrir_listado(client, ticket))

        with fases.verificacion():
            # El reporte de incidente vuelve a aparecer abierto,
            assert navegador.se_ve("observacion_microfonos"), "El reporte aparece cerrado"
            # con la respuesta `"No"`, la descripción `"Falta un micrófono de solapa"` y el tipo, si lo tenía.
            assert {campo: navegador.campos().get(campo) for _, campo, _ in escrito} == {campo: valor for _, campo, valor in escrito}
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac8_002_envio_al_volver_internet(fases, settings, tmp_path):
    """[AC8-002] Envío del reporte guardado cuando vuelve internet."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # El listado completo guardado en el navegador de Pablo sin conexión, con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte: la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el primer tipo.
        navegador = Navegador(client)
        _llenar_sin_conexion(navegador, _abrir_listado(client, ticket))
        assert navegador.recuerda("Falta un micrófono de solapa"), "El Setup no dejó la copia en el navegador"
        fotos = {"foto_microfonos": _imagen("microfono.png", color=(20, 90, 160)), "foto_final": _imagen("final.png")}

    try:
        with fases.ejecucion():
            # Recuperar la conexión y recargar la página, volver a elegir las fotografías y enviar el check-out guardado.
            navegador.abrir(_abrir_listado(client, ticket))
            navegador.enviar(url("checkout_apoyo", ticket.ticket), fotos)

        with fases.verificacion():
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # El bloque tiene exactamente un reporte de incidente, con la descripción `"Falta un micrófono de solapa"`.
            assert _incidentes(ticket) == [("microfonos", "Falta un micrófono de solapa")]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


def test_ac8_003_reintento_de_un_envio_que_llego(fases, settings, tmp_path, django_capture_on_commit_callbacks):
    """[AC8-003] Reintento de un envío que sí había llegado."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # La administradora Andrea Muñoz (`andrea@uach.cl`).
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        # Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
        reporte = _reporte(client, ticket, "microfonos", "Falta un micrófono de solapa", "microfono.png")
        # Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
        with django_capture_on_commit_callbacks(execute=True):
            _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)
        assert _checkout(ticket) is not None, "El Setup no pudo registrar el check-out"
        avisos = len(_correos_a("andrea@uach.cl"))

    try:
        with fases.ejecucion():
            # Como Pablo, repetir el mismo envío, como lo haría un navegador que no alcanzó a recibir la respuesta.
            with django_capture_on_commit_callbacks(execute=True):
                _enviar(client, ticket, {"basura": "si", "microfonos": "no"}, reporte)

        with fases.verificacion():
            # El bloque tiene exactamente un reporte de incidente.
            assert len(_incidentes(ticket)) == 1
            # El reintento no envía otro correo a `andrea@uach.cl`.
            assert len(_correos_a("andrea@uach.cl")) == avisos
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia, andrea], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.mark.vigilar_en_produccion
def test_ac8_004_copia_borrada_tras_el_envio(fases, settings, tmp_path):
    """[AC8-004] Copia del navegador después de registrar el reporte."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj fijado en el lunes 2027-04-05 a las 10:00.
        reloj = _Reloj(time(10, 0))
        # El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
        listado = _publicar_listado("basura", "microfonos")
        # Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
        area = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[area])
        [ticket] = _reserva(sofia, area, "08:10")
        # El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        client = cliente(pablo)
        # El listado completo guardado en el navegador de Pablo sin conexión, con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte: la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el primer tipo.
        navegador = Navegador(client)
        _llenar_sin_conexion(navegador, _abrir_listado(client, ticket))
        assert navegador.recuerda("Falta un micrófono de solapa"), "El Setup no dejó la copia en el navegador"
        fotos = {"foto_microfonos": _imagen("microfono.png", color=(20, 90, 160)), "foto_final": _imagen("final.png")}

    try:
        with fases.ejecucion():
            # Recuperar la conexión, enviar el check-out guardado y volver a abrir su página.
            navegador.hacer(("volver",))
            navegador.enviar(url("checkout_apoyo", ticket.ticket), fotos)
            navegador.abrir(client.get(url("checkout_apoyo", ticket.ticket)))

        with fases.verificacion():
            # El check-out del bloque queda registrado.
            assert _checkout(ticket) is not None
            # El navegador ya no guarda la copia del reporte.
            assert not navegador.recuerda("Falta un micrófono de solapa"), "La copia sigue guardada"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el listado de check-out que venía en la base.
            _restaurar_listado(listado)
            # Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
            _limpiar([pablo, sofia], area)
            # Borrar los archivos subidos.
            shutil.rmtree(tmp_path, ignore_errors=True)
