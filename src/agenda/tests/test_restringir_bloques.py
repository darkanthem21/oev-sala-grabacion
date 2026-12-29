"""US-17: Restringir bloques."""

from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from types import SimpleNamespace
from unittest import mock

import pytest
from django.core import mail
from django.test import Client
from django.utils import timezone

from utiles_pruebas import (
    avisos, cerrar, cliente, crear_area, crear_usuario, datos_json, dom, eliminar, post_confirmacion,
    post_horario, preparar_confirmacion, solicitud_directa, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us17]

# Miércoles: los casos fijan "hoy" en este día para que las fechas bloqueadas
# sean siempre futuras y pedibles, y caigan de lunes a viernes.
HOY = date(2027, 3, 10)
LUNES, MARTES, MIERCOLES, JUEVES, VIERNES = (date(2027, 4, d) for d in range(5, 10))
LUNES_SIGUIENTE = date(2027, 4, 12)

# Lo que el administrador elige en el recuadro (valores del formulario).
MANTENCION, FERIADO, EVENTO = "mantencion", "feriado", "evento"


# ---------------------------------------------------------------------------
# Ayudas de esta historia
# ---------------------------------------------------------------------------

def _reloj(hora=time(15, 0), dia=HOY):
    """Fija la hora del servidor (America/Santiago) hasta `stop()`, como en US-09."""
    momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
    reloj = mock.patch("django.utils.timezone.now", return_value=momento)
    reloj.start()
    return reloj


def _local(dia, hora):
    return timezone.make_aware(datetime.combine(dia, hora))


def _rol(nombre):
    """El nombre del rol (`personas.models.Rol`), importado al usarlo: el runner
    corre estas pruebas en commits en que todavía no existía."""
    from personas.models import Rol

    return getattr(Rol, nombre)


def _solicitudes():
    from solicitudes.models import Solicitud

    return Solicitud.objects


def _ev(nombre):
    from solicitudes.models import Solicitud

    return getattr(Solicitud.EstadoValidacion, nombre)


def _ec(nombre):
    from solicitudes.models import Solicitud

    return getattr(Solicitud.EstadoConfirmacion, nombre)


def _admin(correo="admin@uach.cl", nombre="Alba", apellido="Admin"):
    return crear_usuario(correo, roles=[_rol("ADMINISTRADOR")], nombre=nombre, apellido=apellido)


def _validador(correo="vera@uach.cl"):
    return crear_usuario(correo, roles=[_rol("VALIDADOR")], nombre="Vera", apellido="Valida")


def _cliente_csrf(usuario):
    """Cliente HTTP que, como un navegador, exige el token CSRF."""
    client = Client(enforce_csrf_checks=True)
    client.handler.load_middleware()
    client.force_login(usuario)
    return client


def _bloqueos():
    from agenda.models import Bloqueo

    return list(Bloqueo.objects.all())


def _vigentes():
    from agenda.models import Bloqueo

    return list(Bloqueo.objects.filter(levantado_en__isnull=True))


def _borrar_bloqueos():
    from agenda.models import Bloqueo

    Bloqueo.objects.all().delete()


def _bloqueo(desde, motivo, bloque=None, hasta=None, detalle="", quien=None):
    """Un bloqueo registrado por la vía del sistema (`agenda.services.bloquear`)."""
    from agenda import services
    from agenda.models import Bloqueo

    nuevo = Bloqueo(desde=desde, hasta=hasta or desde, bloque=bloque, motivo=motivo, detalle=detalle)
    return services.bloquear(nuevo, quien)


def _levantar_por_sistema(bloqueo, quien, motivo):
    from agenda import services

    return services.levantar(bloqueo, quien, motivo)


def _cubre(bloqueo, fecha, inicio):
    """Si el sistema deja fuera por ese bloqueo el horario de `inicio` en `fecha`.

    Le pregunta a `bloqueo_de`, que es lo que usan la solicitud y la aprobación,
    en vez de repetir la regla a partir de los campos del bloqueo."""
    from agenda.models import bloqueo_de

    encontrado = bloqueo_de(fecha, time.fromisoformat(inicio))
    return encontrado is not None and encontrado.pk == bloqueo.pk


def _post_bloqueo(client, desde, motivo=None, modo="dia", bloque=None, hasta=None, detalle="", **extra):
    """El POST del recuadro «Bloquear la sala», como lo manda htmx desde la vista mensual."""
    datos = {
        "accion": "bloquear", "vista": "mes", "desde": desde.isoformat(),
        "bq-modo": modo, "bq-desde": desde.isoformat(), "bq-detalle": detalle,
    }
    if motivo is not None:
        datos["bq-motivo"] = motivo
    if hasta is not None:
        datos["bq-hasta"] = hasta.isoformat()
    if bloque is not None:
        datos["bq-bloque"] = bloque.pk
    datos.update(extra)
    return client.post(url("editar_bloqueo"), datos, headers={"HX-Request": "true"})


def _post_levantar(client, bloqueo, motivo):
    """El POST del recuadro de un bloqueo, «Levantar el bloqueo»."""
    return client.post(url("editar_bloqueo"), {
        "accion": "levantar", "bloqueo": bloqueo.pk, "vista": "mes",
        "desde": bloqueo.desde.isoformat(), "levantar-motivo": motivo,
    }, headers={"HX-Request": "true"})


def _avisos(respuesta):
    return avisos(dom(respuesta)) if respuesta.status_code == 200 else []


def _errores_de_bloqueo(respuesta):
    """Los errores que la vista mensual muestra dentro de sus formularios de bloqueo."""
    if respuesta.status_code != 200:
        return []
    return [p.texto for p in dom(respuesta).buscar("p", clase="aviso", role="alert")]


def _confirma_bloqueo(respuesta):
    return any(a.startswith("Bloqueaste la sala") for a in _avisos(respuesta))


def _confirma_levantamiento(respuesta):
    return any(a.startswith("Levantaste el bloqueo") for a in _avisos(respuesta))


def _falla_el_primer_correo():
    """Hace fallar el primer envío de correo, como un servidor que no responde.
    Devuelve los destinatarios que no lo recibieron y el parche, para detenerlo."""
    from django.core.mail.backends.locmem import EmailBackend

    enviar, sin_salir = EmailBackend.send_messages, []

    def enviar_o_fallar(backend, mensajes):
        if not sin_salir:
            sin_salir.extend(m.to[0] for m in mensajes)
            raise ConnectionRefusedError("Correo caído")
        return enviar(backend, mensajes)

    parche = mock.patch.object(EmailBackend, "send_messages", enviar_o_fallar)
    parche.start()
    return sin_salir, parche


def _afectadas(respuesta):
    """Las filas de la advertencia de reservas afectadas, y los códigos que el
    navegador devuelve al confirmar."""
    caja = dom(respuesta).primero("div", clase="afectadas")
    if caja is None:
        return [], ""
    campo = caja.primero("input", name="confirmadas")
    return [li.texto for li in caja.buscar("li")], (campo.attrs.get("value", "") if campo else "")


def _rechaza(respuesta):
    """Si la petición no llegó a la vista: redirigió al ingreso o se prohibió."""
    return respuesta.status_code in (302, 403)


def _marcado(nodo):
    """Si el elemento se distingue como bloqueado, por su clase o por su texto."""
    return nodo is not None and (any("bloquead" in c for c in nodo.clases) or "bloquead" in nodo.texto.lower())


def _bloque_semanal(respuesta, dia, bloque):
    """El botón del bloque en la columna `dia` (0 = lunes) de la vista semanal."""
    columna = dom(respuesta).primero("div", clase="columna", data_dia=str(dia))
    return columna.primero("button", clase="bloque", data_bloque=str(bloque.pk)) if columna else None


def _tarjeta(respuesta, inicio):
    """La tarjeta del bloque que empieza a `inicio` en los bloques del día del solicitante."""
    for label in dom(respuesta).buscar("label", clase="tarjeta-bloque"):
        if label.attrs.get("data-hora", "").startswith(inicio):
            return label
    return None


def _frases(raiz, *partes):
    """Los textos más pequeños de la página que contienen todas las `partes`
    (sin distinguir mayúsculas). Sirve para leer lo que la página dice de una
    fecha sin depender del elemento que lo muestra."""
    buscadas = [p.casefold() for p in partes]

    def contiene(nodo):
        return all(p in nodo.texto.casefold() for p in buscadas)

    encontradas = []

    def recorrer(nodo):
        hijos = [h for h in nodo.hijos if not isinstance(h, str) and h.tag not in ("script", "style")]
        if not contiene(nodo):
            return
        dentro = [h for h in hijos if contiene(h)]
        if not dentro:
            encontradas.append(nodo.texto)
        for h in dentro:
            recorrer(h)

    recorrer(raiz)
    return [t for t in encontradas if len(t) <= 300]


def _paso_1(client, fecha):
    """La página del paso 1 del asistente en el mes de `fecha`."""
    return client.get(url("solicitar", year=fecha.year, month=fecha.month))


def _formulario(raiz, nombre):
    return next((f for f in raiz.buscar("form") if f.attrs.get("aria-label") == nombre), None)


def _grupo(form, leyenda):
    """El `<fieldset>` cuya `<legend>` dice `leyenda`."""
    for fieldset in form.buscar("fieldset"):
        legend = fieldset.primero("legend")
        if legend is not None and legend.texto == leyenda:
            return fieldset
    return None


def _label_de(form, control):
    """El `<label>` asociado al control: el que lo nombra con `for` o el que lo envuelve."""
    if control.attrs.get("id"):
        label = next((lb for lb in form.buscar("label") if lb.attrs.get("for") == control.attrs["id"]), None)
        if label is not None:
            return label
    nodo = control.padre
    while nodo is not None and nodo is not form:
        if nodo.tag == "label":
            return nodo
        nodo = nodo.padre
    return None


def _opciones(grupo):
    """(texto del `<label>`, `<label>`) de cada `<input>` del grupo."""
    if grupo is None:
        return []
    form = grupo
    while form.padre is not None and form.tag != "form":
        form = form.padre
    return [(lb.texto if lb else None, lb) for lb in (_label_de(form, i) for i in grupo.buscar("input"))]


def _rotulado(form, rotulo):
    """El control del `<label>` cuyo texto propio es `rotulo`."""
    for label in form.buscar("label"):
        propio = " ".join(h.strip() for h in label.hijos if isinstance(h, str)).strip()
        if propio != rotulo:
            continue
        if label.attrs.get("for"):
            return next((n for n in form.buscar() if n.attrs.get("id") == label.attrs["for"]), None)
        return next((n for n in label.buscar() if n.tag in ("input", "select", "textarea")), None)
    return None


def _en_panel(datos, iso, bloque):
    """(dibujado, marcado) del bloque en los datos del panel del validador: si
    el panel lo dibuja esa fecha y si lo distingue como bloqueado. La marca es
    del bloque (`bloqueados`) y no del día (`dias_bloqueados`): otro bloque del
    mismo día puede estar libre."""
    dibujado = bloque.pk in (datos.get("dias") or {}).get(iso, [])
    marcado = str(bloque.pk) in (datos.get("bloqueados") or {}).get(iso, {})
    return dibujado, marcado


def _registro(respuesta):
    """Las filas del registro de bloqueos de la vista mensual."""
    dialogo = dom(respuesta).primero("dialog", id="registro-bloqueos")
    tabla = dialogo.primero("table") if dialogo else None
    cuerpo = tabla.primero("tbody") if tabla else None
    if cuerpo is None:
        return []
    return [[td.texto for td in tr.buscar("td")] for tr in cuerpo.buscar("tr")]


# ---------------------------------------------------------------------------
# AC1 — Bloqueo de un bloque, un día o un rango con su motivo
# ---------------------------------------------------------------------------

def test_ac1_001_bloqueo_de_un_dia_completo(fases):
    """[AC1-001] Bloqueo de un día completo con el motivo Evento (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero, segundo = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento y el detalle `"Taller de profesores"`.
            respuesta = _post_bloqueo(client, LUNES, EVENTO, detalle="Taller de profesores")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La respuesta confirma el bloqueo del lunes 5 de abril, todo el día, con el motivo Evento.
            assert "Bloqueaste la sala el lunes 5 de abril, todo el día (Evento: Taller de profesores)." in _avisos(respuesta), \
                f"Avisos de la respuesta: {_avisos(respuesta)}"
            # Queda registrado un único bloqueo vigente
            vigentes = _vigentes()
            assert len(vigentes) == 1, f"Bloqueos vigentes: {len(vigentes)}"
            # con el motivo Evento y el detalle `"Taller de profesores"`.
            assert (vigentes[0].motivo, vigentes[0].detalle) == (EVENTO, "Taller de profesores")
            # El bloqueo cubre el bloque de 08:10 a 09:40 del lunes 2027-04-05
            assert _cubre(vigentes[0], LUNES, f"{primero.inicio:%H:%M}")
            # y el bloque de 09:40 a 11:10 del mismo día.
            assert _cubre(vigentes[0], LUNES, f"{segundo.inicio:%H:%M}"), "El bloqueo de todo el día no cubre el segundo bloque"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_002_recuadro_con_opciones_y_motivos(fases):
    """[AC1-002] Recuadro para bloquear un día con sus opciones y sus motivos."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `GET` a la vista mensual `/configuracion/bloques/?vista=mes&desde=2027-04-05`
            respuesta = client.get(url("panel_bloques", vista="mes", desde=LUNES.isoformat()))
            # y leer el formulario `"Bloquear la sala"`.
            form = _formulario(dom(respuesta), "Bloquear la sala")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe el formulario del bloqueo.
            assert form is not None, "La vista mensual no tiene el formulario «Bloquear la sala»"
            # Su grupo `"Qué bloquear"` ofrece las opciones `"Todo el día"`, `"Un bloque"` y `"Varios días"`,
            modos = _opciones(_grupo(form, "Qué bloquear"))
            assert [texto for texto, _ in modos] == ["Todo el día", "Un bloque", "Varios días"], f"Opciones: {modos}"
            # cada una con un `<label>` asociado a su `<input>`.
            assert all(label is not None for _, label in modos)
            # Su grupo `"Motivo"` ofrece mantención, feriado y evento, sin distinguir mayúsculas, y ningún otro motivo,
            motivos = _opciones(_grupo(form, "Motivo"))
            assert sorted((texto or "").casefold() for texto, _ in motivos) == ["evento", "feriado", "mantención"], \
                f"Motivos: {[texto for texto, _ in motivos]}"
            # cada uno con un `<label>` asociado a su `<input>`.
            assert all(label is not None for _, label in motivos)
            # Existe un campo rotulado `"Bloque"` para elegir el bloque
            assert _rotulado(form, "Bloque") is not None, "No hay un campo rotulado «Bloque»"
            # y otro rotulado `"Hasta"` para la fecha de término.
            assert _rotulado(form, "Hasta") is not None, "No hay un campo rotulado «Hasta»"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_003_bloqueo_de_un_solo_bloque(fases):
    """[AC1-003] Bloqueo de un solo bloque con el motivo Mantención."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero, segundo = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear el bloque de 08:10 a 09:40 del lunes 2027-04-05 con el motivo Mantención.
            respuesta = _post_bloqueo(client, LUNES, MANTENCION, modo="bloque", bloque=primero)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Queda registrado un único bloqueo vigente
            vigentes = _vigentes()
            assert len(vigentes) == 1, f"Bloqueos vigentes: {len(vigentes)}; avisos: {_avisos(respuesta)}"
            # con el motivo Mantención.
            assert vigentes[0].motivo == MANTENCION
            # El bloqueo cubre el bloque de 08:10 a 09:40 del lunes 2027-04-05
            assert _cubre(vigentes[0], LUNES, f"{primero.inicio:%H:%M}")
            # y no cubre el bloque de 09:40 a 11:10 del mismo día.
            assert not _cubre(vigentes[0], LUNES, f"{segundo.inicio:%H:%M}"), "El bloqueo de un bloque dejó fuera el día entero"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_004_bloqueo_de_un_rango_de_fechas(fases):
    """[AC1-004] Bloqueo de un rango de fechas con el motivo Feriado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
        hora = f"{_bloque(MARTES, '08:10').inicio:%H:%M}"

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear varios días, del martes 2027-04-06 al jueves 2027-04-08, con el motivo Feriado.
            respuesta = _post_bloqueo(client, MARTES, FERIADO, modo="rango", hasta=JUEVES)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Queda registrado un único bloqueo vigente
            vigentes = _vigentes()
            assert len(vigentes) == 1, f"Bloqueos vigentes: {len(vigentes)}; avisos: {_avisos(respuesta)}"
            # con el motivo Feriado.
            assert vigentes[0].motivo == FERIADO
            # El bloqueo cubre el bloque de 08:10 a 09:40 el martes 2027-04-06, el primer día del rango,
            assert _cubre(vigentes[0], MARTES, hora)
            # el miércoles 2027-04-07
            assert _cubre(vigentes[0], MIERCOLES, hora)
            # y el jueves 2027-04-08, el último día del rango.
            assert _cubre(vigentes[0], JUEVES, hora), "El bloqueo no incluye el último día del rango"
            # No cubre el lunes 2027-04-05, el día anterior al rango,
            assert not _cubre(vigentes[0], LUNES, hora)
            # ni el viernes 2027-04-09, el día siguiente.
            assert not _cubre(vigentes[0], VIERNES, hora)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_005_motivo_vacio_o_fuera_de_la_lista(fases):
    """[AC1-005] Motivo vacío o distinto de mantención, feriado o evento."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 sin motivo.
            sin_motivo = _post_bloqueo(client, LUNES)
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo `"vacaciones"`.
            otro_motivo = _post_bloqueo(client, LUNES, "vacaciones")

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert sin_motivo.status_code == 200 and otro_motivo.status_code == 200
            # La primera muestra el error `"Elige el motivo: mantención, feriado o evento."`
            assert _errores_de_bloqueo(sin_motivo) == ["Elige el motivo: mantención, feriado o evento."]
            # y la segunda muestra un error del formulario.
            assert _errores_de_bloqueo(otro_motivo), "No se muestra el error del motivo"
            # Ninguna de las dos respuestas confirma un bloqueo.
            assert not _confirma_bloqueo(sin_motivo) and not _confirma_bloqueo(otro_motivo)
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], "Se registró un bloqueo sin uno de los tres motivos"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_006_rango_con_termino_anterior_al_inicio(fases):
    """[AC1-006] Rango con el término anterior al inicio."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
        _bloque(LUNES, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear varios días desde el miércoles 2027-04-07 hasta el lunes 2027-04-05, con el motivo Mantención.
            respuesta = _post_bloqueo(client, MIERCOLES, MANTENCION, modo="rango", hasta=LUNES)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # y muestra el error `"El bloqueo tiene que terminar el mismo día o después."`.
            assert _errores_de_bloqueo(respuesta) == ["El bloqueo tiene que terminar el mismo día o después."]
            # La respuesta no confirma un bloqueo.
            assert not _confirma_bloqueo(respuesta)
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], "Se registró un bloqueo con el rango invertido"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_007_doble_envio_del_mismo_bloqueo(fases):
    """[AC1-007] Doble envío del mismo bloqueo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar dos veces seguidas el mismo `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
            primera = _post_bloqueo(client, LUNES, EVENTO)
            segunda = _post_bloqueo(client, LUNES, EVENTO)

        with fases.verificacion():
            # La primera respuesta confirma el bloqueo
            assert _confirma_bloqueo(primera), f"Avisos de la primera respuesta: {_avisos(primera)}"
            # y la segunda no.
            assert not _confirma_bloqueo(segunda), "El segundo envío también confirmó un bloqueo"
            # Queda registrado un único bloqueo.
            assert len(_bloqueos()) == 1, f"Bloqueos registrados: {len(_bloqueos())}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_008_bloqueo_sin_rol_de_administrador(fases):
    """[AC1-008] Bloqueo sin sesión o con una cuenta que no es administradora."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # Un solicitante con la sesión iniciada en otro cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        como_solicitante = cliente(solicitante)
        # Un validador con la sesión iniciada en un tercer cliente HTTP.
        validador = _validador()
        como_validador = cliente(validador)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Desde cada cliente, realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
            respuestas = [_post_bloqueo(c, LUNES, EVENTO) for c in (anonimo, como_solicitante, como_validador)]

        with fases.verificacion():
            # Las tres respuestas rechazan la petición: redirigen (`302`) o la prohíben (`403`).
            assert all(_rechaza(r) for r in respuestas), f"Códigos: {[r.status_code for r in respuestas]}"
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], "Alguien que no es administrador bloqueó la sala"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, como_solicitante, como_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y los usuarios de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante, validador], areas=[area])


def test_ac1_009_bloqueo_sin_token_csrf(fases):
    """[AC1-009] Bloqueo sin token CSRF."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP que exige el token CSRF.
        admin = _admin()
        client = _cliente_csrf(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` sin token CSRF para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
            respuesta = _post_bloqueo(client, LUNES, EVENTO)

        with fases.verificacion():
            # La respuesta retorna código HTTP `403 Forbidden`.
            assert respuesta.status_code == 403
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac1_010_bloqueo_de_una_fecha_pasada(fases):
    """[AC1-010] Bloqueo de una fecha pasada."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
        _bloque(LUNES, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día martes 2027-03-09 con el motivo Evento.
            respuesta = _post_bloqueo(client, date(2027, 3, 9), EVENTO)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` y muestra el error `"No se puede bloquear un día que ya pasó."`.
            assert respuesta.status_code == 200
            assert _errores_de_bloqueo(respuesta) == ["No se puede bloquear un día que ya pasó."]
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], f"Bloqueos registrados: {len(_bloqueos())}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


@pytest.mark.vigilar_en_produccion
def test_ac1_011_motivo_interno_en_el_formulario(fases):
    """[AC1-011] Motivo interno enviado en el formulario."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo `"jornada"`.
            respuesta = _post_bloqueo(client, LUNES, "jornada")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` y no confirma un bloqueo.
            assert respuesta.status_code == 200
            assert not _confirma_bloqueo(respuesta), f"Avisos: {_avisos(respuesta)}"
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], f"Bloqueos registrados: {len(_bloqueos())}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


@pytest.mark.vigilar_en_produccion
def test_ac1_012_rango_con_termino_extremo(fases):
    """[AC1-012] Rango con un término extremo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        client.raise_request_exception = False  # un error del servidor se lee como 500
        # La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
        _bloque(LUNES, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` desde el mes de abril de 2027 para bloquear varios días, del `9999-12-30` al `9999-12-31`, con el motivo Mantención.
            respuesta = _post_bloqueo(
                client, LUNES, MANTENCION, modo="rango", hasta=date.max, **{"bq-desde": "9999-12-30"})

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` y muestra un error en el término.
            assert respuesta.status_code == 200, f"La respuesta fue {respuesta.status_code}"
            assert _errores_de_bloqueo(respuesta), "No se muestra un error en el término"
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == [], f"Bloqueos registrados: {len(_bloqueos())}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar cualquier bloqueo registrado y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC2 — Bloques bloqueados distinguidos en el calendario de cada rol
# ---------------------------------------------------------------------------

def test_ac2_001_vista_semanal_del_administrador(fases):
    """[AC2-001] Bloque bloqueado en la vista semanal del administrador (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero, segundo = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Realizar `GET` a la vista semanal de `/configuracion/bloques/` en la semana del lunes 2027-04-05
            respuesta = client.get(url("panel_bloques", vista="semana", desde=LUNES.isoformat()))
            # y leer los bloques de la columna del lunes.
            boton_primero = _bloque_semanal(respuesta, 0, primero)
            boton_segundo = _bloque_semanal(respuesta, 0, segundo)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de 08:10 a 09:40 aparece marcado como bloqueado.
            assert boton_primero is not None and _marcado(boton_primero), "La vista semanal no distingue el bloque bloqueado"
            # El bloque de 09:40 a 11:10 aparece sin la marca de bloqueado.
            assert boton_segundo is not None and not _marcado(boton_segundo)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


@pytest.mark.vigilar_en_produccion
def test_ac2_002_panel_del_validador(fases):
    """[AC2-002] Bloque bloqueado en el panel del validador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un validador con la sesión iniciada en un cliente HTTP.
        validador = _validador()
        client = cliente(validador)
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero, segundo = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)
        # Una solicitud en revisión para el bloque de 09:40 a 11:10 del lunes 2027-04-05, para que el panel llegue a esa semana.
        pendiente = solicitud_directa(solicitante, area, LUNES, [segundo])

    try:
        with fases.ejecucion():
            # Realizar `GET` al panel `/validador/`
            respuesta = client.get(url("panel_validador"))
            # y leer los datos que el panel dibuja para el lunes 2027-04-05.
            datos = datos_json(respuesta, "datos-panel") or {}

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de 08:10 a 09:40 del lunes figura como bloqueado.
            dibujado, marcado = _en_panel(datos, LUNES.isoformat(), primero)
            assert dibujado and marcado, \
                f"El panel no distingue el bloque bloqueado (dibujado={dibujado}, marcado={marcado})"
            # El bloque de 09:40 a 11:10 del lunes no figura como bloqueado.
            assert _en_panel(datos, LUNES.isoformat(), segundo) == (True, False)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la solicitud, el bloqueo, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[validador, solicitante], areas=[area], solicitudes=[pendiente])


@pytest.mark.vigilar_en_produccion
def test_ac2_003_bloques_del_dia_del_solicitante(fases):
    """[AC2-003] Bloque bloqueado en los bloques del día del solicitante."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/bloques/?fecha=2027-04-05`
            respuesta = client.get(url("bloques_dia", fecha=LUNES.isoformat()))
            # y leer los bloques del día.
            tarjeta_primero, tarjeta_segundo = _tarjeta(respuesta, "08:10"), _tarjeta(respuesta, "09:40")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de 09:40 a 11:10 aparece como disponible.
            assert tarjeta_segundo is not None and "disponible" in tarjeta_segundo.clases
            # El bloque de 08:10 a 09:40 aparece en la lista
            assert tarjeta_primero is not None, "Los bloques del día omiten el bloque bloqueado en vez de distinguirlo"
            # marcado como bloqueado.
            assert _marcado(tarjeta_primero), "El bloque bloqueado no se distingue de uno disponible"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac2_004_bloques_del_dia_del_personal_de_apoyo(fases):
    """[AC2-004] Bloque bloqueado en los bloques del día del personal de apoyo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un personal de apoyo con la sesión iniciada en un cliente HTTP.
        apoyo = crear_usuario("pablo@uach.cl", roles=[_rol("APOYO")], nombre="Pablo", apellido="Apoyo")
        client = cliente(apoyo)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)
        # Ninguna reserva para ese día.
        assert not _solicitudes().filter(fecha=LUNES).exists()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/apoyo/?fecha=2027-04-05`
            respuesta = client.get(url("panel_apoyo", fecha=LUNES.isoformat()))
            # y leer el contenido de la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página muestra el bloque de 08:10 a 09:40 marcado como bloqueado.
            assert any("08:10 a 09:40" in f for f in _frases(raiz, "bloquead", "08:10")), \
                "La vista del personal de apoyo no muestra el bloque bloqueado"
            # La página no marca como bloqueado el bloque de 09:40 a 11:10.
            assert not any("09:40 a 11:10" in f for f in _frases(raiz, "bloquead", "09:40 a 11:10"))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[apoyo])


def test_ac2_005_mismo_bloque_en_la_semana_siguiente(fases):
    """[AC2-005] Mismo bloque de la jornada en la semana siguiente."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Realizar `GET` a la vista semanal de `/configuracion/bloques/` en la semana del lunes 2027-04-12
            respuesta = client.get(url("panel_bloques", vista="semana", desde=LUNES_SIGUIENTE.isoformat()))
            # y leer los bloques de la columna del lunes.
            boton = _bloque_semanal(respuesta, 0, primero)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El bloque de 08:10 a 09:40 del lunes 2027-04-12 aparece sin la marca de bloqueado.
            assert boton is not None and not _marcado(boton), "El bloqueo de una fecha marca el bloque en otra semana"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac2_006_vista_mensual_del_administrador(fases):
    """[AC2-006] Bloqueos en la vista mensual del administrador."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
        primero = _bloque(LUNES, "08:10")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)
        # Un bloqueo vigente de todo el martes 2027-04-06, con el motivo Feriado.
        _bloqueo(MARTES, FERIADO)

    try:
        with fases.ejecucion():
            # Realizar `GET` a la vista mensual de `/configuracion/bloques/` en abril de 2027
            respuesta = client.get(url("panel_bloques", vista="mes", desde=LUNES.isoformat()))
            # y leer las celdas del lunes 5, el martes 6 y el miércoles 7.
            raiz = dom(respuesta)
            lunes, martes, miercoles = (
                raiz.primero("td", clase="dia", data_fecha=f.isoformat()) for f in (LUNES, MARTES, MIERCOLES))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            assert None not in (lunes, martes, miercoles), "La vista mensual no dibuja esas fechas"
            # La celda del lunes 5 muestra `"08:10 Mantención"` y no está marcada como día bloqueado.
            assert "08:10 Mantención" in lunes.texto, f"Celda del lunes: {lunes.texto}"
            assert "bloqueado" not in lunes.clases
            # La celda del martes 6 está marcada como bloqueada y muestra `"Feriado"`.
            assert "bloqueado" in martes.clases and "Feriado" in martes.texto
            # La celda del miércoles 7 no muestra ningún bloqueo.
            assert "bloqueado" not in miercoles.clases and miercoles.primero("button", clase="bloqueo") is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los bloqueos y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC3 — Bloque bloqueado sin solicitud ni aprobación
# ---------------------------------------------------------------------------

def test_ac3_001_bloque_bloqueado_en_el_paso_1(fases):
    """[AC3-001] Bloque bloqueado enviado en el paso 1 de la solicitud (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Realizar `POST` al paso 1 de `/solicitar/` con la fecha 2027-04-05 y el bloque de 08:10 a 09:40.
            respuesta = post_horario(client, LUNES, [primero])

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200, f"Código {respuesta.status_code}, destino {respuesta.get('Location')}"
            # y vuelve a mostrar el paso 1 con el aviso `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`
            error = dom(respuesta).primero("div", clase="error")
            assert error is not None and error.texto == \
                "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
            # La respuesta no avanza al paso 2.
            assert "paso=2" not in respuesta.get("Location", "")
            # No queda ninguna solicitud registrada.
            assert not _solicitudes().filter(solicitante=solicitante).exists()
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_002_bloqueo_creado_antes_del_envio(fases):
    """[AC3-002] Bloqueo creado entre el paso 1 y el envío de la solicitud."""
    from configuracion.models import Parametros

    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Los términos y condiciones publicados.
        assert Parametros.cargar().terminos.strip(), "Los términos de prueba no están publicados"
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # El solicitante completa el paso 1 con la fecha 2027-04-05 y el bloque de 08:10 a 09:40
        # y el paso 2 con un motivo y una persona en sala.
        preparar_confirmacion(client, LUNES, [primero], motivo="Grabación de cápsula de Bases de Datos", personas=1)
        # Un bloqueo vigente de varios días, del lunes 2027-04-05 al martes 2027-04-06, con el motivo Evento.
        _bloqueo(LUNES, EVENTO, hasta=MARTES)

    try:
        with fases.ejecucion():
            # Realizar `POST` al paso 3 de `/solicitar/` aceptando los términos y condiciones.
            respuesta = post_confirmacion(client)

        with fases.verificacion():
            # La respuesta no muestra `"Solicitud completa"`.
            assert "Solicitud completa" not in respuesta.content.decode("utf-8")
            # No queda ninguna solicitud registrada.
            assert not _solicitudes().filter(solicitante=solicitante).exists(), \
                "Se registró una solicitud por un bloque bloqueado"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac3_003_aprobacion_de_una_solicitud_en_un_bloque_bloqueado(fases, django_capture_on_commit_callbacks):
    """[AC3-003] Aprobación de una solicitud pendiente cuyo bloque se bloqueó."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un validador con la sesión iniciada en un cliente HTTP.
        validador = _validador()
        client = cliente(validador)
        # Un área activa y un solicitante de esa área.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Una solicitud del solicitante, en revisión, para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
        solicitud = solicitud_directa(solicitante, area, LUNES, [primero])
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        _bloqueo(LUNES, MANTENCION, bloque=primero)
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/validador/resolver/` para aprobar la solicitud.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = client.post(url("resolver_solicitud"), {"accion": "aprobar", "solicitud": solicitud.pk})

        with fases.verificacion():
            # La respuesta rechaza la aprobación (`400 Bad Request`) con el aviso `"La sala está bloqueada a las 08:10 (Mantención). No se puede aprobar: recházala."`
            assert respuesta.status_code == 400, f"Código {respuesta.status_code}: {respuesta.content!r}"
            assert respuesta.json().get("error") == \
                "La sala está bloqueada a las 08:10 (Mantención). No se puede aprobar: recházala."
            # La solicitud sigue en revisión
            solicitud.refresh_from_db()
            assert solicitud.estado_validacion == _ev("PENDIENTE"), "Se aprobó una solicitud en un bloque bloqueado"
            # y sin validador que la resolviera.
            assert solicitud.resuelta_por_id is None
            # No se envió ningún correo.
            assert mail.outbox == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar la solicitud, el bloqueo, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[validador, solicitante], areas=[area], solicitudes=[solicitud])


# ---------------------------------------------------------------------------
# AC4 — Advertencia y aviso a las reservas aprobadas afectadas
# ---------------------------------------------------------------------------

def test_ac4_001_advertencia_de_una_reserva_afectada(fases, django_capture_on_commit_callbacks):
    """[AC4-001] Bloqueo sobre una reserva aprobada (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un área activa y la solicitante Ana de esa área.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana", apellido="Solis")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
        reserva = solicitud_directa(ana, area, LUNES, [primero], estado=_ev("ACEPTADA"))
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _post_bloqueo(client, LUNES, EVENTO)
            filas, _ = _afectadas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La respuesta no confirma el bloqueo
            assert not _confirma_bloqueo(respuesta), "El bloqueo se guardó sin advertir la reserva afectada"
            # y lista la reserva de Ana del bloque de 08:10 a 09:40 como afectada.
            assert any("08:10–09:40" in f and "Ana Solis" in f for f in filas), f"Afectadas: {filas}"
            # Ofrece el botón `"Bloquear y avisar"`.
            form = _formulario(dom(respuesta), "Bloquear la sala")
            assert form is not None and any(b.texto == "Bloquear y avisar" for b in form.buscar("button"))
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == []
            # No se envió ningún correo.
            assert mail.outbox == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar cualquier bloqueo registrado, la reserva, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, ana], areas=[area], solicitudes=[reserva])


def test_ac4_002_confirmacion_con_aviso_al_afectado(fases, django_capture_on_commit_callbacks):
    """[AC4-002] Confirmación del bloqueo con una reserva afectada."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un área activa y la solicitante Ana de esa área.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana", apellido="Solis")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
        reserva = solicitud_directa(ana, area, LUNES, [primero], estado=_ev("ACEPTADA"))
        # El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con la reserva de Ana.
        filas, confirmadas = _afectadas(_post_bloqueo(client, LUNES, EVENTO))
        assert confirmadas, f"La preparación no recibió la advertencia: {filas}"
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando la reserva advertida.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _post_bloqueo(client, LUNES, EVENTO, confirmadas=confirmadas)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Queda registrado un único bloqueo vigente.
            assert len(_vigentes()) == 1, f"Bloqueos vigentes: {len(_vigentes())}; avisos: {_avisos(respuesta)}"
            # Se envió un solo correo,
            assert len(mail.outbox) == 1, f"Correos enviados: {[m.to for m in mail.outbox]}"
            # dirigido a Ana,
            assert mail.outbox[0].to == ["ana@uach.cl"]
            # que menciona la fecha de la reserva, `"lunes 5 de abril"`,
            assert "lunes 5 de abril" in mail.outbox[0].body
            # y su horario, `"08:10–09:40"`,
            assert "08:10–09:40" in mail.outbox[0].body
            # y el motivo del bloqueo, `"Evento"`.
            assert "Evento" in mail.outbox[0].body
            # La reserva de Ana queda cancelada.
            reserva.refresh_from_db()
            assert reserva.estado_confirmacion == _ec("CANCELADA"), "La reserva afectada no se canceló"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar el bloqueo, la reserva, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, ana], areas=[area], solicitudes=[reserva])


def test_ac4_003_aviso_solo_a_cada_afectado(fases, django_capture_on_commit_callbacks):
    """[AC4-003] Reservas aprobadas de varios solicitantes junto a solicitudes no afectadas."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un área activa y los solicitantes Ana, Beto, Dani y Eva de esa área.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana", apellido="Solis")
        beto = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto", apellido="Rojas")
        dani = crear_usuario("dani@uach.cl", areas=[area], nombre="Dani", apellido="Vera")
        eva = crear_usuario("eva@uach.cl", areas=[area], nombre="Eva", apellido="Paz")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40, de 09:40 a 11:10 y de 11:10 a 12:40, y el del martes de 08:10 a 09:40.
        b0810, b0940, b1110 = (_bloque(LUNES, h) for h in ("08:10", "09:40", "11:10"))
        martes_0810 = _bloque(MARTES, "08:10")
        # Dos reservas aprobadas de Ana para el lunes 2027-04-05: de 08:10 a 09:40 y de 09:40 a 11:10.
        reservas = [solicitud_directa(ana, area, LUNES, [b], estado=_ev("ACEPTADA")) for b in (b0810, b0940)]
        # Una reserva de Dani, aprobada y después cancelada, para el bloque de 11:10 a 12:40 del lunes 2027-04-05.
        reservas.append(solicitud_directa(dani, area, LUNES, [b1110], estado=_ev("ACEPTADA"), confirmacion=_ec("CANCELADA")))
        # Una reserva aprobada de Beto para el bloque de 11:10 a 12:40 del lunes 2027-04-05.
        reservas.append(solicitud_directa(beto, area, LUNES, [b1110], estado=_ev("ACEPTADA")))
        # Una reserva aprobada de Eva para el bloque de 08:10 a 09:40 del martes 2027-04-06.
        reservas.append(solicitud_directa(eva, area, MARTES, [martes_0810], estado=_ev("ACEPTADA")))
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento
            advertencia = _post_bloqueo(client, LUNES, EVENTO)
            # y leer las reservas afectadas que lista la respuesta.
            filas, confirmadas = _afectadas(advertencia)
            # Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando las reservas advertidas.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _post_bloqueo(client, LUNES, EVENTO, confirmadas=confirmadas)

        with fases.verificacion():
            # La advertencia lista las dos reservas de Ana y la de Beto.
            assert sorted(f.rsplit("·", 1)[-1].strip() for f in filas) == ["Ana Solis", "Ana Solis", "Beto Rojas"], \
                f"Afectadas: {filas}"
            # La advertencia no lista a Dani ni a Eva.
            assert not any("Dani" in f or "Eva" in f for f in filas)
            # Queda registrado un único bloqueo vigente.
            assert len(_vigentes()) == 1, f"Bloqueos vigentes: {len(_vigentes())}; avisos: {_avisos(respuesta)}"
            # Se enviaron dos correos: uno a Ana y uno a Beto.
            assert sorted(m.to[0] for m in mail.outbox) == ["ana@uach.cl", "beto@uach.cl"], \
                f"Correos enviados: {[m.to for m in mail.outbox]}"
            # El correo de Ana menciona sus dos horarios, `"08:10–09:40"` y `"09:40–11:10"`.
            correo_ana = next(m for m in mail.outbox if m.to == ["ana@uach.cl"])
            assert "08:10–09:40" in correo_ana.body and "09:40–11:10" in correo_ana.body
            # Ningún correo va a Dani ni a Eva.
            assert not any(m.to[0] in ("dani@uach.cl", "eva@uach.cl") for m in mail.outbox)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, ana, beto, dani, eva], areas=[area], solicitudes=reservas)


def test_ac4_004_reserva_nueva_antes_de_confirmar(fases, django_capture_on_commit_callbacks):
    """[AC4-004] Reserva aprobada nueva entre la advertencia y la confirmación."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un área activa y los solicitantes Ana y Beto de esa área.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana", apellido="Solis")
        beto = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto", apellido="Rojas")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero, segundo = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")
        # Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
        reservas = [solicitud_directa(ana, area, LUNES, [primero], estado=_ev("ACEPTADA"))]
        # El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con la reserva de Ana.
        filas, solo_ana = _afectadas(_post_bloqueo(client, LUNES, EVENTO))
        assert solo_ana, f"La preparación no recibió la advertencia: {filas}"
        # Después de la advertencia, se aprueba una reserva de Beto para el bloque de 09:40 a 11:10 del lunes 2027-04-05.
        reservas.append(solicitud_directa(beto, area, LUNES, [segundo], estado=_ev("ACEPTADA")))
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando solo la reserva de Ana.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = _post_bloqueo(client, LUNES, EVENTO, confirmadas=solo_ana)
            filas, _ = _afectadas(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La respuesta no confirma el bloqueo
            assert not _confirma_bloqueo(respuesta), "Se guardó el bloqueo sin advertir la reserva nueva"
            # y lista como afectadas la reserva de Ana y la de Beto.
            assert sorted(f.rsplit("·", 1)[-1].strip() for f in filas) == ["Ana Solis", "Beto Rojas"], f"Afectadas: {filas}"
            # No queda ningún bloqueo registrado.
            assert _bloqueos() == []
            # No se envió ningún correo.
            assert mail.outbox == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Vaciar la bandeja de correo de prueba.
            mail.outbox.clear()
            # Eliminar cualquier bloqueo registrado, las reservas, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, ana, beto], areas=[area], solicitudes=reservas)


def test_ac4_005_fallo_del_correo_al_confirmar(fases, django_capture_on_commit_callbacks):
    """[AC4-005] Fallo del correo al confirmar un bloqueo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Un área activa y los solicitantes Ana y Beto de esa área.
        area = crear_area("Decanatura")
        ana = crear_usuario("ana@uach.cl", areas=[area], nombre="Ana", apellido="Solis")
        beto = crear_usuario("beto@uach.cl", areas=[area], nombre="Beto", apellido="Rojas")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        b0810, b0940 = _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")
        # Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05 y otra de Beto para el de 09:40 a 11:10.
        reservas = [solicitud_directa(ana, area, LUNES, [b0810], estado=_ev("ACEPTADA")),
                    solicitud_directa(beto, area, LUNES, [b0940], estado=_ev("ACEPTADA"))]
        # El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con las dos reservas.
        filas, confirmadas = _afectadas(_post_bloqueo(client, LUNES, EVENTO))
        assert confirmadas, f"La preparación no recibió la advertencia: {filas}"
        # Bandeja de correo de prueba vacía.
        mail.outbox.clear()
        # El primer envío de correo falla con un error de conexión; los siguientes funcionan.
        sin_salir, correo = _falla_el_primer_correo()

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando las reservas advertidas.
            respuesta = error = None
            try:
                with django_capture_on_commit_callbacks(execute=True):
                    respuesta = _post_bloqueo(client, LUNES, EVENTO, confirmadas=confirmadas)
            except Exception as e:  # los avisos corren dentro de la petición: lo que lanzan es un 500
                error = e

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` y confirma el bloqueo.
            assert error is None, f"El fallo del correo llega a la respuesta: {error!r}"
            assert respuesta.status_code == 200 and _confirma_bloqueo(respuesta), f"Avisos: {_avisos(respuesta)}"
            # El segundo afectado recibe su correo.
            assert len(sin_salir) == 1, f"Correos que fallaron: {sin_salir}"
            assert [m.to[0] for m in mail.outbox] == [c for c in ("ana@uach.cl", "beto@uach.cl") if c not in sin_salir]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Restaurar el envío de correo y vaciar la bandeja de prueba.
            correo.stop()
            mail.outbox.clear()
            # Eliminar el bloqueo, las reservas, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, ana, beto], areas=[area], solicitudes=reservas)


# ---------------------------------------------------------------------------
# AC5 — Levantamiento de un bloqueo
# ---------------------------------------------------------------------------

def test_ac5_001_levantamiento_de_un_bloqueo_vigente(fases):
    """[AC5-001] Levantamiento de un bloqueo vigente (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        como_admin = cliente(admin)
        # Un área activa y un solicitante de esa área, con la sesión iniciada en otro cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        como_solicitante = cliente(solicitante)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        bloqueo = _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Como administrador, realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Se reprogramó la mantención"`.
            levantamiento = _post_levantar(como_admin, bloqueo, "Se reprogramó la mantención")
            # Como solicitante, realizar `GET` a `/solicitar/bloques/?fecha=2027-04-05`
            respuesta = como_solicitante.get(url("bloques_dia", fecha=LUNES.isoformat()))
            # y leer los bloques del día.
            tarjeta = _tarjeta(respuesta, "08:10")

        with fases.verificacion():
            # La respuesta del levantamiento retorna código HTTP `200 OK`
            assert levantamiento.status_code == 200
            # y confirma que se levantó el bloqueo.
            assert _confirma_levantamiento(levantamiento), f"Avisos: {_avisos(levantamiento)}"
            # El bloqueo ya no está vigente.
            bloqueo.refresh_from_db()
            assert bloqueo.levantado_en is not None
            # El bloque de 08:10 a 09:40 aparece como disponible para el solicitante
            assert tarjeta is not None and "disponible" in tarjeta.clases, "El bloque no volvió a estar disponible"
            # y sin la marca de bloqueado.
            assert not _marcado(tarjeta)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los dos clientes HTTP.
            cerrar(como_admin, como_solicitante)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, los usuarios y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac5_002_levantamiento_de_un_bloqueo_ya_levantado(fases):
    """[AC5-002] Levantamiento de un bloqueo ya levantado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Dos administradores, Ana y Beto; Beto con la sesión iniciada en un cliente HTTP.
        ana = _admin("ana@uach.cl", "Ana", "Rojas")
        beto = _admin("beto@uach.cl", "Beto", "Soto")
        client = cliente(beto)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención,
        bloqueo = _bloqueo(LUNES, MANTENCION, bloque=primero)
        # que Ana levantó a las 14:00 con el motivo `"Primer levantamiento"`.
        reloj.stop()
        reloj = _reloj(time(14, 0))
        _levantar_por_sistema(bloqueo, ana, "Primer levantamiento")
        reloj.stop()
        reloj = _reloj()

    try:
        with fases.ejecucion():
            # Como Beto, realizar `POST` a `/configuracion/bloqueos/` para levantar el mismo bloqueo con el motivo `"Segundo levantamiento"`.
            respuesta = _post_levantar(client, bloqueo, "Segundo levantamiento")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # y muestra el aviso `"Ese bloqueo ya estaba levantado."`.
            assert "Ese bloqueo ya estaba levantado." in _avisos(respuesta)
            # La respuesta no confirma que se levantó el bloqueo.
            assert not _confirma_levantamiento(respuesta)
            # El bloqueo sigue levantado por Ana
            bloqueo.refresh_from_db()
            assert bloqueo.levantado_por_id == ana.pk, "El segundo levantamiento cambió quién levantó el bloqueo"
            # con el motivo `"Primer levantamiento"`
            assert bloqueo.motivo_levantamiento == "Primer levantamiento"
            # y la hora del primer levantamiento, las 14:00.
            assert timezone.localtime(bloqueo.levantado_en) == _local(HOY, time(14, 0))
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y los usuarios de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[ana, beto])


def test_ac5_003_levantamiento_sin_rol_de_administrador(fases):
    """[AC5-003] Levantamiento sin sesión o con una cuenta que no es administradora."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un cliente HTTP sin sesión.
        anonimo = cliente()
        # Un solicitante con la sesión iniciada en otro cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        como_solicitante = cliente(solicitante)
        # Un validador con la sesión iniciada en un tercer cliente HTTP.
        validador = _validador()
        como_validador = cliente(validador)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        bloqueo = _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Desde cada cliente, realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Ya no hace falta"`.
            respuestas = [_post_levantar(c, bloqueo, "Ya no hace falta") for c in (anonimo, como_solicitante, como_validador)]

        with fases.verificacion():
            # Las tres respuestas rechazan la petición: redirigen (`302`) o la prohíben (`403`).
            assert all(_rechaza(r) for r in respuestas), f"Códigos: {[r.status_code for r in respuestas]}"
            # El bloqueo sigue vigente.
            bloqueo.refresh_from_db()
            assert bloqueo.levantado_en is None, "Alguien que no es administrador levantó el bloqueo"
    finally:
        with fases.teardown():
            # Cerrar la sesión de los tres clientes HTTP.
            cerrar(anonimo, como_solicitante, como_validador)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y los usuarios de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante, validador], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac5_004_identificador_de_bloqueo_manipulado(fases):
    """[AC5-004] Identificador de bloqueo manipulado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        client.raise_request_exception = False  # un error del servidor se lee como 500

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para levantar con `bloqueo` igual a `"abc"`, vacío y `"999999"`.
            respuestas = {pk: _post_levantar(client, SimpleNamespace(pk=pk, desde=LUNES), "Prueba")
                          for pk in ("abc", "", "999999")}

        with fases.verificacion():
            # Las tres respuestas retornan código HTTP `404 Not Found`.
            codigos = {pk: r.status_code for pk, r in respuestas.items()}
            assert codigos == {"abc": 404, "": 404, "999999": 404}, f"Códigos: {codigos}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el usuario de prueba.
            eliminar(usuarios=[admin])


# ---------------------------------------------------------------------------
# AC6 — Registro de bloqueos y levantamientos
# ---------------------------------------------------------------------------

def test_ac6_001_registro_de_un_bloqueo(fases):
    """[AC6-001] Registro de un bloqueo con su administrador, su fecha y su motivo (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # La administradora Ana Rojas, `ana@uach.cl`, con la sesión iniciada en un cliente HTTP.
        ana = _admin("ana@uach.cl", "Ana", "Rojas")
        client = cliente(ana)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento y el detalle `"Taller de profesores"`.
            _post_bloqueo(client, LUNES, EVENTO, detalle="Taller de profesores")
            # Realizar `GET` a la vista mensual de `/configuracion/bloques/` de abril de 2027
            respuesta = client.get(url("panel_bloques", vista="mes", desde=LUNES.isoformat()))
            # y leer el registro de bloqueos.
            registro = _registro(respuesta)

        with fases.verificacion():
            # El bloqueo queda registrado a nombre de Ana Rojas,
            bloqueos = _bloqueos()
            assert len(bloqueos) == 1 and bloqueos[0].bloqueado_por_id == ana.pk, "El bloqueo no quedó a nombre de quien lo hizo"
            # con la fecha y hora del registro, el miércoles 2027-03-10 a las 15:00,
            assert timezone.localtime(bloqueos[0].bloqueado_en) == _local(HOY, time(15, 0))
            # y con el motivo Evento.
            assert bloqueos[0].motivo == EVENTO
            # El registro de la vista mensual tiene una entrada del bloqueo del lunes 5 de abril
            entrada = next((f for f in registro if any("lunes 5 de abril" in c.casefold() for c in f)), None)
            assert entrada is not None, f"Registro: {registro}"
            # con el motivo Evento,
            assert any(c.startswith("Evento") for c in entrada), f"Entrada: {entrada}"
            # el correo de Ana, `ana@uach.cl`,
            assert "ana@uach.cl" in entrada
            # y la fecha del registro, `10/03/2027 15:00`.
            assert "10/03/2027 15:00" in entrada
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[ana])


def test_ac6_002_registro_del_levantamiento_por_otro_administrador(fases):
    """[AC6-002] Registro de un levantamiento hecho por otro administrador."""
    with fases.setup():
        # Dos administradores, Ana Rojas (`ana@uach.cl`) y Beto Soto (`beto@uach.cl`).
        ana = _admin("ana@uach.cl", "Ana", "Rojas")
        beto = _admin("beto@uach.cl", "Beto", "Soto")
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención, que Ana registró el lunes 2027-03-08 a las 10:00.
        antes = _reloj(time(10, 0), date(2027, 3, 8))
        bloqueo = _bloqueo(LUNES, MANTENCION, bloque=primero, quien=ana)
        antes.stop()
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Beto con la sesión iniciada en un cliente HTTP.
        client = cliente(beto)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Se reprogramó la mantención"`.
            _post_levantar(client, bloqueo, "Se reprogramó la mantención")
            # Realizar `GET` a la vista mensual de `/configuracion/bloques/` de abril de 2027
            respuesta = client.get(url("panel_bloques", vista="mes", desde=LUNES.isoformat()))
            # y leer el registro de bloqueos.
            registro = _registro(respuesta)

        with fases.verificacion():
            # El bloqueo sigue guardado, a nombre de Ana y con la fecha del lunes 2027-03-08 a las 10:00.
            bloqueos = _bloqueos()
            assert [b.pk for b in bloqueos] == [bloqueo.pk], "Levantar el bloqueo borró la fila"
            assert bloqueos[0].bloqueado_por_id == ana.pk
            assert timezone.localtime(bloqueos[0].bloqueado_en) == _local(date(2027, 3, 8), time(10, 0))
            # El levantamiento queda a nombre de Beto,
            assert bloqueos[0].levantado_por_id == beto.pk
            # con la fecha y hora del miércoles 2027-03-10 a las 15:00
            assert bloqueos[0].levantado_en is not None and timezone.localtime(bloqueos[0].levantado_en) == _local(HOY, time(15, 0))
            # y con el motivo `"Se reprogramó la mantención"`.
            assert bloqueos[0].motivo_levantamiento == "Se reprogramó la mantención"
            # El registro de la vista mensual tiene una entrada del levantamiento con el correo de Beto y el motivo `"Se reprogramó la mantención"`
            assert any("beto@uach.cl" in f and "Se reprogramó la mantención" in f for f in registro), f"Registro: {registro}"
            # y conserva la entrada del bloqueo con el correo de Ana.
            assert any("ana@uach.cl" in f and any(c.startswith("Mantención") for c in f) for f in registro)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y los usuarios de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[ana, beto])


def test_ac6_003_levantamiento_sin_motivo(fases):
    """[AC6-003] Levantamiento sin motivo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un administrador con la sesión iniciada en un cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
        bloqueo = _bloqueo(LUNES, MANTENCION, bloque=primero)

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo sin motivo.
            vacio = _post_levantar(client, bloqueo, "")
            # Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con un motivo de solo espacios.
            espacios = _post_levantar(client, bloqueo, "   ")

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`
            assert vacio.status_code == 200 and espacios.status_code == 200
            # y muestran el error `"Escribe por qué se levanta el bloqueo."`.
            for respuesta in (vacio, espacios):
                assert _errores_de_bloqueo(respuesta) == ["Escribe por qué se levanta el bloqueo."]
            # Ninguna de las dos respuestas confirma que se levantó el bloqueo.
            assert not _confirma_levantamiento(vacio) and not _confirma_levantamiento(espacios)
            # El bloqueo sigue vigente,
            bloqueo.refresh_from_db()
            assert bloqueo.levantado_en is None, "El bloqueo se levantó sin motivo"
            # sin administrador ni fecha de levantamiento.
            assert bloqueo.levantado_por_id is None
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y el usuario de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[admin])


def test_ac6_004_responsable_enviado_en_el_formulario(fases):
    """[AC6-004] Responsable enviado en el formulario del bloqueo."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Dos administradores, Ana y Beto; Ana con la sesión iniciada en un cliente HTTP.
        ana = _admin("ana@uach.cl", "Ana", "Rojas")
        beto = _admin("beto@uach.cl", "Beto", "Soto")
        client = cliente(ana)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        _bloque(LUNES, "08:10"), _bloque(LUNES, "09:40")

    try:
        with fases.ejecucion():
            # Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento, agregando a Beto como responsable del bloqueo.
            _post_bloqueo(client, LUNES, EVENTO, **{"bq-bloqueado_por": beto.pk, "bloqueado_por": beto.pk})

        with fases.verificacion():
            # Queda registrado un único bloqueo
            bloqueos = _bloqueos()
            assert len(bloqueos) == 1, f"Bloqueos registrados: {len(bloqueos)}"
            # a nombre de Ana.
            assert bloqueos[0].bloqueado_por_id == ana.pk, "El registro tomó el responsable que mandó el formulario"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo y los usuarios de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[ana, beto])


# ---------------------------------------------------------------------------
# AC7 — Motivo visible para el solicitante
# ---------------------------------------------------------------------------

def test_ac7_001_motivo_de_un_bloque_en_el_paso_1(fases):
    """[AC7-001] Motivo y detalle del bloqueo de un bloque en el paso 1 de la solicitud (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Evento y el detalle `"Taller de profesores"`.
        _bloqueo(LUNES, EVENTO, bloque=primero, detalle="Taller de profesores")

    try:
        with fases.ejecucion():
            # Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
            respuesta = _paso_1(client, LUNES)
            # y leer el texto de la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página dice que la sala no está disponible el lunes 5 de abril de 08:10 a 09:40,
            frases = _frases(raiz, "lunes 5 de abril", "08:10")
            assert frases, "La página del paso 1 no dice que el bloque del lunes 5 de abril está bloqueado"
            # con el motivo `"Evento"`
            assert any("Evento" in f for f in frases), f"Lo que dice la página: {frases}"
            # y el detalle `"Taller de profesores"`.
            assert any("Taller de profesores" in f for f in frases)
            # La página no da por bloqueado el bloque de 09:40 a 11:10 de ese día.
            assert not _frases(raiz, "lunes 5 de abril", "09:40 a 11:10")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac7_002_motivo_de_un_dia_completo_en_el_paso_1(fases):
    """[AC7-002] Motivo de un día completo bloqueado en el paso 1 de la solicitud."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La jornada por defecto, de lunes a viernes.
        _bloque(LUNES, "08:10"), _bloque(MARTES, "08:10")
        # Un bloqueo vigente de todo el día lunes 2027-04-05, con el motivo Feriado y el detalle `"Aniversario regional"`.
        _bloqueo(LUNES, FERIADO, detalle="Aniversario regional")

    try:
        with fases.ejecucion():
            # Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
            respuesta = _paso_1(client, LUNES)
            # y leer el texto de la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página dice que la sala no está disponible el lunes 5 de abril, todo el día,
            frases = _frases(raiz, "lunes 5 de abril", "todo el día")
            assert frases, "La página del paso 1 no dice que el lunes 5 de abril está bloqueado"
            # con el motivo `"Feriado"`
            assert any("Feriado" in f for f in frases), f"Lo que dice la página: {frases}"
            # y el detalle `"Aniversario regional"`.
            assert any("Aniversario regional" in f for f in frases)
            # La página no da por bloqueado el martes 6 de abril.
            assert not _frases(raiz, "martes 6 de abril")
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


def test_ac7_003_detalle_con_codigo_html(fases):
    """[AC7-003] Detalle del bloqueo con código HTML o JavaScript."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
        primero = _bloque(LUNES, "08:10")
        _bloque(LUNES, "09:40")
        # Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Evento y el detalle `<script>alert("x")</script><b>Taller</b>`.
        _bloqueo(LUNES, EVENTO, bloque=primero, detalle='<script>alert("x")</script><b>Taller</b>')

    try:
        with fases.ejecucion():
            # Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
            respuesta = _paso_1(client, LUNES)
            # y leer el HTML de la respuesta.
            html = respuesta.content.decode("utf-8")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El detalle aparece como texto escapado, con `&lt;script&gt;`.
            assert "&lt;script&gt;" in html, "La página no muestra el detalle del bloqueo"
            # El HTML no contiene la etiqueta `<script>alert("x")</script>`
            assert '<script>alert("x")</script>' not in html
            # ni la etiqueta `<b>Taller</b>`.
            assert "<b>Taller</b>" not in html
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac7_004_motivo_con_mas_de_ocho_bloqueos(fases):
    """[AC7-004] Motivo de un bloqueo con más de ocho vigentes."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _reloj()
        # Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
        area = crear_area("Decanatura")
        solicitante = crear_usuario("rosa@uach.cl", areas=[area])
        client = cliente(solicitante)
        # Ocho bloqueos vigentes del bloque de 08:10 a 09:40, uno por día hábil desde el lunes 2027-04-05, con el motivo Mantención.
        for dia in (5, 6, 7, 8, 9, 12, 13, 14):
            fecha = date(2027, 4, dia)
            _bloqueo(fecha, MANTENCION, bloque=_bloque(fecha, "08:10"))
        # Un bloqueo vigente de todo el lunes 2027-05-03, con el motivo Evento y el detalle `"Claustro"`.
        _bloqueo(date(2027, 5, 3), EVENTO, detalle="Claustro")

    try:
        with fases.ejecucion():
            # Realizar `GET` al paso 1 de `/solicitar/` en mayo de 2027
            respuesta = _paso_1(client, date(2027, 5, 3))
            # y leer el texto de la página.
            raiz = dom(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # La página dice que la sala no está disponible el lunes 3 de mayo, con el detalle `"Claustro"`.
            assert _frases(raiz, "lunes 3 de mayo", "Claustro"), \
                f"Lo que dice la página de ese día: {_frases(raiz, 'lunes 3 de mayo')}"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar los bloqueos, el usuario y el área de prueba.
            _borrar_bloqueos()
            eliminar(usuarios=[solicitante], areas=[area])
