"""Las solicitudes del período y el estado excluyente de cada una (ADR-18-10).

Las reglas que ya existen no se repiten. La no confirmada sale de
`Solicitud.estado_clave` y la cancelación tardía de
`cancelar_cuenta_inasistencia`.
"""
from datetime import datetime

from django.db.models import Prefetch
from django.utils import timezone

from solicitudes.models import Solicitud, SolicitudBloque

# ADR-18-10: las tres etapas del flujo. Cada una con el nombre de lo que
# entra y de lo que avanza a la siguiente, y la tasa de paso que la resume.
ETAPAS = {
    "solicitud": {"nombre": "Solicitud", "rotulo_entran": "Creadas", "rotulo_avanzan": "Aprobadas",
                  "rotulo_tasa": "Aprobación"},
    "compromiso": {"nombre": "Compromiso", "rotulo_entran": "Aprobadas", "rotulo_avanzan": "Confirmadas",
                   "rotulo_tasa": "Confirmación"},
    "uso": {"nombre": "Uso", "rotulo_entran": "Confirmadas", "rotulo_avanzan": "Usadas", "rotulo_tasa": "Asistencia"},
}

# ADR-18-10: los estados excluyentes, con su etapa y lo que hacen en ella:
# avanza, sale o sigue en curso. Una salida lleva además su color
# (docs/diseno-dashboard-us-18.md): ciruela o turquesa si la decidió la
# validación, azul si liberó la sala a tiempo y naranjo si la desperdició
# (ADR-18-17). Dentro de cada etapa las salidas van en este orden, que es el
# que pasó la validación de vecinos: el azul claro nunca queda junto al gris
# y el turquesa nunca toca el azul profundo.
ESTADOS = {
    "rechazada-conflicto": ("Rechazada por conflicto", "solicitud", "sale", "conflicto"),
    "rechazada": ("Rechazada", "solicitud", "sale", "desperdicio"),
    "retirada": ("Retirada", "solicitud", "sale", "liberada"),
    "vencida": ("Vencida sin resolver", "solicitud", "sale", "rechazo"),
    "pendiente": ("Pendiente", "solicitud", "curso", None),
    "cancelada-tarde": ("Cancelada tarde", "compromiso", "sale", "desperdicio"),
    "no-confirmada": ("No confirmada", "compromiso", "sale", "no-confirmada"),
    "cancelada-administracion": ("Cancelada por la administración", "compromiso", "sale", "administracion"),
    "cancelada-a-tiempo": ("Cancelada a tiempo", "compromiso", "sale", "liberada"),
    "por-confirmar": ("Por confirmar", "compromiso", "curso", None),
    "no-asistio": ("No asistió", "uso", "sale", "desperdicio"),
    "por-venir": ("Por venir", "uso", "curso", None),
    "sin-registro": ("Confirmada sin check-out aún", "uso", "curso", None),
    "usada": ("Usada", "uso", "avanza", None),
}

# Las salidas que entran en el denominador de la tasa de paso de cada etapa,
# y si la tasa cuenta solo las reservas con el plazo de confirmación vencido
# (ADR-18-09, ADR-18-16, ADR-18-02). Las demás salidas se muestran, pero no
# son un resultado de la etapa: la retirada no llegó a decidirse y la
# cancelada por la administración no dependió del solicitante.
TASA_DE_PASO = {
    "solicitud": ({"rechazada", "rechazada-conflicto", "vencida"}, False),
    "compromiso": ({"no-confirmada", "cancelada-a-tiempo", "cancelada-tarde"}, True),
    "uso": ({"no-asistio"}, False),
}


def solicitudes(desde, hasta, area=None):
    """Las solicitudes con fecha de reserva en el rango, con sus tickets, el
    bloque de cada uno y su check-out: lo que necesita `estado`, en tres
    consultas."""
    filas = Solicitud.objects.filter(fecha__range=(desde, hasta))
    if area is not None:
        filas = filas.filter(area=area)
    return filas.order_by("fecha", "id").prefetch_related(Prefetch(
        "solicitudes_bloques",
        queryset=SolicitudBloque.objects.select_related("bloque", "reporte_checkout"),
    ))


def _terminado(ticket, ahora):
    termino = timezone.make_aware(datetime.combine(ticket.solicitud.fecha, ticket.bloque.termino))
    return termino <= ahora


def _checkout(ticket):
    return getattr(ticket, "reporte_checkout", None)


def _usado(ticket):
    checkout = _checkout(ticket)
    return checkout is not None and checkout.asistio


def estado(solicitud, ahora=None):
    """ADR-18-10: la clave del único estado excluyente de la solicitud.

    Parte de `estado_clave`, que es lo que ven el solicitante y el personal de
    apoyo, y lo abre donde el dashboard necesita distinguir más: el rechazo por
    conflicto, las tres cancelaciones y lo que pasó con una confirmada. La
    aceptada sin confirmar antes de su fecha está "por confirmar"; la
    confirmada que no termina, "por venir".
    """
    ahora = ahora or timezone.now()
    clave = solicitud.estado_clave
    if clave == "revision":
        # Llegó su fecha sin resolverse: ya no se puede aprobar
        # (`solicitudes.services.resolver`), así que salió del flujo.
        return "vencida" if solicitud.fecha <= timezone.localdate(ahora) else "pendiente"
    if clave in ("retirada", "no-confirmada"):
        return clave
    if clave == "rechazada":
        return "rechazada-conflicto" if solicitud.asignada_a_id else "rechazada"
    if clave == "cancelada":
        if solicitud.cancelada_en is None:
            return "cancelada-administracion"
        return "cancelada-tarde" if solicitud.cancelar_cuenta_inasistencia else "cancelada-a-tiempo"
    if clave in ("aceptada", "por-confirmar"):
        return "por-confirmar"
    # Confirmada: depende del check-out de cada ticket.
    tickets = list(solicitud.solicitudes_bloques.all())
    if any(not _terminado(t, ahora) for t in tickets):
        return "por-venir"
    checkouts = [_checkout(t) for t in tickets]
    if any(c is not None and not c.asistio for c in checkouts):
        return "no-asistio"
    if checkouts and all(c is not None for c in checkouts):
        return "usada"
    return "sin-registro"
