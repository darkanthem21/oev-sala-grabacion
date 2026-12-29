"""Sección Compromiso y uso (US-18b y 18e): la capacidad desperdiciada, la
anticipación de la cancelación y los usos con incidente. La confirmación y la
asistencia son tasas de paso del flujo, en `resumen.flujo`."""
from collections import Counter
from datetime import datetime
from statistics import median

from django.utils import timezone

from ..services import incidentes
from .estados import _checkout, _terminado, _usado
from .medidas import N_MINIMO, Confirmacion, Validacion, _ancho, _minutos, _tasa, _tasa_horas, _tramos
from .periodos import _meses, _rotulo_mes, _ultimo_dia

# Las causas de la capacidad desperdiciada (ADR-18-17), en el orden y con el
# color de las salidas del flujo.
CAUSAS_DESPERDICIO = [
    ("no-confirmada", "No confirmada", "no-confirmada"),
    ("cancelada-tarde", "Cancelada tarde", "desperdicio"),
    ("no-asistio", "No asistió", "desperdicio"),
]

# ADR-18-20: los tramos de la anticipación de la cancelación, en horas. La
# cancelación de menos de un día no deja la sala a otro: va en naranjo.
TRAMOS_CANCELACION = [(24, "Menos de 1 día", "alto"), (72, "1 a 3 días"), (168, "3 a 7 días"),
                      (float("inf"), "7 días o más")]

# ADR-18-18: los niveles de alerta del porcentaje de usos con incidente: desde
# 15 %, naranjo claro; desde 25 %, naranjo. Un mes con menos de N_MINIMO usos
# no se colorea: con una base tan chica, el porcentaje no dice nada.
NIVELES_INCIDENTES = [(0.25, "alto"), (0.15, "medio")]


def desperdicio(propias, claves, ahora):
    """ADR-18-17: horas aprobadas que no se usaron ni se liberaron a tiempo,
    por causa, sobre las horas aprobadas sin las canceladas por la
    administración. Cada ticket cuenta por lo suyo (ADR-18-03): en una
    confirmada, solo el ticket con asistio=False es no asistido. Las horas
    confirmadas y terminadas sin check-out van aparte: no se sabe si se
    usaron."""
    base = casos = sin_checkout = 0
    causas = dict.fromkeys((c for c, _, _ in CAUSAS_DESPERDICIO), 0)
    for s in propias:
        if s.estado_validacion != Validacion.ACEPTADA or claves[s.pk] == "cancelada-administracion":
            continue
        casos += 1
        for t in s.solicitudes_bloques.all():
            m = _minutos(t)
            base += m
            if claves[s.pk] in ("no-confirmada", "cancelada-tarde"):
                causas[claves[s.pk]] += m
            elif s.estado_confirmacion == Confirmacion.CONFIRMADA and _terminado(t, ahora):
                checkout = _checkout(t)
                if checkout is None:
                    sin_checkout += m
                elif not checkout.asistio:
                    causas["no-asistio"] += m
    total = sum(causas.values())
    return {
        "aprobadas": base / 60,
        "horas": total / 60,
        "tasa": _tasa_horas(total, base, casos),
        "causas": [{"clave": c, "nombre": n, "color": color, "horas": causas[c] / 60,
                    "ancho": _ancho(causas[c], total)} for c, n, color in CAUSAS_DESPERDICIO],
        "sin_checkout": sin_checkout / 60,
    }


def anticipacion_cancelacion(propias, claves):
    """ADR-18-20: cuánto antes del primer bloque se canceló, en horas. Sin las
    canceladas por la administración, que no tienen fecha de cancelación."""
    valores = []
    for s in propias:
        if claves[s.pk] not in ("cancelada-a-tiempo", "cancelada-tarde") or s.cancelada_en is None:
            continue
        tickets = list(s.solicitudes_bloques.all())
        if not tickets:
            continue
        inicio = timezone.make_aware(datetime.combine(s.fecha, min(t.bloque.inicio for t in tickets)))
        valores.append((inicio - s.cancelada_en).total_seconds() / 3600)
    if not valores:
        return {"n": 0, "mediana": None, "tramos": []}
    return {
        "n": len(valores),
        "mediana": median(valores),
        "mediana_dias": median(valores) / 24,
        "atenuada": len(valores) < N_MINIMO,
        "tramos": _tramos(valores, TRAMOS_CANCELACION),
    }


def incidentes_uso(propias, desde, hasta, ahora):
    """ADR-18-18: el porcentaje de usos con al menos un incidente, en el
    período y por mes, con la cantidad de incidentes. Un uso es un ticket con
    check-out que asistió; un incidente, una fila de `services.incidentes()`."""
    hoy = timezone.localdate(ahora)
    usos = {t.pk: s.fecha for s in propias for t in s.solicitudes_bloques.all() if _usado(t)}
    if not usos:
        return {"usos": 0}
    por_uso = Counter(incidentes().filter(checkout__ticket_id__in=usos).values_list("checkout__ticket_id", flat=True))

    def _medida(tickets):
        n, total = len(tickets), sum(por_uso[t] for t in tickets)
        return {"usos": n, "incidentes": total,
                "con_incidente": _tasa(sum(1 for t in tickets if por_uso[t]), n), "atenuada": n < N_MINIMO}

    meses = []
    for inicio in _meses(desde, hasta):
        fin = _ultimo_dia(inicio)
        meses.append({"rotulo": _rotulo_mes(inicio, hoy), "inicio": max(inicio, desde), "fin": min(fin, hasta),
                      "incompleto": inicio < desde or fin > hasta or fin >= hoy,
                      **_medida([t for t, fecha in usos.items() if inicio <= fecha <= fin])})
    tope = max((m["con_incidente"]["valor"] for m in meses if m["con_incidente"]), default=0)
    for m in meses:
        tasa = m["con_incidente"]
        m["ancho"] = _ancho(tasa["valor"] if tasa else 0, tope)
        m["nivel"] = (next((nivel for umbral, nivel in NIVELES_INCIDENTES if tasa["valor"] >= umbral), None)
                      if tasa and not tasa["atenuada"] else None)
    return {
        **_medida(list(usos)),
        "meses": meses if len(meses) > 1 else [],
    }
