# Indicadores de US-18: glosario

Dashboard de uso de la sala de grabación, visible solo para el administrador.
Indicadores aprobados por el cliente el 28 de diciembre de 2026. Las decisiones
de diseño e interpretación están en `docs/adr/US-18.md`; cada indicador cita su
ADR.

## Historias

US-18 era una épica (AC8). Con la lista aprobada se divide así:

| Historia | Contenido | Criterios |
|---|---|---|
| US-18 núcleo | Cabecera y filtros, ocupación, ranking de unidades, distribución por estado, mapa de presión de demanda, acceso | AC1 a AC7 |
| US-18b compromiso y uso | Embudo, capacidad desperdiciada, confirmación, no asistió, mapa de aprobadas, comparación con el período anterior | Por definir |
| US-18c tendencias | Series semanales y mensuales, tasa de conflicto, anticipación | Por definir |
| US-18d operación del validador | Tiempo de respuesta, cola, pendientes vencidas, disputa por conflicto, bloqueos | Por definir |
| US-18e incidentes | Tasa por cada 100 usos, secciones y preguntas | Por definir |
| US-18f proyección | Demanda comprometida; pronóstico con 12 meses de datos reales | Por definir |

## Conceptos base

| Concepto | Definición |
|---|---|
| Ticket | Un `SolicitudBloque`: un bloque de una solicitud. El check-out es por ticket. |
| Horas de un ticket | `bloque.termino − bloque.inicio`, en horas. Unidad de los indicadores de uso (ADR-18-03). |
| Franja de un ticket | Día de la semana de `solicitud.fecha`, con `bloque.inicio` y `bloque.termino`. Se deriva al consultar: un bloque no se edita en el lugar. |
| Ticket terminado | Su `fecha` + `termino`, en hora de Chile, ya pasó. |
| Horas ofrecidas | Para cada fecha, las franjas de los bloques vigentes (`vigente_desde ≤ fecha < vigente_hasta`; los de una sola semana, solo en su `fecha`) menos los `Bloqueo` que la cubren y no se levantaron antes de ella (ADR-18-01). |
| Grilla | Día de la semana × hora. Las filas cubren la jornada mínima (`JORNADA_MINIMA`, hoy de 08:00 a 19:00) y toda hora con oferta o demanda en el período; las columnas, de lunes a viernes y todo otro día con oferta o demanda. Cada ticket y cada franja ofrecida aporta a una celda los minutos en que se superponen, divididos por 60 (ADR-18-04). |
| Celda con poca oferta | Ofrecida en menos fechas que el menor entre 5 y las fechas de su día de la semana con alguna oferta en el período. Se muestra atenuada y no entra en las franjas de mayor y menor demanda (ADR-18-04). |
| Fecha de reserva | `solicitud.fecha`. Filtra el período de casi todos los indicadores (ADR-18-12). |
| Fecha de creación | `solicitud.creado_en`, en fecha de Chile. Filtra los indicadores del validador. |
| Área | `solicitud.area`, la unidad académica por la que se pidió. |
| Rechazo por conflicto | Rechazada con `asignada_a` no nulo: perdió el bloque frente a otra solicitud (ADR-18-06). |
| Incidente | Cada pregunta del check-out respondida «No»: una fila de `uso.services.incidentes()`. |
| Uso | Ticket con check-out `asistio=True`. |
| Hoy, ahora | En America/Santiago. |

## Estados excluyentes

Cada solicitud cae en exactamente un estado. Se evalúan en este orden y vale el
primero que se cumple (ADR-18-10).

| Estado | Condición | Grupo de AC3 |
|---|---|---|
| Pendiente | `estado_validacion = PENDIENTE` | Sin resolver |
| Retirada | `RETIRADA` | Sin resolver |
| Rechazada por conflicto | `RECHAZADA` y `asignada_a` no nulo | Rechazadas |
| Rechazada | `RECHAZADA` | Rechazadas |
| Cancelada por la administración | `CANCELADA` y `cancelada_en` nulo (la canceló `liberar`) | Canceladas |
| Cancelada tarde | `CANCELADA` y `cancelada_en` desde el lunes de su semana | Inasistencias |
| Cancelada a tiempo | `CANCELADA` | Canceladas |
| No confirmada | Confirmación `NO_HABILITADA` o `PENDIENTE` y `fecha ≤ hoy` | Inasistencias |
| Por venir | Aceptada sin cancelar y con algún ticket no terminado | Aprobadas |
| No asistió | `CONFIRMADA` y algún ticket con `asistio=False` | Inasistencias |
| Usada | `CONFIRMADA` y todos sus tickets con check-out `asistio=True` | Aprobadas |
| Confirmada sin registro | `CONFIRMADA`, el resto | Aprobadas |

Al cancelar, la confirmación se sobrescribe: no se sabe si una cancelada había
confirmado antes.

## US-18 núcleo

| Indicador | Fórmula | Fecha | Filtro por área | AC, ADR |
|---|---|---|---|---|
| Ocupación usada (principal) | Horas de usos / horas ofrecidas | Reserva | El numerador es solo del área; el denominador es toda la oferta | AC1, 18-08 |
| Ocupación asignada | Horas de tickets aceptados sin cancelar / horas ofrecidas | Reserva | Igual | AC1, 18-08 |
| Ocupación confirmada | Horas de tickets confirmados / horas ofrecidas | Reserva | Igual | AC1, 18-08 |
| Ranking: horas solicitadas | Horas de todos los tickets, en cualquier estado | Reserva | No se filtra | AC2, 18-09 |
| Ranking: horas aprobadas | Horas de tickets de solicitudes aceptadas | Reserva | No se filtra | AC2, 18-09 |
| Ranking: horas usadas | Horas de usos | Reserva | No se filtra | AC2, 18-09 |
| Ranking: tasa de aprobación | Aceptadas / (aceptadas + rechazadas), en solicitudes, con su n | Reserva | No se filtra | AC2, 18-09 |
| Distribución por estado | Solicitudes por estado excluyente, agrupadas en los cinco grupos | Reserva | Sí | AC3, 18-10 |
| Presión de demanda | Por celda: horas solicitadas / horas ofrecidas. Puede superar 1. Una celda sin oferta no tiene valor | Reserva | Sí (numerador) | AC4, 18-11 |
| Franjas de mayor y menor demanda | Las tres celdas con oferta de mayor y de menor presión | Reserva | Sí | AC4, 18-11 |

### Cabecera (AC5, AC6, ADR-18-12, ADR-18-13)

| Dato | Definición |
|---|---|
| Período | Rango de fechas de reserva elegido; por defecto, el mes en curso. |
| Hora del cálculo | Cuándo se calcularon los indicadores. |
| Último check-out | El `registrado_en` más reciente. |
| Cobertura del check-out | Tickets confirmados y terminados con check-out / tickets confirmados y terminados del período. |

## US-18b compromiso y uso

| Indicador | Fórmula | Fecha | Área |
|---|---|---|---|
| Embudo | Horas de tickets: creadas → aceptadas → confirmadas → usadas. Las pérdidas de cada paso van por estado excluyente | Reserva | Sí |
| Capacidad desperdiciada | Horas de no confirmadas + canceladas tarde + no asistió. Las confirmadas sin registro van aparte | Reserva | Sí |
| Tasa de confirmación | Confirmadas / (confirmadas + no confirmadas), con `fecha ≤ hoy` | Reserva | Sí |
| Tasa de no asistió | Tickets con `asistio=False` / tickets con check-out (ADR-18-02) | Reserva | Sí |
| Mapa de asignación | Por celda: horas aceptadas sin cancelar / horas ofrecidas | Reserva | Sí |
| Comparación con el período anterior | Mismo indicador en el período anterior de igual duración. En el período en curso, solo con los días ya transcurridos. Tasas en puntos porcentuales; cantidades en diferencia absoluta y relativa. Sin comparación si alguno de los dos períodos tiene n < 5 | — | — |

## US-18c tendencias

| Indicador | Fórmula | Fecha | Área |
|---|---|---|---|
| Series de demanda y uso | Horas solicitadas y horas de uso por semana o por mes, con los hitos académicos anotados | Reserva | Sí |
| Tasa de conflicto | Pares (bloque, fecha) con 2 o más solicitudes no retiradas de solicitantes distintos / pares con al menos una solicitud | Reserva | Pares en que participa el área |
| Anticipación del envío | `fecha − creado_en`, en días: mediana y rango intercuartílico | Reserva | Sí |
| Anticipación de la cancelación | Inicio del primer bloque − `cancelada_en`, en horas: mediana y rango intercuartílico. Solo cuentan las cancelaciones del solicitante | Reserva | Sí |

## US-18d operación del validador

| Indicador | Fórmula | Fecha | Área |
|---|---|---|---|
| Tiempo de respuesta | `resuelta_en − creado_en`, mediana, en solicitudes resueltas sin `asignada_a`. Incluye los rechazos por corte de horario (ADR-18-06) | Creación | Sí |
| Cola | Pendientes ahora, con su antigüedad (`ahora − creado_en`) | — | Sí |
| Pendientes vencidas | Pendientes con `fecha ≤ hoy`: ya no se pueden aprobar | Reserva | Sí |
| Demanda disputada sin sala | Horas en conflicto perdidas / (horas en conflicto perdidas + ganadas). Una hora en conflicto es un ticket de una rechazada por conflicto cuyo bloque y fecha coinciden con los de su `asignada_a` | Reserva | Sí |
| Horas perdidas por arrastre | Horas de tickets de rechazadas por conflicto que no chocaban con su `asignada_a` | Reserva | Sí |
| Capacidad perdida por bloqueos | Horas de la jornada vigente cubiertas por bloqueos efectivos, por motivo | Reserva | No: no es de un área |

## US-18e incidentes

| Indicador | Fórmula | Fecha | Área |
|---|---|---|---|
| Tasa de incidentes | 100 × incidentes / usos, por mes | Reserva | Sí |
| Ranking de secciones y preguntas | Incidentes agrupados por `respuesta.seccion` y `respuesta.texto` de cada `FotoIntegridad` | Reserva | Sí |

## US-18f proyección

| Indicador | Fórmula | Fecha | Área |
|---|---|---|---|
| Demanda comprometida | Por semana, desde hoy hasta el límite de la ventana de reserva: horas pendientes y horas aceptadas sin cancelar, sobre las horas ofrecidas | Reserva | Sí |
| Pronóstico | Pospuesto hasta tener 12 meses de datos reales (ADR-18-05) | — | — |

## Reglas comunes

- Cada porcentaje se muestra con su n. Con n < 5, la tasa se atenúa.
- Fechas y horas en America/Santiago.
- Los indicadores usan las funciones del dominio (`incidentes()`, `oferta()`, la clasificación en estados) y no repiten sus reglas.
