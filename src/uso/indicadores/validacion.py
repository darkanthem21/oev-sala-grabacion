"""Sección Validación de solicitudes (US-18d): el tiempo de respuesta. La tasa
de aprobación es la tasa de paso de la etapa Solicitud, en `resumen.flujo`."""
from statistics import median

from solicitudes.models import Solicitud

from .medidas import N_MINIMO, Validacion, _tramos

# ADR-18-06: el tiempo de respuesta, en horas, con los tramos de la
# cancelación. Una respuesta de más de 3 días deja poco margen para confirmar.
TRAMOS_RESPUESTA = [(24, "Menos de 1 día"), (72, "1 a 3 días"), (168, "3 a 7 días", "medio"),
                    (float("inf"), "7 días o más", "alto")]


def tiempo_respuesta(desde, hasta, area=None):
    """ADR-18-06: la mediana de `resuelta_en - creado_en` en las resueltas
    creadas en el período (fecha de Chile), sin las rechazadas por conflicto,
    que heredan el momento en que se aprobó la ganadora."""
    filas = Solicitud.objects.filter(
        estado_validacion__in=(Validacion.ACEPTADA, Validacion.RECHAZADA),
        asignada_a__isnull=True, resuelta_en__isnull=False,
        creado_en__date__range=(desde, hasta),
    )
    if area is not None:
        filas = filas.filter(area=area)
    horas = [max(0, (r - c).total_seconds() / 3600) for c, r in filas.values_list("creado_en", "resuelta_en")]
    if not horas:
        return {"n": 0, "mediana": None, "tramos": []}
    mediana = median(horas)
    return {
        "n": len(horas),
        "mediana": mediana,
        "en_dias": mediana >= 48,
        "mediana_dias": mediana / 24,
        "atenuada": len(horas) < N_MINIMO,
        "tramos": _tramos(horas, TRAMOS_RESPUESTA),
    }
