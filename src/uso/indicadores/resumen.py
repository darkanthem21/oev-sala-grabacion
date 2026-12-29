"""Sección Resumen: el flujo de solicitudes (AC3), la ocupación (AC1), la
comparación con el período anterior y la cobertura del check-out (AC6)."""
from collections import Counter

from django.utils import timezone

from agenda.models import minutos

from .estados import ESTADOS, ETAPAS, TASA_DE_PASO, _checkout, _terminado, _usado, estado, solicitudes
from .franjas import oferta
from .medidas import N_MINIMO, Confirmacion, Validacion, _ancho, _minutos, _tasa
from .periodos import periodo_anterior


def _asignada(solicitud):
    return (solicitud.estado_validacion == Validacion.ACEPTADA
            and solicitud.estado_confirmacion != Confirmacion.CANCELADA)


def ocupacion(propias, ofrecido):
    """AC1, ADR-18-08: horas asignadas, confirmadas y usadas sobre las ofrecidas.
    Con el filtro de área, el numerador es solo del área y el denominador
    sigue siendo toda la oferta (ADR-18-12). El n de la tasa son los bloques
    ofrecidos, no los minutos."""
    bloques = [b for del_dia in ofrecido.values() for b in del_dia]
    ofrecidos_min = sum(minutos(b.termino) - minutos(b.inicio) for b in bloques)
    etapas = {"asignada": 0, "confirmada": 0, "usada": 0}
    for s in propias:
        for t in s.solicitudes_bloques.all():
            m = _minutos(t)
            if _asignada(s):
                etapas["asignada"] += m
            if s.estado_confirmacion == Confirmacion.CONFIRMADA:
                etapas["confirmada"] += m
            if _usado(t):
                etapas["usada"] += m
    filas = []
    for clave, nombre in (("asignada", "Asignada"), ("confirmada", "Confirmada"), ("usada", "Usada")):
        tasa = _tasa(etapas[clave], ofrecidos_min)
        if tasa:
            tasa.update(n=len(bloques), atenuada=len(bloques) < N_MINIMO)
        filas.append({"clave": clave, "nombre": nombre, "horas": etapas[clave] / 60,
                      "tasa": tasa, "ancho": _ancho(etapas[clave], ofrecidos_min)})
    return {"ofrecidas": ofrecidos_min / 60, "etapas": filas}


def flujo(propias, ahora):
    """AC3, ADR-18-10: las solicitudes en las tres etapas del flujo.

    Cada etapa dice cuántas entran, cuántas avanzan a la siguiente, cuáles
    salen (por estado) y cuáles siguen en curso, con su tasa de paso. Lo que
    entra y lo que avanza se cuenta por la etapa de cada estado, no por
    diferencia, para que el cuadre de cada etapa sea una comprobación.
    """
    hoy = timezone.localdate(ahora)
    filas = [(estado(s, ahora), s.fecha) for s in propias]
    cuenta = Counter(clave for clave, _ in filas)
    orden = list(ETAPAS)

    def _desde(i, vencidas=False):
        """Las que llegaron a la etapa i o más allá."""
        return sum(1 for clave, fecha in filas
                   if orden.index(ESTADOS[clave][1]) >= i and (not vencidas or fecha <= hoy))

    creadas = len(filas)
    etapas = []
    for i, (etapa, nombres) in enumerate(ETAPAS.items()):
        ultima = i == len(orden) - 1
        avanzan = cuenta["usada"] if ultima else _desde(i + 1)
        estados = [
            {"clave": clave, "nombre": nombre, "papel": papel, "color": color, "cantidad": cuenta[clave],
             "ancho": _ancho(cuenta[clave], creadas)}
            for clave, (nombre, suya, papel, color) in ESTADOS.items() if suya == etapa and papel != "avanza"
        ]
        salidas = [e for e in estados if e["papel"] == "sale"]
        en_curso = [e for e in estados if e["papel"] == "curso"]
        cuentan, vencidas = TASA_DE_PASO[etapa]
        pasan = (sum(1 for clave, fecha in filas if clave == "usada" and (not vencidas or fecha <= hoy)) if ultima
                 else _desde(i + 1, vencidas))
        fallan = sum(1 for clave, fecha in filas if clave in cuentan and (not vencidas or fecha <= hoy))
        etapas.append({
            "clave": etapa, **nombres,
            "entran": _desde(i), "avanzan": avanzan,
            "salen": sum(e["cantidad"] for e in salidas), "siguen": sum(e["cantidad"] for e in en_curso),
            "salidas": salidas, "en_curso": en_curso,
            "ancho_avanzan": _ancho(avanzan, creadas),
            "tasa": _tasa(pasan, pasan + fallan),
        })
    return {"creadas": creadas, "etapas": etapas, "usadas": cuenta["usada"]}


def _con_signo(numero):
    """+3, −3 o 0, con el signo menos tipográfico."""
    return f"+{numero}" if numero > 0 else (f"−{-numero}" if numero < 0 else "0")


def _delta(actual, anterior):
    """La diferencia entre dos tasas en puntos porcentuales, o None si alguna
    tiene menos de N_MINIMO casos."""
    if not actual or not anterior or actual["atenuada"] or anterior["atenuada"]:
        return None
    pp = actual["porcentaje"] - anterior["porcentaje"]
    return {"pp": pp, "texto": f"{_con_signo(pp)} pp", "anterior": anterior}


def comparacion(desde, hasta, area, ahora):
    """ADR-18-21: comparación con el período anterior: creadas, las tres tasas
    de paso y la ocupación usada. En el período en curso, los dos períodos se
    cortan en los días ya transcurridos, para comparar tramos iguales. Un
    período que todavía no empieza no se compara."""
    hoy = timezone.localdate(ahora)
    if desde > hoy:
        return None
    corte = min(hasta, hoy)
    a_desde, a_hasta = periodo_anterior(desde, hasta)
    a_corte = min(a_hasta, a_desde + (corte - desde))

    def medir(d, h):
        propias = list(solicitudes(d, h, area))
        return flujo(propias, ahora), ocupacion(propias, oferta(d, h))

    (f_act, o_act), (f_ant, o_ant) = medir(desde, corte), medir(a_desde, a_corte)
    creadas = None
    if f_act["creadas"] >= N_MINIMO and f_ant["creadas"] >= N_MINIMO:
        diferencia = f_act["creadas"] - f_ant["creadas"]
        relativa = round(100 * diferencia / f_ant["creadas"])
        creadas = {"diferencia": diferencia, "relativa": relativa,
                   "texto": f"{_con_signo(diferencia)} ({_con_signo(relativa)} %)",
                   "anterior": f_ant["creadas"], "actual": f_act["creadas"]}
    return {
        "desde": a_desde, "hasta": a_corte, "corte": corte, "en_curso": corte < hasta,
        "creadas": creadas,
        "tasas": {e["clave"]: _delta(e["tasa"], ea["tasa"]) for e, ea in zip(f_act["etapas"], f_ant["etapas"])},
        "ocupacion": _delta(o_act["etapas"][2]["tasa"], o_ant["etapas"][2]["tasa"]),
    }


def cobertura(propias, ahora):
    """AC6, ADR-18-13: de los tickets confirmados que ya terminaron, cuántos
    tienen check-out. Dice qué tan completo está el uso real."""
    tickets = [t for s in propias if s.estado_confirmacion == Confirmacion.CONFIRMADA
               for t in s.solicitudes_bloques.all() if _terminado(t, ahora)]
    return _tasa(sum(_checkout(t) is not None for t in tickets), len(tickets))
