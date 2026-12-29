from datetime import date
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.views.decorators.http import require_POST, require_safe

from agenda.models import Bloqueo, corte_de, primera_fecha_pedible
from configuracion.models import Parametros
from personas.models import Area, Rol, Sancion
from personas.permisos import solo_administradores

from . import validacion
from .calendar import area_del_asistente, construir_calendario_contexto
from .forms import (
    MAXIMO_ACOMPANANTES,
    MAXIMO_PERSONAS,
    AcompananteFormSet,
    FechaReservaForm,
    HistorialValidacionForm,
    SeleccionAreaForm,
    SeleccionHorarioForm,
    SolicitudForm,
    primer_error,
)
from .models import Solicitud
from .services import (
    cancelar_solicitud,
    confirmar_solicitud,
    guardar_solicitud_completa,
    marcas,
    motivo_horario_invalido,
    obtener_bloques_dia_para_usuario,
    resolver,
    retirar_solicitud,
    revisar_acompanantes,
)
from .wizard import PasoSolicitud, SolicitudWizard

# Los bloqueos que ve el solicitante en el paso 1. El calendario ya no ofrece
# esos bloques; la lista dice por qué faltan. Más que esto ya no es un aviso.
BLOQUEOS_VISIBLES = 8


def es_solicitante(usuario):
    return usuario.is_authenticated and usuario.tiene_rol(Rol.SOLICITANTE)


def es_validador(usuario):
    return usuario.is_authenticated and usuario.tiene_rol(Rol.VALIDADOR)


def puede_validar(usuario):
    """Decisión del 04/10: el administrador también valida."""
    return usuario.is_authenticated and (usuario.es_administrador or usuario.tiene_rol(Rol.VALIDADOR))


def _datos_validacion():
    return {"datos": validacion.cargar()}


@user_passes_test(es_validador, login_url="login_validacion")
def panel_validador(request):
    """Bandeja del validador (US-07)."""
    return render(request, "solicitudes/validador.html", _datos_validacion())


@solo_administradores
def panel_validacion_admin(request):
    """La misma bandeja como pestaña del panel del administrador."""
    return render(request, "solicitudes/validacion_admin.html", {**_datos_validacion(), "pestana": "validacion"})


@user_passes_test(puede_validar, login_url="login_validacion")
@require_POST
def resolver_solicitud(request):
    """Aprobar o rechazar desde el panel. Responde JSON al fetch de Alpine: la
    pantalla cambia solo si esto guardó."""
    accion = request.POST.get("accion")
    try:
        solicitud_id = int(request.POST.get("solicitud", ""))
    except ValueError:
        solicitud_id = None
    if solicitud_id is None or accion not in ("aprobar", "rechazar"):
        return JsonResponse({"error": "Pedido inválido. Recarga la página."}, status=400)
    try:
        resolver(solicitud_id, accion == "aprobar", request.POST.get("motivo", ""), request.user,
                 url_base=request.build_absolute_uri("/").rstrip("/"))
    except ValidationError as error:
        return JsonResponse({"error": " ".join(error.messages)}, status=400)
    return JsonResponse({"ok": True})


RESOLUCIONES_POR_PAGINA = 20


def _envoltorio_validacion(usuario):
    """El administrador ve el historial dentro de su pestaña Validación; el
    validador, con el encabezado de su panel. Con los dos roles manda el de
    administrador, como en destino_tras_login."""
    if usuario.es_administrador:
        return {"envoltorio": "panel.html", "pestana": "validacion", "panel": reverse("panel_validacion")}
    return {"envoltorio": "solicitudes/_base_validador.html", "panel": reverse("panel_validador")}


@user_passes_test(puede_validar, login_url="login_validacion")
@require_safe
def historial_validacion(request):
    """US-11: lo que aprobaron o rechazaron todos los validadores y el
    administrador, filtrado por GET y de RESOLUCIONES_POR_PAGINA por página.

    Es solo lectura (AC4): solo responde a GET, y no hay nada que enviar por POST.
    """
    filtros = HistorialValidacionForm(request.GET)
    resoluciones = (
        filtros.filtrar(Solicitud.objects.resueltas())
        .con_detalle()
        .select_related("solicitante", "resuelta_por")
    )
    # Los filtros con la página al final y vacía: los enlaces de página los
    # repiten, y filtrar de nuevo vuelve a la primera.
    consulta = request.GET.copy()
    consulta.pop("pagina", None)
    consulta["pagina"] = ""
    contexto = {
        **_envoltorio_validacion(request.user),
        "filtros": filtros,
        "filtrado": any(v for k, v in consulta.items() if k != "pagina"),
        # Los enlaces de página le agregan el número al final.
        "url_pagina": f"{reverse('historial_validacion')}?{consulta.urlencode()}",
        # El detalle vuelve a esta misma página con estos mismos filtros.
        "consulta_completa": request.GET.urlencode(),
        "pagina": Paginator(resoluciones, RESOLUCIONES_POR_PAGINA).get_page(request.GET.get("pagina")),
    }
    # Igual que Mis solicitudes: htmx pide solo la tabla, salvo al restaurar
    # el historial del navegador.
    if request.headers.get("HX-Request") and not request.headers.get("HX-History-Restore-Request"):
        respuesta = render(request, "solicitudes/_tabla_resoluciones.html", contexto)
    else:
        respuesta = render(request, "solicitudes/historial_validacion.html", contexto)
    patch_vary_headers(respuesta, ["HX-Request", "HX-History-Restore-Request"])
    return respuesta


@user_passes_test(puede_validar, login_url="login_validacion")
@require_safe
def resolucion(request, solicitud_id):
    """US-11 AC5: la solicitud tal como se envió, junto a su resolución. Solo de
    las resueltas, igual que el historial."""
    solicitud = get_object_or_404(
        Solicitud.objects.resueltas().con_detalle()
        .select_related("solicitante", "resuelta_por", "asignada_a__solicitante")
        .prefetch_related("acompanantes"),
        pk=solicitud_id,
    )
    # Lo que llega por GET son los filtros del historial, y solo se usan para
    # volver a él: el destino es siempre esta misma ruta.
    volver = reverse("historial_validacion")
    if request.GET:
        volver += f"?{request.GET.urlencode()}"
    return render(request, "solicitudes/resolucion.html", {
        **_envoltorio_validacion(request.user),
        "solicitud": solicitud,
        "volver": volver,
        "consulta_completa": request.GET.urlencode(),
    })


SOLICITUDES_POR_PAGINA = 20
VISTAS_HISTORIAL = ("proximas", "anteriores")


def _contexto_historial(usuario, vista, numero_pagina):
    """Lo que dibuja la tabla del historial: pestaña, página y cuentas."""
    if vista not in VISTAS_HISTORIAL:
        vista = "proximas"

    hoy = timezone.localdate()
    propias = Solicitud.objects.de(usuario)
    proximas, anteriores = propias.proximas(hoy), propias.anteriores(hoy)
    solicitudes = (proximas.con_disputa() if vista == "proximas" else anteriores).con_detalle()

    pagina = Paginator(solicitudes, SOLICITUDES_POR_PAGINA).get_page(numero_pagina)
    if vista == "proximas":
        # US-06 AC3: hasta cuándo se puede pedir cada horario en disputa.
        parametros = Parametros.cargar()
        for solicitud in pagina:
            solicitud.corte = corte_de(solicitud.fecha, parametros)

    contexto = {
        "pagina": pagina,
        "vista": vista,
        "total_proximas": proximas.count(),
        "total_anteriores": anteriores.count(),
    }
    return contexto


@user_passes_test(es_solicitante, login_url="login_solicitante")
def mis_solicitudes(request):
    """Historial de solicitudes del solicitante con su estado actual (US-09).

    Cada solicitud muestra su área, sus bloques (hora de inicio y término) y la
    fecha. Se listan todas las del usuario conectado, de cualquiera de sus áreas,
    separadas en próximas y anteriores y de a SOLICITUDES_POR_PAGINA por página.
    """
    contexto = _contexto_historial(request.user, request.GET.get("vista"), request.GET.get("pagina"))

    # htmx pide solo la tabla. Al volver con el botón Atrás sin la página en su
    # caché, htmx la pide entera (HX-History-Restore-Request), igual que el
    # navegador sin htmx.
    if request.headers.get("HX-Request") and not request.headers.get("HX-History-Restore-Request"):
        respuesta = render(request, "solicitudes/_tabla_historial.html", contexto)
    else:
        respuesta = render(request, "solicitudes/mis_solicitudes.html", contexto)
    # La misma URL entrega tabla o página según la cabecera: que la caché del
    # navegador no las confunda.
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


@user_passes_test(es_solicitante, login_url="login_solicitante")
@require_POST
def retirar(request, solicitud_id):
    """Retira una solicitud propia que la Oficina todavía no revisa.

    htmx recibe la tabla redibujada en la misma pestaña y página. Sin htmx se
    redirige al historial, para que recargar no reenvíe el formulario.
    """
    if retirar_solicitud(request.user, solicitud_id):
        messages.success(request, f"Retiraste la solicitud #{solicitud_id}. Su horario queda libre.")
    else:
        # Ajena, inexistente o ya revisada: el mismo mensaje para no revelar
        # cuáles existen.
        messages.error(request, f"No se pudo retirar la solicitud #{solicitud_id}: ya no está en revisión.")

    vista, pagina = request.POST.get("vista"), request.POST.get("pagina")
    if request.headers.get("HX-Request"):
        return render(request, "solicitudes/_tabla_historial.html", _contexto_historial(request.user, vista, pagina))
    return redirect(f"{reverse('mis_solicitudes')}?{urlencode({'vista': vista or 'proximas', 'pagina': pagina or 1})}")


@user_passes_test(es_solicitante, login_url="login_solicitante")
def confirmar(request, solicitud_id):
    """US-03: la página del enlace para confirmar asistencia. Es el mismo enlace
    de Mis solicitudes y del correo de aceptación. El GET solo muestra la
    reserva y confirma el POST, para que un lector de correo que abre los
    enlaces no confirme solo."""
    solicitud = get_object_or_404(Solicitud.objects.de(request.user).con_detalle(), pk=solicitud_id)
    if request.method == "POST":
        if confirmar_solicitud(request.user, solicitud_id):
            messages.success(request, f"Confirmaste tu asistencia a la reserva #{solicitud_id}.")
        else:
            messages.error(request, f"La reserva #{solicitud_id} ya no se puede confirmar.")
        return redirect(f"{reverse('mis_solicitudes')}?vista=proximas")
    return render(request, "solicitudes/confirmar.html", {"solicitud": solicitud})


@user_passes_test(es_solicitante, login_url="login_solicitante")
def cancelar(request, solicitud_id):
    """US-03 AC4: la página del enlace para cancelar, de Mis solicitudes y del
    recordatorio. Como en confirmar, el GET solo muestra la reserva: su pregunta
    es la segunda confirmación, y cancela el POST."""
    solicitud = get_object_or_404(Solicitud.objects.de(request.user).con_detalle(), pk=solicitud_id)
    if request.method == "POST":
        if cancelar_solicitud(request.user, solicitud_id):
            messages.success(request, f"Cancelaste la reserva #{solicitud_id}. Su horario queda libre y la Oficina ya está avisada.")
        else:
            messages.error(request, f"La reserva #{solicitud_id} ya no se puede cancelar.")
        return redirect(f"{reverse('mis_solicitudes')}?vista=proximas")
    return render(request, "solicitudes/cancelar.html", {"solicitud": solicitud})


def calendario(request):
    """Vista pública para consultar disponibilidad de la sala en el calendario."""
    fecha_str = request.POST.get("fecha") if request.method == "POST" else request.GET.get("fecha")
    bloques_ids = []
    mensaje_confirmacion = None
    error_confirmacion = None

    if request.method == "POST":
        form = SeleccionHorarioForm(request.POST, usuario=request.user, exigir_todos=False)
        bloques_ids = form.ids_enviados
        if form.is_valid():
            fecha, bloques = form.cleaned_data["fecha"], form.cleaned_data["bloques"]
            mensaje_confirmacion = (
                f"Día seleccionado: {fecha:%d/%m/%Y}. "
                f"Bloque(s) seleccionado(s): {', '.join(b.texto for b in bloques)}."
            )
        else:
            error_confirmacion = primer_error(form)

    ctx = construir_calendario_contexto(request, fecha_str=fecha_str, bloques_seleccionados_ids=bloques_ids)
    ctx.update({
        "mensaje_confirmacion": mensaje_confirmacion,
        "error_confirmacion": error_confirmacion,
    })
    return render(request, "solicitudes/calendario.html", ctx)


def bloques_dia(request):
    """Vista parcial HTMX para consultar y desplegar los bloques de una fecha."""
    fecha_str = request.GET.get("fecha")
    fecha = FechaReservaForm.fecha_de(fecha_str)
    # Los nombres de la unidad solo dentro del asistente; el calendario público
    # sigue mostrando solo la cantidad.
    area_unidad = area_del_asistente(request) if request.GET.get("paso") else None
    bloques = obtener_bloques_dia_para_usuario(
        fecha=fecha, usuario=request.user, area_id=area_unidad.id if area_unidad else None
    ) if fecha else []
    return render(request, "solicitudes/bloques_dia.html", {
        "area_unidad": area_unidad,
        "fecha": fecha,
        "fecha_str": fecha_str,
        "bloques": bloques,
    })


def _sancionado(request):
    """US-10 AC2: en vez del formulario, el motivo y desde cuándo puede volver a
    pedir. None si no tiene una sanción vigente. Va antes que el área, porque
    elegir un área no le serviría de nada."""
    sancion = request.user.sancion_vigente
    if sancion is None:
        return None
    return render(request, "solicitudes/sancionado.html", {"sancion": sancion})


@user_passes_test(es_solicitante, login_url="login_solicitante")
def mis_sanciones(request):
    """US-10 AC4: las vigentes primero y después las pasadas, siempre del usuario
    conectado. No hay dirección por sanción, así que no hay cómo pedir una ajena."""
    propias = Sancion.objects.filter(usuario=request.user).select_related("levantada_por")
    return render(request, "solicitudes/mis_sanciones.html", {
        "vigentes": propias.vigentes().order_by("-termino", "-id"),
        "pasadas": propias.pasadas(),
    })


@user_passes_test(es_solicitante, login_url="login_solicitante")
def solicitar_area(request):
    """Paso previo de selección de área académica para usuarios con múltiples áreas activas."""
    if respuesta := _sancionado(request):
        return respuesta
    areas = list(request.user.areas.filter(activa=True))
    if not areas:
        return render(request, "solicitudes/sin_area.html")

    wizard = SolicitudWizard(request.session)
    if len(areas) == 1:
        wizard.ajustar_area(areas)
        return redirect(reverse("solicitar"))

    es_cambio = bool(request.GET.get("cambiar"))

    if request.method == "POST":
        form = SeleccionAreaForm(request.POST, usuario=request.user)
        if form.is_valid():
            area_seleccionada = form.cleaned_data["area"]
            wizard.guardar_area(
                area_id=area_seleccionada.id,
                area_nombre=area_seleccionada.nombre,
                reset_horario=es_cambio,
            )
            return redirect(reverse("solicitar"))
    else:
        initial = {}
        if wizard.tiene_area and not es_cambio:
            initial["area"] = wizard.area_id
        form = SeleccionAreaForm(initial=initial, usuario=request.user)

    return render(request, "solicitudes/seleccionar_area.html", {
        "form": form,
        "areas": areas,
        "es_cambio": es_cambio,
    })


@user_passes_test(es_solicitante, login_url="login_solicitante")
def solicitar(request):
    """Flujo multipaso de solicitud de reserva (US-02).

    Paso 1: Selección de horario y bloques en el calendario de disponibilidad.
    Paso 2: Datos de la actividad (motivo y acompañantes).
    Paso 3: Revisión de la reserva, aceptación de términos y confirmación.
    """
    # También corta los POST de cualquier paso: quien está sancionado no avanza.
    if respuesta := _sancionado(request):
        return respuesta
    areas = list(request.user.areas.filter(activa=True))
    if not areas:
        return render(request, "solicitudes/sin_area.html")

    wizard = SolicitudWizard(request.session)
    tiene_multiples_areas = len(areas) > 1

    paso_param = request.POST.get("paso", request.GET.get("paso"))
    paso_solicitado = PasoSolicitud.resolver(paso_param) if paso_param else PasoSolicitud.HORARIO
    # Antes de revisar unidad y horario: si dejaron de valer mientras tanto, lo escrito no se pierde.
    if request.method == "POST" and paso_solicitado == PasoSolicitud.DATOS:
        _guardar_borrador(request.POST, wizard)

    if tiene_multiples_areas and (request.GET.get("cambiar_area") or request.GET.get("cambiar")):
        wizard.limpiar_horario()
        return redirect(f"{reverse('solicitar_area')}?cambiar=1")

    falta_area = wizard.ajustar_area(areas)
    if falta_area == "elegir":
        return redirect(reverse("solicitar_area"))
    if falta_area == "cambiar":
        return redirect(f"{reverse('solicitar_area')}?cambiar=1")

    paso_actual = paso_solicitado.validar_acceso(wizard.datos)
    if paso_actual != paso_solicitado and (
        request.method == "GET" or paso_solicitado == PasoSolicitud.CONFIRMACION
    ):
        return redirect(f"{reverse('solicitar')}?paso={paso_actual.value}")

    # Regresar al paso 1 si el horario seleccionado previamente dejó de ser válido
    if paso_actual >= PasoSolicitud.DATOS:
        fecha = date.fromisoformat(wizard.fecha_str)
        motivo = motivo_horario_invalido(
            request.user, fecha, wizard.bloques_ids, wizard.datos.get("bloques_texto", ""),
            area_id=wizard.area_id,
        )
        if motivo:
            wizard.limpiar_horario()
            messages.error(request, f"{motivo} Elige otro horario.")
            consulta = urlencode({"year": fecha.year, "month": fecha.month, "fecha": fecha.isoformat()})
            return redirect(f"{reverse('solicitar')}?{consulta}")
    
    manejar = {
        PasoSolicitud.HORARIO: _manejar_paso_horario,
        PasoSolicitud.DATOS: _manejar_paso_datos,
        PasoSolicitud.CONFIRMACION: _manejar_paso_confirmacion,
    }[paso_actual]
    return manejar(request, wizard, puede_cambiar_area=tiene_multiples_areas)


@user_passes_test(es_solicitante, login_url="login_solicitante")
def enviada(request, solicitud_id):
    """Confirmación de una solicitud recién enviada, leída de la base."""
    solicitud = get_object_or_404(
        Solicitud.objects.de(request.user).con_detalle().prefetch_related("acompanantes"),
        pk=solicitud_id,
    )
    return render(request, "solicitudes/enviada.html", {"solicitud": solicitud})


def _manejar_paso_horario(request, wizard: SolicitudWizard, puede_cambiar_area: bool = False):
    error_bloques = None

    if request.method == "POST":
        form = SeleccionHorarioForm(request.POST, usuario=request.user, area_id=wizard.area_id)
        if form.is_valid():
            bloques = form.cleaned_data["bloques"]
            wizard.guardar_horario(
                form.cleaned_data["fecha"].isoformat(),
                [b.id for b in bloques],
                ", ".join(b.texto for b in bloques),
            )
            return redirect(f"{reverse('solicitar')}?paso={PasoSolicitud.DATOS.value}")
        error_bloques = primer_error(form)

    # Al volver desde el paso 2, el calendario abre en el mes del día ya elegido.
    guardada = FechaReservaForm.fecha_de(wizard.fecha_str) if wizard.fecha_str and "month" not in request.GET else None
    contexto = construir_calendario_contexto(
        request,
        year=guardada.year if guardada else None,
        month=guardada.month if guardada else None,
        fecha_str=wizard.fecha_str,
        bloques_seleccionados_ids=wizard.bloques_ids,
        paso=PasoSolicitud.HORARIO.value,
    )
    contexto.update({
        "paso": PasoSolicitud.HORARIO.value,
        "error_paso": error_bloques,
        "reserva": wizard.obtener_resumen(),
        "puede_cambiar_area": puede_cambiar_area,
        # US-05: la nota del área se lee antes de elegir bloques, no solo al validar.
        "area": Area.objects.filter(pk=wizard.area_id).first(),
        # US-17 AC7: qué no se puede pedir y por qué. Desde la primera fecha
        # pedible, porque lo anterior tampoco se podría pedir sin bloqueo.
        "bloqueos": Bloqueo.objects.vigentes()
                    .filter(hasta__gte=primera_fecha_pedible())
                    .select_related("bloque")[:BLOQUEOS_VISIBLES],
    })
    return render(request, "solicitudes/solicitar.html", contexto)


def _guardar_borrador(datos, wizard: SolicitudWizard):
    """Lo escrito en el paso 2, tal cual y sin validar."""
    try:
        personas = int(datos.get("personas", ""))
    except ValueError:
        personas = wizard.personas
    wizard.guardar_datos_actividad(
        motivo=datos.get("motivo", ""),
        observaciones=datos.get("observaciones", ""),
        personas=personas,
        acompanantes=[
            {campo: fila[campo].value() or "" for campo in ("nombre", "correo")}
            for fila in AcompananteFormSet(datos).forms[:MAXIMO_ACOMPANANTES]
        ],
        borrador=True,
    )


def _manejar_paso_datos(request, wizard: SolicitudWizard, puede_cambiar_area: bool = False):
    errores_acompanantes = []

    if "volver" in request.POST:
        return redirect(f"{reverse('solicitar')}?paso={PasoSolicitud.HORARIO.value}")

    if request.method == "POST":
        form = SolicitudForm(request.POST, usuario=request.user, exigir_terminos=False)
        formset = AcompananteFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            personas_declaradas = form.cleaned_data["personas"]
            esperados = personas_declaradas - 1
            llenos, errores_acompanantes = revisar_acompanantes(
                formset,
                esperados=esperados,
                correo_solicitante=request.user.email,
            )

            if not errores_acompanantes:
                acompanantes_data = [
                    {"nombre": f.cleaned_data["nombre"].strip(), "correo": f.cleaned_data["correo"].strip().lower()}
                    for f in llenos
                ]
                wizard.guardar_datos_actividad(
                    motivo=form.cleaned_data["motivo"].strip(),
                    observaciones=form.cleaned_data.get("observaciones", "").strip(),
                    personas=personas_declaradas,
                    acompanantes=acompanantes_data,
                )
                return redirect(f"{reverse('solicitar')}?paso={PasoSolicitud.CONFIRMACION.value}")
    else:
        initial_form = {
            "motivo": wizard.motivo,
            "observaciones": wizard.observaciones,
            "personas": wizard.personas,
        }
        form = SolicitudForm(initial=initial_form, usuario=request.user, exigir_terminos=False)
        formset = AcompananteFormSet(initial=wizard.acompanantes)

    contexto = {
        "paso": PasoSolicitud.DATOS.value,
        "form": form,
        "formset": formset,
        "personas_inicial": wizard.personas,
        "maximo_personas": MAXIMO_PERSONAS,
        "maximo_acompanantes": MAXIMO_ACOMPANANTES,
        "reserva": wizard.obtener_resumen(),
        "errores": errores_acompanantes,
        "puede_cambiar_area": puede_cambiar_area,
    }
    return render(request, "solicitudes/solicitar.html", contexto)


def _manejar_paso_confirmacion(request, wizard: SolicitudWizard, puede_cambiar_area: bool = False):
    resumen = wizard.obtener_resumen()
    error_terminos = None
    terminos_texto = Parametros.cargar().terminos.strip()

    if not terminos_texto:
        error_terminos = "No puedes enviar la solicitud porque la OEV aún no ha publicado los términos y condiciones."
    elif request.method == "POST":
        acepta_terminos = request.POST.get("acepta_terminos", "").strip().lower() in {"1", "on", "true"}
        if not acepta_terminos:
            error_terminos = "Tienes que aceptar los términos y condiciones para enviar la solicitud."
        else:
            try:
                solicitud_obj = guardar_solicitud_completa(
                    usuario=request.user,
                    datos_reserva=wizard.datos,
                )
            except ValidationError as e:
                error_terminos = "; ".join(e.messages)
            else:
                wizard.limpiar()
                # Redirección y no la página directa: recargar no reenvía el
                # formulario, y la confirmación queda con dirección propia.
                return redirect("solicitud_enviada", solicitud_id=solicitud_obj.id)

    contexto = {
        "paso": PasoSolicitud.CONFIRMACION.value,
        "reserva": resumen,
        "marcas": marcas(request.user, resumen["fecha"], len(resumen["bloques_ids"])).values(),
        "error_terminos": error_terminos,
        "terminos": terminos_texto,
        "puede_cambiar_area": puede_cambiar_area,
    }
    return render(request, "solicitudes/solicitar.html", contexto)
