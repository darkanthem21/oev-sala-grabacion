# Decisiones de US-17: Restringir bloques

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-17. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-17-restringir-bloques.md` |
| Fecha | 2026-12-24 |
| Decisiones generales que también la afectan | ADR-G-18 (reservas que un bloqueo deja sin sala), ADR-G-25 (los feriados en el plazo de confirmación), ADR-G-34 (jornada de las fechas pasadas), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-17-01 | Cómo ve el solicitante un bloque bloqueado | Conflicto | Propuesto |
| ADR-17-02 | Qué fecha se registra en un bloqueo | Interpretación | Aplicado |

---

## ADR-17-01. Cómo ve el solicitante un bloque bloqueado

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-17 AC2 ("Los bloques bloqueados deben aparecer distinguidos visualmente en el calendario de todos los roles"), AC7 (el motivo visible para el solicitante) |
| Casos afectados | US-17 AC2-003 (hoy falla) |

**Contexto.** Entre los bloques del día del solicitante, el bloqueado no aparece: con el bloque de 08:10 a 09:40 bloqueado, el día ofrece cinco tarjetas desde las 09:40, sin mencionar el bloqueo. El motivo se lee aparte, en la lista «La sala no estará disponible» del paso 1. Es a propósito: hasta `c6f6058`, `docs/uso.md` decía «Los que ya están reservados o bloqueados no aparecen», y el código parte de la disponibilidad, que excluye lo bloqueado. AC2 pide lo contrario para todos los roles, y AC2-003 falla (su Observación QA, Media). Viene de la auditoría de US-17 en `de79529`.

**Opciones.**

1. **Se muestra deshabilitado, con su motivo**, como la tarjeta de un bloque que la persona ya pidió. AC2 y AC2-003 quedan como están.
2. **Se oculta y el motivo se lee aparte.** Se reescribe AC2 para que el solicitante quede fuera, y AC2-003 comprueba que el bloque no aparece y que el motivo está en la lista. Requiere que esa lista muestre siempre los bloqueos del mes que se mira (Observación QA de AC7-001).

**Propuesta.** Opción 1: es la letra del criterio, ya hay un precedente de tarjeta deshabilitada y quien abre el día entiende por qué falta el horario.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Actualización.** `96ef782` redujo `docs/uso.md` a un índice de los manuales por rol, y ninguno dice si el solicitante ve los bloques bloqueados: ya no hay un manual que corregir con la opción 1. AC2-003 sigue fallando en `485e6c5`.

---

## ADR-17-02. Qué fecha se registra en un bloqueo

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-17 AC6 ("Cada bloqueo y cada levantamiento debe registrarse con el administrador, la fecha y el motivo") |
| Casos afectados | US-17 AC6-001 |

**Contexto.** AC6 no dice si «la fecha» es el día en que el administrador hizo el bloqueo o el levantamiento, o las fechas que quedan bloqueadas. AC6-001 supone que es la del registro, y así está implementado: el registro muestra además el período bloqueado. Viene de la auditoría de US-17 en `de79529`.

**Opciones.**

1. **Es la fecha del registro.** Se escribe en AC6. AC6-001 queda como está.
2. **Son las fechas bloqueadas.** Se reescribe AC6, y AC6-001 comprueba solo el período.

**Propuesta.** Opción 1: es lo implementado, y en un registro interesa saber cuándo se hizo cada cambio.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. Es la fecha del registro.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Escribirlo en US-17 AC6.
- **2026-12-29. Aplicado.** US-17 AC6 lo dice. AC6-001 no cambia.
