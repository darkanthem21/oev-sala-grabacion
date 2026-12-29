# Decisiones de US-03: Notificación para confirmar la reserva solicitada

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-03. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-03-notificacion-para-confirmar-la-reserva.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-09 (plazo configurable), ADR-G-12 (concurrencia), ADR-G-14 (textos sin implementar), ADR-G-25 (plazo de confirmación: hora, fin de semana y feriados), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-03-02 | Botones del mensaje y confirmación en dos pasos | Interpretación | Aceptado |
| ADR-03-03 | Aviso de la cancelación a quien aprobó la reserva | Criterio abierto | Aceptado en parte |
| ADR-03-04 | Desde cuándo aparece la alerta en la plataforma y qué dice | Interpretación | Aplicado |

---

## ADR-03-02. Botones del mensaje y confirmación en dos pasos

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-03 AC3 ("Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción"), US-03 AC4 ("redirigirlo a una página de éxito") |
| Casos afectados | US-03 AC3-002 (hoy falla), AC4-001, AC4-003 |

**Contexto.** Tres puntos abiertos:

- **Formato del correo:** el recordatorio es de texto plano, con las dos direcciones pero sin botones ni las etiquetas «Confirmar asistencia» y «Cancelar reserva». AC3-002 falla por eso.
- **Segundo clic:** el enlace abre la reserva y la acción se confirma con un segundo clic, para que un antivirus o la vista previa del correo no confirmen ni cancelen solos (AC4-003). El criterio dice que el botón "gatilla la acción", lo que se puede leer como un solo clic.
- **Página de éxito:** es Mis solicitudes con un aviso de confirmación (AC4-001).

**Opciones.**

1. **Correo HTML con botones y segundo clic.** Se agrega la versión HTML del correo (manteniendo el texto plano) y se acepta el segundo clic como cumplimiento de AC3. AC3-002 pasa sin cambiar su oráculo.
2. **Correo HTML con botones de un solo clic.** Se quita la confirmación en la página; AC4-003 se invierte. Riesgo: confirmaciones o cancelaciones hechas por programas que abren los enlaces.
3. **Texto plano.** Se reescribe AC3 para aceptar enlaces en lugar de botones y se cambia el oráculo de AC3-002.

**Propuesta.** Opción 1, y confirmar que Mis solicitudes con el aviso es la "página de éxito". Al aplicarla, actualizar `docs/uso.md` («El recordatorio»), que habla de "dos enlaces" y no de botones.

**Decisión.** Aceptada (2026-12-18): opción 1, con Mis solicitudes y su aviso como página de éxito.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-03 AC3 y AC4 tienen la decisión desde `c8f2537`, y el segundo clic y la página de éxito ya funcionan así. Falta el correo HTML con los dos botones: US-03 AC3-002 falla. Al corregirlo hay que actualizar `docs/uso.md`, que sigue hablando de «dos enlaces».

---

## ADR-03-03. Aviso de la cancelación a quien aprobó la reserva

| Campo | Valor |
| --- | --- |
| Estado | Aceptado en parte |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-03 AC4 ("Flujo análogo si se da clic en «Cancelar reserva»") |
| Casos afectados | US-03 AC4-002 |

**Contexto.** Cuando el solicitante cancela una reserva, el sistema le avisa por correo a quien la aprobó, que puede ser un validador o un administrador, y la página de éxito dice que «la Oficina ya está avisada». El caso AC4-002 lo exige («El validador que la aprobó recibe un correo»), pero ningún criterio de US-03 lo pide: AC4 solo habla del estado de la reserva y de la página de éxito. Tampoco dice a quién va el aviso si quien aprobó ya no tiene el rol o la cuenta está desactivada. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22 (ADR-G-24).

**Opciones.**

1. **Forma parte de US-03.** Se agrega a AC4 que, al cancelar, quien aprobó la reserva recibe un aviso por correo, y se define a quién va si ya no puede recibirlo. AC4-002 queda como está. El diagrama de US-03b vuelve a mostrar al Validador y al Servidor de correo.
2. **No forma parte.** Se quita el aviso del oráculo de AC4-002 y el texto «la Oficina ya está avisada» de la página de éxito.

**Propuesta.** Opción 1: el aviso le dice a la Oficina que el bloque quedó libre, y otra solicitud puede aprovecharlo.

**Decisión.** Aceptada en parte:

- *Decidido (registrado el 2026-12-29, a pedido de QA).* Opción 1: el aviso por correo a quien aprobó la reserva es parte de US-03.
- *Pendiente.* A quién va el aviso si esa persona ya no tiene el rol o su cuenta está desactivada.

Hasta que se aplique, el diagrama de US-03b no dibuja el aviso: lo nombra en una nota que apunta a este ADR.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Aceptado en parte.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Decidir lo pendiente, escribir el aviso en US-03 AC4 y dibujarlo en el diagrama de US-03b.
- **2026-12-29. Actualización.** US-03 AC4 ya pide el aviso. Falta decidir lo pendiente y dibujarlo en el diagrama de US-03b.

---

## ADR-03-04. Desde cuándo aparece la alerta en la plataforma y qué dice

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-03 AC2 («enviar la notificación por correo electrónico […] y también como una alerta dentro de la plataforma web») |
| Casos afectados | US-03 AC2-002, AC2-003 y AC2-004 |

**Contexto.** Dos cambios de `main` hicieron fallar los tres casos:

- **Cuándo aparece.** Hasta `06f7858` (PR #82, 2026-12-26) la alerta salía recién cuando la tarea enviaba el recordatorio. Ahora sale cuando la reserva entra al plazo de confirmación, aunque el correo falle o la tarea esté detenida. AC2-002 exigía que antes del recordatorio no hubiera alerta.
- **Qué dice.** Desde `1683119` (PR #74, 2026-12-21), con una sola reserva la alerta incluye su fecha («Tienes 1 reserva por confirmar, el miércoles 06/01.») y su enlace es «Confirmar asistencia», directo a esa reserva. Con varias, no cambia.

**Opciones.**

1. **La alerta depende del plazo.** Los casos se ajustan a los dos cambios.
2. **La alerta depende del recordatorio.** Se revierte `06f7858`. Si el correo falla, el solicitante no se entera por ninguna vía y su reserva termina como inasistencia.

**Propuesta.** Opción 1: AC2 pide los dos avisos y no dice que uno dependa del otro.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1. AC2-002 comprueba que la alerta está antes y después del recordatorio, y suma a un solicitante con su reserva fuera del plazo, que no debe verla.

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
- **2026-12-29. Actualización.** Los diagramas de casos de uso y la tabla de relaciones de `docs/tests/casos-de-uso.md` seguían la opción 2: la alerta salía del recordatorio y US-03a era precondición de US-03b. Ahora siguen esta decisión: la alerta está en US-03b y las dos partes quedan unidas solo por los botones del correo (ADR-G-22).
- **2026-12-29. Actualización.** La alerta cuenta el plazo en días corridos, igual que la tarea. Al corregirlo a días hábiles (ADR-G-25) hay que cambiar los dos: `por_confirmar()` (`src/solicitudes/models.py`) y el recordatorio.
