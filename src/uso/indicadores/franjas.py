"""La oferta de la sala y la grilla de franjas horarias.

`oferta()` reconstruye lo que se ofrecía en cada fecha del período. La grilla
reparte en celdas de una hora los minutos de cada franja (ADR-18-04), y
`_mapa()` es la base de un mapa por franja, como el de presión de demanda.
"""
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta

from django.db.models import Q
from django.utils import timezone

from agenda.models import JORNADA_MINIMA, Bloque, Bloqueo, minutos

from .medidas import N_MINIMO

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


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


def fechas_por_celda(ofrecido):
    """En cuántas fechas se ofreció cada celda, y en cuántas fechas de cada
    día de la semana hubo alguna oferta."""
    celdas, dias = defaultdict(set), defaultdict(set)
    for fecha, bloques in ofrecido.items():
        for b in bloques:
            dias[fecha.weekday()].add(fecha)
            for celda in prorratear(fecha.weekday(), b.inicio, b.termino):
                celdas[celda].add(fecha)
    return ({c: len(f) for c, f in celdas.items()}, {d: len(f) for d, f in dias.items()})


def poca_oferta(fechas, fechas_del_dia):
    """ADR-18-04: una celda ofrecida en menos de N_MINIMO fechas da una presión
    poco fiable, salvo que su día no haya tenido más fechas con oferta en el
    período: en una semana, cada celda se ofrece a lo más una vez y eso no la
    hace menos fiable que sus vecinas."""
    return fechas < min(N_MINIMO, fechas_del_dia)


def _mapa(numerador, ofrecido):
    """ADR-18-11: la base de un mapa por franja. `numerador` son minutos por
    celda; el denominador, los ofrecidos. Devuelve los días y horas que se
    dibujan y la medida de cada celda con oferta: una celda sin oferta no
    tiene medida aunque tenga numerador.

    Las filas cubren la jornada mínima, la misma de la Jornada semanal, y toda
    hora con oferta o numerador en el período (US-06 AC6: hay bloques fuera
    del horario laboral)."""
    ofertado = grilla(franjas_ofrecidas(ofrecido))
    fechas, fechas_del_dia = fechas_por_celda(ofrecido)
    celdas = set(numerador) | set(ofertado)
    dias = sorted({0, 1, 2, 3, 4} | {d for d, _ in celdas})
    piso, techo = JORNADA_MINIMA
    primera = min([piso // 60, *(h for _, h in celdas)])
    ultima = max([(techo - 1) // 60, *(h for _, h in celdas)])
    medidas = {
        celda: {"valor": numerador[celda] / ofertado[celda], "parte": numerador[celda] / 60,
                "ofrecidas": ofertado[celda] / 60, "fechas": fechas[celda],
                "poca_oferta": poca_oferta(fechas[celda], fechas_del_dia[celda[0]])}
        for celda in celdas if ofertado[celda]
    }
    return dias, range(primera, ultima + 1), medidas


def _filas_mapa(dias, horas, medidas, destacadas=()):
    return [{"hora": f"{hora:02d}:00", "celdas": [
        {"dia": DIAS[dia], **medidas[(dia, hora)], "destacada": (dia, hora) in destacadas}
        if (dia, hora) in medidas else {"dia": DIAS[dia], "sin_oferta": True}
        for dia in dias
    ]} for hora in horas]
