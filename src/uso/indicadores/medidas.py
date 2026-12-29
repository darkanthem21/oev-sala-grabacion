"""Las piezas con que se arma cada indicador: tasas con su n, anchos de barra
y tramos de una distribución."""
from collections import Counter

from agenda.models import minutos
from solicitudes.models import Solicitud

Validacion = Solicitud.EstadoValidacion
Confirmacion = Solicitud.EstadoConfirmacion

# Una tasa con menos casos se atenúa: 1 de 2 no es un 50 % que informe.
N_MINIMO = 5


def _tasa(parte, total):
    """La tasa en tanto por uno con su n, o None si no hay casos."""
    if not total:
        return None
    return {"valor": parte / total, "porcentaje": round(100 * parte / total), "parte": parte, "n": total,
            "atenuada": total < N_MINIMO}


def _tasa_horas(parte, total, casos):
    """ADR-18-19: una tasa en horas (minutos de entrada), con las horas de su
    denominador. Se atenúa por la cantidad de solicitudes detrás, no por las
    horas: diez horas pueden ser una sola solicitud."""
    if not total:
        return None
    return {"valor": parte / total, "porcentaje": round(100 * parte / total), "horas": total / 60,
            "parte_horas": parte / 60, "n": casos, "atenuada": casos < N_MINIMO}


def _ancho(parte, total):
    """El ancho de una barra para CSS, siempre con punto decimal."""
    return f"{min(100, 100 * parte / total) if total else 0:.2f}%"


def _minutos(ticket):
    return minutos(ticket.bloque.termino) - minutos(ticket.bloque.inicio)


def _tramos(valores, tramos):
    """Cuántos valores caen en cada tramo (límite superior excluido), con el
    ancho de su barra relativo al tramo mayor.

    Cada tramo es (tope, rótulo) o (tope, rótulo, nivel). El nivel de alerta,
    "medio" (naranjo claro) o "alto" (naranjo), marca un tramo malo por
    definición, no el más grande, y se aplica solo si el tramo tiene casos
    (ADR-18-07)."""
    cuenta = Counter(next(i for i, (tope, *_) in enumerate(tramos) if v < tope) for v in valores)
    mayor = max(cuenta.values(), default=0)
    return [{"nombre": nombre, "cantidad": cuenta[i], "ancho": _ancho(cuenta[i], mayor),
             "nivel": (nivel[0] if nivel and cuenta[i] else None)}
            for i, (_, nombre, *nivel) in enumerate(tramos)]
