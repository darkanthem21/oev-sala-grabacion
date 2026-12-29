# Indicadores de US-18: glosario

Dashboard de uso de la sala de grabación, visible solo para el administrador.
Indicadores aprobados por el cliente el 28 de diciembre de 2026. Las decisiones
de diseño e interpretación están en `docs/adr/US-18.md`; cada indicador cita su
ADR.

## Historias

US-18 era una épica (AC8). Con la lista aprobada se divide así. Cada historia
derivada llena una sección del dashboard (ADR-18-14):

| Historia | Secciones | Contenido | Criterios |
|---|---|---|---|
| US-18 núcleo | Resumen, Demanda, Unidades | Cabecera y filtros, flujo de solicitudes, ocupación, mapa de presión de demanda, tabla de Unidades, acceso | AC1 a AC7 |
| US-18b compromiso y uso | Compromiso y uso, Unidades, Resumen | Tasa de confirmación, tasa de no asistencia, capacidad desperdiciada, anticipación de la cancelación; columnas de confirmación y no asistencia en Unidades; comparación con el período anterior en el Resumen | Por definir |
| US-18c demanda | Demanda, Unidades | Tasa de conflicto, series semanales y mensuales, anticipación del envío; columna de solicitudes emitidas en Unidades | Por definir |
| US-18d asignación | Asignación | Tasa de aprobación, mapa de horas aprobadas, tiempo de respuesta, rechazos por conflicto y arrastre, cola, pendientes vencidas, capacidad perdida por bloqueos | Por definir |
| US-18e incidentes | Compromiso y uso | Incidentes por cada 100 usos, usos con incidente, desglose por sección y pregunta | Por definir |
| US-18f proyección | Demanda | Ocupación y demanda comprometidas; pronóstico con 12 meses de datos reales | Por definir |

## Vocabulario

Cada palabra tiene un solo sentido en todo el dashboard.

| Palabra | Sentido | No significa |
|---|---|---|
| Aprobada | Aceptada por el validador (`estado_validacion = ACEPTADA`), pase lo que pase después: confirmada, cancelada, usada o no | Que se haya usado ni que siga vigente |
| Asignada | Aprobada sin cancelar: tiene la sala reservada | — |
| Resuelta | Aprobada o rechazada, por cualquier causa. Las pendientes y las retiradas no están resueltas | — |
| Confirmada | Aprobada con confirmación `CONFIRMADA` | — |
| Uso | Ticket con check-out `asistio=True` | Una reserva confirmada sin check-out |
| Usada | Estado de una confirmada con todos sus tickets usados | — |
| Inasistencia | Check-out con `asistio=False`: la persona confirmó y no llegó (ADR-18-02) | La no confirmada ni la cancelada tarde, que el panel de Sanciones sí llama inasistencia |
| No asistió | Estado de una confirmada con algún ticket con `asistio=False` | — |
| Incidente | Cada pregunta del check-out respondida "No": una fila de `uso.services.incidentes()` | Un check-out con algún "No", que cuenta tantos incidentes como respuestas "No" |
| Unidad | El área académica por la que se pidió (`solicitud.area`) | — |

**Diferencia con Sanciones.** `Solicitud.objects.inasistencias()` y el panel de
Sanciones cuentan como inasistencia la no confirmada y la cancelada tarde, y no
cuentan `asistio=False`. Sus cifras no coinciden con las del dashboard
(ADR-18-02, ADR-18-10).

## Conceptos base

| Concepto | Definición |
|---|---|
| Ticket | Un `SolicitudBloque`: un bloque de una solicitud. El check-out es por ticket. |
| Horas de un ticket | `bloque.termino − bloque.inicio`, en horas. Unidad de los indicadores de volumen (ADR-18-03). |
| Franja de un ticket | Día de la semana de `solicitud.fecha`, con `bloque.inicio` y `bloque.termino`. Se deriva al consultar: un bloque no se edita en el lugar. |
| Ticket terminado | Su `fecha` + `termino`, en hora de Chile, ya pasó. |
| Plazo de confirmación vencido | `fecha ≤ hoy`: se podía confirmar hasta el día anterior (`confirmar_hasta`). |
| Horas ofrecidas | Para cada fecha, las franjas de los bloques vigentes (`vigente_desde ≤ fecha < vigente_hasta`; los de una sola semana, solo en su `fecha`) menos los `Bloqueo` que la cubren y no se levantaron antes de ella (ADR-18-01). |
| Grilla | Día de la semana × hora. Las filas cubren la jornada mínima (`JORNADA_MINIMA`, hoy de 08:00 a 19:00) y toda hora con oferta o demanda en el período; las columnas, de lunes a viernes y todo otro día con oferta o demanda. Cada ticket y cada franja ofrecida aporta a una celda los minutos en que se superponen, divididos por 60 (ADR-18-04). |
| Celda con poca oferta | Ofrecida en menos fechas que el menor entre 5 y las fechas de su día de la semana con alguna oferta en el período. Se muestra atenuada y no entra en las franjas de mayor y menor demanda (ADR-18-04). |
| Par bloque-fecha | Un bloque en una fecha de reserva. Es pedido si alguna solicitud no retirada tiene un ticket con él (ADR-18-15). |
| Fecha de reserva | `solicitud.fecha`. Filtra el período de casi todos los indicadores (ADR-18-12). |
| Fecha de creación | `solicitud.creado_en`, en fecha de Chile. Filtra el tiempo de respuesta. |
| Rechazo por conflicto | Rechazada con `asignada_a` no nulo: perdió el bloque frente a otra solicitud (ADR-18-06). |
| Hoy, ahora | En America/Santiago. |

## Estados excluyentes

Cada solicitud cae en exactamente un estado. Se evalúan en este orden y vale el
primero que se cumple. Cada estado pertenece a una etapa del flujo, donde
avanza, sale o sigue en curso (ADR-18-10).

| Estado | Condición | Etapa | En la etapa |
|---|---|---|---|
| Pendiente | `estado_validacion = PENDIENTE` | Solicitud | Sigue en curso |
| Retirada | `RETIRADA` | Solicitud | Sale |
| Rechazada por conflicto | `RECHAZADA` y `asignada_a` no nulo | Solicitud | Sale |
| Rechazada | `RECHAZADA` | Solicitud | Sale |
| Cancelada por la administración | `CANCELADA` y `cancelada_en` nulo (la canceló `liberar`) | Compromiso | Sale |
| Cancelada tarde | `CANCELADA` y `cancelada_en` desde el lunes de su semana | Compromiso | Sale |
| Cancelada a tiempo | `CANCELADA` | Compromiso | Sale |
| No confirmada | Confirmación `NO_HABILITADA` o `PENDIENTE` y `fecha ≤ hoy` | Compromiso | Sale |
| Por confirmar | Confirmación `NO_HABILITADA` o `PENDIENTE` y `fecha > hoy` | Compromiso | Sigue en curso |
| Por venir | `CONFIRMADA` y algún ticket no terminado | Uso | Sigue en curso |
| No asistió | `CONFIRMADA` y algún ticket con `asistio=False` | Uso | Sale |
| Usada | `CONFIRMADA` y todos sus tickets con check-out `asistio=True` | Uso | Avanza |
| Confirmada sin check-out aún | `CONFIRMADA`, el resto | Uso | Sigue en curso |

Al cancelar, la confirmación se sobrescribe: no se sabe si una cancelada había
confirmado antes. Por eso todas las cancelaciones salen en la etapa de
compromiso.

## Etapas del flujo

Se cuentan en solicitudes. En cada etapa, entran = avanzan + salen + siguen en
curso, y lo que avanza entra a la etapa siguiente (ADR-18-10).

| Etapa | Entran | Avanzan | Salen | Siguen en curso | Tasa de paso, con su n |
|---|---|---|---|---|---|
| Solicitud | Creadas: todas las del período | Aprobadas | Rechazada, rechazada por conflicto, retirada | Pendiente | Tasa de aprobación |
| Compromiso | Aprobadas | Confirmadas | No confirmada, cancelada a tiempo, cancelada tarde, cancelada por la administración | Por confirmar | Tasa de confirmación |
| Uso | Confirmadas | Usadas | No asistió | Por venir, confirmada sin check-out aún | 1 − tasa de no asistencia |

## Resumen

| Indicador | Fórmula | Fecha | Filtro por área | Historia | AC, ADR |
|---|---|---|---|---|---|
| Flujo de solicitudes | Las tres etapas, con sus entradas, avances, salidas por estado, lo que sigue en curso y la tasa de paso | Reserva | Sí | Núcleo | AC3, 18-10 |
| Ocupación usada (principal) | Horas de usos / horas ofrecidas | Reserva | El numerador es solo del área; el denominador es toda la oferta | Núcleo | AC1, 18-08 |
| Ocupación asignada | Horas de tickets asignados / horas ofrecidas | Reserva | Igual | Núcleo | AC1, 18-08 |
| Ocupación confirmada | Horas de tickets confirmados / horas ofrecidas | Reserva | Igual | Núcleo | AC1, 18-08 |
| Comparación con el período anterior | Creadas, las tres tasas de paso y la ocupación usada, frente al período anterior de igual duración (si el período son meses enteros, los mismos meses de antes). En el período en curso, los dos se cortan en los días ya transcurridos y la diferencia dice "a la fecha". Tasas en puntos porcentuales; creadas en diferencia absoluta y relativa. Sin comparación si alguno de los dos períodos tiene n < 5. En gris: subir o bajar no es bueno ni malo por sí solo | Reserva | Igual que el indicador | 18b | — |

## Demanda

| Indicador | Fórmula | Fecha | Filtro por área | Historia | AC, ADR |
|---|---|---|---|---|---|
| Presión de demanda | Por celda: horas solicitadas / horas ofrecidas. Puede superar 1. Una celda sin oferta no tiene valor | Reserva | Sí, en el numerador | Núcleo | AC4, 18-11 |
| Franjas de mayor y menor demanda | Las tres celdas con oferta de mayor y de menor presión | Reserva | Sí | Núcleo | AC4, 18-11 |
| Tasa de conflicto | Pares bloque-fecha pedidos por dos o más solicitudes / pares bloque-fecha pedidos. Sin retiradas | Reserva | Pares que pidió el área, en conflicto con cualquier área | 18c | 18-15 |
| Series de demanda y uso | Horas solicitadas y horas de uso por semana (de lunes a domingo) si el período dura menos de 92 días, y por mes si dura más. Sin hitos del calendario académico. Un tramo que el período corta o que no ha terminado se marca como incompleto | Reserva | Sí | 18c | — |
| Anticipación del envío | Distribución de `fecha − creado_en` (fecha de Chile), en días, en seis tramos (0 a 1, 2 a 3, 4 a 7, 8 a 14, 15 a 30, más de 30), con la mediana y su n. Una solicitud creada después de su fecha no puede ocurrir y queda fuera | Reserva | Sí | 18c | 18-20 |
| Ocupación y demanda comprometidas | Por semana, desde hoy hasta el límite de la ventana de reserva: horas asignadas y horas pendientes, sobre las horas ofrecidas | Reserva, desde hoy | Sí, en el numerador | 18f | 18-05 |
| Pronóstico | Pospuesto hasta tener 12 meses de datos reales, con un rango de incertidumbre | — | — | 18f | 18-05 |

## Asignación

| Indicador | Fórmula | Fecha | Filtro por área | Historia | AC, ADR |
|---|---|---|---|---|---|
| Tasa de aprobación | Aprobadas / resueltas, en solicitudes, con su n | Reserva | Sí | 18d | 18-09 |
| Mapa de horas aprobadas | Por celda: horas aprobadas / horas ofrecidas | Reserva | Sí, en el numerador | 18d | 18-11 |
| Tiempo de respuesta | Mediana de `resuelta_en − creado_en` en las resueltas, sin las rechazadas por conflicto, con su n. Incluye los rechazos por corte de horario | Creación | Sí | 18d | 18-06 |
| Rechazos por conflicto | Horas de tickets de rechazadas por conflicto cuyo bloque y fecha coinciden con los de su `asignada_a`, frente a las horas aprobadas de esos mismos pares | Reserva | Sí | 18d | 18-06 |
| Horas perdidas por arrastre | Horas de tickets de rechazadas por conflicto que no chocaban con su `asignada_a` | Reserva | Sí | 18d | 18-06 |
| Antigüedad de la cola | Pendientes ahora, con su antigüedad (`ahora − creado_en`) | — | Sí | 18d | — |
| Pendientes vencidas | Pendientes con `fecha ≤ hoy`: ya no se pueden aprobar | Reserva | Sí | 18d | — |
| Capacidad perdida por bloqueos | Horas de la jornada vigente cubiertas por bloqueos efectivos, por motivo | Reserva | No: no es de un área | 18d | 18-01 |

## Compromiso y uso

| Indicador | Fórmula | Fecha | Filtro por área | Historia | AC, ADR |
|---|---|---|---|---|---|
| Tasa de confirmación | Confirmadas / aprobadas con el plazo de confirmación vencido, sin las canceladas por la administración. Las canceladas a tiempo y tarde cuentan como no confirmadas. En solicitudes, con su n. Se muestra una sola vez, como tasa de paso del compromiso en el flujo | Reserva | Sí | 18b | 18-16 |
| Tasa de no asistencia | No asistió / (no asistió + usadas), en solicitudes, con su n. Se muestra como su complemento, la asistencia, tasa de paso del uso en el flujo | Reserva | Sí | 18b | 18-02 |
| Capacidad desperdiciada | Horas de no confirmadas + canceladas tarde + tickets con `asistio=False`, por causa y sobre las horas aprobadas sin las canceladas por la administración. Las horas de confirmada sin check-out aún no se cuentan y se nombran en el recuadro de la proporción: el desperdicio puede ser mayor | Reserva | Sí | 18b | 18-17 |
| Anticipación de la cancelación | Mediana del inicio del primer bloque − `cancelada_en`, con su n, en horas o en días desde las 48 h. Con su distribución en cuatro tramos: menos de 1 día, 1 a 3, 3 a 7 y 7 días o más. Sin las canceladas por la administración | Reserva | Sí | 18b | 18-20 |
| Incidentes por cada 100 usos | 100 × incidentes / usos, por mes, con su n | Reserva | Sí | 18e | 18-18 |
| Usos con incidente | Usos con al menos un incidente / usos, por mes, con su n | Reserva | Sí | 18e | 18-18 |
| Incidentes por sección y pregunta | Incidentes agrupados por `seccion` y `texto` de la respuesta guardada en el check-out, de mayor a menor | Reserva | Sí | 18e | 18-18 |

## Unidades

Una sola tabla, una fila por unidad. Todo en horas, también las tasas, que
llevan la unidad en el rótulo y en la cifra ("89 % de 28,5 h"); se atenúan con
menos de 5 solicitudes detrás (ADR-18-19).
Ordenable por cualquier columna con `?orden=`, conservando los filtros; por
defecto, por horas aprobadas (ADR-18-19).

| Columna | Etapa | Fórmula | Fecha | Filtro por área | Historia | AC, ADR |
|---|---|---|---|---|---|---|
| Horas solicitadas | Solicitud | Horas de todos los tickets, en cualquier estado | Reserva | No se filtra | Núcleo | AC2, 18-09 |
| Solicitudes | Solicitud | Solicitudes emitidas, en cualquier estado. Es la única columna que no es en horas: un conteo, sin "h" | Reserva | No se filtra | 18c | 18-19 |
| Horas aprobadas | Asignación | Horas de tickets de solicitudes aprobadas | Reserva | No se filtra | Núcleo | AC2, 18-09 |
| % h aprobadas | Asignación | Horas de las aprobadas / horas de las resueltas (aprobadas y rechazadas, también por conflicto) | Reserva | No se filtra | 18b | 18-09, 18-19 |
| % h confirmadas | Compromiso y uso | Horas de las confirmadas / horas de las solicitudes del denominador de la tasa de confirmación. Se muestra "89 % de 28,5 h" | Reserva | No se filtra | 18b | 18-16, 18-19 |
| Horas de uso | Compromiso y uso | Horas de usos | Reserva | No se filtra | Núcleo | AC2, 18-09 |
| % h no asistidas | Compromiso y uso | Horas de tickets con `asistio=False` / horas de tickets con check-out, en solicitudes confirmadas | Reserva | No se filtra | 18b | 18-02, 18-19 |

## Cabecera (AC5, AC6, ADR-18-12, ADR-18-13)

| Dato | Definición |
|---|---|
| Período | Rango de fechas de reserva elegido; por defecto, el mes en curso. |
| Hora del cálculo | Cuándo se calcularon los indicadores. |
| Último check-out | El `registrado_en` más reciente. |
| Cobertura del check-out | Tickets confirmados y terminados con check-out / tickets confirmados y terminados del período. |

## Reglas comunes

- Cada porcentaje se muestra con su n. Con n < 5, la tasa se atenúa.
- Fechas y horas en America/Santiago.
- Una sección sin indicadores no se muestra; un indicador sin datos muestra su
  estado vacío (ADR-18-14).
- Los indicadores usan las funciones del dominio (`incidentes()`, `oferta()`,
  la clasificación en estados) y no repiten sus reglas.
