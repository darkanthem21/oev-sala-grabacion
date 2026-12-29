# Decisiones de US-03: Notificación para confirmar la reserva solicitada

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-03. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-03-notificacion-para-confirmar-la-reserva.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-09 (plazo configurable), ADR-G-12 (concurrencia), ADR-G-14 (textos sin implementar), ADR-G-25 (feriados en el plazo), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-03-01 | Hora de la tarea y avisos que caen en fin de semana | Interpretación | Aceptado |
| ADR-03-02 | Botones del mensaje y confirmación en dos pasos | Interpretación | Aceptado |
| ADR-03-03 | Aviso de la cancelación a quien aprobó la reserva | Criterio abierto | Propuesto |
| ADR-03-04 | Desde cuándo aparece la alerta en la plataforma y qué dice | Interpretación | Aplicado |

---

## ADR-03-01. Hora de la tarea y avisos que caen en fin de semana

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-03 AC1 ("identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días") |
| Casos afectados | US-03 AC1-001, AC1-002 y AC1-006 (hoy fallan), AC1-004 (pasa); US-04 AC1-005 (hoy falla) |

**Contexto.** La tarea `recordar_confirmaciones` corre cada hora en el contenedor de tareas y una marca impide avisar dos veces la misma reserva (AC1-004). Los casos cuentan "a dos días" como días corridos. Con días corridos, el aviso de una reserva del lunes cae el sábado, y el de una del martes, el domingo.

**Decisiones necesarias.**

1. **Frecuencia:** si basta correr la tarea cada hora (el primer aviso sale en la primera hora del día) o debe correr a una hora fija, por ejemplo a las 08:00.
2. **Fin de semana:** si "a dos días" son días corridos (aviso en fin de semana) o hábiles (la reserva del lunes se avisa el jueves anterior).

**Propuesta de QA.** Correr cada hora pero enviar desde una hora fija (para no mandar correos de madrugada) y contar días hábiles, porque la sala solo funciona de lunes a viernes. Los dos cambios afectan los oráculos de AC1-001 y AC1-002. Al aplicarla, actualizar `docs/casos-de-uso.md` (CU-05): su "Estado" no menciona los fallos de AC1 y sus "Comentarios" dicen que correr la tarea cada hora cumple, sin la regla de la hora fija.

**Decisión.** Propuesta de QA - Aceptada.

> `docs/casos-de-uso.md` y su ficha CU-05 ya no existen. ADR-G-22 las reemplazó por US-03a en `docs/tests/casos-de-uso.md`, que cita los criterios y no los repite: ese punto de la propuesta no tiene nada pendiente.

**Falta para pasar a Aplicado (2026-12-29).** US-03 AC1 tiene las dos reglas desde `a92d655`. Falta el código: la tarea cuenta días corridos y envía a cualquier hora. Si un feriado cuenta como día hábil lo decide ADR-G-25. La alerta de la plataforma usa el mismo plazo y cambia a la vez (ADR-03-04).

---

## ADR-03-02. Botones del mensaje y confirmación en dos pasos

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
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

**Propuesta de QA.** Opción 1, y confirmar que Mis solicitudes con el aviso es la "página de éxito". Al aplicarla, actualizar `docs/uso.md` («El recordatorio»), que habla de "dos enlaces" y no de botones.

**Decisión.** Propuesta de QA - Aceptada.

**Falta para pasar a Aplicado (2026-12-29).** US-03 AC3 y AC4 tienen la decisión desde `a92d655`, y el segundo clic y la página de éxito ya funcionan así. Falta el correo HTML con los dos botones: US-03 AC3-002 falla. Al corregirlo hay que actualizar `docs/uso.md`, que sigue hablando de «dos enlaces».

---

## ADR-03-03. Aviso de la cancelación a quien aprobó la reserva

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-03 AC4 ("Flujo análogo si se da clic en «Cancelar reserva»") |
| Casos afectados | US-03 AC4-002 |

**Contexto.** Cuando el solicitante cancela una reserva, el sistema le avisa por correo a quien la aprobó, que puede ser un validador o un administrador, y la página de éxito dice que «la Oficina ya está avisada». El caso AC4-002 lo exige («El validador que la aprobó recibe un correo»), pero ningún criterio de US-03 lo pide: AC4 solo habla del estado de la reserva y de la página de éxito. Tampoco dice a quién va el aviso si quien aprobó ya no tiene el rol o la cuenta está desactivada. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22 (ADR-G-24).

**Opciones.**

1. **Forma parte de US-03.** Se agrega a AC4 que, al cancelar, quien aprobó la reserva recibe un aviso por correo, y se define a quién va si ya no puede recibirlo. AC4-002 queda como está. El diagrama de US-03b vuelve a mostrar al Validador y al Servidor de correo.
2. **No forma parte.** Se quita el aviso del oráculo de AC4-002 y el texto «la Oficina ya está avisada» de la página de éxito.

**Propuesta de QA.** Opción 1: el aviso le dice a la Oficina que el bloque quedó libre, y otra solicitud puede aprovecharlo.

**Decisión.** Pendiente. Mientras tanto, el diagrama de US-03b no dibuja el aviso: lo nombra en una nota que apunta a este ADR.

---

## ADR-03-04. Desde cuándo aparece la alerta en la plataforma y qué dice

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-03 AC2 («enviar la notificación por correo electrónico […] y también como una alerta dentro de la plataforma web») |
| Casos afectados | US-03 AC2-002, AC2-003 y AC2-004 |

**Contexto.** Dos cambios de `main` hicieron fallar los tres casos:

- **Cuándo aparece.** Hasta `06f7858` (PR #82, 2026-12-26) la alerta salía recién cuando la tarea enviaba el recordatorio. Ahora sale cuando la reserva entra al plazo de confirmación, aunque el correo falle o la tarea esté detenida. AC2-002 exigía que antes del recordatorio no hubiera alerta.
- **Qué dice.** Desde `1683119` (PR #74, 2026-12-21), con una sola reserva la alerta incluye su fecha («Tienes 1 reserva por confirmar, el miércoles 06/01.») y su enlace es «Confirmar asistencia», directo a esa reserva. Con varias, no cambia.

**Opciones.**

1. **La alerta depende del plazo.** Los casos se ajustan a los dos cambios.
2. **La alerta depende del recordatorio.** Se revierte `06f7858`. Si el correo falla, el solicitante no se entera por ninguna vía y su reserva termina como inasistencia.

**Propuesta de QA.** Opción 1: AC2 pide los dos avisos y no dice que uno dependa del otro.

**Decisión.** Opción 1 - Aceptada (2026-12-29), a pedido de QA. AC2-002 comprueba que la alerta está antes y después del recordatorio, y suma a un solicitante con su reserva fuera del plazo, que no debe verla.

**Novedad (2026-12-29).** Los diagramas de casos de uso y la tabla de relaciones de `docs/tests/casos-de-uso.md` seguían la opción 2: la alerta salía del recordatorio y US-03a era precondición de US-03b. Ahora siguen esta decisión: la alerta está en US-03b y las dos partes quedan unidas solo por los botones del correo (ADR-G-22).

**Pendiente en otro ADR.** La alerta cuenta el plazo en días corridos, igual que la tarea. Al corregirlo a días hábiles (ADR-03-01) hay que cambiar los dos: `por_confirmar()` (`src/solicitudes/models.py`) y el recordatorio.
