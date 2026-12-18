# Decisiones de US-05: Definición de áreas académicas

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-05. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-05-definicion-de-areas-academicas.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-03 (bloques exclusivos), ADR-G-07 (oficina como área), ADR-G-11 (prioridad del área) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-05-01 | Criterio AC4 ausente | Interpretación | Aplicado |
| ADR-05-02 | Identificador del área | Interpretación | Propuesto |

---

## ADR-05-01. Criterio AC4 ausente

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-05 (numeración AC1, AC2, AC3, AC5 y AC6, sin AC4) |
| Casos afectados | Ninguno |

**Contexto.** La historia salta de AC3 a AC5. El protocolo QA conserva la numeración del backlog, así que el hueco se mantiene, pero no se sabe si AC4 se eliminó, se fusionó con otro o falta.

**Opciones.** (a) AC4 se eliminó: anotarlo en la historia con la fecha; (b) se fusionó con otro criterio: anotar con cuál; (c) falta: recuperarlo del backlog y diseñar sus casos.

**Propuesta de QA.** Revisar el backlog original y dejar una línea en la historia con lo que pasó.

**Decisión.** El criterio queda como rezago de historias eliminadas y se conserva el hueco en la numeración. No se acepta la propuesta de QA: la historia no cambia.

---

## ADR-05-02. Identificador del área

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Criterios | US-05 AC1 ("editar y desactivar áreas académicas con nombre y un identificador") |
| Casos afectados | US-05 AC1-001, AC1-002 |

**Contexto.** El modelo `Area` no tiene otro código que su clave primaria, y los casos toman esa clave como "identificador". Si el cliente espera un código visible (por ejemplo una sigla como `ICI` o `EC`), hoy no existe.

**Opciones.**

1. **La clave primaria basta.** Se reescribe AC1 diciendo que el identificador es interno.
2. **Agregar una sigla** única y editable al modelo. AC1-001 y AC1-002 verifican la sigla; AC1-003 suma la sigla vacía o duplicada.

**Propuesta de QA.** Preguntar al cliente si usan siglas en sus planillas; si las usan, opción 2, porque además ayudaría a la carga de cuentas por planilla (AC5-003).

**Decisión.** Pendiente.
