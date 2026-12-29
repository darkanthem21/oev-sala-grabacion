# Decisiones de US-07: Panel de validación de solicitudes

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-07. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-07-panel-de-validacion.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-04 (marca de límites), ADR-G-06 (periodicidad de resolución), ADR-G-10 (puerta frente a roles), ADR-G-11 (prioridad), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-19 (registro de las resoluciones), ADR-G-38 (defectos que CI omite), ADR-P-03 (datos de los bloques del panel), ADR-P-04 (fin de vigencia de un bloque) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-07-01 | Largo mínimo del motivo de rechazo | Valor sin criterio | Aplicado |
| ADR-07-02 | Rechazo de solicitudes en competencia de varios bloques | Interpretación | Aplicado |
| ADR-07-03 | Solicitud pendiente que nadie resuelve | Interpretación | Aceptado |
| ADR-07-04 | Aviso al solicitante de una solicitud aprobada | Criterio abierto | Aceptado |

---

## ADR-07-01. Largo mínimo del motivo de rechazo

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Propone | QA |
| Criterios | US-07 AC4 ("Rechazar debe exigir un motivo") |
| Casos afectados | US-07 AC4-002, AC4-005 |

**Contexto.** AC4 exige un motivo sin decir cuánto debe medir. El sistema pide al menos 10 caracteres y los casos verifican ese mínimo.

**Opciones.**

1. **Confirmar 10 caracteres.**
2. **Fijar otro mínimo.**
3. **Aceptar cualquier texto no vacío.** AC4-002 deja de probar el largo.

**Propuesta.** Opción 1, y escribirlo en AC4: evita motivos como "no" que no le dicen nada al solicitante.

**Decisión.** Aceptada (2026-12-18): opción 1.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** US-07 AC4 pide al menos 10 caracteres desde `c8f2537`. Los dos casos pasan.

---

## ADR-07-02. Rechazo de solicitudes en competencia de varios bloques

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-07 AC3 ("aprobar a lo más una solicitud por bloque y fecha") |
| Casos afectados | US-07 AC3-001, AC5-002 |

**Contexto.** Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan **enteras**, aunque pidan también otros bloques que quedaban libres. Las que no compiten no se tocan (AC3-001). El criterio solo exige que no haya dos aprobaciones del mismo bloque.

**Opciones.**

1. **Rechazo completo** (lo implementado). Simple; el solicitante vuelve a pedir los bloques libres.
2. **Rechazo parcial:** se quita solo el bloque en conflicto y la solicitud sigue pendiente con los demás. Cambia el modelo de solicitud y AC3-001.

**Propuesta.** Opción 1: una solicitud describe una actividad y partirla puede dejar horarios que ya no le sirven al solicitante.

**Decisión.** Aceptada (2026-12-18): opción 1. Las solicitudes en competencia se rechazan enteras.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-07 AC3 dice que las solicitudes en competencia se rechazan enteras y que las demás no cambian. Los dos casos pasan.

---

## ADR-07-03. Solicitud pendiente que nadie resuelve

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-07 AC6 ("Ninguna solicitud debe aprobarse sola") |
| Casos afectados | US-07 AC6-003, AC6-005 |

**Contexto.** AC6-003 verifica que una solicitud pendiente cuya fecha ya pasó no se aprueba sola. Hoy queda pendiente indefinidamente. La de un día anterior ya sale del panel por el filtro de fecha; la que sigue en la bandeja es la del mismo día.

**Opciones.**

1. **Sigue pendiente.** Se confirma el comportamiento actual.
2. **Vence sola** al pasar su fecha: pasa a un estado de vencida (o rechazada con un motivo automático), sale de la bandeja y se avisa al solicitante. AC6-003 cambia su oráculo y se agrega un caso para el aviso.

**Propuesta.** Opción 2: una solicitud vencida ya no se puede atender y llena la bandeja.

**Decisión.** Aceptada (2026-12-18): opción 2. La solicitud vence sola al pasar su fecha y se avisa al solicitante.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-07 AC6 tiene el vencimiento desde `c8f2537`. Falta el código: ninguna tarea vence las solicitudes ni avisa al solicitante, y US-07 AC6-003 y AC6-005 fallan.

---

## ADR-07-04. Aviso al solicitante de una solicitud aprobada

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-07 AC3 ("aprobar a lo más una solicitud por bloque y fecha"), AC4 ("ese motivo debe llegarle al solicitante") |
| Casos afectados | US-07 AC4-005, AC3-007 |

**Contexto.** Los criterios de US-07 piden avisar al solicitante cuando su solicitud se rechaza (AC4), cuando se rechaza por competencia al aprobar otra (AC4-005) y cuando vence sin resolverse (AC6). Ninguno pide avisarle cuando se aprueba. El caso AC4-005 sí lo exige: al aprobar una solicitud en competencia «salen exactamente tres correos, uno a cada solicitante», también al de la solicitud aprobada. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22 (ADR-G-24).

**Opciones.**

1. **Forma parte de US-07.** Se agrega a AC3 que el solicitante recibe un aviso por correo cuando su solicitud se aprueba, con un caso propio. AC4-005 queda como está. Los diagramas de US-07a y US-07b vuelven a dibujar el aviso desde «Aprobar una solicitud».
2. **No forma parte.** AC4-005 cuenta solo los correos de las solicitudes rechazadas.

**Propuesta.** Opción 1: con la aprobación, el solicitante sabe que cuenta con la sala, y US-03 le pide confirmar después una reserva de la que no se le avisó.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. El aviso de la aprobación es parte de US-07.

Hasta que se aplique, los diagramas de US-07a y US-07b no dibujan el aviso: lo nombran en una nota que apunta a este ADR.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Escribir el aviso en US-07 AC3, con un caso propio, y dibujarlo en los diagramas de US-07a y US-07b.
- **2026-12-29. Actualización.** US-07 AC3 pide el aviso y AC3-007 lo prueba. Falta para Aplicado: dibujarlo en los diagramas de US-07a y US-07b.
