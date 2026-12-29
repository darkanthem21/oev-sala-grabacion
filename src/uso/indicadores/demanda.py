"""Sección Demanda (US-18c): la serie de demanda y uso, la presión por franja
(AC4), la tasa de conflicto y la anticipación del envío."""
from collections import Counter, defaultdict
from datetime import timedelta
from statistics import median

from django.utils import timezone

from .estados import _usado
from .franjas import DIAS, _filas_mapa, _mapa, franja, grilla
from .medidas import N_MINIMO, Validacion, _ancho, _minutos, _tasa
from .periodos import MESES, _rotulo_mes

# ADR-18-11: las clases de presión, de menor a mayor, con el límite superior
# (excluido) de cada una y su rótulo en la leyenda. La clase es también el
# sufijo del token de color (docs/diseno-dashboard-us-18.md).
CLASES_PRESION = [
    (1 / 3, "baja-3", "menos de 0,33"),
    (2 / 3, "baja-2", "0,33 a 0,67"),
    (0.9, "baja-1", "0,67 a 0,9"),
    (1.1, "media", "0,9 a 1,1"),
    (1.5, "alta-1", "1,1 a 1,5"),
    (2, "alta-2", "1,5 a 2"),
    (float("inf"), "alta-3", "2 o más"),
]
# Las celdas de mayor y de menor presión que se nombran bajo el mapa.
DESTACADAS = 3

# ADR-18-22: hasta este largo, la serie va por semana; más largo, por mes.
DIAS_SERIE_SEMANAL = 92

# ADR-18-20: los tramos de la anticipación del envío, en días, con su rótulo.
# El límite superior se excluye.
TRAMOS_ENVIO = [(2, "0 a 1 día"), (4, "2 a 3 días"), (8, "4 a 7 días"), (15, "8 a 14 días"),
                (31, "15 a 30 días"), (float("inf"), "Más de 30 días")]


def serie(propias, desde, hasta, ahora):
    """ADR-18-22: horas solicitadas y horas de uso por semana (de lunes a
    domingo) o por mes, según la fecha de reserva. Un tramo que el período
    corta, o que no ha terminado, va marcado como incompleto: su uso todavía
    puede crecer o no cubre el tramo entero."""
    hoy = timezone.localdate(ahora)
    semanal = (hasta - desde).days < DIAS_SERIE_SEMANAL

    def inicio_de(fecha):
        return fecha - timedelta(days=fecha.weekday()) if semanal else fecha.replace(day=1)

    def fin_de(inicio):
        if semanal:
            return inicio + timedelta(days=6)
        return (inicio + timedelta(days=32)).replace(day=1) - timedelta(days=1)

    tramos = {}
    inicio = inicio_de(desde)
    while inicio <= hasta:
        tramos[inicio] = {"solicitadas": 0, "usadas": 0}
        inicio = fin_de(inicio) + timedelta(days=1)
    for s in propias:
        tramo = tramos[inicio_de(s.fecha)]
        for t in s.solicitudes_bloques.all():
            tramo["solicitadas"] += _minutos(t)
            tramo["usadas"] += _minutos(t) if _usado(t) else 0
    tope = max((t["solicitadas"] for t in tramos.values()), default=0)
    filas = []
    for inicio, t in tramos.items():
        fin = fin_de(inicio)
        rotulo = f"{inicio.day} {MESES[inicio.month - 1]}" if semanal else _rotulo_mes(inicio, hoy)
        filas.append({
            "inicio": inicio, "fin": fin, "rotulo": rotulo,
            "solicitadas": t["solicitadas"] / 60, "usadas": t["usadas"] / 60,
            "alto_solicitadas": _ancho(t["solicitadas"], tope), "alto_usadas": _ancho(t["usadas"], tope),
            "incompleto": inicio < desde or fin > hasta or fin >= hoy,
        })
    return {"semanal": semanal, "tope": tope / 60, "tramos": filas, "hay": tope > 0}


def _clase(presion):
    return next(clase for limite, clase, _ in CLASES_PRESION if presion < limite)


def presion(propias, ofrecido):
    """AC4, ADR-18-11: horas pedidas sobre horas ofrecidas en cada celda de la
    grilla, con las de mayor y menor presión. Una celda con poca oferta se
    muestra atenuada y no entra en las listas."""
    pedido = grilla(franja(t) for s in propias for t in s.solicitudes_bloques.all())
    dias, horas, medidas = _mapa(pedido, ofrecido)
    for medida in medidas.values():
        medida.update(clase=_clase(medida["valor"]), pedidas=medida["parte"])

    def _lugar(celda):
        dia, hora = celda
        return {"dia": DIAS[dia], "hora": f"{hora:02d}:00", **medidas[celda]}

    fiables = [c for c in medidas if not medidas[c]["poca_oferta"]]
    orden = sorted(fiables, key=lambda c: (medidas[c]["valor"], c))
    mayores = list(reversed(orden))[:DESTACADAS]
    menores = [c for c in orden if c not in mayores][:DESTACADAS]
    filas = _filas_mapa(dias, horas, medidas, set(mayores) | set(menores))
    return {
        "dias": [DIAS[d] for d in dias],
        "filas": filas,
        "mayores": [_lugar(c) for c in mayores],
        "menores": [_lugar(c) for c in menores],
        "clases": [{"clase": clase, "nombre": nombre} for _, clase, nombre in CLASES_PRESION],
        "con_oferta": bool(medidas),
    }


def conflicto(todas, area=None):
    """ADR-18-15: pares bloque-fecha pedidos por dos o más solicitudes, sobre
    los pares pedidos, sin las retiradas. Con el filtro de área, los pares que
    pidió el área, en conflicto con cualquier área."""
    pedidos, del_area = defaultdict(int), set()
    for s in todas:
        if s.estado_validacion == Validacion.RETIRADA:
            continue
        for t in s.solicitudes_bloques.all():
            pedidos[(t.bloque_id, s.fecha)] += 1
            if area is None or s.area_id == area.pk:
                del_area.add((t.bloque_id, s.fecha))
    cuentas = [pedidos[par] for par in del_area]
    grupos = [("1 solicitud", sum(c == 1 for c in cuentas)), ("2 solicitudes", sum(c == 2 for c in cuentas)),
              ("3 o más", sum(c >= 3 for c in cuentas))]
    mayor = max((n for _, n in grupos), default=0)
    return {
        "tasa": _tasa(sum(c >= 2 for c in cuentas), len(cuentas)),
        "grupos": [{"nombre": nombre, "cantidad": n, "ancho": _ancho(n, mayor), "conflicto": i > 0}
                   for i, (nombre, n) in enumerate(grupos)],
    }


def anticipacion_envio(propias):
    """ADR-18-20: días entre la creación (fecha de Chile) y la reserva, con la
    mediana y su distribución. Una solicitud creada después de su fecha no
    puede ocurrir (no se reserva hacia atrás) y queda fuera: solo aparece en
    datos cargados a mano."""
    valores = [d for s in propias if (d := (s.fecha - timezone.localdate(s.creado_en)).days) >= 0]
    if not valores:
        return {"n": 0, "mediana": None, "tramos": []}
    cuenta = Counter(next(i for i, (tope, _) in enumerate(TRAMOS_ENVIO) if v < tope) for v in valores)
    mayor = max(cuenta.values())
    return {
        "n": len(valores),
        "mediana": median(valores),
        "atenuada": len(valores) < N_MINIMO,
        "tramos": [{"nombre": nombre, "cantidad": cuenta[i], "ancho": _ancho(cuenta[i], mayor)}
                   for i, (_, nombre) in enumerate(TRAMOS_ENVIO)],
    }
