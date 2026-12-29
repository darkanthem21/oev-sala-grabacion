"""Los períodos del dashboard: el de por defecto, los atajos, el anterior para
comparar y los meses que toca un rango."""
from datetime import date, timedelta

from django.utils import timezone

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def periodo_por_defecto(hoy=None):
    """El mes en curso, del primero al último día."""
    hoy = hoy or timezone.localdate()
    inicio = hoy.replace(day=1)
    return inicio, _ultimo_dia(inicio)


def atajos(hoy=None):
    """Los períodos que se eligen de un clic, como (nombre, desde, hasta)."""
    hoy = hoy or timezone.localdate()
    mes_desde, mes_hasta = periodo_por_defecto(hoy)
    anterior_desde, anterior_hasta = periodo_por_defecto(mes_desde - timedelta(days=1))
    tres_desde, _ = periodo_por_defecto(anterior_desde - timedelta(days=1))
    return [
        ("Mes en curso", mes_desde, mes_hasta),
        ("Mes anterior", anterior_desde, anterior_hasta),
        ("Últimos 3 meses", tres_desde, mes_hasta),
    ]


def periodo_anterior(desde, hasta):
    """El período de igual duración inmediatamente antes. Si el período son
    meses enteros, los mismos meses de antes: noviembre para diciembre, y no
    los 31 días previos."""
    fin_de_mes = (hasta + timedelta(days=1)).day == 1
    if desde.day == 1 and fin_de_mes:
        meses = (hasta.year - desde.year) * 12 + hasta.month - desde.month + 1
        indice = desde.year * 12 + desde.month - 1 - meses
        anterior = date(indice // 12, indice % 12 + 1, 1)
        return anterior, desde - timedelta(days=1)
    largo = hasta - desde
    return desde - largo - timedelta(days=1), desde - timedelta(days=1)


def _meses(desde, hasta):
    """El primer día de cada mes que toca el rango."""
    mes = desde.replace(day=1)
    while mes <= hasta:
        yield mes
        mes = (mes + timedelta(days=32)).replace(day=1)


def _ultimo_dia(mes):
    return (mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)


def _rotulo_mes(inicio, hoy):
    """"dic" en el año en curso; "dic 25" en otro."""
    return f"{MESES[inicio.month - 1]}{'' if inicio.year == hoy.year else f' {inicio.year % 100:02d}'}"
