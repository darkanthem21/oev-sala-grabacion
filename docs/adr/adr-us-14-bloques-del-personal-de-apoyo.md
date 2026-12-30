# Decisiones de US-14: Vista de bloques de horarios asignados al personal de apoyo

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-14. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-14-bloques-del-personal-de-apoyo.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-13 (navegador), ADR-G-20 (pendientes para el administrador), ADR-G-38 (defectos que CI omite), ADR-P-01 («unidad» en la interfaz), ADR-P-02 (check-out completado) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-14-01 | Asignación de los bloques al personal de apoyo | Conflicto | Aplicado |
| ADR-14-02 | Días que se pueden consultar y estados que se muestran | Interpretación | Aceptado en parte |
| ADR-14-04 | Reserva no confirmada durante su propio día | Interpretación | Aplicado |

---

## ADR-14-01. Asignación de los bloques al personal de apoyo

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-14 AC7 ("¿Los bloques se asignan a una persona de apoyo en específico o todos ven todos los bloques del día? Pendiente. NO ESTÁ EN EL MODELO DE DATOS"), US-14 AC1 ("los bloques asignados al personal de apoyo") |
| Casos afectados | US-14 AC7-001; AC1-001 a AC1-003 habrían cambiado con la opción 2 |

**Contexto.** La historia dice "la lista de bloques que me corresponde", pero el modelo no tiene a quién asignar un bloque. AC7-001 prueba el supuesto vigente: todas las cuentas de apoyo ven todos los bloques del día.

**Opciones.**

1. **Todos ven todos.** Se cierra AC7 con esa regla y se reescribe AC1 sin "asignados".
2. **Asignación por persona.** Requiere un campo nuevo (quién atiende cada reserva o cada día) y una pantalla para asignar. Se rediseñan AC1 y AC7 y se agregan casos de asignación y de bloques sin asignar.

**Propuesta.** Opción 1 mientras el personal de apoyo sea pequeño y comparta los turnos; revisar si el cliente reporta bloques sin atender.

**Decisión.** Aceptada (2026-12-18): opción 1. Todas las cuentas de apoyo ven todos los bloques del día.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-14 AC7 es una regla y no una pregunta, y AC1 ya no habla de bloques asignados. US-14 AC7-001 pasa. Sigue en pie la condición de la propuesta: revisar la regla si el cliente reporta bloques sin atender.

---

## ADR-14-02. Días que se pueden consultar y estados que se muestran

| Campo | Valor |
| --- | --- |
| Estado | Aceptado en parte |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-14 AC3 ("al menos los próximos", reescrito con esta decisión: "Se pueden consultar días futuros y pasados sin límite"), AC4, AC5 ("desaparecer de la lista o marcarse como cancelado") |
| Casos afectados | US-14 AC3-001 a AC3-004 (AC3-003 hoy falla), AC4-001, AC5-001, AC5-003 (cancelada por un bloqueo) |

**Contexto.** Tres interpretaciones de los casos:

| Interpretación | Caso |
| --- | --- |
| Se pueden consultar días futuros y también pasados (con su estado de check-out), sin límite | AC3-001, AC3-004 |
| La reserva cancelada se muestra tachada y marcada «Cancelada», en vez de desaparecer | AC5-001 |
| «Aprobada» agrupa la reserva aceptada con y sin confirmación pendiente | AC4-001 |

*Fechas extremas y formatos compactos (2026-12-20).* La primera decisión dejó la consulta de días sin límite. Con `fecha=9999-12-31` y `fecha=0001-01-01` la vista responde `500`, porque el enlace al día siguiente o al anterior se sale del calendario (Observación QA de AC3-003, Media). Además, la vista acepta formatos ISO compactos como fechas válidas: `20270104` y `2027-W01-1` se muestran como el 4 de enero de 2027. Hoy AC3-003 solo exige que no haya error interno. Viene de la auditoría de US-14 en `d9c19fc`; sigue igual en `de79529`.

La corrección depende de la opción que se elija, porque el día vecino se calcula al armar el contexto, fuera del `try` que atrapa las fechas inválidas: agregar `OverflowError` a ese `except` no corrige nada.

**Opciones.**

*Para las tres interpretaciones (2026-12-18):*

1. **Confirmar las tres.**
2. **Fijar un límite de días** hacia adelante y hacia atrás. AC3 sumaría un caso de valor límite.
3. **Hacer desaparecer las canceladas.** Cambia el oráculo de AC5-001.

*Para las fechas extremas (2026-12-20):*

4. **Mostrar ese día**, sin el enlace que se sale del calendario. Queda un borde en `bloqueos_por_fecha` (`src/agenda/models.py`): si un bloqueo de la sala llega hasta `9999-12-31`, su avance de un día también se sale del calendario.
5. **Tratarlas como una fecha inválida**: mostrar el día actual, como con `fecha=abc`. El cálculo de los dos días vecinos pasa dentro del `try`, que atrapa también `OverflowError`.

*Para los formatos compactos (2026-12-20):*

6. **Aceptarlos.**
7. **Aceptar solo `AAAA-MM-DD`** y tratar lo demás como una fecha inválida.

**Propuesta.** Opción 1; si se quiere un límite, que sea el mismo período pedible de las solicitudes.

Para las fechas, opción 4, que es coherente con "sin límite", y opción 7, porque la interfaz solo genera `AAAA-MM-DD`. AC3-003 agrega el oráculo de lo que se muestra en cada caso.

**Decisión.** Aceptada en parte:

- *Decidido (2026-12-18).* Opción 1: valen las tres interpretaciones, con la consulta de días sin límite.
- *Pendiente.* Qué se muestra en las fechas extremas (opción 4 o 5) y si se aceptan los formatos compactos (opción 6 o 7).

**Historial.**

- **2026-12-18. Propuesto.** Sobre las tres interpretaciones.
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA, la opción 1.
- **2026-12-20. Reabierto.** La auditoría de US-14 encuentra que «sin límite» no se cumple en las fechas extremas. Se abrió ADR-14-03 con las opciones 4 a 7.
- **2026-12-29. Falta para Aplicado.** US-14 AC3, AC4 y AC5 tienen las tres interpretaciones desde `c8f2537`. La consulta «sin límite» no se cumple en las fechas extremas: US-14 AC3-003 falla con un `500`, y falta decidir qué se muestra.
- **2026-12-29. Fusionado.** ADR-14-03, «Fechas extremas y formatos compactos en la consulta de días», continuaba esta decisión y se reúne aquí.

---

## ADR-14-04. Reserva no confirmada durante su propio día

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-14 AC5 (marca de las reservas que no se usan); el plazo de confirmación es de US-03 |
| Casos afectados | US-14 AC5-002 |

**Contexto.** La vista marca como «No confirmada» (tachada y sin check-out) una reserva aprobada que nadie confirmó desde las 00:00 de su propio día (`fecha <= hoy`), antes de que empiece o termine el bloque. La regla vale igual para la reserva aceptada sin confirmación habilitada (auditoría de US-14 en `de79529`). AC5-002 prueba solo una reserva de ayer. Viene de la auditoría de US-14 en `d9c19fc`.

**Opciones.**

1. **Desde las 00:00, como hoy.** El plazo de confirmación (US-03, ADR-G-09) ya venció antes del día de la reserva. AC5-002 agrega la variante del día en curso con el reloj fijado.
2. **Solo cuando termina el bloque.** Durante el día se muestra como aprobada y se ofrece el check-out. Lo de hoy pasa a ser un defecto de la vista.

**Propuesta.** Opción 1: ADR-G-05 ya cuenta la reserva no confirmada a tiempo como inasistencia, y el personal de apoyo debe saber desde temprano que no hay que esperarla.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. La reserva sin confirmar se marca desde las 00:00 de su día.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Agregar a US-14 AC5-002 la variante del día en curso, con el reloj fijado.
- **2026-12-29. Aplicado.** US-14 AC5 tiene la regla y AC5-002 prueba también la reserva de hoy, a las 00:00.
