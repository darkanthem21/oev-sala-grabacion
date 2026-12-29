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
from datetime import date, datetime, time, timedelta
from statistics import median

from django.db.models import Prefetch, Q
from django.utils import timezone

from agenda.models import JORNADA_MINIMA, Bloque, Bloqueo, minutos
from solicitudes.models import Solicitud, SolicitudBloque

from .models import Checkout
from .services import incidentes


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


# ADR-18-19: las columnas de la tabla de Unidades, todas en horas. Cada una se
# puede ordenar con ?orden=clave (de menor a mayor) o ?orden=-clave. Las tasas
# también son en horas y lo dicen en el rótulo, para no confundirse con las
# del flujo, que son en solicitudes.
COLUMNAS_UNIDADES = [
    ("emitidas", "Solicitudes"),
    ("solicitadas", "Horas solicitadas"),
    ("aprobadas", "Horas aprobadas"),
    ("aprobacion", "% h aprobadas"),
    ("confirmacion", "% h confirmadas"),
    ("usadas", "Horas de uso"),
    ("no_asistencia", "% h no asistidas"),
]
# Las columnas que son tasas en horas (US-18b). Una tasa atenuada o sin casos
# va al final en cualquier sentido: no es un valor que se pueda comparar.
TASAS_UNIDADES = {"aprobacion", "confirmacion", "no_asistencia"}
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
    if campo in TASAS_UNIDADES:
        comparables = [f for f in filas if f[campo] and not f[campo]["atenuada"]]
        resto = [f for f in filas if not (f[campo] and not f[campo]["atenuada"])]
        return sorted(comparables, key=lambda f: f[campo]["valor"], reverse=descendente) + resto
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


def unidades(todas, orden=ORDEN_UNIDADES, claves=None, ahora=None):
    """AC2, ADR-18-09, ADR-18-19: una fila por unidad, con las horas de cada
    etapa y, desde US-18b, la aprobación, la confirmación y la no asistencia
    en horas. Cuenta
    también sus solicitudes aceptadas, que son las aprobadas del flujo. No se
    filtra por área (ADR-18-12)."""
    orden = normalizar_orden(orden)
    ahora = ahora or timezone.now()
    hoy = timezone.localdate(ahora)
    claves = claves if claves is not None else {s.pk: estado(s, ahora) for s in todas}
    por_area = {}
    for s in todas:
        fila = por_area.setdefault(s.area_id, {
            "area_id": s.area_id, "nombre": s.area.nombre,
            "emitidas": 0, "solicitadas": 0, "aprobadas": 0, "usadas": 0, "aceptadas": 0,
            # Minutos que pasan, minutos del total y solicitudes, por tasa.
            "apro": [0, 0, 0], "conf": [0, 0, 0], "asist": [0, 0, 0],
        })
        aceptada = s.estado_validacion == Validacion.ACEPTADA
        fila["aceptadas"] += aceptada
        fila["emitidas"] += 1
        tickets = list(s.solicitudes_bloques.all())
        for t in tickets:
            m = _minutos(t)
            fila["solicitadas"] += m
            fila["aprobadas"] += m if aceptada else 0
            fila["usadas"] += m if _usado(t) else 0
        horas_de = sum(_minutos(t) for t in tickets)
        # Aprobación (ADR-18-09), en horas: sobre las resueltas, también por
        # conflicto, y las vencidas sin resolver, como la tasa de paso.
        if s.estado_validacion in (Validacion.ACEPTADA, Validacion.RECHAZADA) or claves.get(s.pk) == "vencida":
            fila["apro"][0] += horas_de if aceptada else 0
            fila["apro"][1] += horas_de
            fila["apro"][2] += 1
        # Confirmación (ADR-18-16), en horas: las del denominador de la tasa de paso.
        if aceptada and s.fecha <= hoy:
            confirmada = s.estado_confirmacion == Confirmacion.CONFIRMADA
            if confirmada or claves[s.pk] in TASA_DE_PASO["compromiso"][0]:
                fila["conf"][0] += horas_de if confirmada else 0
                fila["conf"][1] += horas_de
                fila["conf"][2] += 1
        # No asistencia (ADR-18-02), en horas: cada ticket con check-out cuenta por lo suyo.
        if s.estado_confirmacion == Confirmacion.CONFIRMADA:
            con_checkout = [(t, _checkout(t)) for t in tickets if _checkout(t) is not None]
            for t, c in con_checkout:
                fila["asist"][0] += 0 if c.asistio else _minutos(t)
                fila["asist"][1] += _minutos(t)
            fila["asist"][2] += bool(con_checkout)
    filas = list(por_area.values())
    tope = max((f["solicitadas"] for f in filas), default=0)
    for f in filas:
        f["aprobacion"] = _tasa_horas(*f.pop("apro"))
        f["confirmacion"] = _tasa_horas(*f.pop("conf"))
        f["no_asistencia"] = _tasa_horas(*f.pop("asist"))
        for etapa in ("solicitadas", "aprobadas", "usadas"):
            f[f"ancho_{etapa}"] = _ancho(f[etapa], tope)
            f[etapa] /= 60
    return {"filas": _ordenar(filas, orden), "orden": orden, "columnas": columnas_unidades(orden)}


# --- US-18b: compromiso y uso ---

# Las causas de la capacidad desperdiciada (ADR-18-17), en el orden y con el
# color de las salidas del flujo.
CAUSAS_DESPERDICIO = [
    ("no-confirmada", "No confirmada", "no-confirmada"),
    ("cancelada-tarde", "Cancelada tarde", "desperdicio"),
    ("no-asistio", "No asistió", "desperdicio"),
]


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


# ADR-18-20: los tramos de la anticipación de la cancelación, en horas, con
# su rótulo. El límite superior se excluye.
TRAMOS_CANCELACION = [(24, "Menos de 1 día"), (72, "1 a 3 días"), (168, "3 a 7 días"), (float("inf"), "7 días o más")]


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
    cuenta = Counter(next(i for i, (tope, _) in enumerate(TRAMOS_CANCELACION) if v < tope) for v in valores)
    mayor = max(cuenta.values())
    return {
        "n": len(valores),
        "mediana": median(valores),
        "mediana_dias": median(valores) / 24,
        "atenuada": len(valores) < N_MINIMO,
        "tramos": [{"nombre": nombre, "cantidad": cuenta[i], "ancho": _ancho(cuenta[i], mayor)}
                   for i, (_, nombre) in enumerate(TRAMOS_CANCELACION)],
    }


# --- US-18c: demanda ---

# Hasta este largo, la serie va por semana; más largo, por mes.
DIAS_SERIE_SEMANAL = 92
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def serie(propias, desde, hasta, ahora):
    """Horas solicitadas y horas de uso por semana (de lunes a domingo) o por
    mes, según la fecha de reserva. Un tramo que el período corta, o que no ha
    terminado, va marcado como incompleto: su uso todavía puede crecer o no
    cubre el tramo entero."""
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
        rotulo = (f"{inicio.day} {MESES[inicio.month - 1]}" if semanal
                  else f"{MESES[inicio.month - 1]}{'' if inicio.year == hoy.year else f' {inicio.year % 100:02d}'}")
        filas.append({
            "inicio": inicio, "fin": fin, "rotulo": rotulo,
            "solicitadas": t["solicitadas"] / 60, "usadas": t["usadas"] / 60,
            "alto_solicitadas": _ancho(t["solicitadas"], tope), "alto_usadas": _ancho(t["usadas"], tope),
            "incompleto": inicio < desde or fin > hasta or fin >= hoy,
        })
    return {"semanal": semanal, "tope": tope / 60, "tramos": filas, "hay": tope > 0}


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


# ADR-18-20: los tramos de la anticipación del envío, en días, con su rótulo.
# El límite superior se excluye.
TRAMOS_ENVIO = [(2, "0 a 1 día"), (4, "2 a 3 días"), (8, "4 a 7 días"), (15, "8 a 14 días"),
                (31, "15 a 30 días"), (float("inf"), "Más de 30 días")]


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


def comparacion(desde, hasta, area, ahora, flujo_actual=None):
    """Comparación con el período anterior (US-18b): creadas, las tres tasas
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


# ADR-18-14: las secciones del dashboard, en orden, con los indicadores de
# cada una. Una sección sin indicadores no se muestra; se llena cuando llega
# su historia (US-18b a 18f).
SECCIONES = [
    ("resumen", "Resumen", ["flujo", "ocupacion"]),
    ("demanda", "Demanda", ["serie", "presion", "conflicto", "envio"]),
    ("asignacion", "Validación de solicitudes", ["respuesta"]),
    ("compromiso", "Compromiso y uso", ["desperdicio", "cancelacion", "incidentes"]),
    ("unidades", "Unidades", ["unidades"]),
]


# --- US-18d: validación de solicitudes ---

INF = float("inf")
# El tiempo de respuesta, en horas: los mismos tramos de la cancelación.
TRAMOS_RESPUESTA = [(24, "Menos de 1 día"), (72, "1 a 3 días"), (168, "3 a 7 días"), (INF, "7 días o más")]
def _tramos(valores, tramos):
    """Cuántos valores caen en cada tramo (límite superior excluido), con el
    ancho de su barra relativo al tramo mayor."""
    cuenta = Counter(next(i for i, (tope, _) in enumerate(tramos) if v < tope) for v in valores)
    mayor = max(cuenta.values(), default=0)
    return [{"nombre": nombre, "cantidad": cuenta[i], "ancho": _ancho(cuenta[i], mayor)}
            for i, (_, nombre) in enumerate(tramos)]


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
    horas_ = [max(0, (r - c).total_seconds() / 3600) for c, r in filas.values_list("creado_en", "resuelta_en")]
    if not horas_:
        return {"n": 0, "mediana": None, "tramos": []}
    mediana = median(horas_)
    return {
        "n": len(horas_),
        "mediana": mediana,
        "en_dias": mediana >= 48,
        "mediana_dias": mediana / 24,
        "atenuada": len(horas_) < N_MINIMO,
        "tramos": _tramos(horas_, TRAMOS_RESPUESTA),
    }


# --- US-18e: incidentes ---

def _meses(desde, hasta):
    """El primer día de cada mes que toca el rango."""
    mes = desde.replace(day=1)
    while mes <= hasta:
        yield mes
        mes = (mes + timedelta(days=32)).replace(day=1)


def _ultimo_dia(mes):
    return (mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)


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
        rotulo = f"{MESES[inicio.month - 1]}{'' if inicio.year == hoy.year else f' {inicio.year % 100:02d}'}"
        meses.append({"rotulo": rotulo, "inicio": max(inicio, desde), "fin": min(fin, hasta),
                      "incompleto": inicio < desde or fin > hasta or fin >= hoy,
                      **_medida([t for t, fecha in usos.items() if inicio <= fecha <= fin])})
    tope = max((m["con_incidente"]["valor"] for m in meses if m["con_incidente"]), default=0)
    for m in meses:
        m["ancho"] = _ancho(m["con_incidente"]["valor"] if m["con_incidente"] else 0, tope)
    return {
        **_medida(list(usos)),
        "meses": meses if len(meses) > 1 else [],
    }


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
    claves = {s.pk: estado(s, ahora) for s in todas}
    comparada = comparacion(desde, hasta, area, ahora)
    del_flujo = flujo(propias, ahora)
    for etapa in del_flujo["etapas"]:
        etapa["delta"] = comparada["tasas"][etapa["clave"]] if comparada else None
    ultimo = Checkout.objects.order_by("-registrado_en").values_list("registrado_en", flat=True).first()
    return {
        "desde": desde,
        "hasta": hasta,
        "area": area,
        "calculado": ahora,
        "ultimo_checkout": ultimo,
        "cobertura": cobertura(propias, ahora),
        "ocupacion": ocupacion(propias, ofrecido),
        "flujo": del_flujo,
        "presion": presion(propias, ofrecido),
        "serie": serie(propias, desde, hasta, ahora),
        "conflicto": conflicto(todas, area),
        "envio": anticipacion_envio(propias),
        "unidades": unidades(todas, orden, claves, ahora),
        "desperdicio": desperdicio(propias, claves, ahora),
        "cancelacion": anticipacion_cancelacion(propias, claves),
        "incidentes": incidentes_uso(propias, desde, hasta, ahora),
        "comparacion": comparada,
        "respuesta": tiempo_respuesta(desde, hasta, area),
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
