"""La pantalla de indicadores: sus secciones, en orden, y `calcular()`, que
reúne todo lo que muestra desde una sola lectura del período."""
from django.utils import timezone

from ..models import Checkout
from .compromiso import anticipacion_cancelacion, desperdicio, incidentes_uso
from .demanda import anticipacion_envio, conflicto, presion, serie
from .estados import estado, solicitudes
from .franjas import oferta
from .resumen import cobertura, comparacion, flujo, ocupacion
from .tabla_unidades import ORDEN_UNIDADES, unidades
from .validacion import tiempo_respuesta

# ADR-18-14: las secciones del dashboard, en orden, con los indicadores de
# cada una. Cada sección tiene su módulo y su plantilla en
# `templates/uso/indicadores/secciones/<clave>.html`. Una sección sin
# indicadores no se muestra.
SECCIONES = [
    ("resumen", "Resumen", ["flujo", "ocupacion"]),
    ("demanda", "Demanda", ["serie", "presion", "conflicto", "envio"]),
    ("asignacion", "Validación de solicitudes", ["respuesta"]),
    ("compromiso", "Compromiso y uso", ["desperdicio", "cancelacion", "incidentes"]),
    ("unidades", "Unidades", ["unidades"]),
]


def secciones():
    """Las secciones que se muestran, como {clave, titulo}."""
    return [{"clave": clave, "titulo": titulo} for clave, titulo, cuales in SECCIONES if cuales]


def calcular(desde, hasta, area=None, ahora=None, orden=ORDEN_UNIDADES):
    """Todo lo que muestra la pantalla, desde una sola lectura de las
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
        "secciones": secciones(),
        # Resumen
        "cobertura": cobertura(propias, ahora),
        "flujo": del_flujo,
        "ocupacion": ocupacion(propias, ofrecido),
        "comparacion": comparada,
        # Demanda
        "serie": serie(propias, desde, hasta, ahora),
        "presion": presion(propias, ofrecido),
        "conflicto": conflicto(todas, area),
        "envio": anticipacion_envio(propias),
        # Validación de solicitudes
        "respuesta": tiempo_respuesta(desde, hasta, area),
        # Compromiso y uso
        "desperdicio": desperdicio(propias, claves, ahora),
        "cancelacion": anticipacion_cancelacion(propias, claves),
        "incidentes": incidentes_uso(propias, desde, hasta, ahora),
        # Unidades
        "unidades": unidades(todas, orden),
    }
