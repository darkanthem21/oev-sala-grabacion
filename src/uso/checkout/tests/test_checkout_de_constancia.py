"""US-15: Checkout de constancia."""

import io
import os
import struct
import zlib
from datetime import datetime, time, timedelta
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image

from agenda.models import Bloque
from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
from personas.models import Rol
from solicitudes.models import Solicitud, SolicitudBloque
from uso.checkout.models import Checkout, FormularioCheckout, FotoIntegridad
from uso.checkout.tests.navegador import Navegador
from utiles_pruebas import (
    avisos, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, fecha_base, ficha, filas_de_tabla, jornada_semanal, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us15]

EstadoV, EstadoC = Solicitud.EstadoValidacion, Solicitud.EstadoConfirmacion
REGISTRADO = "Check-out registrado con sus respuestas y evidencias."
REVISAR = "Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."
OBSERVACION = "La sala quedó ordenada, limpia y con los equipos apagados."
OBLIGATORIO = "Este campo es obligatorio."
INCUMPLE = "Quedaron dos sillas fuera de lugar."
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre")


def _reloj_en(fecha, hora):
    """Fija la hora del servidor, en la hora de Santiago, en `fecha` a `hora`."""
    return mock.patch("django.utils.timezone.now", return_value=timezone.make_aware(datetime.combine(fecha, hora)))


def _plazo_vencido():
    """Reloj recién pasados los 10 minutos para corregir un check-out registrado ahora:
    hasta entonces la ausencia no cuenta como inasistencia (ADR-G-05)."""
    return mock.patch("django.utils.timezone.now", return_value=timezone.now() + timedelta(minutes=10, seconds=1))


def _dia_habil_anterior():
    """El último día hábil antes de hoy: una reserva de sábado o domingo no existe en el sistema."""
    fecha = timezone.localdate() - timedelta(days=1)
    while fecha.weekday() >= 5:
        fecha -= timedelta(days=1)
    return fecha


def _imagen(nombre="foto.png", formato="PNG"):
    """Un archivo de imagen en memoria, listo para enviarse en un formulario."""
    imagen = Image.new("RGB", (16, 16), (200, 120, 40))
    datos = io.BytesIO()
    imagen.save(datos, format=formato)
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type=f"image/{formato.lower()}")


def _imagen_de(tamano, nombre="final.png"):
    """Una imagen PNG válida de exactamente `tamano` bytes, rellenada con un bloque de texto."""
    datos = io.BytesIO()
    Image.new("RGB", (16, 16), (200, 120, 40)).save(datos, format="PNG")
    png = datos.getvalue()
    fin = png.rfind(b"IEND") - 4
    relleno = b"Comment\x00" + b"x" * (tamano - len(png) - 12 - 8)
    bloque = struct.pack(">I", len(relleno)) + b"tEXt" + relleno + struct.pack(">I", zlib.crc32(b"tEXt" + relleno))
    return SimpleUploadedFile(nombre, png[:fin] + bloque + png[fin:], content_type="image/png")


def _foto_de_camara(fondo, color, nombre):
    """Una foto JPEG con `fondo` y un cuadrado de `color` en el centro, para reconocerla después."""
    imagen = fondo.copy()
    ancho, alto = imagen.size
    imagen.paste(color, (ancho // 2 - 300, alto // 2 - 300, ancho // 2 + 300, alto // 2 + 300))
    datos = io.BytesIO()
    imagen.save(datos, format="JPEG", quality=85)
    return SimpleUploadedFile(nombre, datos.getvalue(), content_type="image/jpeg")


def _es_la_foto(archivo, color):
    """Si la foto guardada tiene ese color en el centro, con el margen que deja la compresión."""
    with Image.open(archivo.path) as foto:
        centro = foto.convert("RGB").getpixel((foto.width // 2, foto.height // 2))
    return all(abs(a - b) <= 20 for a, b in zip(centro, color))


def _errores(nodo):
    """Los textos de los errores de formulario dentro de `nodo`."""
    return [li.texto for lista in nodo.buscar("ul", clase="errorlist") for li in lista.buscar("li")]


def _errores_de(raiz, campo):
    """Los errores que la página muestra junto al campo `campo`, en el elemento que lo contiene."""
    nodo = next((n for n in raiz.buscar() if n.attrs.get("name") == campo and n.tag in ("input", "textarea")), None)
    return _errores(nodo.padre) if nodo is not None else None


def _reserva(solicitante, area, fecha=None, horas=("08:10",), estado=EstadoV.ACEPTADA,
             confirmacion=EstadoC.CONFIRMADA):
    """Una reserva (por defecto confirmada y del día hábil anterior, así que su bloque ya terminó).

    Los bloques se agregan con `bulk_create`, sin las reglas del modelo, para
    poder fijar reservas en fechas pasadas."""
    fecha = fecha or _dia_habil_anterior()
    dia = fecha.weekday() if fecha.weekday() < 5 else 0
    solicitud = Solicitud.objects.create(solicitante=solicitante, area=area, fecha=fecha, motivo="Grabación")
    SolicitudBloque.objects.bulk_create([
        SolicitudBloque(solicitud=solicitud, bloque=Bloque.objects.get(
            activo=True, dia=dia, inicio=time(*map(int, h.split(":"))), **jornada_semanal(Bloque)))
        for h in horas])
    Solicitud.objects.filter(pk=solicitud.pk).update(estado_validacion=estado, estado_confirmacion=confirmacion)
    solicitud.refresh_from_db()
    return solicitud


def _codigo(solicitud, indice=0):
    return list(solicitud.solicitudes_bloques.order_by("bloque__inicio"))[indice].ticket


def _preguntas():
    """Los identificadores de las preguntas del listado vigente."""
    return [p["id"] for s in FormularioCheckout.cargar().secciones for p in s["preguntas"]]


def _envio(cumple=True, **extra):
    """El formulario completo de un check-out con asistencia: todas las respuestas, cierre y foto final."""
    datos = {"asistencia": "si", "revision": str(FormularioCheckout.cargar().revision), "hora_salida": "09:45",
             "observaciones": OBSERVACION, "foto_final": _imagen("final.png")}
    datos.update({f"respuesta_{p}": "si" if cumple else "no" for p in _preguntas()})
    datos.update(extra)
    return datos


def _abrir_checklist(client, codigo):
    """La página del checklist, después de indicar que el solicitante asistió."""
    return client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"})


def _checklist_completo(pregunta):
    """Todo lo que se escribe en el checklist: `"No"` con su observación en `pregunta` y `"Sí"` en las demás."""
    respuestas = {f"respuesta_{p}": "no" if p == pregunta else "si" for p in _preguntas()}
    return {**respuestas, f"observacion_{pregunta}": INCUMPLE, "hora_salida": "09:45", "observaciones": OBSERVACION}


def _escribir(campos):
    """Las acciones del navegador que responden y escriben esos campos."""
    return [("escribir", campo, valor) for campo, valor in campos.items()]


def _escenario():
    """Área `"Decanatura"`, solicitante `"Rosa Pérez"` y una cuenta de apoyo con su sesión."""
    area = crear_area("Decanatura")
    rosa = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Pérez")
    apoyo = crear_usuario("apoyo@uach.cl", roles=[Rol.APOYO], nombre="Pedro", apellido="Apoyo")
    return area, rosa, apoyo, cliente(apoyo)


def _limpiar(usuarios, areas):
    """Borra los check-outs de las solicitudes de prueba y luego lo demás."""
    Checkout.objects.filter(ticket__solicitud__solicitante__in=[u for u in usuarios if u]).delete()
    eliminar(usuarios=usuarios, areas=areas)


# ---------------------------------------------------------------------------
# AC1 — Checklist por bloque finalizado
# ---------------------------------------------------------------------------

def test_ac1_001_checklist_al_terminar_el_bloque(fases):
    """[AC1-001] Checklist disponible al terminar el bloque (Happy Path)."""
    with fases.setup():
        # Reloj del servidor fijado el día hábil anterior a las 09:40, el término exacto del bloque de las 08:10.
        anterior = _dia_habil_anterior()
        reloj = _reloj_en(anterior, time(9, 40))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada de ese día a las 08:10 de `"Rosa Pérez"`.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area, fecha=anterior)
        codigo = _codigo(reserva)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/checkout/<código>/`.
            respuesta = client.get(url("checkout_apoyo", codigo))
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el título `"Check-out · <fecha>, 08:10–09:40"`.
            assert respuesta.status_code == 200
            titulo = raiz.primero("h2").texto
            assert titulo.startswith("Check-out ·") and titulo.endswith("08:10–09:40")
            # Muestra el solicitante `"Rosa Pérez"` y el formulario de asistencia.
            assert "Rosa Pérez" in raiz.primero("dl", clase="ficha").texto
            assert raiz.primero("form", id="asistencia-form") is not None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac1_002_items_exigidos_en_el_checklist(fases):
    """[AC1-002] Ítems exigidos en el checklist."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)

    try:
        with fases.ejecucion():
            # Leer la pregunta de asistencia del formulario inicial.
            inicial = dom(client.get(url("checkout_apoyo", codigo)))
            # Enviar `asistencia=si` con `accion=asistencia` y leer las preguntas del listado.
            listado = dom(client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"}))
            preguntas = {fs.primero("legend").texto: fs for fs in listado.buscar("fieldset", clase="checkout-pregunta")}

        with fases.verificacion():
            # La asistencia es la pregunta `"¿Asistió el solicitante a este bloque?"`.
            asistencia = inicial.primero("fieldset", clase="checkout-pregunta")
            assert asistencia.primero("legend").texto == "¿Asistió el solicitante a este bloque?"
            # El listado pregunta por limpieza, daños, faltantes y puntualidad.
            for texto in ("¿La sala está sin basura ni objetos personales?",
                          "¿Las paredes y paneles acústicos están sin daños?",
                          "¿Los equipos y cables están sin daños ni faltantes?",
                          "¿El ingreso se realizó a la hora prevista?"):
                assert texto in preguntas, texto
                # Cada pregunta ofrece `"Sí"` y `"No"` como opciones con su etiqueta.
                opciones = [lb.texto for lb in preguntas[texto].buscar("label") if lb.primero("input", type="radio")]
                assert opciones == ["Sí", "No"], texto
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


def test_ac1_003_bloque_aun_no_terminado(fases, settings, tmp_path):
    """[AC1-003] Bloque aún no terminado."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Reloj del servidor fijado el día hábil anterior a las 09:39:59, un segundo antes del término del bloque de las 08:10.
        anterior = _dia_habil_anterior()
        reloj = _reloj_en(anterior, time(9, 39, 59))
        reloj.start()
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada de ese día a las 08:10.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area, fecha=anterior)
        codigo = _codigo(reserva)
        datos = _envio()

    try:
        with fases.ejecucion():
            # Abrir y enviar el check-out del bloque antes de su término.
            abrir = client.get(url("checkout_apoyo", codigo))
            enviar = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Ambas peticiones responden `404 Not Found`.
            assert abrir.status_code == 404 and enviar.status_code == 404
            # No se registra ningún check-out.
            assert not Checkout.objects.filter(ticket__solicitud=reserva).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])
            # Restaurar el reloj.
            reloj.stop()


def test_ac1_004_bloque_que_no_corresponde_revisar(fases):
    """[AC1-004] Bloque que no corresponde revisar."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada.
        area, rosa, apoyo, client = _escenario()
        # Reservas del día hábil anterior: cancelada (08:10), no confirmada (09:40) y solicitud pendiente (11:10).
        cancelada = _reserva(rosa, area, horas=("08:10",), confirmacion=EstadoC.CANCELADA)
        no_confirmada = _reserva(rosa, area, horas=("09:40",), confirmacion=EstadoC.PENDIENTE)
        pendiente = _reserva(rosa, area, horas=("11:10",), estado=EstadoV.PENDIENTE,
                             confirmacion=EstadoC.NO_HABILITADA)

    try:
        with fases.ejecucion():
            # Abrir el check-out de cada una y de los códigos `"T-999999"` y `"X-01"`.
            codigos = [_codigo(s) for s in (cancelada, no_confirmada, pendiente)] + ["T-999999", "X-01"]
            respuestas = [client.get(url("checkout_apoyo", c)) for c in codigos]

        with fases.verificacion():
            # Todas responden `404 Not Found`.
            assert [r.status_code for r in respuestas] == [404] * 5
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


def test_ac1_005_checkout_restringido_al_personal_de_apoyo(fases, settings, tmp_path):
    """[AC1-005] Check-out restringido al personal de apoyo."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Una reserva confirmada del día hábil anterior y clientes sin sesión, de solicitante y de validador.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        clientes = [cliente(), cliente(rosa), cliente(validador)]
        codigo = _codigo(reserva)
        envios = [_envio() for _ in clientes]

    try:
        with fases.ejecucion():
            # Abrir y enviar el check-out con cada cliente.
            respuestas = [c.get(url("checkout_apoyo", codigo)) for c in clientes]
            respuestas += [c.post(url("checkout_apoyo", codigo), datos) for c, datos in zip(clientes, envios)]

        with fases.verificacion():
            # Todas redirigen con `302` a `/apoyo/entrar/`.
            for respuesta in respuestas:
                assert respuesta.status_code == 302 and respuesta["Location"].startswith("/apoyo/entrar/")
            # No se registra ningún check-out.
            assert not Checkout.objects.exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, *clientes)
            # Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa, validador], [area])


# ---------------------------------------------------------------------------
# AC2 — Ítems obligatorios marcados
# ---------------------------------------------------------------------------

def test_ac2_001_envio_con_todos_los_items(fases, settings, tmp_path):
    """[AC2-001] Envío con todos los ítems respondidos (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo, datos = _codigo(reserva), _envio()

    try:
        with fases.ejecucion():
            # Enviar el check-out con todas las respuestas en `"si"`, la hora de salida, las observaciones y la foto final.
            respuesta = client.post(url("checkout_apoyo", codigo), datos, follow=True)

        with fases.verificacion():
            # Vuelve a los bloques con el aviso `"Check-out registrado con sus respuestas y evidencias."`.
            assert REGISTRADO in avisos(dom(respuesta))
            # Queda un check-out con asistencia y una respuesta `"Sí"` (cumple) por cada pregunta del listado.
            registro = Checkout.objects.filter(ticket__solicitud=reserva).first()
            assert registro is not None and registro.asistio
            assert sorted(registro.respuestas) == sorted(_preguntas())
            assert all(r["cumple"] is True for r in registro.respuestas.values())
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac2_002_items_sin_marcar(fases, settings, tmp_path):
    """[AC2-002] Envío con ítems obligatorios sin marcar."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        datos = _envio()
        del datos["respuesta_basura"]
        ninguna = {k: v for k, v in _envio().items() if not k.startswith("respuesta_")}

    try:
        with fases.ejecucion():
            # Enviar el check-out sin responder `"¿La sala está sin basura ni objetos personales?"`.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)
            # Enviarlo de nuevo sin responder ninguna pregunta del listado.
            sin_respuestas = client.post(url("checkout_apoyo", codigo), ninguna)

        with fases.verificacion():
            # Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
            raiz = dom(respuesta)
            assert respuesta.status_code == 200 and REVISAR in avisos(raiz)
            # La pregunta sin responder muestra el error `"Este campo es obligatorio."`, y las demás no.
            errores = {fs.primero("legend").texto: _errores(fs) for fs in raiz.buscar("fieldset", clase="checkout-pregunta")}
            assert errores.pop("¿La sala está sin basura ni objetos personales?") == [OBLIGATORIO]
            assert not any(errores.values())
            # Sin ninguna respuesta, cada pregunta del listado muestra `"Este campo es obligatorio."`.
            preguntas = dom(sin_respuestas).buscar("fieldset", clase="checkout-pregunta")
            assert len(preguntas) == len(_preguntas())
            assert all(_errores(fs) == [OBLIGATORIO] for fs in preguntas)
            # No se registra el check-out.
            assert not Checkout.objects.filter(ticket__solicitud=reserva).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac2_003_asistencia_sin_indicar(fases, settings, tmp_path):
    """[AC2-003] Asistencia sin indicar."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        datos = _envio()
        del datos["asistencia"]

    try:
        with fases.ejecucion():
            # Enviar el check-out completo pero sin el campo `asistencia`.
            respuesta = client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # Responde `200 OK` con el formulario de asistencia y el error `"Este campo es obligatorio."`.
            assert respuesta.status_code == 200
            asistencia = dom(respuesta).primero("form", id="asistencia-form")
            assert asistencia is not None and _errores(asistencia) == [OBLIGATORIO]
            # No se registra el check-out.
            assert not Checkout.objects.filter(ticket__solicitud=reserva).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac2_004_respuestas_manipuladas(fases, settings, tmp_path):
    """[AC2-004] Respuestas manipuladas."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un envío armado con la revisión vigente del listado, que después el administrador reemplaza por una revisión nueva.
        desactualizado = _envio()
        listado = FormularioCheckout.cargar()
        listado.revision += 1
        listado.save()
        invalido_datos, extra_datos = _envio(respuesta_paredes="quizas"), _envio(respuesta_inventada="no")

    try:
        with fases.ejecucion():
            # Enviar el check-out con `respuesta_paredes=quizas`.
            invalido = client.post(url("checkout_apoyo", codigo), invalido_datos)
            sin_registro = not Checkout.objects.filter(ticket__solicitud=reserva).exists()
            # Enviar el check-out armado con la revisión anterior del listado.
            anterior = client.post(url("checkout_apoyo", codigo), desactualizado)
            sin_registro_anterior = not Checkout.objects.filter(ticket__solicitud=reserva).exists()
            # Enviar el check-out válido con una respuesta extra `respuesta_inventada=no`.
            extra = client.post(url("checkout_apoyo", codigo), extra_datos)

        with fases.verificacion():
            # El valor no válido responde `200 OK` con el aviso de revisión y no registra nada.
            assert invalido.status_code == 200 and REVISAR in avisos(dom(invalido))
            assert sin_registro
            # El envío con la revisión anterior responde `"El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."` y no registra nada.
            assert anterior.status_code == 200
            assert ("El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."
                    in anterior.content.decode("utf-8")), "Se aceptó un envío armado sobre un listado anterior"
            assert sin_registro_anterior
            # El envío con la respuesta extra se acepta (`302`) y esa respuesta no queda en el registro.
            assert extra.status_code == 302
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert "inventada" not in registro.respuestas
            assert sorted(registro.respuestas) == sorted(_preguntas())
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar la revisión del listado y eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            listado.revision -= 1
            listado.save()
            _limpiar([apoyo, rosa], [area])


def test_ac2_005_item_incumplido_sin_antecedentes(fases, settings, tmp_path):
    """[AC2-005] Ítem incumplido sin antecedentes."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        sin_nada = _envio(respuesta_basura="no")
        corta_datos = _envio(respuesta_basura="no", observacion_basura="Falta una", foto_basura=_imagen("basura.png"))
        sin_foto_datos = _envio(respuesta_basura="no", observacion_basura="Quedó basura en el piso")
        justa_datos = _envio(respuesta_basura="no", observacion_basura="Mesa sucia", foto_basura=_imagen("basura.png"))

    try:
        with fases.ejecucion():
            # Enviar el check-out con `"No"` en `"¿La sala está sin basura ni objetos personales?"`, sin observación ni foto.
            respuesta = client.post(url("checkout_apoyo", codigo), sin_nada)
            html = respuesta.content.decode("utf-8")
            # Enviarlo de nuevo con foto y con la observación `"Falta una"`, de 9 caracteres.
            corta = client.post(url("checkout_apoyo", codigo), corta_datos)
            # Enviarlo una tercera vez con la observación `"Quedó basura en el piso"` y sin foto.
            sin_foto = client.post(url("checkout_apoyo", codigo), sin_foto_datos)
            # Leer que no hay check-out y enviarlo una cuarta vez con la observación `"Mesa sucia"`, de 10 caracteres, y su foto.
            registrados = Checkout.objects.filter(ticket__solicitud=reserva).count()
            justa = client.post(url("checkout_apoyo", codigo), justa_datos)

        with fases.verificacion():
            # Responde `200 OK` con `"Describe el incumplimiento con al menos 10 caracteres."`.
            assert respuesta.status_code == 200
            assert "Describe el incumplimiento con al menos 10 caracteres." in html
            # Y con `"Adjunta una foto de integridad para esta respuesta No."`.
            assert "Adjunta una foto de integridad para esta respuesta No." in html
            # El segundo envío también responde `"Describe el incumplimiento con al menos 10 caracteres."`.
            assert corta.status_code == 200
            assert "Describe el incumplimiento con al menos 10 caracteres." in corta.content.decode("utf-8")
            # El tercero responde solo `"Adjunta una foto de integridad para esta respuesta No."`.
            tercero = sin_foto.content.decode("utf-8")
            assert sin_foto.status_code == 200 and "Adjunta una foto de integridad para esta respuesta No." in tercero
            assert "Describe el incumplimiento con al menos 10 caracteres." not in tercero
            # Los tres primeros envíos no registran el check-out.
            assert registrados == 0
            # El cuarto se acepta (`302`) y la observación `"Mesa sucia"` queda guardada con su respuesta.
            assert justa.status_code == 302
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert registro.respuestas["basura"]["observacion"] == "Mesa sucia"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


# ---------------------------------------------------------------------------
# AC3 — Observaciones e imagen de evidencia
# ---------------------------------------------------------------------------

def test_ac3_001_observaciones_y_fotografia(fases, settings, tmp_path):
    """[AC3-001] Observaciones y fotografía de evidencia (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y tres reservas confirmadas del día hábil anterior: a las 08:10, 09:40 y 11:10.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        jpeg, webp = _reserva(rosa, area, horas=("09:40",)), _reserva(rosa, area, horas=("11:10",))
        sin_foto_datos = {k: v for k, v in _envio().items() if k != "foto_final"}
        corta_datos, datos = _envio(observaciones="ok"), _envio()
        jpeg_datos, webp_datos = _envio(foto_final=_imagen("final.jpg", "JPEG")), _envio(foto_final=_imagen("final.webp", "WEBP"))

    try:
        with fases.ejecucion():
            # Leer los campos del listado tras indicar la asistencia.
            listado = dom(client.post(url("checkout_apoyo", codigo), {"asistencia": "si", "accion": "asistencia"}))
            # Enviar el check-out de las 08:10 sin foto final, y con las observaciones `"ok"`, de menos de 10 caracteres.
            sin_foto = client.post(url("checkout_apoyo", codigo), sin_foto_datos)
            corta = client.post(url("checkout_apoyo", codigo), corta_datos)
            # Enviar el check-out de las 08:10 con observaciones y la foto final `final.png`.
            client.post(url("checkout_apoyo", codigo), datos)
            # Enviar el de las 09:40 con una foto final JPEG y el de las 11:10 con una WebP.
            con_jpeg = client.post(url("checkout_apoyo", _codigo(jpeg)), jpeg_datos)
            con_webp = client.post(url("checkout_apoyo", _codigo(webp)), webp_datos)

        with fases.verificacion():
            # El formulario incluye el campo `observaciones` y un campo de archivo `foto_final` que acepta imágenes.
            assert listado.primero("textarea", name="observaciones") is not None
            foto = listado.primero("input", name="foto_final")
            assert foto is not None and foto.attrs.get("type") == "file"
            assert foto.attrs.get("accept") == "image/jpeg,image/png,image/webp"
            # Sin foto final, el envío responde el aviso de revisión y `"Este campo es obligatorio."` junto a la foto.
            assert sin_foto.status_code == 200 and REVISAR in avisos(dom(sin_foto))
            assert _errores_de(dom(sin_foto), "foto_final") == [OBLIGATORIO]
            # Con observaciones cortas, responde `"Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2)."` junto a ellas.
            assert _errores_de(dom(corta), "observaciones") == [
                "Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2)."]
            # El registro guarda las observaciones y la fotografía.
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert registro.observaciones == OBSERVACION
            assert registro.foto_final and os.path.exists(registro.foto_final.path)
            # Las fotos JPEG y WebP también se aceptan y quedan registradas.
            assert con_jpeg.status_code == 302 and con_webp.status_code == 302
            assert Checkout.objects.filter(ticket__solicitud__in=[jpeg, webp]).exclude(foto_final="").count() == 2
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac3_002_archivo_que_no_es_imagen_valida(fases, settings, tmp_path):
    """[AC3-002] Archivo que no es una imagen válida."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)

    try:
        with fases.ejecucion():
            # Enviar como foto final un texto llamado `final.png`.
            falso = client.post(url("checkout_apoyo", codigo), _envio(
                foto_final=SimpleUploadedFile("final.png", b"no soy una imagen", content_type="image/png")))
            # Enviar como foto final una imagen GIF real.
            gif = client.post(url("checkout_apoyo", codigo), _envio(foto_final=_imagen("final.gif", "GIF")))
            # Enviar `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su observación y, como foto de integridad, una imagen GIF real.
            integridad = client.post(url("checkout_apoyo", codigo), _envio(
                respuesta_basura="no", observacion_basura="Quedó basura en el piso", foto_basura=_imagen("basura.gif", "GIF")))

        with fases.verificacion():
            # Los tres envíos responden `200 OK` con el aviso de revisión.
            for envio in (falso, gif, integridad):
                assert envio.status_code == 200 and REVISAR in avisos(dom(envio))
            # El GIF, como foto final o como foto de integridad, indica `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."` junto a su campo.
            formato = "Usa una imagen JPEG, PNG o WebP de hasta 5 MB."
            assert _errores_de(dom(gif), "foto_final") == [formato]
            assert formato in _errores_de(dom(integridad), "foto_basura")
            # No se registra el check-out.
            assert not Checkout.objects.filter(ticket__solicitud=reserva).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac3_003_imagen_que_excede_el_tamano(fases, settings, tmp_path):
    """[AC3-003] Imagen que excede el tamaño máximo."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y dos reservas confirmadas del día hábil anterior: a las 08:10 y 09:40.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        justa = _reserva(rosa, area, horas=("09:40",))
        # Imágenes PNG de 5 MB y 1 byte, y de 5 MB exactos.
        grande = _envio(foto_final=_imagen_de(5 * 1024 * 1024 + 1))
        exacta = _envio(foto_final=_imagen_de(5 * 1024 * 1024))

    try:
        with fases.ejecucion():
            # Enviar el check-out de las 08:10 con la imagen de 5 MB y 1 byte, y el de las 09:40 con la de 5 MB exactos.
            respuesta = client.post(url("checkout_apoyo", _codigo(reserva)), grande)
            justo = client.post(url("checkout_apoyo", _codigo(justa)), exacta)

        with fases.verificacion():
            # Responde `200 OK` con `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."`.
            assert respuesta.status_code == 200
            assert "Usa una imagen JPEG, PNG o WebP de hasta 5 MB." in respuesta.content.decode("utf-8")
            # No se registra ese check-out.
            assert not Checkout.objects.filter(ticket__solicitud=reserva).exists()
            # La imagen de 5 MB exactos se acepta (`302`) y su check-out queda registrado.
            assert justo.status_code == 302 and Checkout.objects.filter(ticket__solicitud=justa).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, las reservas, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac3_004_acceso_restringido_a_la_evidencia(fases, settings, tmp_path):
    """[AC3-004] Acceso restringido a la evidencia."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y un check-out registrado con foto final.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        client.post(url("checkout_apoyo", _codigo(reserva)), _envio())
        registro = Checkout.objects.get(ticket__solicitud=reserva)
        # Otro check-out registrado con un `"No"` y su foto de integridad.
        con_no = _reserva(rosa, area, horas=("09:40",))
        client.post(url("checkout_apoyo", _codigo(con_no)), _envio(
            respuesta_basura="no", observacion_basura="Quedó basura en el piso", foto_basura=_imagen("basura.png")))
        integridad = FotoIntegridad.objects.get(checkout__ticket__solicitud=con_no)
        # Clientes sin sesión, de solicitante, de validador y de administrador.
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        otros = {"anónimo": cliente(), "solicitante": cliente(rosa), "validador": cliente(validador),
                 "admin": cliente(admin)}

    try:
        with fases.ejecucion():
            # Pedir `/apoyo/cierre/<id>/foto/` con la cuenta de apoyo y con cada otro cliente.
            destino = url("foto_cierre", registro.pk)
            respuestas = {"apoyo": client.get(destino), **{k: c.get(destino) for k, c in otros.items()}}
            # Pedir `/apoyo/evidencia/<id>/` (la foto de integridad) con los mismos clientes.
            evidencia = url("foto_integridad", integridad.pk)
            de_integridad = {"apoyo": client.get(evidencia), **{k: c.get(evidencia) for k, c in otros.items()}}

        with fases.verificacion():
            for fotos in (respuestas, de_integridad):
                # El personal de apoyo y el administrador descargan las dos fotos (`200 OK`).
                assert fotos["apoyo"].status_code == 200 and fotos["admin"].status_code == 200
                # Sin sesión, como solicitante o como validador redirige con `302` al ingreso `/apoyo/entrar/`.
                for nombre in ("anónimo", "solicitante", "validador"):
                    assert fotos[nombre].status_code == 302, nombre
                    assert fotos[nombre]["Location"].startswith("/apoyo/entrar/"), nombre
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, *otros.values())
            # Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa, validador, admin], [area])


def test_ac3_005_robustez_ante_caracteres_maliciosos(fases, settings, tmp_path):
    """[AC3-005] Robustez ante caracteres especiales o maliciosos."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Un check-out registrado con observaciones `"<script>alert(1)</script> y sala ordenada"`.
        # El mismo registro tiene un `"No"` con la observación `"<script>alert(2)</script> en el piso"` y su foto, y las recomendaciones `"<script>alert(3)</script> y ventilar"`.
        client.post(url("checkout_apoyo", codigo), _envio(
            observaciones="<script>alert(1)</script> y sala ordenada", respuesta_basura="no",
            observacion_basura="<script>alert(2)</script> en el piso", foto_basura=_imagen("basura.png"),
            recomendaciones="<script>alert(3)</script> y ventilar"))

    try:
        with fases.ejecucion():
            # Abrir el registro completado.
            html = client.get(url("checkout_apoyo", codigo)).content.decode("utf-8")

        with fases.verificacion():
            # El registro muestra escapadas las observaciones, la observación del incumplimiento y las recomendaciones, y nunca la etiqueta `<script>`.
            assert "<script>alert(" not in html
            for texto in ("alert(1)&lt;/script&gt; y sala ordenada", "alert(2)&lt;/script&gt; en el piso",
                          "alert(3)&lt;/script&gt; y ventilar"):
                assert f"&lt;script&gt;{texto}" in html, texto
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


@pytest.mark.django_db(transaction=True)
def test_ac3_006_carga_doce_checkouts_con_fotos(fases, servidor, settings, tmp_path):
    """[AC3-006] Doce check-outs con fotografías enviados a la vez."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Área `"Decanatura"`, la solicitante `"Rosa Pérez"` y cuatro cuentas de apoyo.
        area = crear_area("Decanatura")
        rosa = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Pérez")
        apoyos = [crear_usuario(f"apoyo{n}@uach.cl", roles=[Rol.APOYO], nombre=f"Apoyo {n}") for n in range(1, 5)]
        # 12 reservas confirmadas y sin check-out, una por cada bloque de los dos días hábiles anteriores.
        ultimo = _dia_habil_anterior()
        previo = ultimo - timedelta(days=3 if ultimo.weekday() == 0 else 1)
        reservas = [_reserva(rosa, area, fecha=dia, horas=(hora,)) for dia in (previo, ultimo)
                    for hora in ("08:10", "09:40", "11:10", "14:10", "15:40", "17:10")]
        # 24 fotografías JPEG de 2000 × 1500 píxeles, dos por check-out, cada una con un color distinto en el centro.
        fondo = Image.effect_noise((2000, 1500), 30).convert("RGB")
        colores = [((40 + 60 * (i % 4), 40 + 80 * (i // 4), 50), (40 + 60 * (i % 4), 40 + 80 * (i // 4), 200)) for i in range(12)]
        fotos = [(_foto_de_camara(fondo, final, "final.jpg"), _foto_de_camara(fondo, falta, "basura.jpg"))
                 for final, falta in colores]
        # 12 envíos completos, tres por cuenta de apoyo, cada uno con sus propias observaciones finales y foto final, y con un `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su propia observación y foto.
        salidas = ("09:45", "11:15", "12:45", "15:45", "17:15", "18:45")
        envios = [_envio(hora_salida=salidas[i % 6], observaciones=f"Cierre {i:02d}: sala ordenada y equipos apagados.",
                         foto_final=final, respuesta_basura="no", observacion_basura=f"Basura en el piso, cierre {i:02d}",
                         foto_basura=falta)
                  for i, (final, falta) in enumerate(fotos)]
        # Un cliente HTTP del servidor simulado por envío, con la sesión de su cuenta de apoyo.
        clientes = [servidor.cliente(apoyos[i % 4]) for i in range(12)]
        direcciones = [url("checkout_apoyo", _codigo(r)) for r in reservas]

    try:
        with fases.ejecucion():
            # Enviar juntos los 12 check-outs.
            respuestas = servidor.atender([lambda c=c, d=d, datos=datos: c.post(d, datos)
                                           for c, d, datos in zip(clientes, direcciones, envios)])

        with fases.verificacion():
            # Los 12 envíos redirigen con `302`; ninguno falla ni responde `500`.
            distintos = [a for a in respuestas if a.estado != 302]
            assert len(respuestas) == 12 and not distintos, f"{len(distintos)} de 12 envíos no respondieron 302: {distintos}"
            # Cada bloque queda con exactamente un check-out.
            por_reserva = [list(Checkout.objects.filter(ticket__solicitud=r)) for r in reservas]
            cantidades = [len(c) for c in por_reserva]
            assert cantidades == [1] * 12, f"Check-outs registrados por bloque: {cantidades}"
            registros = [c[0] for c in por_reserva]
            # Cada check-out guarda las observaciones finales y la observación del incumplimiento que se enviaron para ese bloque.
            guardado = [(r.observaciones, r.respuestas["basura"]["observacion"]) for r in registros]
            enviado = [(f"Cierre {i:02d}: sala ordenada y equipos apagados.", f"Basura en el piso, cierre {i:02d}") for i in range(12)]
            assert guardado == enviado, f"Observaciones distintas (enviado, guardado): {[p for p in zip(enviado, guardado) if p[0] != p[1]][:2]}"
            # La foto final guardada es la que se envió para ese bloque,
            cruzadas = [i for i, r in enumerate(registros) if not _es_la_foto(r.foto_final, colores[i][0])]
            assert not cruzadas, f"Check-outs con la foto final de otro (posición de 0 a 11): {cruzadas}"
            # y la foto del incumplimiento también.
            faltas = [FotoIntegridad.objects.get(checkout=r) for r in registros]
            cruzadas = [i for i, f in enumerate(faltas) if not _es_la_foto(f.archivo, colores[i][1])]
            assert not cruzadas, f"Check-outs con la foto del incumplimiento de otro (posición de 0 a 11): {cruzadas}"
            # Cada envío termina en menos de `5` segundos, contando la espera.
            demora = max(a.segundos for a in respuestas)
            assert demora < 5, f"El envío más lento tardó {demora:.2f} s"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los 12 clientes HTTP.
            cerrar(*clientes)
            # Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([*apoyos, rosa], [area])


# ---------------------------------------------------------------------------
# AC4 — Registro asociado al bloque y no editable
# ---------------------------------------------------------------------------

def test_ac4_001_registro_asociado_al_bloque(fases, settings, tmp_path):
    """[AC4-001] Registro asociado al bloque (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior con los bloques de las 08:10 y 09:40.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area, horas=("08:10", "09:40"))
        primero = _codigo(reserva, 0)
        datos = _envio()

    try:
        with fases.ejecucion():
            # Enviar el check-out del bloque de las 08:10.
            client.post(url("checkout_apoyo", primero), datos)
            # Abrir el registro desde ese bloque y la lista del día.
            detalle = dom(client.get(url("checkout_apoyo", primero)))
            dia = dom(client.get(url("panel_apoyo", fecha=reserva.fecha.isoformat())))

        with fases.verificacion():
            # El registro queda ligado al bloque de las 08:10 de esa reserva y fecha, y el de las 09:40 no tiene check-out.
            registros = list(Checkout.objects.filter(ticket__solicitud=reserva))
            assert len(registros) == 1
            registro = registros[0]
            assert registro.ticket.solicitud_id == reserva.pk and registro.ticket.ticket == primero
            assert registro.ticket.fecha == reserva.fecha
            # Al abrirlo desde el bloque se ve `"Check-out completado"`.
            assert detalle.primero(clase="completado").texto == "Check-out completado"
            # En la lista del día, el bloque de las 08:10 dice `"Completado"` y el de las 09:40 sigue pendiente.
            filas = [tr.texto for tr in dia.primero("tbody").buscar("tr")]
            assert "Completado" in filas[0] and "Hacer check-out" in filas[1]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac4_002_segundo_envio_para_el_mismo_bloque(fases, settings, tmp_path):
    """[AC4-002] Segundo envío para el mismo bloque."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Dos cuentas de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        primero_datos, repetido_datos = _envio(), _envio()

    try:
        with fases.ejecucion():
            # La primera cuenta envía el check-out.
            client.post(url("checkout_apoyo", codigo), primero_datos)
            # Las dos cuentas lo vuelven a enviar: una con asistencia y otra con inasistencia.
            repetido = client.post(url("checkout_apoyo", codigo), repetido_datos)
            otro = cliente_otra.post(url("checkout_apoyo", codigo), {"asistencia": "no"})

        with fases.verificacion():
            # Ambos reenvíos redirigen con `302` a la lista del día, sin cambios.
            for respuesta in (repetido, otro):
                assert respuesta.status_code == 302 and respuesta["Location"].startswith("/apoyo/?fecha=")
            # Queda un solo registro, el primero, con asistencia.
            registros = list(Checkout.objects.filter(ticket__solicitud=reserva))
            assert len(registros) == 1 and registros[0].registrado_por == apoyo and registros[0].asistio
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, otra, rosa], [area])


def test_ac4_003_edicion_de_un_checkout_enviado(fases, settings, tmp_path):
    """[AC4-003] Edición de un check-out enviado."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Dos cuentas de apoyo con sesión iniciada y un check-out con asistencia recién registrado por la primera.
        area, rosa, apoyo, client = _escenario()
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        client.post(url("checkout_apoyo", codigo), _envio())
        registrado_en = Checkout.objects.get(ticket__solicitud=reserva).registrado_en
        tardio_datos = _envio()

    try:
        with fases.ejecucion():
            # Abrir `/apoyo/checkout/<código>/editar/` como la otra cuenta y enviarle un cambio a inasistencia.
            ajena = cliente_otra.get(url("editar_checkout", codigo))
            cambio_ajeno = cliente_otra.post(url("editar_checkout", codigo), {"asistencia": "no"})
            sin_cambio = Checkout.objects.get(ticket__solicitud=reserva).asistio
            # Abrir la edición como su autor y, con el reloj a los 10 minutos exactos del registro, enviar un cambio a inasistencia.
            autor = client.get(url("editar_checkout", codigo))
            with mock.patch("django.utils.timezone.now", return_value=registrado_en + timedelta(minutes=10)):
                cambio = client.post(url("editar_checkout", codigo), {"asistencia": "no"})
            # Con el reloj adelantado 10 minutos y 1 segundo desde el registro, enviar como su autor el check-out completo con asistencia.
            with mock.patch("django.utils.timezone.now", return_value=registrado_en + timedelta(minutes=10, seconds=1)):
                tardio = client.post(url("editar_checkout", codigo), tardio_datos)

        with fases.verificacion():
            # La otra cuenta no puede abrir ni enviar la edición (`403 Forbidden`) y el registro no cambia.
            assert ajena.status_code == 403 and cambio_ajeno.status_code == 403 and sin_cambio
            # El autor abre la edición (`200 OK`) y su cambio se acepta: el registro pasa a inasistencia y guarda quién y cuándo lo editó.
            assert autor.status_code == 200 and cambio.status_code == 302
            final = Checkout.objects.get(ticket__solicitud=reserva)
            assert final.editado_por == apoyo and final.editado_en == registrado_en + timedelta(minutes=10)
            # Pasados 10 minutos del registro, el envío del autor se rechaza (`403`) aunque lo editó a los 10 minutos, y el registro sigue como inasistencia.
            assert tardio.status_code == 403, "Editar reinició el plazo de 10 minutos"
            assert not final.asistio
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, otra, rosa], [area])


def test_ac4_004_conservacion_del_checklist_respondido(fases, settings, tmp_path):
    """[AC4-004] Conservación del checklist respondido."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y un check-out registrado con el listado vigente.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        client.post(url("checkout_apoyo", codigo), _envio())
        listado = FormularioCheckout.cargar()
        original = listado.secciones
        # Un listado nuevo publicado después, con la pregunta `"¿Se apagó el aire acondicionado?"`.
        listado.secciones = original + [{"id": "clima", "titulo": "Clima", "preguntas": [
            {"id": "aire", "texto": "¿Se apagó el aire acondicionado?"}]}]
        listado.revision += 1
        listado.save()

    try:
        with fases.ejecucion():
            # Abrir el registro completado.
            html = client.get(url("checkout_apoyo", codigo)).content.decode("utf-8")

        with fases.verificacion():
            # El registro conserva el listado con que se respondió, sin la pregunta nueva.
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert registro.formulario == original
            assert "¿Se apagó el aire acondicionado?" not in html
            # Muestra las preguntas originales, como `"¿La sala está sin basura ni objetos personales?"`.
            assert "¿La sala está sin basura ni objetos personales?" in html
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Restaurar el listado original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
            listado.secciones = original
            listado.revision -= 1
            listado.save()
            _limpiar([apoyo, rosa], [area])


@pytest.mark.django_db(transaction=True)
def test_ac4_005_concurrencia_dos_envios_en_el_mismo_instante(fases, servidor, settings, tmp_path):
    """[AC4-005] Dos personas de apoyo envían el check-out del mismo bloque en el mismo instante."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Área `"Decanatura"`, la solicitante `"Rosa Pérez"` y las cuentas de apoyo de Pedro y Paula, cada una con sesión iniciada en su propio cliente HTTP.
        area = crear_area("Decanatura")
        rosa = crear_usuario("rosa@uach.cl", areas=[area], nombre="Rosa", apellido="Pérez")
        apoyos = {nombre: crear_usuario(f"{nombre.lower()}@uach.cl", roles=[Rol.APOYO], nombre=nombre)
                  for nombre in ("Pedro", "Paula")}
        clientes = {nombre: servidor.cliente(apoyo) for nombre, apoyo in apoyos.items()}
        # Cinco reservas confirmadas del día hábil anterior, una por ronda, cada una en un bloque distinto.
        reservas = [_reserva(rosa, area, horas=(hora,)) for hora in ("08:10", "09:40", "11:10", "14:10", "15:40")]
        direcciones = [url("checkout_apoyo", _codigo(r)) for r in reservas]
        # Para cada ronda, un envío de Pedro y otro de Paula, cada uno con sus propias observaciones finales y con un `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su propia observación y una foto.
        envios = [{nombre: _envio(hora_salida=salida, observaciones=f"Cierre revisado por {nombre}.", respuesta_basura="no",
                                  observacion_basura=f"Basura que encontró {nombre}", foto_basura=_imagen("basura.png"))
                   for nombre in apoyos} for salida in ("09:45", "11:15", "12:45", "15:45", "17:15")]

    try:
        with fases.ejecucion():
            # En cada ronda, Pedro y Paula envían en el mismo instante el check-out del mismo bloque.
            rondas = [
                servidor.a_la_vez(*[lambda c=clientes[nombre], d=direccion, datos=datos: c.post(d, datos)
                                    for nombre, datos in de_la_ronda.items()])
                for direccion, de_la_ronda in zip(direcciones, envios)
            ]

        with fases.verificacion():
            # Ninguno de los envíos falla ni responde `500`.
            malos = [a for ronda in rondas for a in ronda if a.estado is None or a.estado >= 500]
            assert not malos, f"{len(malos)} de 10 envíos fallaron: {malos}"
            # Cada bloque queda con exactamente un check-out.
            por_reserva = [list(Checkout.objects.filter(ticket__solicitud=r)) for r in reservas]
            cantidades = [len(c) for c in por_reserva]
            assert cantidades == [1] * 5, f"Check-outs registrados por bloque: {cantidades}"
            registros = [c[0] for c in por_reserva]
            # Las observaciones finales y la del incumplimiento son las de la persona que figura como autora, sin mezclarse con las de la otra.
            autores = {apoyo.pk: nombre for nombre, apoyo in apoyos.items()}
            mezclados = [
                (autor, r.observaciones, r.respuestas["basura"]["observacion"])
                for r, autor in ((r, autores.get(r.registrado_por_id)) for r in registros)
                if (r.observaciones, r.respuestas["basura"]["observacion"]) != (f"Cierre revisado por {autor}.", f"Basura que encontró {autor}")
            ]
            assert not mezclados, f"Check-outs con datos de otra persona (autor, observaciones, incumplimiento): {mezclados}"
            # Cada check-out tiene una sola foto del incumplimiento.
            fotos = [FotoIntegridad.objects.filter(checkout=r).count() for r in registros]
            assert fotos == [1] * 5, f"Fotos del incumplimiento por check-out: {fotos}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([*apoyos.values(), rosa], [area])


# ---------------------------------------------------------------------------
# AC5 — Autor y fecha registrados automáticamente
# ---------------------------------------------------------------------------

def test_ac5_001_autor_y_fecha_del_envio(fases, settings, tmp_path):
    """[AC5-001] Autor, fecha y hora del envío (Happy Path)."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo, datos = _codigo(reserva), _envio()
        antes = timezone.now()

    try:
        with fases.ejecucion():
            # Enviar el check-out del bloque.
            client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # El registro queda a nombre de la cuenta de apoyo.
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert registro.registrado_por == apoyo
            # Con la fecha y hora del envío.
            assert antes <= registro.registrado_en <= timezone.now()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac5_002_autor_y_hora_no_falsificables(fases, settings, tmp_path):
    """[AC5-002] Autor y hora no falsificables."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada, otra cuenta de apoyo y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        reserva = _reserva(rosa, area)
        codigo, datos = _codigo(reserva), _envio(registrado_por=str(otra.pk), registrado_en="2020-01-01T00:00")
        antes = timezone.now()

    try:
        with fases.ejecucion():
            # Enviar el check-out con `registrado_por=<otra cuenta>` y `registrado_en=2020-01-01T00:00`.
            client.post(url("checkout_apoyo", codigo), datos)

        with fases.verificacion():
            # El registro queda a nombre de la cuenta de la sesión.
            registro = Checkout.objects.get(ticket__solicitud=reserva)
            assert registro.registrado_por == apoyo
            # Con la hora del servidor, no la enviada.
            assert antes <= registro.registrado_en <= timezone.now()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, otra, rosa], [area])


def test_ac5_003_autor_y_hora_visibles(fases, settings, tmp_path):
    """[AC5-003] Autor y hora visibles en el registro."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Dos cuentas de apoyo con sesión iniciada y un check-out registrado por `apoyo@uach.cl`.
        area, rosa, apoyo, client = _escenario()
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        client.post(url("checkout_apoyo", codigo), _envio())
        registro = Checkout.objects.get(ticket__solicitud=reserva)

    try:
        with fases.ejecucion():
            # Abrir el registro como la otra cuenta de apoyo.
            raiz = dom(cliente_otra.get(url("checkout_apoyo", codigo)))

        with fases.verificacion():
            # La ficha muestra `"Registrado"` = `"Por apoyo@uach.cl el <día> de <mes> a las <hh:mm>"`.
            local = timezone.localtime(registro.registrado_en)
            esperada = f"Por apoyo@uach.cl el {local.day} de {MESES[local.month - 1]} a las {local:%H:%M}"
            assert ficha(raiz).get("Registrado") == esperada
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, otra, rosa], [area])


# ---------------------------------------------------------------------------
# AC6 — Ausencia registrada como inasistencia
# ---------------------------------------------------------------------------

def test_ac6_001_ausencia_registrada_como_inasistencia(fases):
    """[AC6-001] Ausencia registrada como inasistencia (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior de `"Rosa Pérez"`.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)
        # Rosa, con la sesión iniciada en otro cliente HTTP.
        cliente_rosa = cliente(rosa)

    try:
        with fases.ejecucion():
            # Enviar el check-out con `asistencia=no`.
            respuesta = client.post(url("checkout_apoyo", codigo), {"asistencia": "no"}, follow=True)

        with fases.verificacion():
            # Se muestra el aviso `"Inasistencia registrada. No se requiere revisión de la sala."`.
            assert "Inasistencia registrada. No se requiere revisión de la sala." in avisos(dom(respuesta))
            # Con el plazo de 10 minutos para corregir el check-out ya vencido, leer las inasistencias de Rosa y su historial (`/solicitar/mis-solicitudes/?vista=anteriores`).
            with _plazo_vencido():
                inasistencias = list(Solicitud.objects.inasistencias().filter(solicitante=rosa))
                historial = dom(cliente_rosa.get(url("mis_solicitudes", vista="anteriores")))
            # La reserva cuenta como inasistencia de Rosa.
            assert inasistencias == [reserva]
            # En el historial de Rosa, la reserva dice `"Ausente (inasistencia)"`.
            tabla = historial.primero("table", clase="historial")
            estados = [e.texto for e in tabla.buscar("span", clase="estado")] if tabla is not None else []
            assert estados == ["Ausente (inasistencia)"], f"Estado de la reserva en el historial: {estados}"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los dos clientes HTTP.
            cerrar(client, cliente_rosa)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


def test_ac6_002_asistencia_sin_inasistencia(fases, settings, tmp_path):
    """[AC6-002] Asistencia sin inasistencia."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)
        codigo, datos = _codigo(reserva), _envio()

    try:
        with fases.ejecucion():
            # Enviar el check-out con asistencia y todo en orden.
            client.post(url("checkout_apoyo", codigo), datos)
            # Con el plazo de 10 minutos para corregirlo ya vencido, contar las inasistencias de Rosa.
            with _plazo_vencido():
                inasistencias = Solicitud.objects.inasistencias().filter(solicitante=rosa).count()

        with fases.verificacion():
            # El check-out queda con asistencia.
            assert Checkout.objects.get(ticket__solicitud=reserva).asistio is True
            # Rosa no tiene inasistencias.
            assert inasistencias == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac6_003_inasistencia_considerada_para_sancionar(fases):
    """[AC6-003] Inasistencia considerada para sancionar."""
    with fases.setup():
        # Cuenta de apoyo y administrador con sesión iniciada, y una reserva confirmada del día hábil anterior de `"Rosa Pérez"`.
        area, rosa, apoyo, client = _escenario()
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        cliente_admin = cliente(admin)
        reserva = _reserva(rosa, area)
        codigo = _codigo(reserva)

    try:
        with fases.ejecucion():
            # Enviar el check-out con `asistencia=no`.
            client.post(url("checkout_apoyo", codigo), {"asistencia": "no"})
            # Con el plazo de 10 minutos para corregirlo ya vencido, abrir la pestaña Sanciones `/configuracion/sanciones/` como administrador.
            with _plazo_vencido():
                sanciones = dom(cliente_admin.get(url("panel_sanciones")))

        with fases.verificacion():
            # En la fila de Rosa, la columna `"Inasistencias"` dice `1`.
            fila = next((tr for tr in sanciones.buscar("tr") if "rosa@uach.cl" in tr.texto), None)
            assert fila is not None, "Rosa no aparece en la pestaña Sanciones"
            assert fila.primero("td", data_titulo="Inasistencias").texto.split()[0] == "1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_admin)
            # Eliminar el check-out, la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa, admin], [area])


def test_ac6_004_reserva_de_varios_bloques_con_ausencia(fases):
    """[AC6-004] Reserva de varios bloques con ausencia."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior con los bloques de las 08:10 y 09:40.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area, horas=("08:10", "09:40"))
        codigos = [_codigo(reserva, 0), _codigo(reserva, 1)]

    try:
        with fases.ejecucion():
            # Registrar la ausencia en el check-out de ambos bloques.
            for codigo in codigos:
                client.post(url("checkout_apoyo", codigo), {"asistencia": "no"})
            # Con el plazo de 10 minutos para corregirlos ya vencido, contar las inasistencias de Rosa.
            with _plazo_vencido():
                inasistencias = Solicitud.objects.inasistencias().filter(solicitante=rosa).count()

        with fases.verificacion():
            # Se registran dos check-outs de inasistencia.
            assert Checkout.objects.filter(ticket__solicitud=reserva, asistio=False).count() == 2
            # La reserva cuenta como una sola inasistencia.
            assert inasistencias == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los check-outs, la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


# ---------------------------------------------------------------------------
# AC7 — Bloques sin check-out señalados como pendientes
# ---------------------------------------------------------------------------

def test_ac7_001_pendiente_para_el_personal_de_apoyo(fases):
    """[AC7-001] Bloque pendiente para el personal de apoyo (Happy Path)."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior sin check-out.
        area, rosa, apoyo, client = _escenario()
        reserva = _reserva(rosa, area)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=<día hábil anterior>`.
            raiz = dom(client.get(url("panel_apoyo", fecha=reserva.fecha.isoformat())))

        with fases.verificacion():
            # El bloque aparece señalado con `"Hacer check-out"`, con el enlace a su check-out.
            cuerpo = raiz.primero("tbody")
            accion = cuerpo.primero("a", clase="btn") if cuerpo is not None else None
            assert accion is not None and accion.texto == "Hacer check-out"
            assert accion.attrs["href"] == url("checkout_apoyo", _codigo(reserva))
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


@pytest.mark.vigilar_en_produccion
def test_ac7_002_pendiente_para_el_administrador(fases):
    """[AC7-002] Bloque pendiente para el administrador."""
    with fases.setup():
        # Administrador con sesión iniciada y una reserva confirmada del día hábil anterior sin check-out.
        area, rosa, apoyo, _ = _escenario()
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        client = cliente(admin)
        reserva = _reserva(rosa, area)

    try:
        with fases.ejecucion():
            # Realizar `GET` a la vista de bloques del día hábil anterior y al historial de check-out.
            dia = client.get(url("panel_apoyo", fecha=reserva.fecha.isoformat()))
            historial = client.get(url("historial_checkout"))
            visto = dia.content.decode("utf-8") + historial.content.decode("utf-8")

        with fases.verificacion():
            # El administrador ve el bloque de Rosa señalado como pendiente de check-out.
            assert dia.status_code == 200 or historial.status_code == 200
            assert "Rosa Pérez" in visto and ("Hacer check-out" in visto or "Pendiente" in visto)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa, admin], [area])


def test_ac7_003_fin_del_senalamiento_al_completar(fases, settings, tmp_path):
    """[AC7-003] Fin del señalamiento al completar."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo y administrador con sesión iniciada, y una reserva confirmada del día hábil anterior sin check-out.
        area, rosa, apoyo, client = _escenario()
        admin = crear_usuario("admin@uach.cl", roles=[Rol.ADMINISTRADOR])
        cliente_admin = cliente(admin)
        reserva = _reserva(rosa, area)
        codigo, datos = _codigo(reserva), _envio()

    try:
        with fases.ejecucion():
            # Enviar el check-out del bloque.
            client.post(url("checkout_apoyo", codigo), datos)
            # Leer la vista del día como apoyo y el historial de check-out como administrador.
            dia = dom(client.get(url("panel_apoyo", fecha=reserva.fecha.isoformat()))).primero("tbody").texto
            historial = cliente_admin.get(url("historial_checkout")).content.decode("utf-8")

        with fases.verificacion():
            # El personal de apoyo ya no ve `"Hacer check-out"`, sino `"Completado"`.
            assert "Hacer check-out" not in dia and "Completado" in dia
            # El administrador ve el check-out de Rosa en el historial.
            assert "Rosa Pérez" in historial
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_admin)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa, admin], [area])


def test_ac7_004_bloques_que_no_requieren_checkout(fases):
    """[AC7-004] Bloques que no requieren check-out."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada.
        area, rosa, apoyo, client = _escenario()
        # El día hábil anterior, una reserva cancelada (08:10) y otra no confirmada (09:40); y una confirmada en la primera fecha pedible.
        anterior = _dia_habil_anterior()
        _reserva(rosa, area, anterior, ("08:10",), confirmacion=EstadoC.CANCELADA)
        _reserva(rosa, area, anterior, ("09:40",), confirmacion=EstadoC.PENDIENTE)
        futura = _reserva(rosa, area, fecha_base(), ("08:10",))

    try:
        with fases.ejecucion():
            # Leer la vista del día hábil anterior y la de la primera fecha pedible.
            de_anterior = dom(client.get(url("panel_apoyo", fecha=anterior.isoformat())))
            de_futura = dom(client.get(url("panel_apoyo", fecha=futura.fecha.isoformat())))

        with fases.verificacion():
            # Las tres filas aparecen y ninguna se señala con `"Hacer check-out"`: su check-out dice `"—"`.
            checkouts = [[fila[-1] for fila in filas_de_tabla(raiz.primero("table", clase="bloques"))]
                         for raiz in (de_anterior, de_futura)]
            assert checkouts == [["—", "—"], ["—"]]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las reservas, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


# ---------------------------------------------------------------------------
# AC8 — Respaldo en el navegador ante cortes de conexión
# ---------------------------------------------------------------------------

@pytest.mark.vigilar_en_produccion
def test_ac8_001_respuestas_conservadas_sin_conexion(fases):
    """[AC8-001] Respuestas conservadas ante un corte de conexión."""
    with fases.setup():
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        codigo = _codigo(_reserva(rosa, area))
        # El checklist de ese bloque abierto en el navegador.
        navegador = Navegador(client)
        navegador.abrir(_abrir_checklist(client, codigo))
        pregunta = _preguntas()[0]

    try:
        with fases.ejecucion():
            # Responder `"No"` en la primera pregunta, con su observación, y escribir las observaciones finales.
            navegador.hacer(*_escribir({f"respuesta_{pregunta}": "no", f"observacion_{pregunta}": INCUMPLE, "observaciones": OBSERVACION}))
            # Cortar la conexión y, cuando vuelve, recargar la página.
            navegador.hacer(("cortar",))
            navegador.abrir(_abrir_checklist(client, codigo))
            al_recargar = navegador.campos()
            # Cerrar la pestaña y volver a abrir el checklist el mismo día.
            navegador.cerrar_pestana()
            navegador.abrir(_abrir_checklist(client, codigo))
            al_reabrir = navegador.campos()

        with fases.verificacion():
            # Al recargar, la respuesta y las dos observaciones siguen en el formulario.
            escrito = ("no", INCUMPLE, OBSERVACION)
            nombres = (f"respuesta_{pregunta}", f"observacion_{pregunta}", "observaciones")
            assert tuple(al_recargar.get(n) for n in nombres) == escrito, "No se conservan al recargar"
            # Al volver a abrir el checklist, también siguen.
            assert tuple(al_reabrir.get(n) for n in nombres) == escrito, "Se pierden al cerrar la pestaña"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar la reserva, los usuarios y el área de prueba.
            _limpiar([apoyo, rosa], [area])


def test_ac8_002_envio_al_recuperar_la_conexion(fases, settings, tmp_path):
    """[AC8-002] Envío al recuperar la conexión."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        codigo = _codigo(_reserva(rosa, area))
        # El checklist de ese bloque abierto en el navegador, y la conexión cortada.
        navegador = Navegador(client)
        navegador.abrir(_abrir_checklist(client, codigo))
        navegador.hacer(("cortar",))
        pregunta = _preguntas()[0]
        fotos = {f"foto_{pregunta}": _imagen(), "foto_final": _imagen("final.png")}

    try:
        with fases.ejecucion():
            # Completar el checklist sin conexión, con `"No"` y su observación en la primera pregunta.
            navegador.hacer(*_escribir(_checklist_completo(pregunta)))
            # Cuando vuelve la conexión, recargar la página, elegir las fotografías y enviarlo.
            navegador.abrir(_abrir_checklist(client, codigo))
            navegador.enviar(url("checkout_apoyo", codigo), fotos)

        with fases.verificacion():
            # El check-out queda registrado una sola vez
            registros = list(Checkout.objects.filter(ticket__solicitud__solicitante=rosa))
            assert len(registros) == 1
            # con las respuestas
            respuestas = registros[0].respuestas
            assert {p: r["cumple"] for p, r in respuestas.items()} == {p: p != pregunta for p in _preguntas()}
            # y las observaciones escritas sin conexión.
            assert (respuestas[pregunta]["observacion"], registros[0].observaciones) == (INCUMPLE, OBSERVACION)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


@pytest.mark.vigilar_en_produccion
def test_ac8_003_limpieza_de_la_copia_local(fases, settings, tmp_path):
    """[AC8-003] Limpieza de la copia local tras el envío."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        codigo = _codigo(_reserva(rosa, area))
        # Una copia del checklist de ese bloque guardada en el navegador.
        pregunta = _preguntas()[0]
        navegador = Navegador(client)
        navegador.abrir(_abrir_checklist(client, codigo))
        navegador.hacer(("cortar",), *_escribir(_checklist_completo(pregunta)))
        assert navegador.recuerda(OBSERVACION), "El Setup no dejó la copia en el navegador"
        fotos = {f"foto_{pregunta}": _imagen(), "foto_final": _imagen("final.png")}

    try:
        with fases.ejecucion():
            # Enviar el check-out de ese bloque cuando vuelve la conexión.
            navegador.hacer(("volver",))
            navegador.enviar(url("checkout_apoyo", codigo), fotos)

        with fases.verificacion():
            # El check-out queda registrado.
            assert Checkout.objects.filter(ticket__solicitud__solicitante=rosa).count() == 1
            # La copia ya no está en el navegador.
            assert not navegador.recuerda(OBSERVACION) and not navegador.recuerda(INCUMPLE), "La copia sigue guardada"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, rosa], [area])


def test_ac8_004_envio_diferido_de_un_bloque_registrado(fases, settings, tmp_path):
    """[AC8-004] Envío diferido de un bloque ya registrado."""
    with fases.setup():
        # Archivos subidos en una carpeta temporal.
        settings.MEDIA_ROOT = str(tmp_path)
        # Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
        area, rosa, apoyo, client = _escenario()
        codigo = _codigo(_reserva(rosa, area))
        # Un check-out de ese bloque guardado en el navegador sin conexión, y otra cuenta de apoyo que registró el check-out del mismo bloque.
        pregunta = _preguntas()[0]
        navegador = Navegador(client)
        navegador.abrir(_abrir_checklist(client, codigo))
        navegador.hacer(("cortar",), *_escribir(_checklist_completo(pregunta)))
        assert navegador.recuerda(OBSERVACION), "El Setup no dejó la copia en el navegador"
        fotos = {f"foto_{pregunta}": _imagen(), "foto_final": _imagen("final.png")}
        otra = crear_usuario("apoyo2@uach.cl", roles=[Rol.APOYO])
        cliente_otra = cliente(otra)
        cliente_otra.post(url("checkout_apoyo", codigo), _envio())
        assert Checkout.objects.filter(registrado_por=otra).count() == 1, "El Setup no registró el check-out de la otra cuenta"

    try:
        with fases.ejecucion():
            # Enviar el check-out guardado al volver la conexión.
            navegador.hacer(("volver",))
            respuesta = navegador.enviar(url("checkout_apoyo", codigo), fotos)

        with fases.verificacion():
            # El navegador termina en la lista del día, sin el aviso de check-out registrado.
            assert respuesta.redirect_chain and respuesta.redirect_chain[-1][0].startswith("/apoyo/?fecha=")
            assert REGISTRADO not in avisos(dom(respuesta))
            # Queda un solo registro, el de la otra cuenta, sin las respuestas del envío diferido.
            registros = list(Checkout.objects.filter(ticket__solicitud__solicitante=rosa))
            assert len(registros) == 1 and registros[0].registrado_por == otra
            assert all(r["cumple"] for r in registros[0].respuestas.values())
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_otra)
            # Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
            _limpiar([apoyo, otra, rosa], [area])
