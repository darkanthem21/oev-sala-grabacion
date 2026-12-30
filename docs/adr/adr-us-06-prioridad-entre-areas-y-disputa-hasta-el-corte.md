# Decisiones de US-06: Prioridad entre áreas y disputa hasta el corte

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-06. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md` |
| Fecha | 2026-12-29 |
| Decisiones generales que también la afectan | ADR-G-11 (qué es la prioridad de una solicitud), ADR-G-13 (comportamiento en el navegador), ADR-G-22 (división en US-06a, US-06b y US-06c), ADR-G-38 (defectos que CI omite) |
| Decisiones de otras historias que también la afectan | ADR-05-05 (quién edita la prioridad y su escala de 1 a 99) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-06-01 | Quién explica que el bloque se asignó a otra solicitud | Interpretación | Propuesto |
| ADR-06-02 | Si Mis solicitudes nombra a quienes piden el mismo bloque | Conflicto | Propuesto |

---

## ADR-06-01. Quién explica que el bloque se asignó a otra solicitud

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-06 AC7 ("las demás se rechazan con un motivo que explica que el bloque se asignó a otra solicitud"). US-07 AC4 pide que el validador escriba un motivo de al menos 10 caracteres y no dice qué debe contener |
| Casos afectados | US-06 AC7-002 (hoy falla) |

**Contexto.** Al aprobar una solicitud en disputa, el validador escribe un solo motivo y las demás se rechazan con ese texto. Nada le pide que explique la asignación: con `"Decisión de la jefatura."`, el rechazo se guarda igual.

El sistema ya sabe qué solicitud ganó, porque la guarda en `asignada_a`, pero lo dice solo en un lugar:

- El correo del rechazo agrega "Uno o más de esos bloques se asignaron a otra solicitud.".
- Mis solicitudes muestra solo lo que escribió el validador (`_tabla_historial.html`). Es así desde `124ae67` (PR #28), el primer commit con rechazo en el que se puede medir el caso.

AC7-002 supone que la explicación no depende del validador, y por eso falla (su Observación QA, Media). Viene de escribir los casos de US-06.

**Opciones.**

1. **La agrega el sistema, en el correo y en Mis solicitudes.** La fila muestra la frase del correo junto al motivo del validador, sin nombrar a la otra persona. Se escribe en AC7. AC7-002 no cambia.
2. **Basta con el correo.** Se escribe en AC7, y AC7-002 deja de mirar Mis solicitudes. Quien no lee el correo no sabe por qué perdió el bloque.
3. **La escribe el validador.** El panel se lo recuerda, pero no puede comprobar qué dice el texto. AC7-002 se reescribe, y US-07 AC4 tiene que decir qué contiene el motivo.

**Propuesta.** Opción 1: el sistema ya tiene el dato, y así la explicación llega siempre y es la misma en los dos lugares.

**Decisión.** Pendiente. Mientras tanto, AC7-002 se vigila en producción (ADR-G-38).

**Historial.**

- **2026-12-29. Propuesto.**
- **2026-12-29. Actualización.** El contexto decía «desde `9cf198f` (PR #86)». El caso falla con la misma aserción en los 70 commits medidos desde `124ae67` (auditoría de US-06 en `485e6c5`).

---

## ADR-06-02. Si Mis solicitudes nombra a quienes piden el mismo bloque

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-06 AC8 ("cada bloque en disputa muestra quién más lo pidió (nombre y área), en qué orden quedan según la prioridad y desde cuándo se puede resolver") |
| Casos afectados | US-06 AC8-001, AC8-002, AC8-003 y AC8-005 (pendientes de implementación) |

**Contexto.** El criterio pide nombrar a las otras personas, y la historia lo justifica: saber «con quién» es la disputa para «coordinarme con un colega». El sistema hace lo contrario a propósito desde `9cf198f` (PR #86). La fila avisa que hay más de una solicitud y muestra el plazo, pero no dice quién más pide el bloque. Lo dicen un comentario de `_tabla_historial.html` y `docs/diagramas.md`, que lo atribuye a AC9. También lo decía el manual (`docs/uso.md`, «sin nombrarla») hasta que `96ef782` lo redujo a un índice de los manuales por rol, que no lo mencionan. AC9 pide que el orden se presente como una referencia; no pide ocultar los nombres.

No hay registro de por qué se eligió no nombrarlas. Con el sistema actual, el solicitante sabe que compite, pero no con quién ni en qué lugar está.

El criterio tampoco dice cómo se ordenan dos áreas con la misma prioridad en esta vista. AC8-003 supone que por hora de envío, como en AC4.

**Opciones.**

1. **Se nombran, como pide AC8.** Cada bloque en disputa muestra nombre, área y orden, y nada más de la otra solicitud (AC8-005). En un empate se ordena por hora de envío, como en AC4. Hay que cambiar la pantalla, el manual y `docs/diagramas.md`. Los casos no cambian.
2. **No se nombran.** Se reescribe AC8, y también la historia, que habla de coordinarse con un colega. AC8-001, AC8-002 y AC8-003 se retiran, y AC8-005 comprueba que no aparece ningún nombre.
3. **Se muestran el área y el orden, sin el nombre.** El solicitante puede anticipar el resultado sin saber quién compite. Se reescribe AC8, y los cuatro casos buscan el área en lugar del nombre.

**Propuesta.** Opción 1: es lo que dice el criterio, y sin los nombres no se cumple el propósito de la historia. Si el motivo para ocultarlos es la privacidad, la opción 3 conserva el orden.

**Decisión.** Pendiente. Mientras tanto, los cuatro casos siguen pendientes de implementación.

**Historial.**

- **2026-12-29. Propuesto.**
- **2026-12-29. Actualización.** Se corrige la cita a `docs/uso.md` (auditoría de US-06 en `485e6c5`).
