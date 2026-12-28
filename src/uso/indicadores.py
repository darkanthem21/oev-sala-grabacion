"""US-18: la base de cálculo de los indicadores del dashboard.

Las definiciones están en docs/indicadores-us-18.md y las decisiones en
docs/adr/US-18.md. Vive en `uso`, como Sanciones (US-12), porque es el módulo
que ya lee la agenda, las solicitudes y el check-out. En `agenda` o en
`solicitudes` los haría depender de `uso`, que depende de ellos.

Las reglas que ya existen no se repiten. La no confirmada sale de
`Solicitud.estado_clave`, la cancelación tardía de `cancelar_cuenta_inasistencia`
y el alcance de un bloqueo de `Bloqueo.cubre`.
"""
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta

from django.db.models import Prefetch, Q
from django.utils import timezone

from agenda.models import Bloque, Bloqueo, minutos
from solicitudes.models import Solicitud, SolicitudBloque


def _vigente(bloque, fecha):
    """ADR-18-01: si el bloque era parte de la jornada esa fecha."""
    if bloque.vigente_desde > fecha:
        return False
    return bloque.vigente_hasta is None or fecha < bloque.vigente_hasta


def _efectivo(bloqueo, fecha):
    """Un bloqueo levantado antes de la fecha no la alcanzó. Uno levantado ese
    mismo día o después sí."""
    return bloqueo.levantado_en is None or timezone.localdate(bloqueo.levantado_en) >= fecha


def oferta(desde, hasta):
    """Lo que se ofreció en cada fecha del rango, ambos extremos incluidos.

    Son los bloques vigentes esa fecha (los de la plantilla de su día y los
    que son solo de esa fecha) menos los que alcanza un bloqueo efectivo. A
    diferencia de `agenda.models.disponibilidad`, que dice qué se puede pedir
    hoy, esto reconstruye lo que se ofrecía entonces.

    Devuelve {fecha: [bloques]} ordenados por hora. Una fecha sin oferta no
    aparece.
    """
    bloques = Bloque.objects.filter(
        Q(fecha__isnull=True) | Q(fecha__range=(desde, hasta)),
        Q(vigente_hasta__isnull=True) | Q(vigente_hasta__gt=desde),
        vigente_desde__lte=hasta,
    )
    plantilla, propios = defaultdict(list), defaultdict(list)
    for bloque in bloques:
        if bloque.fecha is None:
            plantilla[bloque.dia].append(bloque)
        else:
            propios[bloque.fecha].append(bloque)
    inicio = timezone.make_aware(datetime.combine(desde, time.min))
    bloqueos = list(
        Bloqueo.objects.entre(desde, hasta)
        .filter(Q(levantado_en__isnull=True) | Q(levantado_en__gte=inicio))
        .select_related("bloque")
    )

    dias = {}
    fecha = desde
    while fecha <= hasta:
        del_dia = [b for b in bloqueos if _efectivo(b, fecha)]
        ofrecidos = sorted(
            (
                b for b in plantilla[fecha.weekday()] + propios[fecha]
                if _vigente(b, fecha) and not any(x.cubre(fecha, b.inicio, b.pk) for x in del_dia)
            ),
            key=lambda b: b.inicio,
        )
        if ofrecidos:
            dias[fecha] = ofrecidos
        fecha += timedelta(days=1)
    return dias


def prorratear(dia, inicio, termino):
    """ADR-18-04: los minutos que una franja aporta a cada celda de una hora.

    `dia` es el día de la semana (0 es lunes). Devuelve {(dia, hora): minutos}:
    de 08:10 a 09:40 da 50 minutos a las 8 y 40 a las 9. Se cuenta en minutos
    enteros para que sumar muchas franjas no acumule error; las horas son de
    la presentación.
    """
    celdas = {}
    desde, hasta = minutos(inicio), minutos(termino)
    for hora in range(desde // 60, (hasta - 1) // 60 + 1):
        dentro = min(hasta, (hora + 1) * 60) - max(desde, hora * 60)
        if dentro > 0:
            celdas[(dia, hora)] = dentro
    return celdas


def grilla(franjas):
    """La suma de muchas franjas (dia, inicio, termino) en la grilla."""
    total = Counter()
    for dia, inicio, termino in franjas:
        total.update(prorratear(dia, inicio, termino))
    return total


def franjas_ofrecidas(ofrecido):
    """Las franjas de `oferta()`, una por bloque y fecha, para `grilla`."""
    return [(fecha.weekday(), b.inicio, b.termino) for fecha, bloques in ofrecido.items() for b in bloques]


def franja(ticket):
    """La franja de un ticket: el día de su fecha y la hora de su bloque. El
    bloque no se edita en el lugar, así que es la hora que tuvo la reserva."""
    return (ticket.solicitud.fecha.weekday(), ticket.bloque.inicio, ticket.bloque.termino)


def horas(ticket):
    """ADR-18-03: la unidad de los indicadores de uso."""
    return (minutos(ticket.bloque.termino) - minutos(ticket.bloque.inicio)) / 60


# ADR-18-10: los estados excluyentes, en el orden en que se muestran, con el
# grupo de AC3 al que pertenecen.
ESTADOS = {
    "pendiente": ("Pendiente", "sin-resolver"),
    "retirada": ("Retirada", "sin-resolver"),
    "rechazada-conflicto": ("Rechazada por conflicto", "rechazadas"),
    "rechazada": ("Rechazada", "rechazadas"),
    "cancelada-administracion": ("Cancelada por la administración", "canceladas"),
    "cancelada-a-tiempo": ("Cancelada a tiempo", "canceladas"),
    "cancelada-tarde": ("Cancelada tarde", "inasistencias"),
    "no-confirmada": ("No confirmada", "inasistencias"),
    "no-asistio": ("No asistió", "inasistencias"),
    "por-venir": ("Por venir", "aprobadas"),
    "usada": ("Usada", "aprobadas"),
    "sin-registro": ("Confirmada sin registro", "aprobadas"),
}

GRUPOS = {
    "aprobadas": "Aprobadas",
    "rechazadas": "Rechazadas",
    "canceladas": "Canceladas",
    "inasistencias": "Inasistencias",
    "sin-resolver": "Sin resolver",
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


def estado(solicitud, ahora=None):
    """ADR-18-10: la clave del único estado excluyente de la solicitud.

    Parte de `estado_clave`, que es lo que ven el solicitante y el personal de
    apoyo, y lo abre donde el dashboard necesita distinguir más: el rechazo por
    conflicto, las tres cancelaciones y lo que pasó con una confirmada.
    """
    ahora = ahora or timezone.now()
    clave = solicitud.estado_clave
    if clave == "revision":
        return "pendiente"
    if clave in ("retirada", "no-confirmada"):
        return clave
    if clave == "rechazada":
        return "rechazada-conflicto" if solicitud.asignada_a_id else "rechazada"
    if clave == "cancelada":
        if solicitud.cancelada_en is None:
            return "cancelada-administracion"
        return "cancelada-tarde" if solicitud.cancelar_cuenta_inasistencia else "cancelada-a-tiempo"
    if clave in ("aceptada", "por-confirmar"):
        return "por-venir"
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
