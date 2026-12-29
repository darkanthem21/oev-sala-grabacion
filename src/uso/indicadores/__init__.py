"""US-18: los indicadores del dashboard de uso de la sala.

Las definiciones están en docs/indicadores-us-18.md y las decisiones en
docs/adr/adr-us-18-indicador-visual-de-ocupacion.md. Vive en `uso`, como
Sanciones (US-12), porque es el módulo que ya lee la agenda, las solicitudes y el
check-out. En `agenda` o en `solicitudes` los haría depender de `uso`, que depende
de ellos.

Un módulo por sección de la pantalla, en el orden en que aparecen:

- `resumen`: flujo de solicitudes, ocupación, comparación y cobertura.
- `demanda`: serie, presión por franja, conflicto y anticipación del envío.
- `validacion`: tiempo de respuesta.
- `compromiso`: capacidad desperdiciada, anticipación de la cancelación e
  incidentes.
- `tabla_unidades`: la tabla de Unidades y su orden.

Y la base que comparten:

- `pantalla`: las secciones y `calcular()`, que arma la pantalla entera.
- `estados`: las solicitudes del período y el estado excluyente de cada una.
- `franjas`: la oferta y la grilla de franjas horarias.
- `periodos`: el período por defecto, los atajos y el período anterior.
- `medidas`: tasas, anchos de barra y tramos.

Aquí se reexporta lo que usan las vistas, los formularios y las pruebas. Los
ayudantes privados (`_algo`) se importan desde su módulo.
"""
from .compromiso import (
    CAUSAS_DESPERDICIO, NIVELES_INCIDENTES, TRAMOS_CANCELACION, anticipacion_cancelacion, desperdicio,
    incidentes_uso,
)
from .demanda import CLASES_PRESION, TRAMOS_ENVIO, anticipacion_envio, conflicto, presion, serie
from .estados import ESTADOS, ETAPAS, TASA_DE_PASO, estado, solicitudes
from .franjas import (
    fechas_por_celda, franja, franjas_ofrecidas, grilla, horas, oferta, poca_oferta, prorratear,
)
from .medidas import N_MINIMO
from .pantalla import SECCIONES, calcular, secciones
from .periodos import atajos, periodo_anterior, periodo_por_defecto
from .resumen import cobertura, comparacion, flujo, ocupacion
from .tabla_unidades import (
    COLUMNAS_UNIDADES, ORDEN_UNIDADES, columnas_unidades, normalizar_orden, unidades,
)
from .validacion import TRAMOS_RESPUESTA, tiempo_respuesta

__all__ = [
    "CAUSAS_DESPERDICIO", "NIVELES_INCIDENTES", "TRAMOS_CANCELACION", "anticipacion_cancelacion",
    "desperdicio", "incidentes_uso", "CLASES_PRESION", "TRAMOS_ENVIO", "anticipacion_envio", "conflicto",
    "presion", "serie", "ESTADOS", "ETAPAS", "TASA_DE_PASO", "estado", "solicitudes", "fechas_por_celda",
    "franja", "franjas_ofrecidas", "grilla", "horas", "oferta", "poca_oferta", "prorratear", "N_MINIMO",
    "SECCIONES", "calcular", "secciones", "atajos", "periodo_anterior", "periodo_por_defecto", "cobertura",
    "comparacion", "flujo", "ocupacion", "COLUMNAS_UNIDADES", "ORDEN_UNIDADES", "columnas_unidades",
    "normalizar_orden", "unidades", "TRAMOS_RESPUESTA", "tiempo_respuesta",
]
