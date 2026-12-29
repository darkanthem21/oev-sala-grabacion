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

from agenda.models import JORNADA_MINIMA, Bloque, Bloqueo, minutos
from solicitudes.models import Solicitud, SolicitudBloque

from .models import Checkout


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
    "rechazada": ("Rechazada", "solicitud", "sale", "rechazo"),
    "retirada": ("Retirada", "solicitud", "sale", "liberada"),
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
    "solicitud": ({"rechazada", "rechazada-conflicto"}, False),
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


# --- US-18 núcleo: lo que muestra el dashboard (AC1 a AC6) ---

Validacion = Solicitud.EstadoValidacion
Confirmacion = Solicitud.EstadoConfirmacion

# Una tasa con menos casos se atenúa: 1 de 2 no es un 50 % que informe.
N_MINIMO = 5
DESTACADAS = 3
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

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


def periodo_por_defecto(hoy=None):
    """El mes en curso, del primero al último día."""
    hoy = hoy or timezone.localdate()
    inicio = hoy.replace(day=1)
    siguiente = (inicio + timedelta(days=32)).replace(day=1)
    return inicio, siguiente - timedelta(days=1)


def _tasa(parte, total):
    """La tasa en tanto por uno con su n, o None si no hay casos."""
    if not total:
        return None
    return {"valor": parte / total, "porcentaje": round(100 * parte / total), "parte": parte, "n": total,
            "atenuada": total < N_MINIMO}


def _ancho(parte, total):
    """El ancho de una barra para CSS, siempre con punto decimal."""
    return f"{min(100, 100 * parte / total) if total else 0:.2f}%"


def _minutos(ticket):
    return minutos(ticket.bloque.termino) - minutos(ticket.bloque.inicio)


def _asignada(solicitud):
    return (solicitud.estado_validacion == Validacion.ACEPTADA
            and solicitud.estado_confirmacion != Confirmacion.CANCELADA)


def _usado(ticket):
    checkout = _checkout(ticket)
    return checkout is not None and checkout.asistio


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


def _clase(presion):
    return next(clase for limite, clase, _ in CLASES_PRESION if presion < limite)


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


def presion(propias, ofrecido):
    """AC4, ADR-18-11: horas pedidas sobre horas ofrecidas en cada celda de la
    grilla, con las de mayor y menor presión. Una celda sin oferta no tiene
    presión, aunque se hayan pedido horas en ella, y una con poca oferta se
    muestra atenuada y no entra en las listas.

    Las filas cubren la jornada mínima, la misma de la Jornada semanal, y toda
    hora con oferta o demanda en el período (US-06 AC6: hay bloques fuera del
    horario laboral)."""
    pedido = grilla(franja(t) for s in propias for t in s.solicitudes_bloques.all())
    ofertado = grilla(franjas_ofrecidas(ofrecido))
    fechas, fechas_del_dia = fechas_por_celda(ofrecido)
    celdas = set(pedido) | set(ofertado)
    dias = sorted({0, 1, 2, 3, 4} | {d for d, _ in celdas})
    piso, techo = JORNADA_MINIMA
    primera = min([piso // 60, *(h for _, h in celdas)])
    ultima = max([(techo - 1) // 60, *(h for _, h in celdas)])

    medidas = {}
    for celda in celdas:
        if ofertado[celda]:
            valor = pedido[celda] / ofertado[celda]
            medidas[celda] = {"valor": valor, "clase": _clase(valor),
                              "pedidas": pedido[celda] / 60, "ofrecidas": ofertado[celda] / 60,
                              "fechas": fechas[celda],
                              "poca_oferta": poca_oferta(fechas[celda], fechas_del_dia[celda[0]])}

    def _lugar(celda):
        dia, hora = celda
        return {"dia": DIAS[dia], "hora": f"{hora:02d}:00", **medidas[celda]}

    fiables = [c for c in medidas if not medidas[c]["poca_oferta"]]
    orden = sorted(fiables, key=lambda c: (medidas[c]["valor"], c))
    mayores = list(reversed(orden))[:DESTACADAS]
    menores = [c for c in orden if c not in mayores][:DESTACADAS]
    destacadas = set(mayores) | set(menores)

    filas = []
    for hora in range(primera, ultima + 1):
        filas.append({"hora": f"{hora:02d}:00", "celdas": [
            {"dia": DIAS[dia], **medidas[(dia, hora)], "destacada": (dia, hora) in destacadas}
            if (dia, hora) in medidas else {"dia": DIAS[dia], "sin_oferta": True, "pedidas": pedido[(dia, hora)] / 60}
            for dia in dias
        ]})
    return {
        "dias": [DIAS[d] for d in dias],
        "filas": filas,
        "mayores": [_lugar(c) for c in mayores],
        "menores": [_lugar(c) for c in menores],
        "clases": [{"clase": clase, "nombre": nombre} for _, clase, nombre in CLASES_PRESION],
        "con_oferta": bool(medidas),
    }


# ADR-18-19: las columnas de la tabla de Unidades, todas en horas. Cada una se
# puede ordenar con ?orden=clave (de menor a mayor) o ?orden=-clave. No lleva
# tasa de aprobación: se confundiría con la del flujo, que es en solicitudes.
COLUMNAS_UNIDADES = [
    ("solicitadas", "Horas solicitadas"),
    ("aprobadas", "Horas aprobadas"),
    ("usadas", "Horas de uso"),
]
ORDEN_UNIDADES = "-aprobadas"


def _campo(orden):
    """La columna de un orden: 'usadas' o '-usadas' dan 'usadas'."""
    return orden[1:] if orden.startswith("-") else orden


def normalizar_orden(orden):
    """El orden pedido si existe; si no, el de por defecto."""
    claves = {"nombre"} | {clave for clave, _ in COLUMNAS_UNIDADES}
    return orden if orden and _campo(orden) in claves else ORDEN_UNIDADES


def _ordenar(filas, orden):
    """Por nombre para desempatar y después por la columna pedida."""
    campo, descendente = _campo(orden), orden.startswith("-")
    filas = sorted(filas, key=lambda f: f["nombre"])
    if campo == "nombre":
        return sorted(filas, key=lambda f: f["nombre"], reverse=descendente)
    return sorted(filas, key=lambda f: f[campo], reverse=descendente)


def columnas_unidades(orden):
    """Los encabezados de la tabla: el orden en que está y el que pide su
    enlace. La primera vez, las cifras se ordenan de mayor a menor y el nombre
    de la A a la Z."""
    columnas = []
    for clave, nombre in [("nombre", "Unidad"), *COLUMNAS_UNIDADES]:
        actual = None
        if _campo(orden) == clave:
            actual = "descending" if orden.startswith("-") else "ascending"
        if actual:
            siguiente = clave if actual == "descending" else f"-{clave}"
        else:
            siguiente = clave if clave == "nombre" else f"-{clave}"
        columnas.append({"clave": clave, "nombre": nombre, "actual": actual, "siguiente": siguiente})
    return columnas


def unidades(todas, orden=ORDEN_UNIDADES):
    """AC2, ADR-18-09, ADR-18-19: una fila por unidad, con las horas de cada
    etapa. Cuenta también sus solicitudes aceptadas, que son las aprobadas
    del flujo. No se filtra por área (ADR-18-12)."""
    orden = normalizar_orden(orden)
    por_area = {}
    for s in todas:
        fila = por_area.setdefault(s.area_id, {
            "area_id": s.area_id, "nombre": s.area.nombre,
            "solicitadas": 0, "aprobadas": 0, "usadas": 0, "aceptadas": 0,
        })
        aceptada = s.estado_validacion == Validacion.ACEPTADA
        fila["aceptadas"] += aceptada
        for t in s.solicitudes_bloques.all():
            m = _minutos(t)
            fila["solicitadas"] += m
            fila["aprobadas"] += m if aceptada else 0
            fila["usadas"] += m if _usado(t) else 0
    filas = list(por_area.values())
    tope = max((f["solicitadas"] for f in filas), default=0)
    for f in filas:
        for etapa in ("solicitadas", "aprobadas", "usadas"):
            f[f"ancho_{etapa}"] = _ancho(f[etapa], tope)
            f[etapa] /= 60
    return {"filas": _ordenar(filas, orden), "orden": orden, "columnas": columnas_unidades(orden)}


def cobertura(propias, ahora):
    """AC6, ADR-18-13: de los tickets confirmados que ya terminaron, cuántos
    tienen check-out. Dice qué tan completo está el uso real."""
    tickets = [t for s in propias if s.estado_confirmacion == Confirmacion.CONFIRMADA
               for t in s.solicitudes_bloques.all() if _terminado(t, ahora)]
    return _tasa(sum(_checkout(t) is not None for t in tickets), len(tickets))


# ADR-18-14: las secciones del dashboard, en orden, con los indicadores de
# cada una. Una sección sin indicadores no se muestra; se llena cuando llega
# su historia (US-18b a 18f).
SECCIONES = [
    ("resumen", "Resumen", ["flujo", "ocupacion"]),
    ("demanda", "Demanda", ["presion"]),
    ("asignacion", "Asignación", []),
    ("compromiso", "Compromiso y uso", []),
    ("unidades", "Unidades", ["unidades"]),
]


def secciones():
    """Las secciones que se muestran, como {clave, titulo}."""
    return [{"clave": clave, "titulo": titulo} for clave, titulo, cuales in SECCIONES if cuales]


def calcular(desde, hasta, area=None, ahora=None, orden=ORDEN_UNIDADES):
    """Todo lo que muestra US-18 núcleo, desde una sola lectura de las
    solicitudes del período y de su oferta."""
    ahora = ahora or timezone.now()
    todas = list(solicitudes(desde, hasta).select_related("area"))
    propias = [s for s in todas if area is None or s.area_id == area.pk]
    ofrecido = oferta(desde, hasta)
    ultimo = Checkout.objects.order_by("-registrado_en").values_list("registrado_en", flat=True).first()
    return {
        "desde": desde,
        "hasta": hasta,
        "area": area,
        "calculado": ahora,
        "ultimo_checkout": ultimo,
        "cobertura": cobertura(propias, ahora),
        "ocupacion": ocupacion(propias, ofrecido),
        "flujo": flujo(propias, ahora),
        "presion": presion(propias, ofrecido),
        "unidades": unidades(todas, orden),
        "secciones": secciones(),
    }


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
