import calendar
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from functools import partial
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, List, Tuple

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.formats import date_format

from agenda.models import Bloque, disponibilidad, impedimento
from agenda.signals import Pedido
from configuracion.models import Parametros
from notificaciones.services import avisar
from personas.models import Area, Usuario
from django.urls import reverse

from .models import Acompanante, Solicitud, SolicitudBloque
from .wizard import obtener_limites_reserva

logger = logging.getLogger(__name__)


def revisar_acompanantes(formset, esperados: int, correo_solicitante: str) -> Tuple[List[Any], List[str]]:
    """Cruza las filas llenas con la cantidad de personas declarada.

    Valida que los acompañantes requeridos estén completos, sin correos repetidos
    y sin duplicar la cuenta del propio solicitante (US-02 AC6).
    Devuelve (filas_llenas, lista_de_errores).
    """
    llenos = [f for f in formset.forms if f.esta_lleno]
    errores = []

    diferencia = esperados - len(llenos)
    if diferencia > 0:
        plural = "s" if diferencia > 1 else ""
        errores.append(f"Faltan los datos de {diferencia} acompañante{plural}.")
    elif diferencia < 0:
        errores.append("Sobra 1 acompañante." if diferencia == -1 else f"Sobran {-diferencia} acompañantes.")

    # US-02 AC6: si dos filas traen el mismo correo no hay identificación que
    # valga, y el correo es lo único que distingue a una persona de otra.
    correos = [f.cleaned_data["correo"].lower() for f in llenos if f.cleaned_data.get("correo")]
    if len(correos) != len(set(correos)):
        errores.append("Hay un correo repetido entre los acompañantes.")
    if correo_solicitante and correo_solicitante.lower() in correos:
        errores.append("Tu propio correo ya está incluido: eres parte de la cuenta de personas.")

    return llenos, errores


@dataclass
class BloqueVista:
    """Un bloque de la jornada de un día, como lo ve un usuario al elegir horario.

    Los aceptados no llegan hasta acá: obtener_bloques_dia_para_usuario los
    deja fuera. Los que el usuario ya tiene pendientes se muestran, marcados y
    sin poder elegirse otra vez.
    """

    id: int
    inicio: time
    termino: time
    es_propio: bool = False
    solicitantes: int = 0
    # Nombres de quienes, además del usuario, lo piden con el área que eligió
    # en el asistente. Vacío fuera del asistente: el calendario público solo
    # muestra la cantidad.
    de_mi_unidad: List[str] = field(default_factory=list)
    # US-05: las áreas que pueden pedirlo, si el administrador lo restringió.
    solo_para: str = ""

    @property
    def disponible_para_reserva(self) -> bool:
        return not self.es_propio

    @property
    def texto(self) -> str:
        return f"{self.inicio:%H:%M} - {self.termino:%H:%M}"

    @property
    def otros_solicitantes(self) -> int:
        """Si el usuario ya solicitó el bloque, ¿cuántos otros lo están
        pidiendo también?"""
        if not self.es_propio:
            return self.solicitantes
        return self.solicitantes - 1


def obtener_dias_con_disponibilidad(year: int, month: int, area_id=None, usuario=None) -> set:
    """Retorna un conjunto de números de día del mes que tienen al menos un bloque disponible.
    Con `area_id`, solo cuentan los bloques que se pueden pedir para esa área."""
    _, ultimo_dia = calendar.monthrange(year, month)
    desde = date(year, month, 1)
    hasta = date(year, month, ultimo_dia)

    jornada_mes = disponibilidad(desde, hasta)
    if not jornada_mes:
        return set()

    # Obtener todas las reservas aceptadas en el rango de fechas
    bloques_ocupados = set(
        SolicitudBloque.objects.filter(
            solicitud__fecha__gte=desde,
            solicitud__fecha__lte=hasta,
            solicitud__estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
            solicitud__estado_confirmacion__in=[
                Solicitud.EstadoConfirmacion.NO_HABILITADA,
                Solicitud.EstadoConfirmacion.PENDIENTE,
                Solicitud.EstadoConfirmacion.CONFIRMADA,
            ],
        ).values_list("solicitud__fecha", "bloque_id")
    )

    if usuario and usuario.is_authenticated:
        pendientes = SolicitudBloque.objects.filter(
            solicitud__fecha__range=(desde, hasta),
            solicitud__solicitante=usuario,
            solicitud__estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
        ).exclude(solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
        bloques_ocupados.update(pendientes.values_list("solicitud__fecha", "bloque_id"))

    dias_disponibles = set()
    for fecha, bloques in jornada_mes.items():
        for b in bloques:
            if (fecha, b.id) not in bloques_ocupados and (area_id is None or b.admite(area_id)):
                dias_disponibles.add(fecha.day)
                break

    return dias_disponibles


def obtener_bloques_dia_para_usuario(fecha: date, usuario=None, area_id=None) -> List["BloqueVista"]:
    """Retorna los bloques de la jornada configurada para una fecha visibles para el usuario:
    - Bloques disponibles (sin reservas aceptadas).
    - Bloques con solicitud activa propia del usuario (marcado con es_propio=True).
    - Cuántos usuarios distintos están solicitando cada bloque (para mostrarlo al usuario).
    - Con `area_id`, los nombres de quienes lo piden con esa área (sin el usuario).
      Quien llama debe asegurarse de que el área es una de las del usuario.
    Excluye:
    - Bloques con reserva aceptada.
    - Con `area_id`, los que el administrador dejó para otras áreas (US-05).
    """
    bloques_plantilla = [
        b for b in disponibilidad(fecha, fecha).get(fecha, []) if area_id is None or b.admite(area_id)
    ]
    if not bloques_plantilla:
        return []

    bloques_ids = [b.id for b in bloques_plantilla]

    # Obtener relaciones para esa fecha
    relaciones = (
        SolicitudBloque.objects.filter(
            solicitud__fecha=fecha,
            bloque_id__in=bloques_ids,
            solicitud__estado_validacion__in=[
                Solicitud.EstadoValidacion.PENDIENTE,
                Solicitud.EstadoValidacion.ACEPTADA,
            ],
        )
        .exclude(solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
        .select_related("solicitud__solicitante")
    )

    solicitudes_por_bloque = {}
    for rel in relaciones:
        solicitudes_por_bloque.setdefault(rel.bloque_id, []).append(rel.solicitud)

    usuario_id = usuario.id if (usuario and getattr(usuario, "is_authenticated", False)) else None

    resultado = []
    for b in sorted(bloques_plantilla, key=lambda x: x.inicio):
        solicitudes = solicitudes_por_bloque.get(b.id, [])

        # Si el bloque tiene una solicitud ACEPTADA, no se muestra
        if any(s.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA for s in solicitudes):
            continue

        # Personas distintas con una solicitud pendiente por este bloque
        solicitantes = len({s.solicitante_id for s in solicitudes if s.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE})

        # Si el usuario actual tiene una solicitud PENDIENTE para este bloque:
        es_propio = bool(usuario_id) and any(
            s.solicitante_id == usuario_id and s.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            for s in solicitudes
        )

        de_mi_unidad = []
        if usuario_id and area_id:
            colegas = {
                s.solicitante_id: s.solicitante
                for s in solicitudes
                if s.area_id == area_id
                and s.solicitante_id != usuario_id
                and s.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            }
            de_mi_unidad = sorted(
                (u.get_full_name() or u.email for u in colegas.values()), key=str.casefold
            )

        resultado.append(BloqueVista(
            id=b.id,
            inicio=b.inicio,
            termino=b.termino,
            es_propio=es_propio,
            solicitantes=solicitantes,
            de_mi_unidad=de_mi_unidad,
            solo_para=b.solo_para,
        ))

    return resultado


def marcas(usuario, fecha: date, cantidad: int) -> Dict[str, str]:
    """Suma al pedido los bloques vivos del solicitante en el mes calendario de la reserva.
    Cuentan las solicitudes pendientes y aceptadas, salvo las canceladas, en todas sus áreas.
    """
    parametros = Parametros.cargar()
    previos = SolicitudBloque.objects.filter(
        solicitud__solicitante=usuario,
        solicitud__fecha__year=fecha.year,
        solicitud__fecha__month=fecha.month,
        solicitud__estado_validacion__in=[
            Solicitud.EstadoValidacion.PENDIENTE, Solicitud.EstadoValidacion.ACEPTADA,
        ],
    ).exclude(solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA).count()

    avisos = {}
    if cantidad > parametros.max_bloques_solicitud:
        avisos["sobre_bloques_por_solicitud"] = (
            f"Pides {cantidad} bloques y el máximo por solicitud es {parametros.max_bloques_solicitud}."
        )
    if previos + cantidad > parametros.tope_mensual:
        avisos["sobre_tope_mensual"] = (
            f"Con esta solicitud sumas {previos + cantidad} bloques en {date_format(fecha, 'F')} "
            f"y el tope mensual es {parametros.tope_mensual}."
        )
    return avisos


def guardar_solicitud_completa(
    usuario,
    datos_reserva: Dict[str, Any],
) -> Solicitud:
    """Crea y persiste una nueva Solicitud, sus SolicitudBloque y Acompanantes de forma atómica."""
    # US-10 T2: la vista ya no muestra el formulario a quien está sancionado.
    # Esto es para el POST que llega igual, armado a mano o desde una pestaña
    # que quedó abierta antes de la sanción. La fila de la cuenta se bloquea
    # primero y se vuelve a comprobar acá, compartiendo el bloqueo que usa
    # aplicar() al sancionar: si una operación llega primero, la otra espera.
    with transaction.atomic():
        Usuario.objects.select_for_update().get(pk=usuario.pk)
        sancion = usuario.sancion_vigente
        if sancion is not None:
            raise ValidationError(
                f"Tienes una sanción vigente hasta el {sancion.hasta}: no puedes enviar solicitudes."
            )
        area = Area.objects.get(id=datos_reserva["area_id"])
        fecha_obj = datos_reserva.get("fecha")
        if isinstance(fecha_obj, str):
            fecha_obj = datetime.strptime(fecha_obj, "%Y-%m-%d").date()
        bloques_ids = datos_reserva.get("bloques_ids", [])
        motivo = motivo_horario_invalido(
            usuario, fecha_obj, bloques_ids, datos_reserva.get("bloques_texto", ""),
            area_id=area.id,
        )
        if motivo:
            raise ValidationError(f"{motivo} Elige otro horario.")

        avisos = marcas(usuario, fecha_obj, len(bloques_ids))
        solicitud = Solicitud(
            solicitante=usuario,
            sobre_tope_mensual="sobre_tope_mensual" in avisos,
            sobre_bloques_por_solicitud="sobre_bloques_por_solicitud" in avisos,
            area=area,
            fecha=fecha_obj,
            motivo=datos_reserva.get("motivo", "").strip(),
            observaciones=datos_reserva.get("observaciones", "").strip(),
            personas=datos_reserva.get("personas", 1),
            estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
            estado_confirmacion=Solicitud.EstadoConfirmacion.NO_HABILITADA,
        )
        solicitud.full_clean()
        solicitud.save()

        # Si un bloque ya no se puede pedir esa fecha, lo dice el full_clean de
        # cada SolicitudBloque (`impedimento`).
        bloques_db = Bloque.objects.filter(id__in=bloques_ids)
        if len(bloques_db) != len(bloques_ids):
            raise ValidationError("Uno o más bloques seleccionados no son válidos o ya no están activos.")

        for b in bloques_db:
            sol_bloque = SolicitudBloque(solicitud=solicitud, bloque=b)
            sol_bloque.full_clean()
            sol_bloque.save()

        for acomp in datos_reserva.get("acompanantes", []):
            if acomp.get("nombre") and acomp.get("correo"):
                Acompanante.objects.create(
                    solicitud=solicitud,
                    nombre=acomp["nombre"].strip(),
                    correo=acomp["correo"].strip().lower(),
                )

        return solicitud


def retirar_solicitud(usuario, solicitud_id: int) -> bool:
    """Retira una solicitud propia que el validador todavía no revisa.

    Pasa a RETIRADA y no se borra: sigue en el historial. La disponibilidad y
    la regla de bloque ya pedido solo cuentan las pendientes y aceptadas, así
    que el bloque queda libre para pedirlo de nuevo.

    Es un solo UPDATE condicionado al estado: si el validador la acepta o
    rechaza en el mismo instante, no se pisa su decisión. Devuelve si se retiró.
    """
    return Solicitud.objects.filter(
        pk=solicitud_id,
        solicitante=usuario,
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    ).update(
        estado_validacion=Solicitud.EstadoValidacion.RETIRADA,
        # update() se salta auto_now.
        actualizado_en=timezone.now(),
    ) == 1


def pedidos_vivos(sender, desde, hasta=None, bloque=None, **kwargs):
    """Los bloques que piden las solicitudes pendientes y las aprobadas sin
    cancelar desde `desde`, para que agenda sepa a quién le quita la sala cuando
    saca horario. Se conecta en `apps.py`."""
    filas = SolicitudBloque.objects.filter(
        solicitud__fecha__gte=desde,
        solicitud__estado_validacion__in=[
            Solicitud.EstadoValidacion.PENDIENTE, Solicitud.EstadoValidacion.ACEPTADA,
        ],
    ).exclude(
        solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA,
    ).select_related("bloque", "solicitud__solicitante")
    if hasta is not None:
        filas = filas.filter(solicitud__fecha__lte=hasta)
    if bloque is not None:
        filas = filas.filter(bloque_id=bloque)
    return [
        Pedido(
            solicitud=f.solicitud_id,
            codigo=f.ticket,
            fecha=f.fecha,
            bloque=f.bloque_id,
            inicio=f.inicio,
            termino=f.termino,
            pendiente=f.solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE,
            solicitante=f.solicitud.solicitante.get_full_name() or f.solicitud.solicitante.email,
            correo=f.solicitud.solicitante.email,
        )
        for f in filas
    ]


def liberar(sender, afectadas, razon, quien, **kwargs):
    """Lo que les pasa a las solicitudes que pierden su horario: la pendiente
    se rechaza con la razón y la aprobada se cancela, cada una con su correo.
    Se afecta la solicitud entera, como al validar.

    Corre dentro de la transacción que guarda el corte. Las filas se bloquean en
    orden de id, igual que en `resolver`, y lo que alguien resolvió entremedio
    se salta.
    """
    ids = sorted({p.solicitud for p in afectadas})
    filas = Solicitud.objects.select_for_update(of=("self",)).filter(pk__in=ids).order_by("pk")
    ahora = timezone.now()
    canceladas = defaultdict(list)
    for s in filas.select_related("solicitante"):
        if s.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE:
            s.estado_validacion = Solicitud.EstadoValidacion.RECHAZADA
            s.motivo_resolucion = razon
            s.resuelta_por, s.resuelta_en = quien, ahora
            s.save(update_fields=[
                "estado_validacion", "motivo_resolucion", "resuelta_por", "resuelta_en", "actualizado_en",
            ])
            _avisar_resolucion(s)
        elif (s.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA
              and s.estado_confirmacion != Solicitud.EstadoConfirmacion.CANCELADA):
            s.estado_confirmacion = Solicitud.EstadoConfirmacion.CANCELADA
            s.save(update_fields=["estado_confirmacion", "actualizado_en"])
            canceladas[s.solicitante].append(s)
    # Uno por persona, con todas sus reservas; si uno falla, los demás igual salen.
    for persona, solicitudes in canceladas.items():
        transaction.on_commit(
            partial(
                avisar,
                persona.email,
                "Tu reserva de la sala de grabación se canceló",
                "notificaciones/bloqueo.txt",
                {"nombre": persona.get_full_name() or persona.email, "razon": razon, "solicitudes": solicitudes},
            ),
            robust=True,
        )


# US-07 AC4: el motivo le llega al solicitante, así que tiene que decir algo.
# El panel exige lo mismo antes de enviar.
MINIMO_MOTIVO = 10


def _rivales(solicitud):
    """US-07 AC2: las otras pendientes que piden alguno de sus bloques el mismo día."""
    return Solicitud.objects.filter(
        fecha=solicitud.fecha,
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
        solicitudes_bloques__bloque__in=solicitud.solicitudes_bloques.values("bloque"),
    ).exclude(pk=solicitud.pk)


def _avisar_resolucion(solicitud, asignada=None, url_base=""):
    """AC4: un correo por solicitud, cuando la resolución se confirma. El de una
    aceptada trae el enlace para confirmar la asistencia (US-03)."""
    persona = solicitud.solicitante
    url_confirmar = ""
    if url_base and solicitud.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA:
        url_confirmar = url_base + reverse("confirmar_solicitud", args=[solicitud.pk])
    transaction.on_commit(
        partial(
            avisar,
            persona.email,
            f"Tu solicitud de la sala de grabación fue {solicitud.get_estado_validacion_display().lower()}",
            "notificaciones/resolucion.txt",
            {
                "nombre": persona.get_full_name() or persona.email,
                "solicitud": solicitud,
                "bloques": [
                    sb.bloque for sb in
                    solicitud.solicitudes_bloques.select_related("bloque").order_by("bloque__inicio")
                ],
                "asignada": asignada,
                "url_confirmar": url_confirmar,
            },
        ),
        robust=True,
    )


@transaction.atomic
def resolver(solicitud_id, aprobar, motivo, quien, url_base=""):
    """US-07: aprueba o rechaza una solicitud entera; devuelve las que cambiaron.

    Aprobar rechaza enteras a sus rivales con el mismo motivo (AC2 y AC4). AC3
    se sostiene con bloqueos de fila: la solicitud y sus rivales se bloquean en
    orden de id, así dos validadores que resuelven el mismo bloque a la vez
    quedan en fila y el segundo ve lo que decidió el primero.

    `url_base` (esquema y dominio) arma el enlace absoluto de confirmación del
    correo; sin él, el correo sale sin enlace.
    """
    solicitud = Solicitud.objects.filter(pk=solicitud_id).first()
    if solicitud is None:
        raise ValidationError("Esta solicitud ya no existe.")
    # FOR UPDATE no admite DISTINCT, así que primero los ids y después el bloqueo.
    ids = {solicitud.pk, *_rivales(solicitud).values_list("pk", flat=True)}
    filas = {s.pk: s for s in Solicitud.objects.select_for_update().filter(pk__in=ids).order_by("pk")}
    solicitud = filas.pop(solicitud.pk)
    if solicitud.estado_validacion != Solicitud.EstadoValidacion.PENDIENTE:
        raise ValidationError("Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último.")
    rivales = [s for s in filas.values() if s.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE]
    motivo = (motivo or "").strip()

    if aprobar:
        # Se aprueba hasta el día anterior, porque hasta entonces se confirma
        # (US-03): aprobada el mismo día, el solicitante ya no podría confirmar.
        if solicitud.fecha <= timezone.localdate():
            raise ValidationError(
                "La reserva es para hoy o ya pasó: ya no se puede aprobar, porque no alcanzaría "
                "a confirmarse. Recházala."
            )
        pedidos = list(solicitud.solicitudes_bloques.select_related("bloque"))
        for pedido in pedidos:
            # Quitado, bloqueado (US-17 AC3) o ajeno a la fecha: no se aprueba.
            razon = impedimento(pedido.bloque, solicitud.fecha)
            if razon is not None:
                raise ValidationError(f"{razon} No se puede aprobar: recházala.")
        ocupada = Solicitud.objects.filter(
            fecha=solicitud.fecha,
            estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
            solicitudes_bloques__bloque__in=[p.bloque_id for p in pedidos],
        ).exclude(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
        if ocupada.exists():
            raise ValidationError("Uno de sus bloques ya está aprobado para otra solicitud ese día.")
        if rivales and len(motivo) < MINIMO_MOTIVO:
            raise ValidationError(
                f"Escribe el motivo del rechazo de las otras solicitudes (mínimo {MINIMO_MOTIVO} caracteres). "
                "Si no las ves, recarga la página."
            )
    elif len(motivo) < MINIMO_MOTIVO:
        raise ValidationError(f"Escribe el motivo del rechazo (mínimo {MINIMO_MOTIVO} caracteres).")

    estado = Solicitud.EstadoValidacion.ACEPTADA if aprobar else Solicitud.EstadoValidacion.RECHAZADA
    cambios = [(solicitud, estado)]
    if aprobar:
        cambios += [(r, Solicitud.EstadoValidacion.RECHAZADA) for r in rivales]
    ahora = timezone.now()
    for s, e in cambios:
        # El motivo es de quien queda rechazado: la aprobada no lo lleva, ni en
        # la base ni en su correo.
        s.estado_validacion = e
        s.motivo_resolucion = motivo if e == Solicitud.EstadoValidacion.RECHAZADA else ""
        s.resuelta_por, s.resuelta_en = quien, ahora
        s.asignada_a = None if s is solicitud else solicitud
        s.save(update_fields=[
            "estado_validacion", "motivo_resolucion", "resuelta_por", "resuelta_en", "asignada_a",
            "actualizado_en",
        ])
        _avisar_resolucion(s, asignada=s.asignada_a, url_base=url_base)
    return [s for s, _ in cambios]


def confirmar_solicitud(usuario, solicitud_id):
    """US-03: quien pidió confirma que va a usar la sala, a más tardar el día
    anterior. Un solo UPDATE condicionado, como retirar_solicitud: si ya no
    cumple (ajena, sin aceptar, ya confirmada o cancelada, o es hoy), no cambia
    nada. Devuelve si se confirmó."""
    return Solicitud.objects.filter(
        pk=solicitud_id,
        solicitante=usuario,
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion__in=[Solicitud.EstadoConfirmacion.NO_HABILITADA, Solicitud.EstadoConfirmacion.PENDIENTE],
        fecha__gt=timezone.localdate(),
    ).update(
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
        actualizado_en=timezone.now(),
    ) == 1

def motivo_horario_invalido(usuario, fecha, bloques_ids, bloques_texto="", area_id=None):
    """Por qué ese horario ya no se puede pedir, o None si sigue libre. El
    asistente guarda el horario en la sesión, y mientras se completa la jornada
    los bloqueos, las aprobaciones o las áreas de un bloque pueden cambiar."""
    if fecha > obtener_limites_reserva()[1]:
        return "La fecha que elegiste ya no está dentro del período permitido."
    bloques = list(Bloque.objects.filter(id__in=bloques_ids).order_by("inicio").prefetch_related("areas"))
    for bloque in bloques:
        if not bloque.activo:
            return f"El bloque de las {bloque.inicio:%H:%M} ya no está en la jornada."
    actual = ", ".join(f"{b.inicio:%H:%M} - {b.termino:%H:%M}" for b in bloques)
    if bloques_texto and actual != bloques_texto:
        return f"El horario que marcaste ({bloques_texto}) ya no coincide con la jornada actual ({actual})."
    # Otra fecha, otro día o bloqueado: lo mismo que miran el envío y el validador.
    for bloque in bloques:
        razon = impedimento(bloque, fecha)
        if razon is not None:
            return razon
        if area_id is not None and not bloque.admite(area_id):
            return f"El bloque de las {bloque.inicio:%H:%M} es solo para {bloque.solo_para}."
    pedidos = SolicitudBloque.objects.filter(solicitud__fecha=fecha, bloque_id__in=bloques_ids).select_related("bloque")
    reservado = pedidos.filter(
        solicitud__estado_validacion=Solicitud.EstadoValidacion.ACEPTADA
    ).exclude(solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA).first()
    if reservado:
        return f"El bloque de las {reservado.bloque.inicio:%H:%M} ya está reservado."
    propio = pedidos.filter(
        solicitud__solicitante=usuario,
        solicitud__estado_validacion=Solicitud.EstadoValidacion.PENDIENTE
    ).first()
    if propio:
        return f"Ya tienes una solicitud pendiente para el bloque de las {propio.bloque.inicio:%H:%M}."
    return None

def _avisar_cancelacion(solicitud):
    """AC6: el correo a quien aprobó la reserva, cuando la cancelación se
    confirma."""
    validador = solicitud.resuelta_por
    # Las aceptadas antes de la migración 0004 no guardan quién las aprobó.
    if validador is None:
        return
    solicitante = solicitud.solicitante
    transaction.on_commit(
        partial(
            avisar,
            validador.email,
            f"Se canceló la reserva #{solicitud.pk} de la sala de grabación",
            "notificaciones/cancelacion.txt",
            {
                "nombre": validador.get_full_name() or validador.email,
                "solicitante": solicitante.get_full_name() or solicitante.email,
                "solicitud": solicitud,
                "bloques": [
                    sb.bloque for sb in
                    solicitud.solicitudes_bloques.select_related("bloque").order_by("bloque__inicio")
                ],
            },
        ),
        robust=True,
    )


@transaction.atomic
def cancelar_solicitud(usuario, solicitud_id):
    """US-03 AC6: quien pidió cancela una reserva aceptada (ver
    Solicitud.puede_cancelarse). La regla del primer bloque no cabe en un
    UPDATE condicionado, así que la fila se bloquea y se revisa: si en otra
    pestaña confirma al mismo tiempo, una de las dos espera a la otra.
    Devuelve si se canceló."""
    solicitud = Solicitud.objects.select_for_update().filter(pk=solicitud_id, solicitante=usuario).first()
    if solicitud is None or not solicitud.puede_cancelarse:
        return False
    solicitud.estado_confirmacion = Solicitud.EstadoConfirmacion.CANCELADA
    solicitud.cancelada_en = timezone.now()
    solicitud.save(update_fields=["estado_confirmacion", "cancelada_en", "actualizado_en"])
    _avisar_cancelacion(solicitud)
    return True


def recordar_confirmaciones(url_base):
    """US-03 AC1 a AC3: un recordatorio por cada reserva aceptada que entró al
    plazo de confirmación (`plazo_confirmacion_dias` antes de su fecha) sin
    confirmar, cancelar ni recordatorio previo. La corre la tarea cada hora.

    Se puede repetir: la marca es el paso a PENDIENTE con su
    `recordatorio_enviado_en`, así que nadie recibe dos. Si la tarea estuvo
    detenida, al volver avisa las que siguen a tiempo y no las que ya pasaron.
    La marca va después del correo: si el envío falla, queda sin marca y la
    vuelta siguiente lo reintenta. Devuelve cuántas avisó.
    """
    hoy = timezone.localdate()
    plazo = Parametros.cargar().plazo_confirmacion_dias
    por_avisar = Solicitud.objects.filter(
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.NO_HABILITADA,
        recordatorio_enviado_en__isnull=True,
        fecha__gt=hoy,
        fecha__lte=hoy + timedelta(days=plazo),
    ).con_detalle().select_related("solicitante")

    avisadas = 0
    for solicitud in por_avisar:
        persona = solicitud.solicitante
        try:
            avisar(
                persona.email,
                f"Confirma tu reserva de la sala de grabación del {solicitud.fecha:%d/%m}",
                "notificaciones/recordatorio.txt",
                {
                    "nombre": persona.get_full_name() or persona.email,
                    "solicitud": solicitud,
                    "bloques": [sb.bloque for sb in solicitud.solicitudes_bloques.all()],
                    "url_confirmar": url_base + reverse("confirmar_solicitud", args=[solicitud.pk]),
                    "url_cancelar": url_base + reverse("cancelar_solicitud", args=[solicitud.pk]),
                },
            )
        except Exception:
            logger.exception("No salió el recordatorio de la reserva #%s: se reintenta en la vuelta siguiente.", solicitud.pk)
            continue
        # Condicionado, como confirmar: si confirmó o canceló mientras salía el
        # correo, no se pisa.
        ahora = timezone.now()
        avisadas += Solicitud.objects.filter(
            pk=solicitud.pk, estado_confirmacion=Solicitud.EstadoConfirmacion.NO_HABILITADA,
        ).update(
            estado_confirmacion=Solicitud.EstadoConfirmacion.PENDIENTE,
            recordatorio_enviado_en=ahora,
            actualizado_en=ahora,
        )
    return avisadas
