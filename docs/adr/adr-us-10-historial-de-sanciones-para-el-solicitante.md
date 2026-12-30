# Decisiones de US-10: Historial de sanciones (para el solicitante)

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-10. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-10-historial-de-sanciones-para-el-solicitante.md` |
| Fecha | 2026-12-22 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-24 (lo abierto en los diagramas de casos de uso) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-10-01 | Tarjeta de la historia: «Necesito» en lugar de «Quiero» | Interpretación | Aceptado |
| ADR-10-02 | Reservas aprobadas antes de la sanción | Criterio abierto | Aceptado |

---

## ADR-10-01. Tarjeta de la historia: «Necesito» en lugar de «Quiero»

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Propone | El equipo |
| Criterios | US-10 (tarjeta de la historia) |
| Casos afectados | Ninguno |

**Contexto.** La tarjeta de US-10 tenía cuatro líneas: «Como usuario solicitante», «Necesito ver si tengo una sanción activa, desde cuándo, hasta cuándo y por qué motivo», «Quiero Pendiente de definir» y el «Para». La plantilla de las historias (qa-1) es *Como / Quiero / Para*. El «Necesito» decía lo que la persona quiere hacer y el «Quiero» quedó sin definir, así que no se podía contrastar la historia con su diagrama de casos de uso. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22.

**Opciones.**

1. **El «Necesito» pasa a ser el «Quiero».** La tarjeta queda como *Como / Quiero / Para*, con el texto del «Necesito» en el «Quiero». Se quita la línea «Quiero Pendiente de definir».
2. **Definir un «Quiero» nuevo con el cliente** y conservar el «Necesito».

**Propuesta.** No hubo una propuesta aparte: la opción 1 la pidió el equipo.

**Decisión.** Aceptada (2026-12-22), a pedido del equipo: opción 1. La tarjeta del documento de casos queda así:

> **Como** usuario solicitante,
> **Quiero** ver si tengo una sanción activa, desde cuándo, hasta cuándo y por qué motivo,
> **Para** entender por qué no puedo reservar y saber cuándo se me habilita de nuevo.

**Historial.**

- **2026-12-22. Aceptado.** Los criterios y los casos no cambian. Queda pendiente copiar el cambio en el backlog.
- **2026-12-29. Actualización.** El mismo criterio se aplicó en `b654ddc` a las tarjetas de US-12, que decía «Deseo», y de US-13 y US-16, que decían «Necesito». Solo cambió esa palabra. Falta copiar las cuatro tarjetas en el backlog, y por eso este ADR sigue en Aceptado.

---

## ADR-10-02. Reservas aprobadas antes de la sanción

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-10 AC6 ("Las reservas ya aprobadas antes de la sanción deben quedar en un estado definido: mantenerse o cancelarse. Pendiente de confirmar con el cliente") |
| Casos afectados | US-10 AC6-001, AC6-002 |

**Contexto.** AC6 deja abiertas las dos opciones y dice que está pendiente de confirmar con el cliente. `docs/uso.md` (Sanciones) y `docs/diagramas.md` registran una decisión del 20/10: la sanción solo impide pedir, y las reservas ya aceptadas y las solicitudes en revisión siguen su curso. Esa decisión no tenía ADR. AC6-002 prueba esa lectura: la reserva aprobada antes de la sanción se mantiene y se confirma como en US-03b. El diagrama de casos de uso de US-10 la dibujaba como un caso de uso propio, «Confirmar una reserva aprobada antes de la sanción». Viene de la auditoría de los diagramas de casos de uso del 2026-12-22 (ADR-G-24).

El código ya aplica la opción 1 desde `2865189` (PR #42): lo dice el docstring de `Sancion` («las reservas que ya estaban aprobadas y las solicitudes en revisión siguen su curso»), `confirmar_solicitud` no mira la sanción y AC6-002 pasa al ejecutarlo en los 16 commits probados de `2865189` a `758fc2d` y en `de79529` (auditoría de US-10 en `de79529`). AC6-002 no se ejecuta por defecto: lleva `@pytest.mark.decision_pendiente`.

**Opciones.**

1. **Se mantienen** (la lectura del 20/10). Se reescribe AC6 con esa regla. Se quita `@pytest.mark.decision_pendiente` de AC6-002, y AC6-001 puede fijar «mantenida» en vez de aceptar los dos estados.
2. **Se cancelan.** Se reescribe AC6 con esa regla y con el aviso al solicitante. AC6-002 se reescribe con el oráculo contrario.

**Propuesta.** Confirmar con el cliente la lectura del 20/10 (opción 1), que es la que documentan el manual y los diagramas de secuencia. Al reescribir AC6, quitar del criterio el texto duplicado («Pendiente de confirmar con el cliente» dos veces) y los «!!!!!!».

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. Las reservas aprobadas antes de la sanción se mantienen.

Hasta que se aplique, el diagrama de US-10 no dibuja ningún caso de uso para AC6: lo nombra en una nota que apunta a este ADR.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Actualización.** El código, `docs/uso.md` y `docs/diagramas.md` daban AC6 por decidido el 20/10. Ahora dicen que esa lectura falta confirmarla con el cliente y citan este ADR (ADR-G-39). El sistema no cambia.
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Reescribir US-10 AC6 con la regla, quitar `decision_pendiente` de AC6-002 y fijar «mantenida» en AC6-001. El código, `docs/uso.md`, `docs/diagramas.md` y el diagrama de US-10 todavía dicen que está por confirmar.
- **2026-12-29. Actualización.** US-10 AC6 tiene la regla, AC6-001 exige la reserva mantenida y AC6-002 ya no lleva `decision_pendiente`. Falta para Aplicado: `docs/uso.md`, `docs/diagramas.md` y el diagrama de US-10, que todavía dicen que está por confirmar.
- **2026-12-29. Actualización.** AC6-001 y AC6-002 pasan en `485e6c5`. Para Aplicado sigue faltando corregir los documentos que dicen que la regla está por confirmar: `docs/diagramas.md` y el diagrama de casos de uso de US-10. `docs/uso.md` ya no lo dice en `main` desde `96ef782`.
