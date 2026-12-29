# Decisiones de US-07: Panel de validación de solicitudes

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-07. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-07-panel-de-validacion.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-04 (marca de límites), ADR-G-06 (periodicidad de resolución), ADR-G-10 (puerta frente a roles), ADR-G-11 (prioridad), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-19 (registro de las resoluciones), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-07-01 | Largo mínimo del motivo de rechazo | Valor sin criterio | Aplicado |
| ADR-07-02 | Rechazo de solicitudes en competencia de varios bloques | Interpretación | Aplicado |
| ADR-07-03 | Solicitud pendiente que nadie resuelve | Interpretación | Aceptado |
| ADR-07-04 | Aviso al solicitante de una solicitud aprobada | Criterio abierto | Propuesto |
| ADR-07-05 | Qué se compara de los bloques que recibe el panel | Alcance de las pruebas | Aplicado |

---

## ADR-07-01. Largo mínimo del motivo de rechazo

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Criterios | US-07 AC4 ("Rechazar debe exigir un motivo") |
| Casos afectados | US-07 AC4-002, AC4-005 |

**Contexto.** AC4 exige un motivo sin decir cuánto debe medir. El sistema pide al menos 10 caracteres y los casos verifican ese mínimo.

**Opciones.** Confirmar 10 caracteres, fijar otro mínimo o aceptar cualquier texto no vacío (AC4-002 deja de probar el largo).

**Propuesta de QA.** Confirmar 10 y escribirlo en AC4: evita motivos como "no" que no le dicen nada al solicitante.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. US-07 AC4 pide al menos 10 caracteres desde `a92d655`. Los dos casos pasan.

---

## ADR-07-02. Rechazo de solicitudes en competencia de varios bloques

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-07 AC3 ("aprobar a lo más una solicitud por bloque y fecha") |
| Casos afectados | US-07 AC3-001, AC5-002 |

**Contexto.** Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan **enteras**, aunque pidan también otros bloques que quedaban libres. Las que no compiten no se tocan (AC3-001). El criterio solo exige que no haya dos aprobaciones del mismo bloque.

**Opciones.**

1. **Rechazo completo** (lo implementado). Simple; el solicitante vuelve a pedir los bloques libres.
2. **Rechazo parcial:** se quita solo el bloque en conflicto y la solicitud sigue pendiente con los demás. Cambia el modelo de solicitud y AC3-001.

**Propuesta de QA.** Opción 1: una solicitud describe una actividad y partirla puede dejar horarios que ya no le sirven al solicitante.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. Desde `a92d655`, US-07 AC3 dice que las solicitudes en competencia se rechazan enteras y que las demás no cambian. Los dos casos pasan.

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

**Falta para pasar a Aplicado (2026-12-29).** US-07 AC6 tiene el vencimiento desde `a92d655`. Falta el código: ninguna tarea vence las solicitudes ni avisa al solicitante, y US-07 AC6-003 y AC6-005 fallan.

---

## ADR-07-04. Aviso al solicitante de una solicitud aprobada

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-07 AC3 ("aprobar a lo más una solicitud por bloque y fecha"), AC4 ("ese motivo debe llegarle al solicitante") |
| Casos afectados | US-07 AC4-005 |

**Contexto.** Los criterios de US-07 piden avisar al solicitante cuando su solicitud se rechaza (AC4), cuando se rechaza por competencia al aprobar otra (AC4-005) y cuando vence sin resolverse (AC6). Ninguno pide avisarle cuando se aprueba. El caso AC4-005 sí lo exige: al aprobar una solicitud en competencia «salen exactamente tres correos, uno a cada solicitante», también al de la solicitud aprobada. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22 (ADR-G-24).

**Opciones.**

1. **Forma parte de US-07.** Se agrega a AC3 que el solicitante recibe un aviso por correo cuando su solicitud se aprueba, con un caso propio. AC4-005 queda como está. Los diagramas de US-07a y US-07b vuelven a dibujar el aviso desde «Aprobar una solicitud».
2. **No forma parte.** AC4-005 cuenta solo los correos de las solicitudes rechazadas.

**Propuesta de QA.** Opción 1: con la aprobación, el solicitante sabe que cuenta con la sala, y US-03 le pide confirmar después una reserva de la que no se le avisó.

**Decisión.** Pendiente. Mientras tanto, los diagramas de US-07a y US-07b no dibujan el aviso de la aprobación: lo nombran en una nota que apunta a este ADR.

---

## ADR-07-05. Qué se compara de los bloques que recibe el panel

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Criterios | US-07 AC1 (solicitudes pendientes con sus bloques) |
| Casos afectados | US-07 AC1-003 |

**Contexto.** El panel recibe los bloques como datos JSON. AC1-003 comparaba la descripción completa del bloque desactivado con `id`, `inicio` y `termino`. `9cf198f` (PR #86, US-06) le agregó `areas`, y el caso empezó a fallar aunque el horario seguía bien.

**Opciones.**

1. **Comparar solo lo que dice el guion**: que el bloque está y que su horario es `09:40 - 11:10`.
2. **Agregar `areas` a la comparación.** Fallaría de nuevo con el próximo dato que se sume.

**Propuesta de QA.** Opción 1.

**Decisión.** Opción 1 - Aceptada (2026-12-29), a pedido de QA. El guion no cambia.
