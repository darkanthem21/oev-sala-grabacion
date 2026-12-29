"""Sección Unidades (AC2): una fila por unidad académica, con sus solicitudes
y las horas de cada etapa, ordenable por cualquier columna (ADR-18-19)."""
from .estados import _usado
from .medidas import Validacion, _ancho, _minutos

# ADR-18-19: las columnas de la tabla. Cada una se puede ordenar con
# ?orden=clave (de menor a mayor) o ?orden=-clave. Sin tasas: la barra de cada
# unidad ya muestra cuánto de lo solicitado se aprobó y se usó, y las tasas
# del flujo están en el Resumen.
COLUMNAS_UNIDADES = [
    ("emitidas", "Solicitudes"),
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
    """AC2, ADR-18-09, ADR-18-19: una fila por unidad, con sus solicitudes y
    las horas de cada etapa. Cuenta también sus solicitudes aceptadas, que son
    las aprobadas del flujo. No se filtra por área (ADR-18-12)."""
    orden = normalizar_orden(orden)
    por_area = {}
    for s in todas:
        fila = por_area.setdefault(s.area_id, {
            "area_id": s.area_id, "nombre": s.area.nombre,
            "emitidas": 0, "solicitadas": 0, "aprobadas": 0, "usadas": 0, "aceptadas": 0,
        })
        aceptada = s.estado_validacion == Validacion.ACEPTADA
        fila["aceptadas"] += aceptada
        fila["emitidas"] += 1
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
