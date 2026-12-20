# Decisiones de US-07: Panel de validación de solicitudes

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-07. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-07-panel-de-validacion.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-04 (marca de límites), ADR-G-06 (periodicidad de resolución), ADR-G-11 (prioridad), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-19 (registro de las resoluciones) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-07-01 | Largo mínimo del motivo de rechazo | Valor sin criterio | Aceptado |
| ADR-07-02 | Rechazo de solicitudes en competencia de varios bloques | Interpretación | Aceptado |
| ADR-07-03 | Solicitud pendiente que nadie resuelve | Interpretación | Aceptado |

---

## ADR-07-01. Largo mínimo del motivo de rechazo

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Valor sin criterio |
| Criterios | US-07 AC4 ("Rechazar debe exigir un motivo") |
| Casos afectados | US-07 AC4-002, AC4-005 |

**Contexto.** AC4 exige un motivo sin decir cuánto debe medir. El sistema pide al menos 10 caracteres y los casos verifican ese mínimo.

**Opciones.** Confirmar 10 caracteres, fijar otro mínimo o aceptar cualquier texto no vacío (AC4-002 deja de probar el largo).

**Propuesta de QA.** Confirmar 10 y escribirlo en AC4: evita motivos como "no" que no le dicen nada al solicitante.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-07-02. Rechazo de solicitudes en competencia de varios bloques

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-07 AC3 ("aprobar a lo más una solicitud por bloque y fecha") |
| Casos afectados | US-07 AC3-001, AC5-002 |

**Contexto.** Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan **enteras**, aunque pidan también otros bloques que quedaban libres. Las que no compiten no se tocan (AC3-001). El criterio solo exige que no haya dos aprobaciones del mismo bloque.

**Opciones.**

1. **Rechazo completo** (lo implementado). Simple; el solicitante vuelve a pedir los bloques libres.
2. **Rechazo parcial:** se quita solo el bloque en conflicto y la solicitud sigue pendiente con los demás. Cambia el modelo de solicitud y AC3-001.

**Propuesta de QA.** Opción 1: una solicitud describe una actividad y partirla puede dejar horarios que ya no le sirven al solicitante.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-07-03. Solicitud pendiente que nadie resuelve

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-07 AC6 ("Ninguna solicitud debe aprobarse sola") |
| Casos afectados | US-07 AC6-003, AC6-005 |

**Contexto.** AC6-003 verifica que una solicitud pendiente cuya fecha ya pasó no se aprueba sola. Hoy queda pendiente indefinidamente. La de un día anterior ya sale del panel por el filtro de fecha; la que sigue en la bandeja es la del mismo día.

**Opciones.**

1. **Sigue pendiente.** Se confirma el comportamiento actual.
2. **Vence sola** al pasar su fecha: pasa a un estado de vencida (o rechazada con un motivo automático), sale de la bandeja y se avisa al solicitante. AC6-003 cambia su oráculo y se agrega un caso para el aviso.

**Propuesta de QA.** Opción 2: una solicitud vencida ya no se puede atender y llena la bandeja.

**Decisión.** Propuesta de QA - Aceptada.
