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
    return {"valor": parte / total, "porcentaje": round(100 * parte / total), "n": total, "atenuada": total < N_MINIMO}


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


def distribucion(propias, ahora):
    """AC3, ADR-18-10: cuántas solicitudes hay en cada estado excluyente,
    agrupadas en los cinco grupos y en el orden fijo de la paleta."""
    cuenta = Counter(estado(s, ahora) for s in propias)
    total = sum(cuenta.values())
    grupos = []
    for grupo, nombre in GRUPOS.items():
        estados = [
            {"clave": clave, "nombre": etiqueta, "cantidad": cuenta[clave],
             "tasa": _tasa(cuenta[clave], total), "ancho": _ancho(cuenta[clave], total)}
            for clave, (etiqueta, suyo) in ESTADOS.items() if suyo == grupo
        ]
        cantidad = sum(e["cantidad"] for e in estados)
        grupos.append({
            "clave": grupo, "nombre": nombre, "cantidad": cantidad, "estados": estados,
            "tasa": _tasa(cantidad, total), "ancho": _ancho(cantidad, total),
            # Dentro del bloque solo si cabe: desde un décimo de la barra.
            "rotulo": total and cantidad / total >= 0.1,
        })
    return {"total": total, "grupos": grupos}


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


def ranking(todas):
    """AC2, ADR-18-09: las unidades por horas aprobadas, con las solicitadas y
    las usadas, y la tasa de aprobación sobre las resueltas. No se filtra por
    área (ADR-18-12)."""
    por_area = {}
    for s in todas:
        fila = por_area.setdefault(s.area_id, {
            "area_id": s.area_id, "nombre": s.area.nombre,
            "solicitadas": 0, "aprobadas": 0, "usadas": 0, "aceptadas": 0, "rechazadas": 0,
        })
        aceptada = s.estado_validacion == Validacion.ACEPTADA
        fila["aceptadas"] += aceptada
        fila["rechazadas"] += s.estado_validacion == Validacion.RECHAZADA
        for t in s.solicitudes_bloques.all():
            m = _minutos(t)
            fila["solicitadas"] += m
            fila["aprobadas"] += m if aceptada else 0
            fila["usadas"] += m if _usado(t) else 0
    filas = sorted(por_area.values(), key=lambda f: (-f["aprobadas"], -f["solicitadas"], f["nombre"]))
    tope = max((f["solicitadas"] for f in filas), default=0)
    for f in filas:
        f["tasa"] = _tasa(f["aceptadas"], f["aceptadas"] + f["rechazadas"])
        for etapa in ("solicitadas", "aprobadas", "usadas"):
            f[f"ancho_{etapa}"] = _ancho(f[etapa], tope)
            f[etapa] /= 60
    return filas


def cobertura(propias, ahora):
    """AC6, ADR-18-13: de los tickets confirmados que ya terminaron, cuántos
    tienen check-out. Dice qué tan completo está el uso real."""
    tickets = [t for s in propias if s.estado_confirmacion == Confirmacion.CONFIRMADA
               for t in s.solicitudes_bloques.all() if _terminado(t, ahora)]
    return _tasa(sum(_checkout(t) is not None for t in tickets), len(tickets))


def calcular(desde, hasta, area=None, ahora=None):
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
        "distribucion": distribucion(propias, ahora),
        "presion": presion(propias, ofrecido),
        "ranking": ranking(todas),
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
