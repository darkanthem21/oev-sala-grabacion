# Decisiones de US-05: Definición de áreas académicas

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-05. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-05-definicion-de-areas-academicas.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-03 (bloques exclusivos), ADR-G-07 (oficina como área), ADR-G-11 (prioridad del área), ADR-G-38 (defectos que CI omite), ADR-P-01 («unidad» en la interfaz) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-05-01 | Criterio AC4 ausente | Interpretación | Aplicado |
| ADR-05-02 | Identificador del área | Interpretación | Propuesto |
| ADR-05-03 | Nombres de área que difieren solo en tildes o espacios | Interpretación | Propuesto |
| ADR-05-04 | Mensaje ante un área inactiva | Criterio abierto | Propuesto |
| ADR-05-05 | Quién edita la prioridad del área | Criterio abierto | Aceptado |
| ADR-05-06 | La cuenta de soporte en la gestión de áreas | Interpretación | Aplicado |

---

## ADR-05-01. Criterio AC4 ausente

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-05 (numeración AC1, AC2, AC3, AC5 y AC6, sin AC4) |
| Casos afectados | Ninguno |

**Contexto.** La historia salta de AC3 a AC5. El ciclo QA (qa-1, 5) conserva la numeración del backlog, así que el hueco se mantiene, pero no se sabe si AC4 se eliminó, se fusionó con otro o falta.

**Opciones.**

1. **AC4 se eliminó.** Anotarlo en la historia con la fecha.
2. **Se fusionó con otro criterio.** Anotar con cuál.
3. **Falta.** Recuperarlo del backlog y diseñar sus casos.

**Propuesta.** Revisar el backlog original y dejar una línea en la historia con lo que pasó.

**Decisión.** Aceptada (2026-12-18): el criterio queda como rezago de historias eliminadas y se conserva el hueco en la numeración. No se acepta la propuesta de QA: la historia no cambia.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aplicado.** No pide cambios.
- **2026-12-29. Actualización.** El código citaba AC4 para dos cosas: la nota del área que ve el validador y que toda solicitud se vincula a un área. La primera no tiene criterio y cita solo la historia; la segunda es US-02 AC3. Ya nada cita US-05 AC4 (ADR-G-39).

---

## ADR-05-02. Identificador del área

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-05 AC1 ("editar y desactivar áreas académicas con nombre y un identificador") |
| Casos afectados | US-05 AC1-001, AC1-002; AC1-003 y AC5-003 si se agrega la sigla |

**Contexto.** El modelo `Area` no tiene otro código que su clave primaria, y los casos toman esa clave como "identificador". Si el cliente espera un código visible (por ejemplo una sigla como `ICI` o `EC`), hoy no existe.

**Opciones.**

1. **La clave primaria basta.** Se reescribe AC1 diciendo que el identificador es interno.
2. **Agregar una sigla** única y editable al modelo. AC1-001 y AC1-002 verifican la sigla; AC1-003 suma la sigla vacía o duplicada.

**Propuesta.** Preguntar al cliente si usan siglas en sus planillas; si las usan, opción 2, porque además ayudaría a la carga de cuentas por planilla (AC5-003).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-18. Propuesto.**

---

## ADR-05-03. Nombres de área que difieren solo en tildes o espacios

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-05 AC1 (áreas con nombre), AC5 (áreas como datos cargados; AC5-003 prueba la carga de cuentas por planilla) |
| Casos afectados | US-05 AC1-003, AC5-003 |

**Contexto.** El panel y la carga por planilla comparan los nombres de forma distinta. `AreaForm.clean_nombre` solo ignora las mayúsculas, así que el panel acepta "Educacion Continua", "Educación Continua" y "Educación  Continua" como tres áreas. `carga.revisar` quita además las tildes y junta los espacios: los tres nombres dan la misma clave y gana el último. Resultado: la carga asigna a algunas cuentas un área que no es la de la planilla, sin avisar (Media). Se confirmó fuera de pytest: la vista previa muestra "Educación Continua" en las dos filas, y al aplicar, `uno@uach.cl`, que en la planilla pidió "Educacion Continua", queda con la otra área; ni la vista previa ni el resultado lo advierten. La cuenta queda ligada a un área equivocada, y con ella su prioridad (ADR-G-11) y los bloques que puede pedir (AC6); si el equipo lo ve como corrupción de datos, sube a Alta. Ningún test lo detecta todavía, porque el caso que lo cubra depende de esta decisión. Viene de la auditoría de US-05 en `d9c19fc`.

**Opciones.**

1. **El panel rechaza los nombres que solo difieren en tildes, mayúsculas o espacios**, con la misma comparación que la carga. AC1-003 suma esos nombres como duplicados. Las áreas que ya existan así se revisan a mano.
2. **La carga avisa** cuando un nombre de la planilla corresponde a más de un área y no asigna ninguna. AC5-003 suma una fila ambigua y el aviso que se defina.

**Propuesta.** Opción 1: corrige el origen, y dos áreas que se leen igual confunden también al solicitante y al validador. QA escribe la Observación QA de D-1 en el caso que corresponda cuando se decida.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-05-04. Mensaje ante un área inactiva

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-05 AC3 ("Desactivar un área debe sacarla del formulario de solicitud"), AC2, AC6 |
| Casos afectados | US-05 AC2-004 (cuenta nueva), AC3-002 (selector del asistente), AC6-001 (restricción de un bloque) |

**Contexto.** Los formularios no ofrecen las áreas inactivas. Si una llega igual, la rechazan con el mensaje genérico de Django ("Escoja una opción válida…"), que no dice el motivo y trata de usted, mientras el resto del sistema tutea. Se llega ahí con un envío manipulado, pero también con un formulario que quedó abierto mientras el administrador desactivaba el área. Las tres pruebas ya comprueban que el envío se rechaza sin efectos. Viene de la auditoría de US-05 en `d9c19fc`.

**Opciones.**

1. **Mensaje propio** en los tres formularios, que diga que el área está desactivada. Las tres pruebas afirman ese literal.
2. **Mantener el mensaje genérico.** Las pruebas quedan como están.

**Propuesta.** Opción 1, por el caso del formulario abierto: quien lo envía no hizo nada raro y merece saber por qué se rechazó.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-05-05. Quién edita la prioridad del área

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-05 AC1 ("Cada área tiene también una prioridad") |
| Casos afectados | US-05 AC1-001, AC1-002, AC1-003, AC1-004, AC2-005, AC5-001 y AC5-002 |

**Contexto.** ADR-G-11 fijó que la prioridad de una solicitud es la de su área, y esa prioridad ordena las solicitudes en competencia (US-07 AC2). El panel de áreas no la muestra ni la edita: solo se cambia en la administración de Django (`/admin/`), que no es parte de la interfaz que prueban los casos. Viene de la auditoría de US-05 en `d9c19fc`.

**Opciones.**

1. **El panel de áreas muestra y edita la prioridad.** Se agrega un caso en AC1 y hay que fijar la escala (valores permitidos y qué significa un empate).
2. **Solo se edita en `/admin/`.** Se escribe en AC1 y no se agrega caso.

**Propuesta.** Opción 1: la prioridad decide qué solicitud se sugiere aprobar, y quien la define es el administrador, no la cuenta de soporte.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1, porque el panel ya funciona así desde `001862b` (PR #72, US-06). La escala va de 1 a 99, 1 es la más alta y se puede repetir; el formulario propone 3.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-29. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Actualización.** La prioridad pasó a ser obligatoria al crear y al editar, y el listado tiene una columna más. Por eso fallaban siete casos:

  - Los que crean o editan un área envían ahora la prioridad 3, la que propone el formulario. AC1-001 envía `2` y comprueba que queda guardada.
  - Los que leen el listado buscan cada dato por el nombre de su columna y no por su posición.
- **2026-12-29. Falta para Aplicado.** Un caso en AC1 que edite la prioridad y pruebe sus límites (vacía, 0, 100 y un texto).
- **2026-12-29. Actualización.** US-06 AC1-001 y AC1-004 (`e46a9ef`) ya editan la prioridad y prueban esos límites. Falta decidir si basta con ellos o si US-05 los repite.

---

## ADR-05-06. La cuenta de soporte en la gestión de áreas

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-05 AC1; la cuenta técnica la define US-08 (AC11 en el código) |
| Casos afectados | US-05 AC1-006 |

**Contexto.** AC1-006 prueba que el panel de áreas solo lo usa el administrador: sin sesión, el solicitante y el validador van al ingreso de administración. No prueba la cuenta de soporte (`is_staff` sin el rol de administrador), que entra a `/admin/`. ADR-G-10 resolvió las puertas frente a los roles, pero no esta cuenta. Viene de la auditoría de US-05 en `d9c19fc`.

**Opciones.**

1. **La cuenta de soporte no gestiona las áreas desde el panel.** AC1-006 la suma con el mismo resultado que las demás.
2. **La cuenta de soporte también las gestiona.** AC1-006 la suma con acceso y se escribe en AC1.

**Propuesta.** Opción 1: la cuenta de soporte es técnica y tiene `/admin/` para lo excepcional. Si la respuesta vale para todos los paneles del administrador, la decisión pasa a `adr-general.md`.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. La cuenta de soporte no gestiona las áreas desde el panel.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Sumar la cuenta de soporte a US-05 AC1-006.
- **2026-12-29. Aplicado.** US-05 AC1-006 incluye la cuenta de soporte, con el mismo resultado que las demás.
