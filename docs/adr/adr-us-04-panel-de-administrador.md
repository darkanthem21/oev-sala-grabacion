# Decisiones de US-04: Panel de administrador

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-04. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-04-panel-de-administrador.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-04, ADR-G-06, ADR-G-07, ADR-G-08, ADR-G-09, ADR-G-16, ADR-G-18, ADR-G-25, ADR-G-26 y ADR-G-34 (tabla siguiente), ADR-G-38 (defectos que CI omite), ADR-P-04 (fin de vigencia de un bloque) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-04-01 | Registro de los cambios de la jornada de bloques | Interpretación | Propuesto |
| ADR-04-02 | Tope de reservas por usuario frente al tope mensual por persona | Interpretación | Propuesto |

La mayor parte de lo que está por decidir en sus criterios se aplica en otras historias (los límites y parámetros, al solicitar o al resolver; los términos, en el asistente; el plazo, en el recordatorio; la jornada, en las solicitudes ya enviadas). Esas decisiones están en `adr-general.md`:

| ADR | Decisión | Criterio de US-04 | Otras historias |
| --- | --- | --- | --- |
| ADR-G-04 | Solicitud que supera un límite: rechazo o marca | AC6, AC7 | US-02, US-07 |
| ADR-G-06 | Otros parámetros configurables | AC6 | US-02, US-07 |
| ADR-G-07 | Límite de bloques por oficina y por persona | AC7 | US-02, US-05 |
| ADR-G-08 | Términos vacíos y evidencia de la aceptación | AC5 | US-02 |
| ADR-G-09 | Plazo de confirmación: fijo o configurable | AC1 | US-03 |
| ADR-G-16 | Duración y configuración del bloqueo temporal | AC1, AC2 | US-01 |
| ADR-G-18 | Cambios de la jornada frente a solicitudes ya enviadas | AC3 | US-17 |
| ADR-G-25 | Plazo de confirmación: hora de la tarea, fin de semana y feriados | AC1 | US-03, US-17 |
| ADR-G-26 | Qué datos de una solicitud resuelta se congelan | AC3 | US-11, US-09 |
| ADR-G-34 | Vigencia de los bloques y jornada de las fechas pasadas | AC3 | US-17, US-18, US-19 |

---

## ADR-04-01. Registro de los cambios de la jornada de bloques

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-04 AC4 ("registrar quién cambió cada parámetro y cuándo"), AC1 (los bloques de la jornada son parámetros) |
| Casos afectados | US-04 AC4-002 (hoy falla) |

**Contexto.** AC1 cuenta los bloques de la jornada entre los parámetros mínimos del panel, y AC4 pide registrar quién cambió cada parámetro y cuándo. El sistema registra los cambios de Reglas, pero no los de la jornada; AC4-002 lo pide y falla (su Observación QA, Media). No está claro si "cada parámetro" de AC4 incluye la jornada. Viene de la auditoría de US-04 en `d9c19fc`; sigue igual en `de79529`.

**Opciones.**

1. **AC4 cubre la jornada.** Se escribe en AC4 que también quedan registrados los cambios de bloques. AC4-002 y su observación se mantienen.
2. **AC4 cubre solo las Reglas.** Se reescribe AC4 en ese sentido. AC4-002 se retira o pasa a otra historia, con su observación.

**Propuesta.** Opción 1: AC1 trata la jornada como un parámetro, y un cambio de bloques afecta a las solicitudes ya enviadas (ADR-G-18) más que cualquier regla.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-04-02. Tope de reservas por usuario frente al tope mensual por persona

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-04 AC6 ("tope de reservas por usuario"), AC7 (límite por persona por mes calendario) |
| Casos afectados | US-04 AC6-001 (pendiente de implementación), AC7-001 |

**Contexto.** AC6 nombra como candidato un "tope de reservas por usuario" (ADR-G-06), y AC7 ya fija un límite de bloques por persona al mes; Reglas tiene un "tope mensual por usuario" (por defecto 8). AC6-001 se escribió como un tope de solicitudes, distinto del tope mensual de bloques, porque ese ya lo prueban AC2-001 (valor por defecto), AC2-002 (edición) y AC7-001 (cómo se aplica). Si es el mismo parámetro, AC6-001 no mide nada propio. Viene de la auditoría de US-04 en `d9c19fc`.

**Opciones.**

1. **Es el mismo tope.** El candidato de AC6 se da por cubierto con AC7: se retira AC6-001 y la fila del tope en ADR-G-06.
2. **Son dos topes.** AC6 queda con un tope de solicitudes, que cuenta solicitudes y no bloques. Hay que fijar su período y qué pasa al superarlo, como en ADR-G-04 y ADR-G-07, y AC6-001 se implementa cuando exista el parámetro.

**Propuesta.** Opción 1, salvo que el cliente pida contar solicitudes además de bloques: dos topes parecidos son difíciles de explicar al solicitante y al validador. Conviene decidirlo antes de cerrar ADR-G-06.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**
