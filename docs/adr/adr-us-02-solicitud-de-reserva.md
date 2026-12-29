# Decisiones de US-02: Solicitud de reserva

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-02. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-02-solicitud-de-reserva.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-03 (bloques exclusivos), ADR-G-04 (límites), ADR-G-06 (otros parámetros), ADR-G-07 (límite por oficina y persona), ADR-G-08 (términos), ADR-G-11 (prioridad), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-14 (textos de AC8), ADR-G-38 (defectos que CI omite), ADR-P-01 («unidad» en la interfaz), ADR-P-04 (fin de vigencia de un bloque) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-02-01 | Criterio AC2 ausente | Interpretación | Aplicado |
| ADR-02-02 | Solicitud de un horario en un rango de fechas | Criterio abierto | Aceptado |
| ADR-02-03 | Motivo y requerimientos: obligatoriedad y largos | Valor sin criterio | Aplicado |
| ADR-02-04 | Personas en sala: máximo y datos de cada una | Valor sin criterio | Propuesto |
| ADR-02-05 | Qué es un día con bloques disponibles | Interpretación | Aplicado |
| ADR-02-06 | Calendario de lunes a viernes: lo que se ve o lo que se elige | Interpretación | Propuesto |

---

## ADR-02-01. Criterio AC2 ausente

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-02 (numeración de AC1 a AC10 sin AC2) |
| Casos afectados | Ninguno |

**Contexto.** La historia salta de AC1 a AC3. El ciclo QA (qa-1, 5) conserva la numeración del backlog, así que el hueco se mantiene, pero no se sabe si AC2 se eliminó, se fusionó con otro o falta.

**Opciones.** (a) AC2 se eliminó: anotarlo en la historia con la fecha; (b) se fusionó con otro criterio: anotar con cuál; (c) falta: recuperarlo del backlog y diseñar sus casos.

**Propuesta de QA.** Revisar el backlog original y dejar una línea en la historia con lo que pasó.

**Decisión.** El criterio queda como rezago de historias eliminadas y se conserva el hueco en la numeración. No se acepta la propuesta de QA: la historia no cambia.

---

## ADR-02-02. Solicitud de un horario en un rango de fechas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-02 AC8 ("Poder solicitar un mismo horario en un determinado rango de tiempo.") |
| Casos afectados | US-02 AC8-001 a AC8-008 (pendientes de implementación) |

**Contexto.** AC8 no está implementado. Sus casos se escribieron con estos supuestos:

| Supuesto | Caso |
| --- | --- |
| Se registra una solicitud por cada fecha, no una solicitud con varias fechas | AC8-001 |
| El rango genera solo fechas hábiles | AC8-006 |
| El rango no puede salir del período pedible | AC8-003 |
| Un fallo en una fecha no deja solicitudes a medias | AC8-007 |
| Área, motivo, requerimientos y personas son los mismos en todas las fechas | AC8-008 |

AC8-004 pide que el sistema "actúe de forma definida" cuando el horario no está disponible en alguna fecha, sin decir cómo.

**Opciones para una fecha no disponible.**

1. **Rechazar todo el rango** e informar qué fechas fallan. Simple y coherente con AC8-007.
2. **Registrar solo las fechas libres** e informar las que se omitieron.
3. **Mostrar el detalle y pedir confirmación** antes de registrar las fechas libres.

**Propuesta de QA.** Confirmar los cinco supuestos y elegir la opción 3: el solicitante decide con la información completa y no queda una solicitud que no esperaba.

**Decisión.** Propuesta de QA - Aceptada.

**Falta para pasar a Aplicado (2026-12-29).** US-02 AC8 tiene los cinco supuestos y la opción 3 desde `a92d655`. Falta implementarlo: sus ocho casos se saltan hasta entonces.

---

## ADR-02-03. Motivo y requerimientos: obligatoriedad y largos

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Criterios | US-02 AC3 ("motivo, requerimientos…") |
| Casos afectados | US-02 AC3-005, AC3-006 |

**Contexto.** AC3 nombra el motivo y los requerimientos sin decir si son obligatorios ni cuánto pueden medir. Los casos usan los valores del código: motivo obligatorio de hasta 300 caracteres; requerimientos opcionales de hasta 500.

**Opciones.** Confirmar los valores, o fijar otros (los casos cambian sus valores límite y el texto esperado del error).

**Propuesta de QA.** Confirmar y escribir los valores en AC3, para que no dependan del código.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. US-02 AC3 tiene los valores desde `a92d655`: motivo obligatorio de hasta 300 caracteres y requerimientos opcionales de hasta 500. Los dos casos pasan.

---

## ADR-02-04. Personas en sala: máximo y datos de cada una

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Valor sin criterio |
| Criterios | US-02 AC6 ("Identificación de las personas en sala.") |
| Casos afectados | US-02 AC3-007, AC6-001 a AC6-006 |

**Contexto.** AC6 repite su título y no da reglas. Los casos suponen:

- máximo 5 personas en sala: el solicitante y hasta 4 acompañantes (AC6-006);
- el solicitante cuenta como una de las personas declaradas (AC6-003);
- de cada acompañante se pide nombre y correo, y el correo no puede repetirse ni ser el del solicitante (AC6-004, AC6-005).

**Opciones.** Confirmar los tres supuestos o ajustar: otro máximo (según la capacidad de la sala), pedir otros datos (por ejemplo RUT o solo el nombre) o no contar al solicitante.

**Propuesta de QA.** Confirmar con el cliente el máximo según la capacidad física de la sala y reescribir AC6 con las tres reglas.

**Decisión.** Pendiente.

---

## ADR-02-05. Qué es un día con bloques disponibles

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-02 AC9 ("solamente los días que tengan bloques disponibles sean seleccionables") |
| Casos afectados | US-02 AC9-003, AC9-006 |

**Contexto.** AC9 no define "disponible". Los casos suponen dos reglas:

1. Un día con solo solicitudes pendientes de otros sigue disponible: deja de estarlo cuando sus bloques están aceptados (AC9-003). Así varias personas pueden pedir el mismo bloque y el validador elige (US-07 AC2).
2. Un día cuyos bloques libres ya pidió el mismo usuario no se ofrece, porque no tiene nada nuevo que pedir (AC9-006, hoy falla).

**Opciones.** Confirmar ambas reglas, o cambiar la primera para que un bloque con solicitudes pendientes deje de ofrecerse (habría menos competencia, pero se pierde la elección del validador).

**Propuesta de QA.** Confirmar ambas.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. US-02 AC9 tiene las dos reglas desde `a92d655`. US-02 AC9-006, que el contexto da por fallido, pasa desde `5f55e1f` (PR #68): el calendario descuenta los bloques que el usuario ya pidió.

---

## ADR-02-06. Calendario de lunes a viernes: lo que se ve o lo que se elige

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Criterios | US-02 AC7 ("visualizar un calendario de lunes a viernes") |
| Casos afectados | US-02 AC7-002 (hoy falla) |

**Contexto.** El calendario dibuja 7 columnas, con los encabezados `Sáb` y `Dom`. Ninguna celda de fin de semana se puede elegir y el modelo rechaza un bloque de sábado. AC7-002 falla por los encabezados (su Observación QA, Baja). AC7 dice que el cliente pidió la vista mensual como herramienta visual principal, pero no si "de lunes a viernes" se refiere a lo que se ve o a lo que se puede pedir. Viene de la auditoría de US-02 en `d9c19fc`.

**Opciones.**

1. **Es un requisito visual.** El calendario dibuja solo de lunes a viernes. AC7-002 se mantiene y su observación sube a Media.
2. **Basta con que el fin de semana no se pueda elegir.** Se reescribe AC7 en ese sentido y AC7-002 retira el oráculo de los encabezados.

**Propuesta de QA.** Preguntar al cliente. Si no tiene preferencia, opción 1: es la lectura literal del criterio y la corrección es solo de presentación.

**Decisión.** Pendiente.
