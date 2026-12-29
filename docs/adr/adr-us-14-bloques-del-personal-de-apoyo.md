# Decisiones de US-14: Vista de bloques de horarios asignados al personal de apoyo

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-14. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-14-bloques-del-personal-de-apoyo.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-13 (navegador), ADR-G-20 (pendientes para el administrador), ADR-G-36 («unidad» en la interfaz), ADR-G-37 (check-out completado), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-14-01 | Asignación de los bloques al personal de apoyo | Conflicto | Aplicado |
| ADR-14-02 | Días que se pueden consultar y estados que se muestran | Interpretación | Aceptado |
| ADR-14-03 | Fechas extremas y formatos compactos en la consulta de días | Criterio abierto | Propuesto |
| ADR-14-04 | Reserva no confirmada durante su propio día | Interpretación | Propuesto |

---

## ADR-14-01. Asignación de los bloques al personal de apoyo

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Criterios | US-14 AC7 ("¿Los bloques se asignan a una persona de apoyo en específico o todos ven todos los bloques del día? Pendiente. NO ESTÁ EN EL MODELO DE DATOS"), US-14 AC1 ("los bloques asignados al personal de apoyo") |
| Casos afectados | US-14 AC7-001; AC1-001 a AC1-003 habrían cambiado con la opción 2 |

**Contexto.** La historia dice "la lista de bloques que me corresponde", pero el modelo no tiene a quién asignar un bloque. AC7-001 prueba el supuesto vigente: todas las cuentas de apoyo ven todos los bloques del día.

**Opciones.**

1. **Todos ven todos.** Se cierra AC7 con esa regla y se reescribe AC1 sin "asignados".
2. **Asignación por persona.** Requiere un campo nuevo (quién atiende cada reserva o cada día) y una pantalla para asignar. Se rediseñan AC1 y AC7 y se agregan casos de asignación y de bloques sin asignar.

**Propuesta de QA.** Opción 1 mientras el personal de apoyo sea pequeño y comparta los turnos; revisar si el cliente reporta bloques sin atender.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. Desde `a92d655`, US-14 AC7 es una regla y no una pregunta, y AC1 ya no habla de bloques asignados. US-14 AC7-001 pasa. Sigue en pie la condición de la propuesta: revisar la regla si el cliente reporta bloques sin atender.

---

## ADR-14-02. Días que se pueden consultar y estados que se muestran

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-14 AC3 ("al menos los próximos"), AC4, AC5 ("desaparecer de la lista o marcarse como cancelado") |
| Casos afectados | US-14 AC3-001 a AC3-004 (AC3-003 hoy falla), AC4-001, AC5-001, AC5-003 (cancelada por un bloqueo) |

**Contexto.** Tres interpretaciones de los casos:

| Interpretación | Caso |
| --- | --- |
| Se pueden consultar días futuros y también pasados (con su estado de check-out), sin límite | AC3-001, AC3-004 |
| La reserva cancelada se muestra tachada y marcada «Cancelada», en vez de desaparecer | AC5-001 |
| «Aprobada» agrupa la reserva aceptada con y sin confirmación pendiente | AC4-001 |

**Opciones.** Confirmar las tres, o fijar un límite de días hacia adelante y hacia atrás (AC3 sumaría un caso de valor límite), o hacer desaparecer las canceladas (cambia el oráculo de AC5-001).

**Propuesta de QA.** Confirmar las tres; si se quiere un límite, que sea el mismo período pedible de las solicitudes.

**Decisión.** Propuesta de QA - Aceptada.

**Falta para pasar a Aplicado (2026-12-29).** US-14 AC3, AC4 y AC5 tienen las tres interpretaciones desde `a92d655`. La consulta «sin límite» no se cumple en las fechas extremas: US-14 AC3-003 falla con un `500`, y ADR-14-03 tiene que decidir qué se muestra.

---

## ADR-14-03. Fechas extremas y formatos compactos en la consulta de días

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-14 AC3 ("Se pueden consultar días futuros y pasados sin límite") |
| Casos afectados | US-14 AC3-003 (hoy falla) |

**Contexto.** ADR-14-02 dejó la consulta de días sin límite. Con `fecha=9999-12-31` y `fecha=0001-01-01` la vista responde `500`, porque el enlace al día siguiente o al anterior se sale del calendario (Observación QA de AC3-003, Media). Además, la vista acepta formatos ISO compactos como fechas válidas: `20270104` y `2027-W01-1` se muestran como el 4 de enero de 2027. Hoy AC3-003 solo exige que no haya error interno. Viene de la auditoría de US-14 en `d9c19fc`; sigue igual en `de79529`.

La corrección depende de la opción que se elija, porque el día vecino se calcula al armar el contexto, fuera del `try` que atrapa las fechas inválidas: agregar `OverflowError` a ese `except` no corrige nada.

**Opciones para las fechas extremas.**

1. **Mostrar ese día**, sin el enlace que se sale del calendario. Queda un borde en `bloqueos_por_fecha` (`src/agenda/models.py`): si un bloqueo de la sala llega hasta `9999-12-31`, su avance de un día también se sale del calendario.
2. **Tratarlas como una fecha inválida**: mostrar el día actual, como con `fecha=abc`. El cálculo de los dos días vecinos pasa dentro del `try`, que atrapa también `OverflowError`.

**Opciones para los formatos compactos.** (a) Aceptarlos; (b) aceptar solo `AAAA-MM-DD` y tratar lo demás como una fecha inválida.

**Propuesta de QA.** Opción 1, que es coherente con "sin límite", y formato (b), porque la interfaz solo genera `AAAA-MM-DD`. AC3-003 agrega el oráculo de lo que se muestra en cada caso.

**Decisión.** Pendiente.

---

## ADR-14-04. Reserva no confirmada durante su propio día

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Criterios | US-14 AC5 (marca de las reservas que no se usan); el plazo de confirmación es de US-03 |
| Casos afectados | US-14 AC5-002 |

**Contexto.** La vista marca como «No confirmada» (tachada y sin check-out) una reserva aprobada que nadie confirmó desde las 00:00 de su propio día (`fecha <= hoy`), antes de que empiece o termine el bloque. La regla vale igual para la reserva aceptada sin confirmación habilitada (auditoría de US-14 en `de79529`). AC5-002 prueba solo una reserva de ayer. Viene de la auditoría de US-14 en `d9c19fc`.

**Opciones.**

1. **Desde las 00:00, como hoy.** El plazo de confirmación (US-03, ADR-G-09) ya venció antes del día de la reserva. AC5-002 agrega la variante del día en curso con el reloj fijado.
2. **Solo cuando termina el bloque.** Durante el día se muestra como aprobada y se ofrece el check-out. Lo de hoy pasa a ser un defecto de la vista.

**Propuesta de QA.** Opción 1: ADR-G-05 ya cuenta la reserva no confirmada a tiempo como inasistencia, y el personal de apoyo debe saber desde temprano que no hay que esperarla.

**Decisión.** Pendiente.
