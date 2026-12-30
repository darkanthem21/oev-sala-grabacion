# Decisiones generales (dos o más historias)

Registro de decisiones (ADR) que involucran a dos o más historias de usuario: la causa está en una y la repercusión en otra, o dos criterios piden cosas opuestas. Las decisiones que caben en una sola historia están en `adr-us-XX-<slug>.md` (hay un archivo por historia, aunque todavía no tenga decisiones propias), y las que ajustan casos porque cambió el sistema, en `adr-pruebas.md`, en esta misma carpeta.

| Campo | Valor |
| --- | --- |
| Fecha | 2026-12-17 |

## Formato de un ADR

Todas las fichas, en todos los archivos de esta carpeta, tienen los mismos campos y las mismas secciones, en este orden. Lo que cambia es la lista de cada archivo.

```markdown
## ADR-XX-NN. Título

| Campo | Valor |
| --- | --- |
| Estado | Uno de la tabla de estados |
| Tipo | Uno de la tabla de tipos |
| Propone | QA, Desarrollo o El equipo |
| Criterios | Los criterios que lo causan y en cuáles repercute |
| Casos afectados | Los casos que cambian según la decisión, o «Ninguno» |

**Contexto.** Qué pasa hoy, por qué hay que decidir y de dónde viene.

**Opciones.**

1. **Primera opción.** Qué implica.
2. **Segunda opción.** Qué implica.

**Propuesta.** Opción N: por qué.

**Decisión.** Pendiente.

**Historial.**

- **AAAA-MM-DD. Propuesto.**
```

- **Opciones.** Van numeradas. Si el ADR responde varias preguntas, cada una lleva su título en cursiva y la numeración sigue: «opción 3» es una sola en toda la ficha. Si no hubo opciones o propuesta, la sección lo dice.
- **Decisión.** Dice lo que vale hoy: `Pendiente.` o `Aceptada (AAAA-MM-DD): opción N`, con quién la pidió si no fue por la propuesta. Si solo se decidió una parte, separa *Decidido* de *Pendiente*.
- **Historial.** Una entrada por hecho, con su fecha, de la más antigua a la más nueva. Es la última sección: todo lo que pasa después de escribir la ficha va aquí.
- **Subtemas.** Van en cursiva dentro de su sección. No se agregan otras secciones en negrita.

Estados:

| Estado | Qué significa |
| --- | --- |
| Propuesto | En discusión |
| Aceptado | Decidido, con tareas pendientes |
| Aceptado en parte | Una parte está decidida y otra sigue en discusión. La Decisión dice cuál es cada una |
| Implementado | El código ya tiene la propuesta, pero el equipo no la ha decidido |
| Aplicado | Criterio, casos y código ya ajustados |
| Reemplazado | Lo sustituye otro ADR |

Tipos de decisión:

| Tipo | Qué tienen en común |
| --- | --- |
| Conflicto | Dos criterios, o un criterio y el sistema, piden cosas opuestas, o un caso quedó desactualizado por otra historia; algún caso falla o queda pendiente hasta decidir |
| Criterio abierto | El criterio es una pregunta, está pendiente o le falta información para escribir un oráculo; sus casos están pendientes |
| Valor sin criterio | Los casos usan un número que el criterio no da (lo tomaron del código o de una decisión anterior); cambiarlo cambia el oráculo |
| Interpretación | El criterio admite más de una lectura y los casos eligieron una |
| Alcance de las pruebas | No es una duda del criterio, sino de lo que pytest puede asegurar con el diseño actual |
| Diseño | Cómo se construye algo, sin que el criterio lo defina |

Entradas del historial. Las que llevan el nombre de un estado dicen cuándo se llegó a él. Las demás son:

| Entrada | Cuándo se usa |
| --- | --- |
| Actualización | Un hecho nuevo que no cambia la decisión |
| Falta para Aplicado | Qué queda por hacer en un ADR ya decidido |
| Propuesta cambiada | La propuesta pasó de una opción a otra antes de decidirse |
| Reabierto | Algo nuevo obliga a discutir otra vez una parte ya decidida |
| Decisión cambiada | Se decidió otra cosa: qué valía antes, qué vale ahora y por qué |
| Fusionado | Otro ADR sobre lo mismo se reunió aquí |
| Renumerado | El ADR tenía otro número |

## Cuándo se abre un ADR y cuándo se continúa

Una pregunta tiene un solo ADR, aunque se decida varias veces. Antes de abrir uno se busca si ya hay otro sobre lo mismo:

- **Es la misma pregunta**, o una parte que la decisión dejó sin resolver: se continúa el mismo ADR. Se agregan el contexto y las opciones nuevas con su fecha y, en el Historial, `Reabierto` o `Decisión cambiada`.
- **Es otra pregunta**, aunque dependa de la primera: se abre un ADR nuevo y los dos se citan.

Si una decisión de una historia empieza a alcanzar a otra, pasa a este archivo con un número general y el anterior se retira.

El contexto y las opciones anteriores se conservan, aunque ya no describan el sistema de hoy. La decisión anterior pasa al Historial. Un historial puede decir «sí, no, sí».

## Cómo cerrar un ADR

1. Escribir la opción elegida en **Decisión**, con la fecha y quién decidió, pasar el estado a **Aceptado** y anotarlo en el **Historial**.
2. Ajustar el criterio en el backlog y en el `.md` de la historia; ajustar los casos con el mismo texto en el `.md` y en el `.py` (ciclo QA, qa-2, 5.4).
3. Pasar el estado a **Aplicado** cuando el criterio, los casos y el código estén ajustados, con su entrada en el **Historial**. Los casos tocados se miden en el ciclo QA siguiente (ciclo QA, qa-5, 4.3).
4. Actualizar el estado en la tabla índice del archivo.

> **Revisión del 2026-12-29.** Quince ADR pasaron de Aceptado a Aplicado: el criterio y los casos están en el `.md` de la historia, y el código los cumple en `ca92549`. El backlog está en el Drive del equipo y no se comprobó si tiene los mismos criterios: si a alguno le falta, hay que copiarlo. Las decisiones con fecha 2026-12-18 las tomó el equipo y se registraron ese día en `c8f2537`.

> **Nota para quien mantenga estos archivos.** La herramienta QA recorre todos los `.md` del proyecto. Estos archivos no usan los encabezados de historia, criterios o casos de prueba, ni encabezados de caso con corchetes, ni la negrita de la firma de implementación, para que no los tome como documentos de historia. Los casos se nombran como `US-01 AC4-007`.

## Índice

| ADR | Decisión | Historias | Tipo | Estado |
| --- | --- | --- | --- | --- |
| ADR-G-01 | Mensaje al ingresar con una cuenta desactivada | US-01, US-08 | Conflicto | Aplicado |
| ADR-G-03 | Bloques exclusivos por área: dónde se prueban | US-02, US-05 | Conflicto | Aplicado |
| ADR-G-04 | Solicitud que supera un límite: rechazo o marca | US-04, US-02, US-07 | Conflicto | Aplicado |
| ADR-G-05 | Qué cuenta como inasistencia | US-15, US-03, US-09, US-10/US-12, US-18 | Conflicto | Aceptado |
| ADR-G-06 | Otros parámetros configurables | US-04, US-02, US-07 | Criterio abierto | Propuesto |
| ADR-G-07 | Límite de bloques por oficina y por persona | US-04, US-02, US-05 | Criterio abierto | Aceptado |
| ADR-G-08 | Términos vacíos y evidencia de la aceptación | US-02, US-04 | Criterio abierto | Aceptado |
| ADR-G-09 | Plazo de confirmación: fijo o configurable | US-03, US-04 | Valor sin criterio | Aceptado |
| ADR-G-10 | Puerta de ingreso frente a roles de la cuenta | US-01, US-07, US-08 | Interpretación | Aplicado |
| ADR-G-11 | Qué es la prioridad de una solicitud | US-02, US-05, US-06, US-07 | Interpretación | Aplicado |
| ADR-G-12 | Concurrencia en las pruebas | US-01, US-02, US-03, US-07, US-08, US-09, US-11, US-12, US-15, US-20 | Alcance de las pruebas | Aplicado |
| ADR-G-13 | Pruebas de comportamiento en el navegador | US-01, US-02, US-06, US-07, US-09, US-13, US-14, US-15, US-16, US-20 | Alcance de las pruebas | Aplicado |
| ADR-G-14 | Textos de funcionalidades no implementadas | US-01, US-02, US-03, US-13, US-15, US-16, US-18, US-19 | Alcance de las pruebas | Aceptado |
| ADR-G-15 | Ítems mínimos del listado de check-out | US-15, US-20 | Alcance de las pruebas | Aplicado |
| ADR-G-16 | Duración y configuración del bloqueo temporal | US-01, US-04 | Valor sin criterio | Aplicado |
| ADR-G-17 | Intentos de ingreso de una cuenta desactivada | US-01, US-08 | Interpretación | Propuesto |
| ADR-G-18 | Cambios de la jornada frente a solicitudes ya enviadas | US-04, US-17 | Conflicto | Aceptado |
| ADR-G-19 | Qué vista es el registro de las resoluciones | US-07, US-11 | Interpretación | Propuesto |
| ADR-G-20 | Dónde ve el administrador los bloques sin check-out | US-15, US-14 | Criterio abierto | Propuesto |
| ADR-G-21 | Cómo muestra el historial del solicitante una inasistencia | US-15, US-09 | Criterio abierto | Aplicado |
| ADR-G-22 | Una historia, un caso de uso, con un solo actor iniciador | Todas; divide US-03, US-06, US-07, US-08, US-11 y US-15 | Interpretación | Aplicado |
| ADR-G-24 | Lo que un criterio deja abierto no va en los diagramas de casos de uso | Todas; retira US-12b | Interpretación | Aplicado |
| ADR-G-25 | Plazo de confirmación: hora de la tarea, fin de semana y feriados | US-03, US-04, US-17 | Interpretación | Aceptado en parte |
| ADR-G-26 | Qué datos de una solicitud resuelta se congelan | US-11, US-09, US-04 | Interpretación | Propuesto |
| ADR-G-27 | En qué fase se mide el parseo de la respuesta | Todas | Alcance de las pruebas | Propuesto |
| ADR-G-28 | Imagen en una inasistencia y observaciones obligatorias del check-out | US-20, US-15 | Criterio abierto | Aplicado |
| ADR-G-29 | Qué es un reporte de incidente y qué es su tipo | US-16, US-13, US-12 | Conflicto | Propuesto |
| ADR-G-30 | Corrección de un check-out ya enviado | US-16, US-13, US-15 | Conflicto | Aceptado en parte |
| ADR-G-31 | Respaldo sin conexión del check-out y su envío diferido | US-15, US-16 | Conflicto | Aceptado |
| ADR-G-32 | Cómo se calculan los indicadores de ocupación | US-18, US-19 | Criterio abierto | Aceptado |
| ADR-G-33 | Lista de indicadores de ocupación | US-18, US-19 | Criterio abierto | Aceptado |
| ADR-G-34 | Vigencia de los bloques y jornada de las fechas pasadas | US-18, US-04, US-17, US-19 | Diseño | Aplicado |
| ADR-G-35 | Consultas del check-out que ningún criterio pide | US-20, US-16, US-13, US-15 | Criterio abierto | Propuesto |
| ADR-G-38 | Defectos conocidos: CI los omite y se vigilan en producción | US-01 a US-08, US-12 a US-17, US-20 | Alcance de las pruebas | Aplicado |
| ADR-G-39 | Con qué número se cita un criterio en el código, los diagramas y los documentos | Todas; corrige US-01 a US-03, US-05, US-07, US-08, US-10 a US-12 y US-15 | Interpretación | Aplicado |
| ADR-G-40 | Tiempo máximo de respuesta en las pruebas de carga | US-01, US-02, US-07, US-08, US-09, US-11, US-15 | Valor sin criterio | Aplicado |

## Números retirados

Un número retirado no se reutiliza. Los mensajes de commit anteriores todavía citan algunos.

| Número | Dónde está hoy | Por qué |
| --- | --- | --- |
| ADR-G-02 | ADR-G-30 | Pasó a US-15 como ADR-15-03, que se fusionó |
| ADR-G-23 | ADR-G-22 | Fusionado: cambió una parte de su decisión |
| ADR-G-36 | ADR-P-01 | Renumerado al crear `adr-pruebas.md` |
| ADR-G-37 | ADR-P-02 | Renumerado al crear `adr-pruebas.md` |
| ADR-03-01 | ADR-G-25 | Fusionado: es la primera decisión sobre el mismo plazo |
| ADR-07-05 | ADR-P-03 | Renumerado al crear `adr-pruebas.md` |
| ADR-08-04 | ADR-08-03 | Fusionado: decidió una parte |
| ADR-14-03 | ADR-14-02 | Fusionado: reabre una parte |
| ADR-15-01 | ADR-G-31 | Fusionado: es la primera decisión sobre el mismo respaldo |
| ADR-15-03 | ADR-G-30 | Fusionado: es la primera decisión sobre la misma corrección |
| ADR-15-04 | ADR-G-15 | Volvió a su número original |
| ADR-15-05 | ADR-G-31 | Renumerado al alcanzar a US-16 |
| ADR-18-01 | ADR-G-34 | Fusionado: el mismo problema y la misma opción |
| ADR-18-02 | ADR-18-10 y ADR-G-05 | Eliminado: proponía no contar en Sanciones la ausencia del check-out, y ADR-G-05 ya había decidido contarla. ADR-18-10 conserva la métrica del dashboard |

---

## ADR-G-01. Mensaje al ingresar con una cuenta desactivada

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-01 AC4, US-08 AC4 |
| Casos afectados | US-01 AC4-007, US-08 AC4-002 |

**Contexto.** US-01 AC4 pide un mensaje de error genérico para cualquier fallo de ingreso, para no revelar qué correos tienen cuenta. US-08 AC4 pide que quien está desactivado "ve un mensaje de cuenta desactivada". Hoy la puerta responde el mensaje genérico y US-01 AC4-007 lo exige.

**Opciones.**

1. **Manda US-01.** Se reescribe US-08 AC4 sin el mensaje de cuenta desactivada. US-08 AC4-002 verifica el mensaje genérico y deja de estar pendiente. No hay cambios de código.
2. **Manda US-08.** La puerta muestra "cuenta desactivada" solo si la contraseña es correcta. Cambia el oráculo de US-01 AC4-007 y se acepta que una contraseña correcta revele el estado de la cuenta. Requiere cambiar `personas/views.py`.
3. **Mensaje genérico en la puerta y aviso por correo.** Al intentar ingresar con una cuenta desactivada y la contraseña correcta, se envía un correo a esa cuenta. Se reescribe US-08 AC4; US-01 no cambia. Requiere código nuevo y un caso nuevo en US-08.

**Propuesta.** Opción 1. Es la única que no abre una vía para saber qué cuentas existen y no requiere código.

**Decisión.** Aceptada (2026-12-18): opción 1. Manda US-01: el mensaje es genérico también para una cuenta desactivada.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-08 AC4 pide el mismo mensaje genérico de US-01 AC4, y US-08 AC4-002 lo comprueba y pasa. El conflicto que describe el contexto es el anterior a ese commit. No hubo cambios de código, como preveía la opción 1.

---

## ADR-G-03. Bloques exclusivos por área: dónde se prueban

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-02 AC4 y AC7, US-05 AC6 |
| Casos afectados | US-02 AC4-007 y AC7-003 (retirados en `c8f2537`); US-05 AC6-002 a AC6-004 |

**Contexto.** US-02 AC4 pide que la selección de área sea "consistente con la disponibilidad-exclusividad de los bloques" y US-02 AC7 habla de "bloques disponibles según su rol seleccionado". US-05 AC6 implementó después los bloques reservados para algunas áreas (`Bloque.areas`) y los prueba. US-02 AC4-007 y AC7-003 siguen marcados como pendientes con notas que ya no son ciertas: "el sistema no tiene bloques exclusivos por área" y "los bloques no se habilitan por área o rol".

**Opciones.**

1. **Implementar los casos de US-02.** US-02 AC4-007 y AC7-003 se escriben con la funcionalidad actual. Hay dos historias probando lo mismo desde el asistente; un defecto falla en ambas.
2. **Darlos por cubiertos en US-05.** Se retiran US-02 AC4-007 y AC7-003 y se anota en US-02 que la exclusividad la prueba US-05 AC6. Hay que aclarar también que "rol" en US-02 AC7 se refiere al área elegida.

**Propuesta.** Opción 2, aclarando en US-02 AC7 que "rol" se refiere al área elegida. Evita casos duplicados.

**Decisión.** Aceptada (2026-12-18): opción 2. La exclusividad se prueba solo en US-05 AC6, y «rol» en US-02 AC7 se refiere al área elegida.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-02 AC4 y AC7 dicen que la exclusividad se prueba en US-05 AC6, y AC7 habla del área académica seleccionada y no del rol. US-02 AC4-007 y AC7-003, que el contexto describe como pendientes, se retiraron en ese commit. US-05 AC6-002 a AC6-004 pasan.

---

## ADR-G-04. Solicitud que supera un límite: rechazo o marca

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-04 AC6 y AC7; repercute en US-02 (asistente) y US-07 (panel del validador) |
| Casos afectados | US-04 AC6-001 (`decision_pendiente`), US-04 AC7-003 (reescrito), US-04 AC7-001 (implementado con la marca de `758fc2d`), US-07 AC1-008 |

**Contexto.** El panel de Reglas dice que una solicitud que supera el tope mensual o el máximo de bloques "llega marcada al validador". US-04 AC7-003 pide rechazarla en el servidor. Hoy el asistente acepta más bloques que el máximo y la marca no existe.

**Opciones.**

1. **Rechazar en el servidor.** El asistente de US-02 no deja avanzar e informa el límite. US-04 AC7-003 y AC6-001 verifican el rechazo. Cambia el texto del panel de Reglas.
2. **Aceptar y marcar.** La solicitud se registra con una marca que el validador ve en su panel (US-07). Hay que agregar un caso en US-07 (la marca se muestra) y reescribir US-04 AC7-003.
3. **Mixto.** El máximo de bloques por solicitud se rechaza (es un límite del formulario) y el tope mensual se marca (es una decisión del validador).

**Propuesta.** Opción 3: el máximo por solicitud es un dato del formulario y el tope mensual depende de criterio humano. Requiere decidir antes ADR-G-07.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 2. Tanto el máximo de bloques por solicitud como el tope mensual se marcan: la solicitud se registra y el validador ve la marca.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-24. Actualización.** Por confirmar (auditoría de US-04 en `de79529`). `758fc2d` (PR #69) marcó las dos cosas: el tope mensual (`sobre_tope_mensual`, «Supera el tope mensual» en el panel del validador) y también el máximo de bloques por solicitud (`sobre_bloques_por_solicitud`). Lo segundo es la opción 2, no la 3 aceptada: con el máximo en 2, el asistente acepta 3 bloques, avisa en el paso 3 y registra la solicitud. Reglas dice además «Por encima de este número también llega marcada». US-04 AC7-003 falla por eso (su Observación QA, Alta). El equipo confirma la opción 3 y se corrige el código, o reabre este ADR; si elige marcar, se reescriben US-04 AC7 y AC7-003 y el defecto desaparece. US-04 AC7-001 ya no está pendiente: la marca del tope mensual existe.
- **2026-12-29. Falta para Aplicado.** Confirmar el punto anterior, que sigue igual en `ca92549`: el máximo por solicitud se marca, y US-04 AC7-003 falla. La marca del tope mensual ya cumple la opción 3, y US-04 AC7-001 pasa.
- **2026-12-29. Decisión cambiada.** Desde el 2026-12-18 valía la opción 3: rechazar la solicitud que supera el máximo de bloques y marcar la que supera el tope mensual. Ahora se marcan las dos, como hace el sistema desde `758fc2d`. El cambio viene de conversaciones del equipo y del cliente, y no quedó anotado de cuál de los dos ni su fecha.
- **2026-12-29. Falta para Aplicado.** Reescribir US-04 AC7 y AC7-003, que todavía piden el rechazo, y agregar en US-07 el caso de la marca. Con eso AC7-003 deja de ser un defecto: se quitan su Observación QA, su etiqueta `vigilar_en_produccion` y su fila en ADR-G-38. También hay que corregir el comentario de `src/configuracion/models.py`, que da este punto por confirmar.
- **2026-12-29. Aplicado.** US-04 AC7 y AC7-003 piden la marca, y US-07 AC1-008 prueba que el validador distingue la solicitud que supera el máximo, la que supera los dos límites y la que no supera ninguno. AC7-003 salió de la lista de ADR-G-38.

---

## ADR-G-05. Qué cuenta como inasistencia

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-15 AC6; repercute en US-03 (no confirmar a tiempo), en el historial del solicitante (US-09 AC5), en las sanciones (US-10 y US-12, con documento de casos) y en la distribución de solicitudes por estado (US-18 AC3) |
| Casos afectados | US-15 AC6-001, AC6-003 y AC6-004 (fallaban hasta `313e7a0`; ajustados el 2026-12-29), AC6-002 (asistencia sin inasistencia, pasa); US-09 AC5-003 (las otras dos causas, pasa); US-18 AC3-003 (pendiente de implementación) |

**Contexto.** US-15 AC6 dice que la ausencia marcada en el check-out queda como inasistencia. Hoy el sistema solo cuenta como inasistencia la reserva no confirmada a tiempo y la cancelada en su semana (`Solicitud.objects.inasistencias()`), así que la ausencia del check-out no suma y no llega a las sanciones. Ningún criterio dice si se cuenta por reserva o por bloque. Al aplicar la decisión hay que ajustar también `docs/uso.md` (sección del check-out): dice "Registrar inasistencia no aplica sanciones automáticas en este flujo", y se puede leer como que la ausencia no cuenta para las sanciones. Tiene que decir que sí cuenta como inasistencia, aunque la sanción no sea automática.

La distribución por estado de US-18 muestra las inasistencias. Si reutiliza `Solicitud.objects.inasistencias()` antes de que se corrija US-15 AC6-001, mostrará de menos: con una inasistencia por cada una de las tres causas, la consulta devuelve 2 y no 3 (auditoría de US-18 en `4792cf3`). Conviene corregir US-15 antes de hacer la página.

**Opciones.**

1. **Lista cerrada y conteo por reserva.** Cuentan la ausencia en el check-out, no confirmar a tiempo y cancelar en la misma semana; una reserva de varios bloques es una sola inasistencia. Coincide con US-15 AC6-004.
2. **Igual, pero por bloque.** Una reserva de 3 bloques con ausencia suma 3. Cambia el oráculo de US-15 AC6-004 y endurece las sanciones.
3. **Solo el check-out.** No confirmar a tiempo deja de ser inasistencia. Cambia las sanciones actuales.

**Propuesta.** Opción 1.

**Decisión.** Aceptada (2026-12-18): opción 1. Cuentan las tres causas, y una reserva de varios bloques es una sola inasistencia.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Actualización.** `313e7a0` (PR #83) cuenta la ausencia del check-out y ajusta `docs/uso.md`. Lo hace cuando vence el plazo de 10 minutos para corregir el check-out, porque antes el autor todavía puede cambiarla (US-15 AC4). Los tres casos miraban las inasistencias apenas enviado el check-out y por eso seguían fallando: ahora adelantan el reloj a 10 minutos y 1 segundo y pasan. Lo que esperan no cambia.

  Queda por confirmar una regla que agregó ese commit: si la persona faltó solo a algunos bloques de la reserva, no cuenta como inasistencia. Ni US-15 AC6 ni esta decisión lo dicen, y ningún caso lo prueba.

  El contexto es anterior a `313e7a0`. `Solicitud.objects.inasistencias()` ya cuenta las tres causas, así que la ausencia llega a las sanciones y la página de US-18 puede usar esa consulta. La ausencia recién cuenta cuando vence el plazo para corregir el check-out.
- **2026-12-29. Actualización.** El código citaba «US-03 AC6», que no existe, para la reserva cancelada en su semana. Ahora cita US-15 AC6 y este ADR (ADR-G-39).
- **2026-12-29. Falta para Aplicado.** Que el equipo confirme la regla de la ausencia parcial y que se escriba en US-15 AC6 con su caso.
- **2026-12-29. Actualización.** US-15 AC6-001, AC6-003 y AC6-004 pasan en los 15 commits medidos desde `8849f74` (auditoría de US-15 en `485e6c5`). Sigue sin confirmar la regla de la ausencia parcial: el código la aplica, el criterio no la dice y ningún caso la prueba.

---

## ADR-G-06. Otros parámetros configurables

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-04 AC6 (pregunta abierta); repercute en US-02 (al solicitar) y US-07 (al resolver) |
| Casos afectados | US-04 AC6-001 a AC6-003 (`decision_pendiente`); AC1-006, AC2-001 y AC2-002 (anticipación máxima) |

**Contexto.** US-04 AC6 dice: "¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes." El tope por usuario existe en Reglas (por defecto 8) pero no se aplica (ADR-G-04). Los otros dos no existen. Desde `758fc2d` (PR #69), Reglas tiene además la «Anticipación máxima» (`meses_anticipacion`, 4 meses por defecto, de 1 a 12), que ningún criterio pide: hay que decidir si entra a AC1, como parámetro mínimo, o a AC6 (auditoría de US-04 en `de79529`).

**Opciones.** Se elige una para cada candidato:

1. **Entra.** Hay que fijar con qué valor por defecto y dónde se aplica.
2. **No entra.** Se retira de AC6 junto con su caso.

| Candidato | Si entra, se aplica en | Caso |
| --- | --- | --- |
| Tope de reservas por usuario | Asistente de US-02 o panel de US-07 (ADR-G-04) | US-04 AC6-001 |
| Duración mínima de una reserva | Asistente de US-02 (mínimo de bloques) | US-04 AC6-002 |
| Periodicidad de resolución | Panel de US-07 (plazo para resolver) | US-04 AC6-003 |
| Anticipación máxima (ya existe en Reglas) | Asistente de US-02 (último mes que se puede pedir) | US-04 AC1-006, AC2-001 y AC2-002 la cubren como parámetro |

**Propuesta.** Cerrar AC6 con la lista que el cliente confirme y reescribirlo como criterio, no como pregunta.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-29. Actualización.** El contexto dice que el tope por usuario no se aplica, y ya no es así: desde `758fc2d` (PR #69) la solicitud que lo supera llega al validador con la marca «Supera el tope mensual» (ADR-G-04). Los otros dos candidatos siguen sin existir. Si el candidato de AC6 es este mismo tope se decide en ADR-04-02.

---

## ADR-G-07. Límite de bloques por oficina y por persona

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-04 AC7; repercute en US-02 (al solicitar) y US-05 (si "oficina" es el área académica) |
| Casos afectados | US-04 AC7-001 (hoy pasa), AC7-002 (pendiente de implementación) y AC7-003 (hoy falla) |

**Contexto.** US-04 AC7 dice solo "limite de bloques por oficina y persona". Los casos interpretaron "oficina" como área académica y escribieron tres límites: por persona al mes (AC7-001), por área (AC7-002) y por solicitud (AC7-003). El criterio no da el período ni qué pasa al superarlo (ADR-G-04).

**Opciones.** El criterio no da alternativas. Hay que responder tres preguntas:

1. **Qué es una "oficina":** el área académica (US-05) u otra unidad.
2. **En qué período se cuenta cada límite:** mes, semana o solicitud.
3. **Qué solicitudes cuentan:** las pendientes y las aceptadas, o solo las aceptadas.

**Propuesta.** Oficina = área académica; límites por mes calendario contando pendientes y aceptadas, para que no se pueda saturar la bandeja del validador.

**Decisión.** Aceptada (2026-12-18): oficina es el área académica, y los límites son por mes calendario y cuentan las solicitudes pendientes y las aceptadas.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-04 AC7 tiene la decisión desde `c8f2537`, y el límite por persona funciona desde `758fc2d` (PR #69). Falta el límite por área (US-04 AC7-002), que no está implementado. US-04 AC7-003 falla por lo que hay que confirmar en ADR-G-04.
- **2026-12-29. Actualización.** ADR-G-04 ya no está por confirmar: el máximo por solicitud se marca y no se rechaza. US-04 AC7-003 falla porque todavía pide el rechazo, y hay que reescribirlo.

---

## ADR-G-08. Términos vacíos y evidencia de la aceptación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-02 AC10, US-04 AC5 |
| Casos afectados | US-02 AC10-007 (pendiente de implementación), US-04 AC5-001 a AC5-004. US-02 AC10-006, que nombran el contexto y las opciones, se retiró en `c8f2537`; hoy los términos vacíos los prueba US-04 AC5-004 |

**Contexto.** US-02 AC10 dice que la solicitud solo se ingresa si se aceptaron los términos. Si el administrador deja vacío el texto (US-04 AC5), hoy el asistente ofrece la casilla y registra la solicitud. US-02 AC10-006 pide "un comportamiento definido" y, mientras no se decida, espera que no se ofrezca la casilla ni se registre la solicitud; por eso falla. Tampoco está decidido si se guarda constancia de la aceptación y de la versión aceptada.

**Opciones.**

*Para el texto vacío:*

1. **El panel no deja guardar términos vacíos** (US-04 AC5). Se agrega un caso en US-04 AC5 y US-02 AC10-006 deja de poder darse.
2. **El asistente bloquea las solicitudes mientras estén vacíos** (US-02 AC10). US-02 AC10-006 verifica el bloqueo.

*Para la evidencia de la aceptación:*

3. **Guardar en cada solicitud** la fecha de aceptación y la versión de los términos.
4. **No guardar nada** y retirar US-02 AC10-007.

**Propuesta.** Opciones 1 y 3: impedir el error en su origen y dejar trazabilidad de qué aceptó cada solicitante.

**Decisión.** Aceptada (2026-12-18): opciones 1 y 3.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** La opción 1 está hecha: desde `2b633d7` el panel rechaza los términos vacíos, y US-04 AC5-004 pasa. Falta la opción 3, la evidencia: la solicitud no guarda cuándo se aceptaron los términos ni qué versión (US-02 AC10-007).

---

## ADR-G-09. Plazo de confirmación: fijo o configurable

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Valor sin criterio |
| Propone | QA |
| Criterios | US-03 AC1 ("a dos días"), US-04 AC1 ("el plazo de confirmación previa" es configurable) |
| Casos afectados | US-03 AC1-001 a AC1-006, US-04 AC1-005 |

**Contexto.** US-03 AC1 fija "a dos días". US-04 AC1 pide que el plazo de confirmación previa sea configurable, y los casos de US-03 usan 2 como valor por defecto de ese parámetro (US-03 AC1-006).

**Opciones.**

1. **Configurable, 2 por defecto.** Se reescribe US-03 AC1 como "a la distancia configurada (2 días por defecto)". Es lo que hacen hoy los casos y el código.
2. **Fijo en 2.** Se quita el parámetro del panel y US-04 AC1-005; US-03 AC1-006 deja de tener sentido.

**Propuesta.** Opción 1.

**Decisión.** Aceptada (2026-12-18): opción 1. El plazo es configurable, con 2 días por defecto.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** El plazo ya es configurable, con 2 por defecto, y US-03 AC1 lo dice desde `c8f2537`. No se da por aplicado porque el código cuenta días corridos y no hábiles: US-03 AC1-001 y AC1-006 y US-04 AC1-005 fallan por eso (ADR-G-25).

---

## ADR-G-10. Puerta de ingreso frente a roles de la cuenta

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-01 AC3 ("panel principal de reservas"), US-08 AC5 (acceso según el rol) |
| Casos afectados | US-01 AC3-006, AC3-007; US-07 AC1-004; US-08 AC5-003, AC5-005, AC5-007 |

**Contexto.** Cada rol tiene su propia puerta de ingreso. Los casos suponen que una cuenta con varios roles va al panel de la puerta por la que entró (US-01 AC3-007) y que no puede ingresar por la puerta de un rol que no tiene (US-08 AC5-005). US-01 AC3 solo habla del solicitante.

**Opciones.** El criterio no da alternativas. Hay que responder dos preguntas:

1. **Si la puerta manda sobre los roles al ingresar**, que es la regla actual.
2. **Qué ve en la raíz `/` una cuenta con varios roles:** el panel del primer rol, un selector de paneles u otro.

**Propuesta.** Confirmar la regla actual y escribirla en US-08 AC5, que es el criterio de acceso por rol; US-01 AC3 queda solo para el solicitante.

**Decisión.** Aceptada (2026-12-18): la puerta manda al ingresar, y en la raíz `/` se abre el panel del primer rol.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** US-08 AC5 responde las dos preguntas desde `c8f2537`: la puerta manda al ingresar, y en la raíz `/` se abre el panel del primer rol, en el orden administrador, validador, personal de apoyo y solicitante. US-08 AC5-007 se agregó después, en `6ba846a`, para probar las dos reglas con la puerta del validador. Los casos afectados pasan.

---

## ADR-G-11. Qué es la prioridad de una solicitud

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-02 AC3 ("prioridad de la solicitud"); repercute en US-05 (las áreas tienen prioridad) US-06 AC4 (orden de la disputa) y US-07 AC2 (orden de las solicitudes en competencia) |
| Casos afectados | US-02 AC3-009, US-07 AC2-004 |

**Contexto.** US-02 AC3 nombra la "prioridad de la solicitud" sin decir de dónde sale. Los casos suponen que es la prioridad del área académica de la solicitud y que sirve para ordenar las solicitudes en competencia y sugerir cuál aprobar.

**Opciones.**

1. **Sale del área.** Confirmar y escribirlo en US-02 AC3 y en US-05 (la prioridad como dato del área).
2. **La elige el solicitante.** Hay que agregar el campo al asistente y reescribir US-02 AC3-009 y US-07 AC2-004.
3. **Combina área y otro dato** (cargo, tipo de actividad). Hay que definir la fórmula.

**Propuesta.** Opción 1: es lo implementado y evita que cada solicitante se asigne la máxima prioridad.

**Decisión.** Aceptada (2026-12-18): opción 1. La prioridad de una solicitud es la de su área.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-02 AC3 dice que la prioridad es la del área y que el solicitante no la elige, y US-05 AC1 la incluye como dato del área. Los dos casos pasan. Quién edita esa prioridad se decidió aparte, en ADR-05-05.

---

## ADR-G-12. Concurrencia en las pruebas

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-01 AC3 y AC5, US-02 AC5 y AC9, US-03 AC4, US-07 AC1 y AC3, US-08 AC2, AC6 y AC9, US-09 AC1 y AC3, US-11 AC1, US-12 AC3 y AC5, US-15 AC3 y AC4, US-20 AC1 |
| Casos afectados | En secuencia: US-03 AC4-005, US-07 AC3-003, US-08 AC2-004, US-08 AC6-004, US-09 AC3-002, US-12 AC3-005 y AC5-004, US-15 AC4-002, US-20 AC1-006. Con hilos, de concurrencia: US-02 AC5-007, US-01 AC5-012, US-07 AC3-006 y US-15 AC4-005. Con hilos, de carga: US-01 AC3-008, US-02 AC5-008 y AC9-009, US-07 AC1-007, US-08 AC9-003, US-09 AC1-007, US-11 AC1-006 y US-15 AC3-006 |

**Contexto.** Los casos de "dos acciones a la vez" las reproducen en secuencia: el segundo actor usa la pantalla de antes. El código bloquea filas en la base (`SELECT … FOR UPDATE`), pero las pruebas no fuerzan el choque real. El doble envío simultáneo del paso 3 de US-02 lo cubre AC5-007 con hilos. De `8d11c4c` a `50acfac` fallaba de forma intermitente: dos envíos simultáneos registraban dos solicitudes. Desde `63c714a` (PR #60, auditoría de US-10) pasa siempre, porque `guardar_solicitud_completa` bloquea la cuenta (`Usuario.objects.select_for_update()`) para que una sanción y un envío no se crucen, y ese bloqueo también serializa dos envíos de la misma cuenta. La protección depende de esa línea: si se quita, la carrera vuelve y solo AC5-007 la detecta (en PostgreSQL; en SQLite se salta). Conviene un comentario en el código que diga que el bloqueo también protege US-02 AC5. Con concurrencia real en US-08 AC6-004, cada transacción bloquea a un administrador y espera al otro: PostgreSQL podría cortarlo como *deadlock*, con un error 500 en vez del mensaje; probarlo requiere la opción 2.

**Opciones.**

1. **Aceptar la simulación en secuencia** y dejarlo escrito en las notas de cada caso (ya lo está).
2. **Agregar pruebas con hilos** (`TransactionTestCase`) para los casos de concurrencia y un caso nuevo en US-02 AC5. Son más lentas y no se miden con la herramienta igual que las demás (no usan la transacción de cada test).

**Propuesta.** Opción 1 para los casos actuales y un caso con hilos solo para el doble envío de US-02 (AC5-007), cuya protección depende de un bloqueo escrito para otra historia.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1 para los casos que ya existían y opción 2 para once casos nuevos, tres de concurrencia y ocho de carga. Con US-02 AC5-007, que ya usaba hilos, son doce.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** US-02 AC5-007 existe desde `c8f2537` y usa hilos; los demás casos reproducen el choque en secuencia. Los que corren en SQLite pasan. AC5-007 solo corre en PostgreSQL: su último resultado es el de la medición en `de79529`, y pasa.

  El comentario en el código que recomienda el contexto no se escribió: el de `guardar_solicitud_completa` (`src/solicitudes/services.py`) explica el bloqueo solo por la sanción de US-10. No era parte de la decisión, pero la recomendación sigue vigente.
- **2026-12-29. Decisión cambiada.** Hasta hoy valía la opción 1 para todos los casos, menos US-02 AC5-007. QA pidió pruebas de carga y de concurrencia, que no se pueden reproducir en secuencia. Los casos en secuencia no cambian. Los nuevos están escritos, pero todavía no se han ejecutado: se miden en el ciclo QA siguiente.
- **2026-12-29. Actualización.** Los once casos nuevos se midieron en `485e6c5`, con PostgreSQL. Diez pasan. US-01 AC5-012 falla por un defecto del código: los intentos fallidos simultáneos se cuentan como uno (su Observación QA, Media).

---

## ADR-G-13. Pruebas de comportamiento en el navegador

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-01 AC2, US-02 AC7, US-06 AC1, AC4 y AC5, US-07 AC1 y AC2, US-09 AC3, US-13 AC3, US-14 AC5, US-15 AC8, US-16 AC1 y AC8, US-20 AC1 y AC2 |
| Casos afectados | US-01 AC2-002; US-02 AC7-006; US-06 AC1-005, AC4-001, AC4-002, AC5-001 y AC5-003; US-07 AC1-001, AC1-005, AC2-001 a AC2-005; US-09 AC3-001; US-13 AC3-001; US-14 AC5-001 (comprueba la clase `cancelada`, no el tachado); US-15 AC8-001 a AC8-004; US-16 AC1-001, AC8-001, AC8-002 y AC8-004; US-20 AC1-002, AC2-001 y AC2-002 |

**Contexto.** Parte del comportamiento lo dibuja el navegador (Alpine): el agrupamiento y el orden del panel del validador, el control de mostrar contraseña y, cuando exista, el respaldo del check-out sin conexión. pytest verifica los datos que entrega el servidor, no lo que ve el usuario.

En US-20, AC2-002 busca `preventDefault`, `showModal` y `requestSubmit` en el texto de `editor.js`. Tres cambios que anulan AC2 conservan esas palabras y pasan: publicar sin preguntar, que «Seguir editando» publique y que «Guardar y publicar» no haga nada. El script actual, ejecutado en Node con un DOM mínimo, cumple AC2 (auditoría de US-20 en `de79529`).

**Opciones.**

1. **Aceptar el contrato de datos** como cobertura y dejar US-15 AC8 como manual.
2. **Incorporar una herramienta de navegador** (por ejemplo Playwright) para estos casos. Requiere decidir cómo se miden con la herramienta QA, que hoy trabaja con pytest y sus fases.
3. **Ejecutar el script de la página en Node, con un DOM mínimo** (2026-12-29). Django sirve la página y Node ejecuta el mismo `reporte.js` del commit que se mide. No instala nada, pero solo imita lo que ese script usa.

**Propuesta.** Opción 1 hasta que se implemente US-15 AC8, que no tiene alternativa; entonces evaluar la opción 2.

**Decisión.** Aceptada (2026-12-18): opción 1 hasta que se implemente US-15 AC8; entonces se evalúa la opción 2.

Aceptada (2026-12-29): opción 3 para US-15 AC8 y US-16 AC8, porque el respaldo ya existe en parte (`1d16fb9`) y hay que medirlo. Los demás casos siguen con la opción 1. La opción 2 queda descartada por ahora: pide un navegador en cada equipo y en los 86 commits que mide la herramienta QA.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** La decisión vale hasta que se implemente US-15 AC8, y hoy no lo está. Cuando se implemente, hay que evaluar la opción 2. US-16 AC8 pide el mismo respaldo y espera lo mismo.
- **2026-12-29. Aplicado.** Los siete casos de US-15 AC8 y US-16 AC8 que esperaban esta decisión se ejecutan con `src/uso/checkout/tests/navegador.py`. Hace falta `node` en el PATH; la imagen de CI (`ubuntu-latest`) ya lo trae. Si el respaldo pasa a usar IndexedDB o un service worker, hay que agregarlos a esa ayuda.
- **2026-12-29. Actualización.** La opción 3 se usa también en US-16 AC1-001 (auditoría de US-16 en `485e6c5`). El caso comprobaba que la página cargara `reporte.js`, no lo que hace: con un script que nunca muestra el reporte, seguía pasando. Ahora ejecuta el script con la misma ayuda.

---

## ADR-G-14. Textos de funcionalidades no implementadas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-01 AC7, US-02 AC8; vale para todo caso con un texto que su criterio no fija |
| Casos afectados | US-01 AC7-001 a AC7-008, US-02 AC8-001 a AC8-008. La misma regla la citan US-01 AC6-002; US-03 AC3-002; US-13 AC4-008 y AC5-002; US-15 AC3-001; US-16 AC3-001, AC4-001 y AC7-001; US-19 AC1-006, AC4-001 y AC6-001 |

**Contexto.** Estos casos se escribieron antes de que existan las pantallas: sus oráculos dicen "se rechaza" o "se acepta" sin el texto exacto del mensaje. El ciclo QA pide literales en las aserciones (qa-1, 8.4).

**Opciones.**

1. **Quien implementa la funcionalidad escribe los literales** en el caso (`.md` y `.py`) en el mismo pull request, antes de medir.
2. **QA define los textos ahora** y la implementación los usa tal cual.

**Propuesta.** Opción 1, con revisión de QA en el pull request.

**Decisión.** Aceptada (2026-12-18): opción 1, con revisión de QA en el pull request.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** Es una regla para quien implemente: sigue en Aceptado mientras haya casos sin sus literales. Los de US-01 AC7 y US-02 AC8 continúan pendientes de implementación. US-04 AC5-004, que `2b633d7` hizo pasar, tiene el texto exacto del error desde `b654ddc`.

---

## ADR-G-15. Ítems mínimos del listado de check-out

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-15 AC1 (ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad); US-20 AC1 (el administrador crea el formulario y agrega, edita o elimina sus ítems) |
| Casos afectados | US-15 AC1-002; US-20 AC1-004 (no exige ítems mínimos) |

**Contexto.** US-15 AC1 fija los ítems del checklist. US-20 AC1 deja que el administrador cambie el listado, y US-15 AC1-002 prueba solo el listado por defecto. Hoy nada impide publicar un listado sin esos ítems. US-20 AC4 y AC5 sí fijan lo que el administrador no puede quitar: las observaciones, la imagen de integridad de la sala y la asistencia de los solicitantes.

**Opciones.**

1. **El sistema exige los ítems mínimos** al publicar un listado. Se agrega un caso (en US-20 o en US-15 AC1).
2. **Basta con el listado por defecto.** Se reescribe US-15 AC1: los ítems son los del listado inicial y el administrador puede cambiarlos.

**Propuesta.** Opción 2, si el cliente acepta que el listado es responsabilidad del administrador; si no, opción 1.

**Decisión.** Aceptada (2026-12-18): opción 2. Basta con el listado por defecto, y el administrador responde por sus cambios.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-18. Actualización.** Pasa al archivo de US-15 como ADR-15-04, porque entonces solo se contaba esa historia.
- **2026-12-21. Actualización.** Vuelve a `adr-general.md` con su número original, ADR-G-15: al contar US-20 otra vez como historia (ADR-G-22), involucra a US-15 y a US-20.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-15 AC1 dice que los ítems son los del listado inicial y que el contenido queda bajo la responsabilidad del administrador. Los dos casos pasan.

---

## ADR-G-16. Duración y configuración del bloqueo temporal

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Propone | QA |
| Criterios | US-01 AC5; repercute en US-04 AC1 y AC2 (los parámetros se editan en el panel de Reglas) |
| Casos afectados | US-01 AC5-001 a AC5-011, US-04 AC2-002 |

**Contexto.** US-01 AC5 dice "bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos", sin decir cuánto dura el bloqueo. El sistema bloquea 15 minutos y los dos valores (intentos y minutos) se configuran en el panel de Reglas de US-04. US-01 AC5-011 verifica que se respetan los valores configurados y US-04 AC2-002 que se pueden editar.

**Opciones.**

1. **5 intentos y 15 minutos como valores por defecto, configurables.** Se reescribe US-01 AC5 con la duración y se aclara que son valores por defecto. Es lo implementado.
2. **5 intentos fijos, como dice el criterio.** Se quitan los dos parámetros del panel de Reglas; US-01 AC5-011 deja de tener sentido y US-04 AC2-002 pierde esos dos campos.

**Propuesta.** Opción 1.

**Decisión.** Aceptada (2026-12-18): opción 1. 5 intentos y 15 minutos por defecto, configurables.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Desde `c8f2537`, US-01 AC5 fija los 15 minutos y dice que los dos valores son configurables en Reglas. Los casos afectados pasan.

---

## ADR-G-17. Intentos de ingreso de una cuenta desactivada

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-01 AC5 (bloqueo tras 5 intentos fallidos), US-08 AC4 (cuenta desactivada) |
| Casos afectados | US-01 AC4-007; US-08 AC4-006 (hoy falla) |

**Contexto.** Hoy cada intento de ingreso de una cuenta desactivada cuenta como fallido, aunque la contraseña sea correcta: suma `intentos_fallidos` y, al quinto, fija `bloqueado_hasta`. Ningún criterio dice si debe ser así. La consecuencia está en US-08: reactivar la cuenta no limpia ese bloqueo, y el aviso del panel ("Puede volver a entrar con su contraseña.") es falso hasta que el bloqueo vence (Observación QA de US-08 AC4-006, Baja). US-01 AC4-007 no comprueba hoy qué pasa con el contador de una cuenta desactivada. Viene de la auditoría de US-01 y US-08 en `d9c19fc`; sigue igual en `de79529`.

La opción 2 se probó en una copia de `de79529` (auditoría de US-08): al reactivar se ponen en 0 los dos campos, US-08 AC4-006 pasa y ningún resultado de US-01 cambia (39 passed, 12 skipped).

**Opciones.**

1. **No acumula.** La puerta no cuenta los intentos de una cuenta desactivada. US-01 AC4-007 agrega esa aserción. La puerta hace distinto trabajo según el estado de la cuenta, que es la misma clase de diferencia de ADR-01-06.
2. **Acumula, y reactivar la limpia.** Al reactivar se ponen en 0 `intentos_fallidos` y `bloqueado_hasta`. US-01 AC4-007 afirma que acumula.

Con cualquiera de las dos se agrega a US-08 AC4 el caso de D-2: la cuenta recibe 5 intentos con su clave mientras está desactivada y, después de reactivarla, entra con su clave.

**Propuesta.** Opción 2: la puerta trata igual a todas las cuentas, como pide ADR-G-01, y el aviso de US-08 queda cierto.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-G-18. Cambios de la jornada frente a solicitudes ya enviadas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-04 AC3 ("no deben invalidar las ya enviadas"), US-17 AC4 (pedidos que quedan sin sala) |
| Casos afectados | US-04 AC3-002 (la pendiente se rechaza) y AC3-005 (la aprobada se cancela); US-17 AC4-002 (la reserva se cancela) y AC4-003 (el aviso a cada afectado) |

**Contexto.** US-04 AC3 dice que los cambios del panel "deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas". Al quitar o cambiar un bloque con pedidos encima, el sistema hace lo mismo que un bloqueo de US-17 AC4: primero muestra la lista de afectadas sin guardar nada y, al confirmar, rechaza las pendientes, cancela las aprobadas y avisa por correo (`agenda/views.py`, `editar_bloque`). Lo hace a propósito. El caso de uso CU-08 (curso 3a) solo dice que las solicitudes conservan su horario. Hoy US-04 AC3-002 certifica el rechazo de la pendiente: el test pasa, pero contra la letra de US-04 AC3. US-17 tiene documento de casos (`docs/tests/us-17-restringir-bloques.md`), y su AC4 ya dice que las reservas afectadas se cancelan. Viene de la auditoría de US-04 en `d9c19fc`.

**Opciones.**

1. **Manda US-04 AC3.** Las solicitudes ya enviadas conservan su horario y siguen su curso; el bloque queda vivo para esas fechas. Cambia el código de `agenda` y US-04 AC3-002 exige que la pendiente siga en revisión.
2. **Manda US-17 AC4.** Se reescribe US-04 AC3: los cambios se aplican a las solicitudes nuevas y, si dejan sin sala a solicitudes enviadas, el administrador las ve antes de confirmar; al confirmar, las pendientes se rechazan y las aprobadas se cancelan, con aviso. US-04 AC3-002 queda como está y se reescribe CU-08 (curso 3a).

**Propuesta.** Opción 2: es lo implementado, el administrador ve a quién afecta antes de confirmar y los solicitantes reciben aviso. Con la opción 1 quedarían reservas en un horario que la sala ya no ofrece.

**Decisión.** Aceptada (2026-12-22): opción 2. Es una decisión posterior al kickoff, que se añadió tras conversaciones con el cliente: por eso ningún criterio de US-04 ni de US-17 decía que se cancele una reserva. Vale para las dos historias:

- **US-04.** Cambiar el horario de un bloque o quitarlo de la jornada, con solicitudes encima, se hace en dos tiempos: el administrador ve primero las solicitudes afectadas y, al confirmar, las pendientes se rechazan, las aprobadas se cancelan y cada solicitante recibe un aviso por correo.
- **US-17.** Un bloqueo que afecta reservas aprobadas se advierte antes de confirmar (AC4) y, al confirmar, las reservas afectadas se cancelan y cada solicitante recibe un aviso por correo.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-22. Aceptado.** Se acepta la propuesta de QA. Quedaba pendiente reescribir US-04 AC3 en el backlog y en su documento de casos, y US-17 AC4 en el backlog; en el documento de casos de US-17 ya estaba (consumo de la auditoría de US-17 en `de79529`). El diagrama de casos de uso de US-04 citaba este ADR donde muestra la cancelación (ADR-G-24). El de US-17 lo citó hasta el 2026-12-27: desde entonces cita AC4, que ya la pide.
- **2026-12-28. Actualización.** CU-08, que nombran el contexto y la opción 2, es de la versión 0.1 de los casos de uso. ADR-G-22 la reemplazó por US-04, así que ya no hay que reescribirla.
- **2026-12-29. Falta para Aplicado.** US-04 AC3 ya dice lo que se decidió, en su documento de casos y desde `b654ddc`, y US-04 AC3-005 prueba la reserva aprobada que se cancela. Los cuatro casos afectados pasan. Falta copiar US-04 AC3 y US-17 AC4 en el backlog. El diagrama de US-04 todavía cita este ADR: con el criterio escrito, le corresponde citar AC3 (ADR-G-24).
- **2026-12-29. Actualización.** El diagrama de casos de uso de US-04 ya cita AC3. Solo falta el backlog.

---

## ADR-G-19. Qué vista es el registro de las resoluciones

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-07 AC5 ("Cada resolución debe quedar registrada con el validador, la hora y el motivo."); el historial de validación es de US-11 |
| Casos afectados | US-07 AC5-006 |

**Contexto.** US-07 AC5-006 lee la resolución en el historial de validación (`/validacion/historial/`), que es la vista de US-11. El panel de US-07 también muestra las resueltas, pero solo las del día. Si "el registro" de AC5 es el panel, el caso prueba otra historia y un cambio del historial bajaría la salud de US-07. US-11 tiene documento de casos (`docs/tests/us-11-historial-de-solicitudes-validador.md`), y sus AC1 a AC5 prueban el historial en sí: filtros, orden, permisos y solo lectura. Viene de la auditoría de US-07 en `d9c19fc`.

**Opciones.**

1. **El registro es el historial de US-11.** Se escribe en US-07 AC5. AC5-006 queda como está, y la prueba de la vista misma (filtros, orden, permisos) queda para US-11.
2. **El registro es el panel de US-07.** AC5-006 afirma las resueltas del panel y deja el historial a US-11.

**Propuesta.** Opción 1: el panel solo muestra lo resuelto en el día, y el historial es el único lugar donde la resolución queda a la vista después.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-G-20. Dónde ve el administrador los bloques sin check-out

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-15 AC7 ("para el personal técnico y el administrador"); US-14 AC1 y AC7 (el panel de bloques es del personal de apoyo) |
| Casos afectados | US-15 AC7-002 (hoy falla), AC7-003 |

**Contexto.** US-15 AC7 pide que un bloque sin check-out quede señalado como pendiente también para el administrador. El panel de bloques `/apoyo/` exige el rol de apoyo y lleva al administrador a `/apoyo/entrar/`; el historial de check-out solo lista los registrados, y ninguna otra vista del administrador muestra los pendientes: con una cuenta solo Administrador, el bloque sin check-out no aparece en ninguna de las 20 rutas probadas en `de79529`. Es un defecto real con cualquiera de las opciones (Observación QA de US-15 AC7-002, Alta); este ADR decide en qué vista se corrige. Hoy AC7-002 acepta cualquier "Pendiente" de dos páginas, y AC7-003 verifica la parte del administrador por la presencia del bloque en el historial. Viene de la auditoría de US-15 en `d9c19fc`.

**Opciones.**

1. **El administrador entra al panel de bloques de US-14.** Se escribe en US-14 (ADR-14-01 habla solo del personal de apoyo) y se prueba ahí su acceso. US-15 AC7-002 y AC7-003 se reescriben sobre la fila del bloque y su marca literal.
2. **Una vista del administrador muestra los pendientes**, por ejemplo el historial de check-out con los bloques terminados sin registro. US-14 no cambia; hay que definir la vista y la marca.

**Propuesta.** Opción 1: reutiliza una vista que ya muestra la marca "Pendiente" y que US-14 ya prueba. Al decidir, el oráculo de US-15 AC7-002 se ajusta a la vista elegida, y AC7-003 afirma que el bloque deja de estar pendiente también ahí.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-G-21. Cómo muestra el historial del solicitante una inasistencia

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-15 AC6 ("la reserva debe quedar registrada como inasistencia en el historial del solicitante"); el historial es Mis solicitudes (US-09) |
| Casos afectados | US-15 AC6-001 (falló hasta `313e7a0`, hoy pasa); US-09 AC5-003 |

**Contexto.** El historial del solicitante (`?vista=anteriores` de Mis solicitudes, US-09) dice "Confirmada" para una reserva a la que no asistió. US-15 AC6-001 verifica la inasistencia en la API del modelo (`Solicitud.objects.inasistencias()`), y hoy falla porque la ausencia del check-out no cuenta (ADR-G-05). Falta el oráculo visible que nombra el criterio, y para escribirlo hace falta el texto. US-09 prueba las causas de no confirmar a tiempo y de cancelar en la semana en AC5-003: `#E` con el texto actual "No confirmada (inasistencia)" y `#D` solo con la palabra "inasistencia". Viene de la auditoría de US-15 en `d9c19fc`.

**Opciones.**

1. **Una sola etiqueta**, por ejemplo "Inasistencia", para las tres causas de ADR-G-05.
2. **Una etiqueta por causa**: la ausencia en el check-out, la reserva no confirmada a tiempo y la cancelada en su semana. El solicitante sabe además por qué cuenta.

**Propuesta.** Opción 2, con el texto que escriba quien corrija AC6-001 y revise QA, como en ADR-G-14. US-15 AC6-001 suma el oráculo de la ausencia y US-09 AC5-003 exige el texto de las otras dos causas.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 2. Cada causa tiene su texto.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-29. Actualización.** Desde `313e7a0` el historial muestra «Ausente (inasistencia)» cuando la ausencia vale para todos los bloques. Es la opción 2, implementada sin que este ADR se decidiera. Ningún caso verifica todavía ese texto. Con ese commit la ausencia ya cuenta y US-15 AC6-001, que el contexto da por fallido, pasa. Sigue en Propuesto: que el código lo haga no reemplaza la decisión del equipo.
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Que US-15 AC6-001 compruebe «Ausente (inasistencia)», y que US-09 AC5-003 exija el texto exacto de las otras dos causas.
- **2026-12-29. Aplicado.** US-15 AC6-001 comprueba «Ausente (inasistencia)» y US-09 AC5-003 exige el texto exacto de las otras dos causas.

---

## ADR-G-22. Una historia, un caso de uso, con un solo actor iniciador

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA (la división de US-03) y el equipo (la de las demás historias) |
| Criterios | US-03 AC1 a AC4; US-06, US-07, US-08, US-11, US-12 y US-15; vale para todas las historias de `docs/casos-de-uso.md` |
| Casos afectados | Ninguno: los documentos de casos, las pruebas, los marcadores y los CSV de las historias no cambian |

**Contexto.** El documento de casos de uso trataba los casos de uso como una capa aparte (CU-01 a CU-13), derivada de las historias después del diseño. Sus fichas repetían los criterios y los casos de prueba, y quedaron atrasadas respecto de ellos. Se decidió que cada historia sea un caso de uso y que el documento conserve solo lo que no está en otro lado: los actores, quién inicia cada historia y cómo se relacionan las historias. La especificación de cada caso de uso son los criterios y los casos de prueba de su historia.

Un caso de uso tiene un solo actor iniciador, que persigue un objetivo. US-03 tiene dos. La tarea programada inicia el recordatorio (AC1 y AC2) y el solicitante inicia la confirmación o la cancelación (AC4). AC3 tiene una parte de cada uno: el mensaje lo envía el recordatorio, y sus botones los usa el solicitante.

*Las demás historias (2026-12-21).* La primera decisión dividió US-03, pero dejó como participante, sin división, al rol que hace parte de lo que hace otro: el Administrador que resuelve solicitudes (US-07) y consulta su historial (US-11). Al cubrir todos los criterios en los diagramas aparecieron más historias con dos o tres actores que inician casos de uso:

- US-07: el Validador, el Administrador (desde su pestaña Validación) y el Planificador de tareas (el vencimiento de AC6).
- US-08: el Administrador y el Superusuario (el rol de administrador, AC6).
- US-11: el Validador y el Administrador.
- US-12: el Administrador y el Personal de apoyo (el check-out que gatilla la sanción automática, AC8).
- US-15: el Personal de apoyo y el Administrador (los bloques pendientes, AC7).

Un diagrama con varios iniciadores no dice qué hace cada uno: el lector tiene que seguir las flechas para saber qué casos de uso son de quién.

**Opciones.**

*Para US-03 (2026-12-20):*

1. **Un caso de uso con dos iniciadores.** US-03 queda entera, con el Planificador de tareas y el Solicitante como iniciadores. Sería el único caso de uso con dos objetivos.
2. **Dividir US-03 en el documento de casos de uso**, con el número de la historia y una letra:
   - **US-03a. Recordar la confirmación de las reservas.** La inicia el Planificador de tareas. Abarca AC1, AC2 y la parte de AC3 sobre el mensaje: AC3-001, AC3-002 y AC3-005.
   - **US-03b. Confirmar o cancelar una reserva.** La inicia el Solicitante. Abarca la parte de AC3 sobre los botones (AC3-003 y AC3-004) y AC4.
   - AC3-005 protege el mensaje y también las páginas de la acción: lo citan las dos.

   La historia del backlog, su documento de casos y sus pruebas no se dividen.

*Para las demás historias con más de un actor (2026-12-21):*

3. **Mantener la primera decisión tal cual.** Se divide solo la historia con dos objetivos distintos (US-03); los demás iniciadores se dibujan juntos y se anotan como participación.
4. **Un actor iniciador por caso de uso.** Toda historia con más de un actor iniciador se divide con una letra por actor (a, b, c…), como US-03.

**Propuesta.** Opción 2, como regla para todas las historias:

- Cada historia es un caso de uso con un solo actor iniciador. Si tiene dos, se divide en el documento de casos de uso con el número de la historia y una letra (a, b…). Se conserva el número para que la trazabilidad con el documento de casos, las pruebas y el CSV de la historia no cambie.
- Dos historias de actores distintos que dependen una de otra no se fusionan: la dependencia se anota como precondición. Es el caso de US-20, donde el administrador define el formulario, y US-15, donde el personal de apoyo lo completa.
- Un rol al que el sistema le deja hacer parte de lo que hace otro no es un segundo iniciador: se anota como participación en la ficha de su actor. Es el caso del Administrador, que resuelve solicitudes y consulta su historial (US-07 y US-11) aunque el panel del validador es solo del rol Validador. La opción 4 reemplazó este punto (ver Historial).

La opción 4 la pidió el equipo.

**Decisión.** Aceptada (2026-12-20 y 2026-12-21): opciones 2 y 4. Vigente hoy:

- Cada caso de uso (`US-XX` o `US-XXa`) y su diagrama tienen un solo actor iniciador. Una historia con más de uno se divide con una letra por actor. La letra a es del actor del «Como»; en US-03 es del Planificador de tareas.
- Los actores que solo reciben algo (un correo, un aviso, un acceso) no cuentan: siguen a la derecha del diagrama de la parte que se lo entrega.
- Cada parte repite los casos de uso que comparte con otra: US-07a y US-07b tienen los mismos casos, cada uno con su actor. Entre todas las partes de una historia se cubren todos sus criterios.
- Un `<<extend>>` sobre el caso de uso de otra historia cuenta como iniciador al actor del caso base.
- Dos historias de actores distintos que dependen una de otra no se fusionan: la dependencia se anota como precondición.
- La división vale solo en `docs/casos-de-uso.md` y en sus diagramas: el documento de casos, las pruebas, el marcador y el CSV siguen siendo de la historia entera.

*Divisiones vigentes:*

| Historia | Partes |
| --- | --- |
| US-03 | US-03a Planificador de tareas; US-03b Solicitante |
| US-06 | US-06a Validador; US-06b Solicitante; US-06c Administrador |
| US-07 | US-07a Validador; US-07b Administrador; US-07c Planificador de tareas |
| US-08 | US-08a Administrador; US-08b Superusuario |
| US-11 | US-11a Validador; US-11b Administrador |
| US-15 | US-15a Personal de apoyo; US-15b Administrador |

**Historial.**

- **2026-12-20. Aceptado.** Se acepta la propuesta de QA, la opción 2, con sus tres puntos.
- **2026-12-21. Aplicado.** US-03 se divide en US-03a y US-03b en `docs/casos-de-uso.md`.
- **2026-12-21. Decisión cambiada.** A pedido del equipo se acepta la opción 4, porque es más clara. Reemplaza el tercer punto de la propuesta: un rol que hace parte de lo que hace otro sí es un iniciador, y tiene su propia parte. Se dividen US-07, US-08, US-11, US-12 y US-15. US-12 queda en US-12a, del Administrador, y US-12b, del Personal de apoyo: la sanción automática de AC8, como extensión del check-out. La letra a de US-03 es del Planificador de tareas porque su recordatorio era precondición de US-03b.
- **2026-12-22. Decisión cambiada.** ADR-G-24 retira US-12b: la sanción automática sale de US-12 AC8, que es una pregunta abierta (ADR-12-01). US-12 queda con un solo actor iniciador y no se divide.
- **2026-12-29. Actualización.** La alerta de la plataforma (US-03 AC2-002 a AC2-004) pasa de US-03a a US-03b. ADR-03-04 decidió que aparece cuando la reserva entra al plazo de confirmación, sin esperar la tarea, así que no la inicia el Planificador de tareas: la ve el Solicitante al entrar. US-03a conserva AC1, AC2-001 y la parte de AC3 sobre el mensaje, y deja de ser precondición de US-03b, que es la razón por la que lleva la letra a. Las letras no cambian, para no romper las referencias.
- **2026-12-29. Actualización.** US-06 ya tiene documento de casos, con dos «Como» y tres actores que inician algo:

  | Parte | Actor iniciador | Criterios |
  | --- | --- | --- |
  | US-06a | Validador, del primer «Como» | AC2 a AC7 |
  | US-06b | Solicitante, del segundo «Como» | AC2, AC3, AC8 y AC9 |
  | US-06c | Administrador, que define la prioridad de cada área | AC1 |

  US-06 nombra solo al validador como quien resuelve (AC4, AC5 y AC9), así que no hay una parte para el Administrador que resuelve solicitudes, como US-07b.
- **2026-12-29. Fusionado.** ADR-G-23, «Un actor iniciador por caso de uso: división de las historias», era la continuación de este ADR y se reúne aquí. Es el cambio de decisión del 2026-12-21.

---

## ADR-G-24. Lo que un criterio deja abierto no va en los diagramas de casos de uso

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | El equipo |
| Criterios | Vale para todas las historias de `docs/casos-de-uso.md`; retira US-12b (US-12 AC8) |
| Casos afectados | Ninguno: los documentos de casos, las pruebas, los marcadores y los CSV de las historias no cambian |

**Contexto.** La auditoría de los diagramas de casos de uso del 2026-12-22 encontró casos de uso y actores que ningún criterio respalda, o que eligen una opción de un criterio abierto:

- US-03b: el aviso al validador que aprobó una reserva que se cancela. Solo lo pide el caso US-03 AC4-002.
- US-04 y US-17: la cancelación de las reservas que un cambio de la jornada o un bloqueo deja sin sala (ADR-G-18).
- US-04: AC6 (otros parámetros) bajo «Configurar los parámetros», con AC6 como pregunta abierta (ADR-G-06).
- US-07a y US-07b: el aviso al solicitante cuya solicitud se aprueba. Solo lo pide el caso US-07 AC4-005.
- US-08a: la carga de cuentas desde una planilla, sin criterio (ADR-08-03).
- US-10: «Confirmar una reserva aprobada antes de la sanción», que elige la lectura del 20/10 de AC6, pendiente con el cliente.
- US-12b: la sanción automática al llegar al umbral de incidentes. AC8 es una pregunta, y que la sanción sea automática sale del supuesto del caso AC8-001.

**Opciones.** No se registraron: la regla se tomó directamente para resolver lo que encontró la auditoría.

**Propuesta.** No hubo una propuesta aparte: la regla la pidió el equipo.

**Decisión.** Aceptada (2026-12-22), a pedido del equipo:

- El diagrama dice solo lo que dicen los criterios. Lo que un criterio deja abierto (una pregunta, un pendiente con el cliente, dos lecturas posibles) no es un caso de uso ni un actor: el diagrama lo nombra en una nota que apunta al ADR con la ambigüedad.
- Lo mismo con las incompletitudes: un comportamiento que ningún criterio pide, aunque lo pida un caso de prueba o esté en el código, va en una nota que apunta a su ADR.
- Si el ADR no existe, se crea.
- Un ADR aceptado que agrega o cambia un comportamiento antes de que se reescriba el criterio, como una decisión posterior al kickoff acordada con el cliente, sí respalda un caso de uso: el caso cita en gris el ADR en lugar del criterio.
- US-12b se retira: su único criterio era AC8. US-12 vuelve a ser un solo caso de uso, del Administrador (ADR-G-22).

**Historial.**

- **2026-12-22. Aplicado.** Cambios en los diagramas:

  | Diagrama | Qué cambia | ADR |
  | --- | --- | --- |
  | US-03b | Salen el Validador y el Servidor de correo (aviso de la cancelación) | ADR-03-03 (nuevo, propuesto) |
  | US-04 | La cancelación por un cambio de la jornada cita el ADR. AC6 y el registro de la jornada pasan a notas | ADR-G-18 (aceptado), ADR-G-06, ADR-04-01 |
  | US-07a, US-07b | Sale la flecha del aviso desde «Aprobar una solicitud» | ADR-07-04 (nuevo, propuesto) |
  | US-08a | La carga desde una planilla cita el ADR | ADR-08-04, hoy en ADR-08-03 (aceptado) |
  | US-10 | Sale «Confirmar una reserva aprobada antes de la sanción» | ADR-10-02 (nuevo, propuesto) |
  | US-12 | Sale US-12b; AC8 pasa a una nota | ADR-12-01 (nuevo, propuesto) |
  | US-17 | La cancelación de las reservas afectadas cita el ADR | ADR-G-18 (aceptado) |
- **2026-12-27. Actualización.** Aplicación a las historias nuevas. US-13, US-16, US-18 y US-19 ya tienen documento de casos y diagrama. Cada una tiene un solo actor iniciador, así que ninguna se divide (ADR-G-22). La misma regla da estos cambios:

  | Diagrama | Qué lleva | ADR |
  | --- | --- | --- |
  | US-12 | Nota nueva: qué cuenta como un incidente | ADR-G-29 (propuesto) |
  | US-13 | Notas: si el personal de apoyo entra, cuándo un reporte derivó en una sanción, cuántos reportes hay por check-out y desde cuándo se sanciona | ADR-13-03, ADR-13-02, ADR-G-29 y ADR-G-30 (propuestos) |
  | US-15a | Notas nuevas: la corrección con un incidente ya enviado y el envío diferido sin fotos | ADR-G-30 y ADR-G-31 (propuestos) |
  | US-16 | Notas: el tipo y la cantidad de reportes, la corrección, el envío diferido y el aviso. El Servidor de correo no se dibuja, porque el canal está abierto | ADR-G-29, ADR-G-30, ADR-G-31 y ADR-16-01 (propuestos) |
  | US-17 | La cancelación deja de citar el ADR: AC4 ya la pide | ADR-G-18 (aceptado) |
  | US-18 | AC8 va en una nota | ADR-G-33 (propuesto) |
  | US-19 | AC7 va en una nota. Otra dice que está abierto qué guarda el registro y quién lo ve | ADR-19-04 y ADR-19-03 (propuestos) |
  | US-20 | Nota nueva: las consultas del check-out sin criterio | ADR-G-35 (nuevo, propuesto) |
- **2026-12-29. Actualización.** Los casos vuelven a citar el criterio. Los criterios que faltaban ya están escritos, así que ningún diagrama cita un ADR en lugar de un criterio:

  | Diagrama | Qué cambia | ADR |
  | --- | --- | --- |
  | US-04 | «Rechazar o cancelar las solicitudes afectadas» cita AC3 | ADR-G-18 (aceptado) |
  | US-08a | «Cargar cuentas desde una planilla» cita AC8 y AC9; el correo de la cuenta nueva, AC1 y AC9 | ADR-08-03 (aceptado) |
  | US-03a, US-03b | La alerta pasa a US-03b, con una nota que explica por qué no depende del recordatorio | ADR-03-04 (aplicado) |
  | US-06a, US-06b, US-06c | Nuevos, con todos sus criterios | ADR-G-22 (aplicado) |

---

## ADR-G-25. Plazo de confirmación: hora de la tarea, fin de semana y feriados

| Campo | Valor |
| --- | --- |
| Estado | Aceptado en parte |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-03 AC1 ("identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días"); US-04 AC1 (el plazo de confirmación es configurable, ADR-G-09); los feriados se cargan como bloqueos de US-17 |
| Casos afectados | US-03 AC1-001, AC1-002 y AC1-006 (hoy fallan), AC1-004 (pasa); US-04 AC1-005 (hoy falla) |

**Contexto.** La tarea `recordar_confirmaciones` corre cada hora en el contenedor de tareas y una marca impide avisar dos veces la misma reserva (AC1-004). Los casos contaban "a dos días" como días corridos. Con días corridos, el aviso de una reserva del lunes cae el sábado, y el de una del martes, el domingo.

*Los feriados (2026-12-24).* La primera decisión cuenta el plazo en días hábiles. La corrección salta sábados y domingos, pero no dice qué pasa con un feriado. En el sistema, un feriado solo existe como un bloqueo de la agenda con el motivo Feriado (US-17), y nada cuenta días hábiles. Hoy `recordar_confirmaciones` cuenta días corridos y tres casos fallan (Observación QA de US-03 AC1-001, Alta). Ningún caso prueba un plazo que cruza un feriado. Viene de la auditoría de US-03 en `de79529`.

**Opciones.**

*Para la hora del aviso (2026-12-18):*

1. **Basta correr la tarea cada hora.** El primer aviso sale en la primera hora del día.
2. **Una hora fija**, por ejemplo las 08:00.

*Para el fin de semana (2026-12-18):*

3. **Días corridos.** El aviso puede caer en fin de semana.
4. **Días hábiles.** La reserva del lunes se avisa el jueves anterior.

*Para los feriados (2026-12-24):*

5. **Los feriados no cuentan como hábiles.** Un día completo bloqueado con el motivo Feriado se salta igual que un sábado. Se escribe en US-03 AC1 y se agrega un caso con un feriado dentro del plazo. Si el feriado se carga tarde, el plazo de las reservas cercanas cambia.
6. **Solo se saltan sábados y domingos.** Se escribe en US-03 AC1. Un aviso puede caer en un feriado.

**Propuesta.** Opciones 2 y 4: correr cada hora pero enviar desde una hora fija (para no mandar correos de madrugada) y contar días hábiles, porque la sala solo funciona de lunes a viernes. Los dos cambios afectan los oráculos de AC1-001 y AC1-002. Al aplicarla, actualizar `docs/casos-de-uso.md` (CU-05): su "Estado" no menciona los fallos de AC1 y sus "Comentarios" dicen que correr la tarea cada hora cumple, sin la regla de la hora fija.

Para los feriados, opción 5: la sala no funciona en un feriado cargado, y es la misma razón por la que se dejó fuera el fin de semana.

**Decisión.** Aceptada en parte:

- *Decidido (2026-12-18).* Opciones 2 y 4: el aviso sale desde una hora fija y el plazo se cuenta en días hábiles.
- *Pendiente.* Si un feriado cuenta como día hábil: opción 5 o 6.

**Historial.**

- **2026-12-18. Propuesto.** Como ADR-03-01, sobre la hora del aviso y el fin de semana.
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA, las opciones 2 y 4.
- **2026-12-24. Reabierto.** La auditoría de US-03 encuentra que «días hábiles» no dice nada de los feriados. Se abrió este ADR con las opciones 5 y 6.
- **2026-12-28. Actualización.** `docs/casos-de-uso.md` y su ficha CU-05 ya no existen. ADR-G-22 las reemplazó por US-03a en el documento actual, entonces en `docs/tests/` y desde el 2026-12-29 en `docs/casos-de-uso.md`, que cita los criterios y no los repite: ese punto de la propuesta no tiene nada pendiente.
- **2026-12-29. Falta para Aplicado.** US-03 AC1 tiene las dos reglas desde `c8f2537`. Falta el código: la tarea cuenta días corridos y envía a cualquier hora. También falta decidir los feriados. La alerta de la plataforma usa el mismo plazo y cambia a la vez (ADR-03-04).
- **2026-12-29. Fusionado.** ADR-03-01, «Hora de la tarea y avisos que caen en fin de semana», tenía la primera decisión, y este ADR, «Los feriados en el plazo de confirmación en días hábiles», la completaba. Se reúnen aquí porque la decisión alcanza a tres historias.

---

## ADR-G-26. Qué datos de una solicitud resuelta se congelan

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-11 AC2 (datos de cada registro), AC4 ("Los registros deben ser de solo lectura") y AC5 ("abrir la solicitud original completa tal como fue enviada"); repercute en el historial del solicitante (US-09) y en la administración de la agenda (US-04, ADR-G-18) |
| Casos afectados | US-11 AC4-005, AC5-001 |

**Contexto.** El registro de una resolución muestra las horas del bloque y el nombre del área leyéndolos en vivo. Hasta `abe5dcb` (PR #92), un bloque de la jornada que usan solicitudes resueltas se podía editar en el lugar en `/admin/agenda/bloque/<id>/change/`: al cambiar el de 09:40 a 11:10 por 09:45 a 11:05, el historial y el detalle de la solicitud ya resuelta pasaban a decir «09:45–11:05», sin que la solicitud cambiara ni el registro lo dijera (US-11 AC4-005). El panel de la agenda evita ese cambio: `agenda.services.cambiar` no edita en el lugar, «así las reservas que ya pasaron siguen diciendo la hora que tuvieron», y ADR-G-18 pide ver antes las solicitudes afectadas. Con el área pasa lo mismo: renombrarla cambia el nombre en los registros. Solo se llega por `/admin/`, con la cuenta técnica o un superusuario. Viene de la auditoría de US-11 en `de79529`.

**Opciones.**

1. **Horas de solo lectura en `/admin/`** (`BloqueAdmin`) si el bloque tiene solicitudes. Los bloques sin uso se siguen pudiendo corregir ahí, y un horario se cambia desde el panel de la agenda.
2. **Guardar las horas en `SolicitudBloque` al resolver.** El registro no depende del bloque. Requiere una migración.
3. **Aceptar que `/admin/` corrige también lo ya resuelto**, y decirlo en `docs/uso.md`. US-11 AC4-005 pierde el paso del horario.

En las tres hay que decir si el nombre del área se congela o se muestra siempre el actual.

**Propuesta.** Opción 1, y el área como está, con su nombre actual: es el menor cambio y deja un solo camino para cambiar un horario con solicitudes encima.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Actualización.** `abe5dcb` (PR #92) ya aplica la opción 1 cuando el bloque tiene solicitudes resueltas: `BloqueAdmin` deja `inicio` y `termino` de solo lectura, y US-11 AC4-005 pasa. La decisión sigue pendiente, también para el nombre del área.

---

## ADR-G-27. En qué fase se mide el parseo de la respuesta

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | Ninguno: vale para las pruebas de todas las historias |
| Casos afectados | Todos los que leen el HTML de la respuesta; en US-09, los 17 que leen el historial o los bloques; en US-11, 26 en la Ejecución y tres (AC3-009, AC4-003 y AC5-002) en la Verificación; en US-18, todos menos AC5-005 y AC7-002. También los que leen un archivo descargado: en US-19, AC1-001 a AC1-005, AC1-008, AC2-002 a AC2-005, AC3-001, AC4-001 a AC4-004, AC5-001, AC5-002 y AC7-001 en la Ejecución, y AC3-002 a AC3-005 en la Verificación |

**Contexto.** `docs/casos-de-prueba.md` y qa-2 ponen en la Ejecución la acción y el parseo de su respuesta. El árbol del HTML sigue vivo al cerrar la fase, así que buena parte de la memoria que mide el test es la de su propio parseo, y crece con todo el HTML que otras historias agregan a la página. En un `GET` del historial de US-09, el parseo suma de 35 a 40 KB al pico y de 65 a 73 KB a la memoria final; de `29a9106` a `de79529` la página pasó de 8743 a 9471 bytes. Eso agranda los saltos de memoria ajenos que hoy se descuentan con ajustes de salud. qa-1 (7.2) prohíbe las peticiones en Verificación, no leer un HTML ya recibido. Viene de las auditorías de US-09 y US-11 en `de79529`.

La auditoría de US-18 y US-19 en `4792cf3` agrega dos situaciones. Ninguna se ha medido, porque esos casos están pendientes de implementación:

- **La misma página leída varias veces.** En US-18 cada ayuda de lectura vuelve a interpretar la página completa: AC6-001 lo hace 8 veces en la Ejecución.
- **Archivos descargados.** En US-19 las ayudas descomprimen el Excel, interpretan el CSV y extraen el texto del PDF, y la historia mezcla los dos criterios: AC3-001 lee en la Ejecución y AC3-002, en la Verificación. La decisión vale igual para el HTML y para estos archivos.

**Opciones.**

1. **El parseo sigue en la Ejecución.** Las series no cambian. Los casos que hoy parsean en la Verificación se mueven, para que todos midan lo mismo.
2. **El parseo pasa a la Verificación.** La Ejecución mide solo el sistema. Cambian `docs/casos-de-prueba.md`, qa-2 y las pruebas de todas las historias, y las mediciones anteriores dejan de ser comparables (cada ciclo mide todos los commits de nuevo, así que solo se pierde la comparación entre ciclos).

**Propuesta.** Opción 2, hecha en todas las historias a la vez y entre dos ciclos: la métrica pasa a hablar del sistema y no de la prueba, y deja de hacer falta parte de los ajustes de memoria.

**Decisión.** Pendiente. Mientras tanto, los saltos se tratan con ajustes de salud (qa-5, 5.4).

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Actualización.** Los casos de US-18 ya se ejecutan, así que esa parte se medirá en el próximo ciclo. US-19 sigue pendiente de implementación.

---

## ADR-G-28. Imagen en una inasistencia y observaciones obligatorias del check-out

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-20 AC4 (observaciones e imagen de la sala no modificables) y AC5 (asistencia en todo check-out); US-15 AC3 (observaciones e imagen de evidencia) |
| Casos afectados | US-20 AC4-003, AC5-002 |

**Contexto.** US-20 AC4 dice que "deberá subirse una imagen que asegure la integridad de la sala" y que el formulario incluye una sección de observaciones, sin distinguir si el solicitante asistió. Dos puntos quedan abiertos:

- **Inasistencia.** Hoy un check-out con «No, no asistió» se registra sin imagen ni observaciones (`302`, `asistio=False`).
- **Observaciones finales.** Cuando asistió, el sistema exige al menos 10 caracteres. AC4 solo pide que la sección exista, y US-15 AC3 fija los 10 caracteres para la observación de cada ítem incumplido, no para las finales.

`docs/uso.md` (Hacer el check-out) describe lo que hace hoy el sistema en los dos puntos. ADR-15-02 trata la evidencia de US-15, pero no la inasistencia. Viene de la auditoría de US-20 en `de79529`.

**Opciones.**

*Para la inasistencia:*

1. **Se registra sin imagen ni observaciones**, como hoy.
2. **También exige la imagen de la sala**, y US-20 AC5-002 cambia su oráculo.

*Para las observaciones finales:*

3. **Obligatorias, con un mínimo de 10 caracteres**, como hoy, y se escribe en US-20 AC4.
4. **Opcionales.**

**Propuesta.** Opciones 1 y 3, mantener lo de hoy en los dos puntos: si nadie usó la sala no hay cierre que documentar, y es lo que describe el manual.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opciones 1 y 3. La inasistencia se registra sin imagen ni observaciones, y las observaciones finales son obligatorias, con un mínimo de 10 caracteres.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Escribir las dos reglas en US-20 AC4.
- **2026-12-29. Aplicado.** US-20 AC4 tiene las dos reglas. US-20 AC5-002 prueba la inasistencia sin imagen ni observaciones, y US-15 AC3-001 el mínimo de 10 caracteres.

---

## ADR-G-29. Qué es un reporte de incidente y qué es su tipo

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-16 AC2 (tipo, descripción y evidencia), AC3 ("El tipo de incidente debe elegirse desde una lista predefinida, no como texto libre") y AC1 (cuándo se abre el reporte); US-13 AC1 y AC2 (listado y datos de cada reporte); US-12 AC8 (incidentes que gatillan una sanción, ADR-12-01) |
| Casos afectados | Por el tipo: US-16 AC2-001, AC2-002, AC3-001, AC3-002 y AC4-001 (hoy fallan); US-13 AC2-001 (pasa). Por la cantidad de reportes: US-16 AC1-003 y AC4-003; US-13 AC1-001, AC1-002, AC1-004, AC2-002 y AC2-003 (pasan) |

**Contexto.** Tres historias usan «incidente» para cosas distintas:

| Historia | Qué cuenta como incidente o reporte |
| --- | --- |
| US-16 | Un formulario por cada problema marcado, con un tipo elegido de una lista predefinida |
| US-13 | Un reporte por check-out, con todas sus preguntas respondidas «No» |
| US-12 | Cada pregunta respondida «No» es un incidente (ADR-12-01) |

El sistema guarda cada pregunta respondida «No» con su sección, su descripción y su foto (`RespuestaCheckout`), sin un campo de tipo, y el administrador las ve reunidas en una página por check-out. US-13 AC2-001 da por cumplido el «tipo de incidente» con la sección y la pregunta; US-16 AC3-001 exige una lista, y falla. Las dos historias no pueden tener razón a la vez. Además, ningún criterio dice cuáles son los tipos. Viene de las auditorías de US-13 y US-16 en `4792cf3`.

**Opciones.**

*Para el tipo:*

1. **Un dato propio.** El tipo sale de una lista predefinida, se elige en el check-out y se guarda con el incidente. Cumple US-16 AC3 al pie de la letra. Pide código (Observación QA de US-16 AC3-001), y US-13 AC2-001 pasa a exigir el tipo en el reporte. Los incidentes anteriores quedan sin tipo. Solo con esta opción hay que decidir cuáles son los tipos; lista para partir: daño, faltante, orden y limpieza, y otro.
2. **La pregunta con su sección.** No pide código. Se reescribe US-16 AC3, cambian sus cinco casos del tipo y se cierran sus Observaciones QA.

*Para la cantidad:*

3. **Un reporte por cada problema**, como lo registra hoy el sistema; la página del administrador reúne los de un mismo check-out.
4. **Un reporte por check-out**, con todos sus problemas: cambian US-16 AC1-003 y AC4-003.

**Propuesta.** Opción 1, con esos cuatro tipos, y opción 3. Con la opción 3, en US-13 hay que escribir que una fila del listado es un check-out con sus incidentes; sus casos no cambian mientras se mantenga esa agrupación.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-G-30. Corrección de un check-out ya enviado

| Campo | Valor |
| --- | --- |
| Estado | Aceptado en parte |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-15 AC4 (el registro "no debe ser editable"); US-16 AC6 (el reporte "no debe ser editable después del envío"); US-13 AC5 y AC7 (sanción desde el reporte y su vínculo) |
| Casos afectados | US-15 AC4-003 (aplica la opción 2 y prueba además que editar no reinicia el plazo); US-16 AC6-003, AC6-004 y AC6-006 (hoy fallan) y AC7-005; US-13 AC5-001 a AC5-004 y AC7-001 a AC7-003 (pendientes de implementación: suponen que el reporte sigue existiendo) |

**Contexto.** US-15 AC4 decía que el registro "no debe ser editable". El sistema permite que su autor lo modifique durante los primeros 10 minutos (`editar_checkout`, solo el autor, plazo que no se reinicia al editar).

*Con un incidente ya enviado (2026-12-28).* La primera decisión deja que el autor corrija el check-out durante 10 minutos, y solo consideró US-15 AC4. El reporte de incidente es parte del check-out, y US-16 AC6 pide que no se edite después del envío. En ese plazo el autor puede cambiar la descripción y la foto, o borrar el incidente al corregir la respuesta a «Sí» o el check-out a inasistencia. Reproducido: a los 5 minutos, el reporte que el administrador ya veía sale del listado y su dirección responde `404`. La página avisa «En período de corrección», pero no lo impide. `EdicionCheckout` guarda la descripción anterior y el archivo de la foto, aunque ninguna página los muestra. Cuando el reporte permita sancionar (US-13 AC5), una sanción podría quedar apuntando a un reporte que desapareció. Viene de las auditorías de US-13 y US-16 en `4792cf3`.

**Opciones.**

*Si el check-out se puede corregir (2026-12-18):*

1. **Manda el criterio.** Se quita la edición del sistema. US-15 AC4-003 deja de estar pendiente y verifica que nadie edita. Se pierde la corrección de errores de tipeo justo después de enviar.
2. **Manda el sistema.** Se reescribe US-15 AC4 como "no editable por otras personas ni pasados 10 minutos del registro". US-15 AC4-003 verifica la edición del autor dentro del plazo y el rechazo fuera de él y por otra persona. No hay cambios de código.

*Si tiene un incidente ya enviado (2026-12-28):*

3. **Se cierra solo el check-out que tiene un incidente.** Si todo quedó en «Sí», el autor conserva sus 10 minutos. Se agrega una condición a `Checkout.puede_editar` (Observación QA de US-16 AC6-003) y se ajusta el alcance de la opción 2. Un error de tipeo en un incidente ya no se puede corregir.
4. **La opción 2 vale también con un incidente.** Se reescribe US-16 AC6 como «no editable pasados 10 minutos del registro», cambian sus tres casos y no hay cambios en la edición. La sanción desde el reporte se habilita solo cuando termina el plazo, igual que el PDF.

**Propuesta.** Opción 2: el sistema ya funciona así y la regla es verificable.

Con un incidente ya enviado, opción 3. Cumple US-16 AC6, evita avisar al administrador de un incidente que después desaparece y permite sancionar sin esperar. Probada en una copia, no agrega fallos en las pruebas de US-13, US-15 y US-20.

**Decisión.** Aceptada en parte:

- *Decidido (2026-12-18).* Opción 2: el autor corrige su check-out durante 10 minutos.
- *Pendiente.* Si esa regla vale también cuando el check-out tiene un incidente ya enviado: opción 3 o 4.

**Historial.**

- **2026-12-18. Propuesto.** Como ADR-G-02, sobre US-15 AC4.
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA, la opción 2. El ADR pasa al archivo de US-15 como ADR-15-03, porque solo afectaba a esa historia.
- **2026-12-28. Reabierto.** La auditoría de US-13 y US-16 encuentra que la decisión choca con US-16 AC6 cuando hay un incidente ya enviado. Se abrió ADR-G-30 con las opciones 3 y 4: cualquiera de las dos cambia o confirma el alcance de la opción 2.
- **2026-12-29. Aplicado.** La parte decidida. Desde `c8f2537`, US-15 AC4 permite que el autor corrija durante 10 minutos, y US-15 AC4-003 pasa. US-16 AC6-003, AC6-004 y AC6-006 fallan por la parte pendiente.
- **2026-12-29. Fusionado.** ADR-15-03, «Edición del check-out ya enviado», trataba la misma decisión y se reúne aquí con este número, porque ya involucra a tres historias.

---

## ADR-G-31. Respaldo sin conexión del check-out y su envío diferido

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-15 AC8 ("Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet."; "sin las fotos"; "se rechaza sin duplicarlo"), AC3 (foto final obligatoria) y AC4; US-16 AC8 (respaldo del reporte de incidente, en el mismo formulario) |
| Casos afectados | US-15 AC8-001 a AC8-004 y US-16 AC8-001, AC8-002 y AC8-004; US-15 AC4-002 |

**Contexto.** US-15 AC8 no está implementado. Faltaban reglas para diseñarlo y probarlo:

| Tema | Supuesto de los casos | Caso |
| --- | --- | --- |
| Qué se guarda | Lo ingresado en el checklist, que se recupera si se pierde la conexión o se recarga la página | AC8-001 |
| Envío diferido | Se puede enviar al volver la conexión y queda registrado una vez | AC8-002 |
| Limpieza | La copia local se borra al registrarse | AC8-003 |
| Otro registró mientras tanto | El envío diferido se rechaza sin duplicar | AC8-004 |
| Cuánto dura la copia | Sin definir | — |
| Protección de la copia | Sin definir (puede tener fotos y observaciones de otras personas) | — |

*La foto obligatoria y el aviso de rechazo (2026-12-20).* Dos reglas aceptadas chocan en el respaldo sin conexión. La primera decisión de este ADR no guarda las fotos en el navegador, y ADR-15-02 hace obligatoria la foto final del cierre: un envío diferido llegaría siempre sin foto y se rechazaría. Además, el servidor responde al segundo envío de un bloque con la misma redirección que a un envío aceptado, así que un envío diferido no sabría que fue rechazado, y AC8 pide que "se rechaza". AC4-002 prueba hoy que el servidor no duplica el registro. Viene de la auditoría de US-15 en `d9c19fc`.

US-16 AC8 pide lo mismo que US-15 AC8, porque el reporte de incidente se escribe dentro del check-out: conservar lo escrito sin internet y enviarlo después. El choque es mayor en US-16, porque cada incidente exige además su propia foto (US-16 AC4). Hoy el navegador no guarda nada (`src/uso/static/uso/checkout/reporte.js`), y al reenviar un check-out que ya había llegado el servidor responde `302` a la lista del día, sin aviso, con un solo registro y una sola foto (auditoría de US-16 en `4792cf3`).

**Opciones.**

*Para las reglas del respaldo (2026-12-18):*

1. **Confirmar los cuatro supuestos** y fijar la duración (por ejemplo, hasta el fin del día) y si la copia se cifra o se limita a texto sin fotos.

*Para la foto (2026-12-20):*

2. **Pedir las fotos al volver la conexión.** La copia guarda las respuestas y las observaciones; antes de enviar, el formulario vuelve a pedir las fotos: la final y la de cada incidente. US-15 AC8-002 y US-16 AC8-002 lo verifican.
3. **Guardar también las fotos en el navegador.** Reemplaza esa parte de la primera decisión y hay que resolver la protección de la copia.
4. **Aceptar el envío diferido sin fotos** y pedirlas después. Es una excepción a ADR-15-02.

*Para el segundo envío (2026-12-20):*

5. **Un aviso propio.** El servidor responde que el bloque ya tiene check-out, y US-15 AC4-002 afirma ese aviso en lugar de la redirección.
6. **La respuesta no cambia** y US-15 AC8-004 solo prueba que no se duplica.

**Propuesta.** Opción 1: confirmar los supuestos, guardar hasta el fin del día y no guardar fotos en el navegador si no se pueden proteger. La forma de probarlo depende de ADR-G-13.

Para la foto y el segundo envío, opciones 2 y 5: se mantienen las dos reglas aceptadas y quien hizo el envío diferido sabe qué pasó. Una sola implementación sirve para las dos historias. US-15 AC8-002 y AC8-004, y US-16 AC8-001 y AC8-002, se escriben con esta decisión cuando se implemente AC8 (ADR-G-13).

**Decisión.** Aceptada:

- *Decidido (2026-12-18).* Opción 1: se guarda lo escrito, sin las fotos, hasta el fin del día.
- *Decidido (2026-12-29), a pedido de QA.* Lo que está implementado: la foto se elige al volver la conexión, antes de enviar (opción 2), y la respuesta al segundo envío no cambia (opción 6). US-15 AC8-004 comprueba que el envío diferido no duplica ni reemplaza el registro y que no se anuncia como registrado.

**Historial.**

- **2026-12-18. Propuesto.** Como ADR-15-01, sobre las reglas del respaldo.
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA, la opción 1.
- **2026-12-20. Reabierto.** La auditoría de US-15 encuentra que no guardar las fotos choca con la foto final obligatoria. Se abrió ADR-15-05 con las opciones 2 a 6.
- **2026-12-28. Actualización.** ADR-15-05 pasa a `adr-general.md` como ADR-G-31, porque US-16 AC8 pide el mismo respaldo sobre el mismo formulario.
- **2026-12-29. Falta para Aplicado.** US-15 AC8 tiene las reglas desde `c8f2537`: qué se guarda, hasta cuándo y sin las fotos. Falta decidir lo pendiente y después implementar el respaldo. La forma de probarlo depende de ADR-G-13.
- **2026-12-29. Fusionado.** ADR-15-01, «Respaldo del check-out en el navegador», se reúne aquí: este ADR siempre fue su continuación.
- **2026-12-29. Aceptado.** Se decide lo que faltaba. El Contexto dice que el navegador no guarda nada: así era al escribirlo. Desde `1d16fb9`, `reporte.js` guarda lo escrito en la pestaña (`sessionStorage`) y lo recupera al recargar.
- **2026-12-29. Falta para Aplicado.** El código cumple a medias lo decidido el 2026-12-18: la copia se pierde al cerrar la pestaña en vez de durar hasta el fin del día (US-15 AC8-001), y no se borra al registrarse el check-out (US-15 AC8-003 y US-16 AC8-004). Los tres casos fallan y están en ADR-G-38. Falta también quitar esa nota de los diagramas de US-15a y US-16.

---

## ADR-G-32. Cómo se calculan los indicadores de ocupación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-18 AC1 a AC6 (indicadores, filtros y periodo); US-19 AC1 y AC3 (exporta los mismos valores) |
| Casos afectados | Cambian de valor con otra decisión: US-18 AC1-003, AC1-004, AC3-003, AC4-003, AC4-004, AC5-001 a AC5-004 y AC6-002; US-19 AC1-005, AC2-003, AC2-004, AC3-001 a AC3-003 y AC7-001. Los de US-18 se ejecutan; los de US-19 siguen pendientes de implementación |

**Contexto.** Los criterios nombran los indicadores, pero no sus reglas. Los casos suponen una lectura y la declaran en su Nota. Con una página de prueba se comprobó que hay reglas que ningún caso fija: los casos de US-18 pasan igual si se cuentan o no como aprobados los bloques cancelados o no confirmados, si se cuentan o no las retiradas en la demanda, si el ranking se ordena por solicitados o por aprobados, y si los datos se guardan o se recalculan. Lo mismo pasa con la reserva a la que nadie asistió. La página no existe todavía. Viene de las auditorías de US-18 y US-19 en `4792cf3`.

**Opciones.** Cada punto de la tabla se decide por separado y cambia los casos de su fila, y los de US-19 que exportan ese indicador:

1. **Aceptar la tabla completa.**
2. **Cambiar puntos sueltos.**

**Propuesta.** Opción 1, con estas reglas:

| Punto | Qué falta decidir | Propuesta de QA | Casos de US-18 |
| --- | --- | --- | --- |
| 1 | Fórmula de la tasa | Bloques con una reserva confirmada, sobre los que la sala ofreció. Sin bloques en el periodo, un aviso y no un porcentaje | AC1-001, AC1-004, AC1-005 |
| 2 | Si ocupa la sala una reserva confirmada a la que nadie asistió | Sí: el horario no quedó libre para otra persona. La ausencia se ve en la distribución | AC1-003 |
| 3 | Qué ordena el ranking, si lista áreas en cero y qué es un bloque aprobado | Ordena por solicitados; no lista áreas en cero; los cancelados y los no confirmados no cuentan como aprobados | AC2-001, AC2-003 |
| 4 | Si cada solicitud está en un solo estado | Sí, y la inasistencia manda sobre aprobada y cancelada. En revisión y retiradas no se suman a los cuatro | AC3-002, AC3-003 |
| 5 | Qué es la demanda y qué es un bloque horario | Todo lo pedido, aprobado o no, sin las retiradas. Un bloque horario es un día de la semana y sus horas | AC4-001, AC4-003, AC4-004 |
| 6 | A qué fecha se aplica el rango y cuál es el inicial | A la fecha de la reserva, con los dos extremos incluidos. Al entrar, el mes en curso | AC5-001, AC5-002, AC6-002 |
| 7 | Qué es la tasa de un área | Los bloques que ocupó el área, sobre todos los que ofreció la sala | AC5-003, AC5-004 |
| 8 | Si el filtro ofrece áreas desactivadas | Sí, como el filtro de Sanciones (`FiltroSancionesForm`): su historial sigue siendo un dato | Ninguno |
| 9 | Si los datos se guardan o se calculan al abrir la página | Al abrir la página. Guardarlos solo si resulta lenta, con su fecha real | AC6-004 |

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 2. En cada punto vale lo que está implementado:

| Punto | Regla decidida | ADR |
| --- | --- | --- |
| 1 | Horas de la reserva sobre horas ofrecidas, en tres tasas: asignada, confirmada y usada. La principal es la usada. Sin horas ofrecidas, un aviso y no un porcentaje | ADR-18-03, ADR-18-08 |
| 2 | La reserva confirmada a la que nadie asistió cuenta en la tasa confirmada y no en la usada | ADR-18-08 |
| 3 | La tabla de unidades ordena por horas aprobadas, de mayor a menor, y no lista áreas sin solicitudes. Aprobada es toda solicitud aceptada, aunque después se cancele o no se confirme | ADR-18-09, ADR-18-19 |
| 4 | Un solo estado por solicitud, en un flujo de tres etapas. No asistió, no confirmada y cancelada tarde se muestran por separado | ADR-18-10 |
| 5 | Horas pedidas sobre horas ofrecidas, por día de la semana y hora. Cuenta todo lo pedido, también lo rechazado y lo retirado | ADR-18-04, ADR-18-11 |
| 6 | La fecha de la reserva, con los dos extremos incluidos; el tiempo de respuesta usa la fecha de envío. Al entrar, el mes en curso | ADR-18-12 |
| 7 | Las horas del área sobre todas las que ofreció la sala. La tabla de unidades no se filtra por área: destaca la elegida | ADR-18-12 |
| 8 | El filtro ofrece también las áreas desactivadas | — |
| 9 | Se calcula al abrir la página, y la cabecera dice a qué hora | ADR-18-13 |

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Actualización.** La página ya existe (`3ab1b1c`, PR #87), y `adr-us-18-indicador-visual-de-ocupacion.md` tiene una propuesta de desarrollo, ya implementada, para casi todos estos puntos. Las dos propuestas no siempre coinciden, así que conviene decidirlas juntas:

  | Punto | Propuesta de desarrollo | Diferencia con la de QA |
  | --- | --- | --- |
  | 1 y 7 | ADR-18-08 y ADR-18-12 | Mide en horas y muestra tres tasas (asignada, confirmada y usada), con la usada como principal |
  | 2 | ADR-18-08 y ADR-18-10 | La reserva a la que nadie asistió no suma a la tasa usada, que es la principal |
  | 3 | ADR-18-09 y ADR-18-19 | Ordena por horas aprobadas y no por solicitadas; se puede cambiar el orden |
  | 4 | ADR-18-10 | Un solo estado por solicitud, pero en un flujo por etapas |
  | 5 | ADR-18-04 y ADR-18-11 | Divide lo pedido por lo ofrecido, en franjas de una hora |
  | 6 | ADR-18-12 | Filtra por fecha de reserva, salvo el tiempo de respuesta |
  | 8 | Sin ADR | Ninguna: el filtro del dashboard también ofrece las áreas desactivadas (`FiltroIndicadoresForm`) |
  | 9 | ADR-18-13 | Ninguna: también calcula al abrir la página |
- **2026-12-29. Aceptado.** Se decide lo que está implementado. Los criterios AC1 a AC6 de US-18 y sus 27 casos se ajustaron a estas reglas y se ejecutan, junto con los dos de AC7.
- **2026-12-29. Falta para Aplicado.** Los casos de US-19 que exportan indicadores todavía esperan los valores de la propuesta de QA, en bloques. Se ajustan al implementar la exportación.
- **2026-12-29. Actualización.** Se agrega US-19 AC2-003 a los casos afectados: espera el ranking en bloques, y la tabla de unidades mide en horas (auditoría de US-19 en `485e6c5`).

---

## ADR-G-33. Lista de indicadores de ocupación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-18 AC8 ("La lista definitiva de indicadores debe confirmarla el cliente antes de estimar: esta historia es hoy una épica"); US-19 AC1 (exporta los indicadores del dashboard) |
| Casos afectados | US-18 AC8-001 (pendiente de decisión), US-19 AC1-005 (pendiente de implementación) |

**Contexto.** AC8 pide que el cliente confirme la lista antes de estimar la historia, y no hay constancia de que lo haya hecho. Los casos suponen que la lista es la de US-18 AC1 a AC4: tasa de ocupación, ranking de unidades, distribución de solicitudes por estado y demanda de los bloques horarios. Si sale o entra un indicador, cambian sus casos y los de su exportación. Viene de la auditoría de US-18 en `4792cf3`.

**Opciones.**

1. **Los cuatro indicadores de AC1 a AC4.** Los casos no cambian.
2. **Otra lista.** Se agregan o retiran criterios y casos en US-18, y US-19 AC1-005 sigue a la lista nueva.

**Propuesta.** Llevar al cliente la opción 1 como lista inicial y registrar aquí su respuesta, con fecha. Al aceptarse, US-18 AC8-001 pierde la etiqueta `decision_pendiente`.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 2. La lista es la de `docs/indicadores-us-18.md`, que según ese documento aprobó el cliente el 2026-12-28.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Actualización.** `docs/indicadores-us-18.md` (`5fd9b20`) dice que el cliente aprobó los indicadores el 2026-12-28 y divide la épica en US-18 (núcleo, AC1 a AC7) y US-18b a US-18e, con US-18f descartada. Es una lista más larga que la de la opción 1, así que corresponde a la opción 2. Para cerrar este ADR falta que el equipo lo confirme, escribir los criterios de US-18b a US-18e, que siguen «Por definir», y ajustar US-18 AC8-001 y US-19 AC1-005.
- **2026-12-29. Aceptado.** El equipo da por buena la lista que aprobó el cliente. De esa aprobación solo hay constancia en `docs/indicadores-us-18.md`.
- **2026-12-29. Falta para Aplicado.** Escribir la lista en US-18 AC8 y los criterios de US-18b a US-18e, que siguen «Por definir», y ajustar US-18 AC8-001 y US-19 AC1-005.
- **2026-12-29. Actualización.** US-18 AC8 tiene la lista y US-18 AC8-001 comprueba que la página muestra esos once gráficos y ninguno más; ya no lleva `decision_pendiente`. Falta para Aplicado: los criterios de US-18b a US-18e, que siguen «Por definir», y US-19 AC1-005, que espera la exportación y las reglas de ADR-G-32. El diagrama de US-18 todavía dice que la lista está pendiente.
- **2026-12-29. Actualización.** Las reglas de cálculo que esperaba US-19 AC1-005 ya están decididas (ADR-G-32).

---

## ADR-G-34. Vigencia de los bloques y jornada de las fechas pasadas

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Diseño |
| Propone | Desarrollo y QA |
| Criterios | US-18 AC1 (tasa de ocupación en un periodo elegido) y AC4; US-04 AC3 (cambios de la jornada); US-17 (restricción de bloques); US-19 AC1 (calendario de un periodo) |
| Casos afectados | US-18 AC1-006; US-19 AC1-009; `agenda/tests/test_vigencia.py` (nuevo); `solicitudes/tests/test_solicitud_reserva.py`: `test_ac3_008_bloques_invalidos_o_manipulados`, `_desactivar_dia` y `_reactivar` fijan `vigente_hasta` |

**Contexto.** La ocupación (AC1) y la presión de demanda por franja (AC4) se calculan sobre las horas ofrecidas en el período. Las suspensiones temporales quedan en `Bloqueo`, con su rango y la fecha en que se levantaron. Los cambios permanentes de la plantilla semanal no guardaban cuándo ocurrieron:

- quitar un bloque de todas las semanas solo ponía `activo=False`;
- cambiar su horario desactivaba el bloque viejo y creaba otro;
- un bloque nuevo no registraba cuándo se creó;
- reponer un bloque quitado volvía a poner `activo=True`.

`activo` dice qué bloques forman la jornada de hoy, no la de una fecha pasada, así que la oferta de un período anterior se calculaba mal. Si no se conoce el día en que un bloque se quitó, tampoco se puede distinguir un martes en que existió y nadie lo pidió de uno en que ya no existía. La franja de cada reserva no tiene este problema, porque `cambiar` nunca edita un bloque en el lugar.

*Efecto en los periodos pasados.* QA llegó al mismo problema en las auditorías de US-18 y US-19 en `4792cf3`: `jornada()` y `disponibilidad()` (`src/agenda/models.py`) responden con la jornada de hoy también para una fecha pasada. Las reservas pasadas sí conservan su bloque: el error está en el total de bloques ofrecidos. Si la tasa usa esas funciones, cada cambio de la jornada cambia los periodos anteriores:

| Semana pasada | Cambio posterior | Tasa antes | Tasa después |
| --- | --- | --- | --- |
| 1 bloque ocupado de 10 | Se quitan los cinco bloques de las 09:50 | `10 %` | `20 %` |
| 1 bloque ocupado de 10 | Jornada nueva de 4 bloques por día | `10 %` | `5 %` |
| 2 bloques ocupados de 2 | Se quita uno | `100 %` | `200 %` |

El calendario exportado de un periodo pasado (US-19) usaría la misma función: un bloque quitado después dejaría de figurar como bloqueado.

**Opciones.**

1. **Guardar la vigencia de cada bloque.** Se agregan a `Bloque` las fechas `vigente_desde` y `vigente_hasta`, con una restricción que las ata a `activo`. Requiere una migración.
2. **Historial automático del modelo** con `django-simple-history`.
3. **Una foto diaria de la oferta** que guarda una tarea programada. No toca `Bloque`, pero agrega una tarea y una tabla.
4. **Registrar el retiro permanente como un `Bloqueo`** sin fecha de término.
5. **Aceptar que el pasado se calcula con la jornada de hoy** y avisarlo en la página. No pide código, pero la tasa puede pasar de `100 %` y no sirve para justificar decisiones, que es el propósito de US-18. US-18 AC1-006 se retira.

**Propuesta.** Opción 1, de desarrollo y de QA. QA pidió hacerla aunque la página de indicadores se dejara para después: los cambios de jornada que se hicieran mientras tanto no se podrían reconstruir. El diseño es de desarrollo:

- `vigente_desde` toma por defecto la fecha local de creación, sin cambios en los puntos donde se crean bloques.
- `vigente_hasta`, exclusiva, la escriben `quitar` y `cambiar` en el mismo lugar donde hoy desactivan el bloque.
- La restricción `bloque_vigencia_coherente` exige que un bloque activo no tenga `vigente_hasta` y que uno inactivo sí la tenga. La base rechaza cualquier camino que desactive un bloque sin fecha, y el admin la muestra como error de formulario.
- Reponer crea un bloque nuevo con la misma franja y las mismas áreas, en vez de reactivar el viejo, porque un solo intervalo no representa una vigencia interrumpida.
- `jornada()`, la disponibilidad y las restricciones únicas parciales siguen usando `activo`: el flujo de reservas no cambia.

Se descartan:

- la opción 2, por la dependencia nueva y una reconstrucción más compleja;
- la opción 3, porque crea una segunda fuente de verdad que queda con huecos si la tarea no corre;
- la opción 4, porque cambia el sentido temporal de `Bloqueo`, obliga a revisar toda su lógica y no registra cuándo nace un bloque.

**Decisión.** Aceptada (2026-12-28): opción 1.

*Consecuencias:*

- La oferta de cualquier fecha posterior a la migración se reconstruye exactamente.
- Los bloques existentes son datos de desarrollo: la migración los deja vigentes desde ese día y cierra ese mismo día los inactivos.
- Reponer cambia el id del bloque. Los bloqueos de semanas futuras del bloque viejo no se trasladan, como ya ocurre con `cambiar`.
- Las áreas de un bloque siguen editándose en el lugar, sin historia.
- `inicio` y `termino` todavía se pueden editar desde el admin, lo que cambiaría la franja de reservas pasadas. Es un riesgo aceptado: el panel nunca lo hace.
- `activo` queda redundante con `vigente_hasta`. Eliminarlo se deja para otra historia.

**Historial.**

- **2026-12-28. Propuesto.** QA lo propone aquí y desarrollo, por separado, en el archivo de US-18, como ADR-18-01.
- **2026-12-28. Aplicado.** En `37d0a86`: la migración `agenda/0007_vigencia_de_bloques`, `quitar` y `cambiar` (`agenda/services.py`) y la acción reponer de `agenda/views.py`. El dashboard calcula la oferta de cada fecha con la vigencia (`oferta()`, en `src/uso/indicadores/franjas.py`).
- **2026-12-29. Actualización.** ADR-P-04 ajusta los casos que desactivaban bloques sin escribir `vigente_hasta`.
- **2026-12-29. Actualización.** `jornada()` y `disponibilidad()` siguen respondiendo con la jornada de hoy. Quien haga el calendario exportado de US-19 tiene que usar la vigencia para los periodos pasados, como `oferta()`.
- **2026-12-29. Fusionado.** ADR-18-01, con este mismo título, planteaba el mismo problema y tenía aplicada la misma opción. Este ADR se llamaba «Jornada de las fechas pasadas» y seguía en Propuesto. Se reúnen aquí porque la decisión alcanza a cuatro historias.
- **2026-12-29. Actualización.** US-18 AC1-006 ya se ejecuta sobre la página de indicadores: comprueba que un cambio de jornada no mueve la tasa de una semana pasada.
- **2026-12-29. Actualización.** Desde `abe5dcb` (PR #92), `/admin/` no deja editar `inicio` ni `termino` de un bloque con solicitudes resueltas. El riesgo aceptado en las consecuencias queda solo para los bloques sin ellas.
- **2026-12-29. Actualización.** US-19 AC1-009 (pendiente de implementación) comprueba que el calendario exportado de un periodo pasado siga mostrando bloqueado un bloque que después se quitó de la jornada.

---

## ADR-G-35. Consultas del check-out que ningún criterio pide

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-20 AC1 (sección de gestión del check-out), US-16 AC5 (reporte visible para el administrador), US-13 AC1 y AC2 (listado y datos de cada reporte), US-15 AC7 (bloques sin check-out señalados). Ninguno pide estas páginas |
| Casos afectados | Ninguno prueba estas páginas por sí mismas. US-15 AC7-003 lee el historial, y dos casos de US-16 abren el reporte del personal de apoyo |

**Contexto.** El sistema tiene consultas del check-out que ningún criterio pide:

| Qué | Quién | Dirección |
| --- | --- | --- |
| Historial de check-out de los últimos dos meses | Administrador | `/configuracion/checkout/historial/` |
| PDF del check-out completo | Administrador | `/configuracion/checkout/historial/<id>/pdf/` |
| PDF del reporte de incidentes | Administrador | `/configuracion/checkout/incidencias/<id>/pdf/` |
| Listado de check-outs con incidentes | Personal de apoyo | `/apoyo/incidencias/` |
| Reporte de faltas de integridad de un check-out | Personal de apoyo | `/apoyo/checkout/<código>/integridad/` |

`docs/uso.md` describe el historial, su PDF y el reporte de faltas de integridad como parte de US-20, cuyos criterios solo hablan del formulario. ADR-13-03 trata otra cosa: si el personal de apoyo puede abrir las páginas del administrador. Viene de la revisión de los diagramas de casos de uso del 2026-12-27 (ADR-G-24).

**Opciones.**

1. **Se escriben como criterios.** El historial y los PDF entran en US-13 o en US-20, y la consulta del personal de apoyo, en US-16, con sus casos. Los diagramas las dibujan como casos de uso.
2. **Quedan como ayudas sin criterio.** Se dice en `docs/uso.md`, y los diagramas siguen sin dibujarlas.

**Propuesta.** Opción 1: el manual ya las ofrece a los usuarios, y sin criterio un cambio puede quitarlas sin que falle ninguna prueba propia.

**Decisión.** Pendiente. Mientras tanto, el diagrama de US-20 las nombra en una nota que apunta a este ADR.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-G-38. Defectos conocidos: CI los omite y se vigilan en producción

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | Ninguno cambia |
| Casos afectados | Los 47 de la tabla |

**Contexto.** Hasta el 2026-12-29, las pruebas que documentan un defecto quedaban activas y fallaban en CI hasta corregir el código (qa-1, 8.6, y qa-5, 4.1). El job `publicar` de `.github/workflows/imagen.yml` depende del job `pruebas`: con esas pruebas en `main`, no se publica ninguna imagen, ni siquiera la que corrige uno de los defectos.

**Opciones.**

1. **Dejar CI en rojo** hasta corregir los 42. Bloquea la publicación.
2. **Saltar esas pruebas siempre.** Los defectos dejan de verse también en local y en las mediciones de QA.
3. **Saltarlas solo en CI, con una etiqueta propia.** En local y en las mediciones se siguen ejecutando y fallan.

**Propuesta.** Opción 3, a pedido de QA.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 3. Reemplaza, solo para CI, la regla de no saltar pruebas.

- Etiqueta: `@pytest.mark.vigilar_en_produccion`.
- CI ejecuta `pytest -q --skip-vigilar-en-produccion`. Sin esa opción, las pruebas etiquetadas se ejecutan.
- Para ver cómo están los defectos: `pytest -m vigilar_en_produccion`.

*Ojo.* Omitir la prueba no corrige el defecto: **los 47 llegan a producción**, y CI ya no avisa si alguno empeora. Los de prioridad Alta incumplen un criterio en su flujo principal o les falta una función que el criterio exige.

*Cómo entra y sale un caso.* - Entra solo si el defecto está comprobado, con su fila en esta tabla y su Nota en el documento de la historia. Una prueba que falla porque quedó desactualizada se corrige; no se etiqueta.
- Sale en el mismo pull request que corrige el defecto: se quitan la etiqueta, la Nota y la fila. Desde ahí CI vuelve a protegerlo.
- Si una prueba etiquetada pasa en local, el defecto ya está corregido y hay que sacarla de la lista.

La prioridad es la Etiqueta QA del caso (qa-5, 5.1). Nueve casos entraron sin prioridad, porque todavía no pasaban por un informe de conclusiones; el mismo 2026-12-29 recibieron la del caso donde se comprobó el defecto, y su Observación QA lo cita. Los tres de AC8 (US-15 y US-16) la recibieron al consumir las conclusiones de `485e6c5`.

| Caso | Prioridad | Qué pasa hoy |
| --- | --- | --- |
| US-03 AC1-001 | Alta | El plazo de confirmación se cuenta en días corridos y no en hábiles |
| US-03 AC1-006 | Alta | Lo mismo, con el plazo cambiado en la configuración |
| US-03 AC2-005 | Alta | La alerta de Mis solicitudes también cuenta días corridos: el jueves no muestra la reserva del lunes |
| US-07 AC6-003 | Alta | Una solicitud que nadie resolvió no vence al llegar su fecha |
| US-07 AC6-005 | Alta | No se avisa al solicitante de la solicitud vencida |
| US-15 AC7-002 | Alta | El administrador no ve los bloques terminados sin check-out |
| US-16 AC2-001 | Alta | El reporte de incidente no guarda el tipo |
| US-16 AC2-002 | Alta | El formulario del reporte no pide el tipo |
| US-16 AC3-001 | Alta | No hay una lista de tipos para elegir |
| US-16 AC3-002 | Alta | El servidor no revisa el tipo recibido |
| US-16 AC4-001 | Alta | El check-out se cierra con un reporte sin tipo |
| US-16 AC7-001 | Alta | No se avisa al administrador de un incidente nuevo |
| US-16 AC7-002 | Alta | Ningún administrador recibe el aviso |
| US-16 AC7-003 | Alta | Un check-out con un incidente no genera aviso |
| US-16 AC7-004 | Alta | Con el correo caído no se llega a intentar el aviso |
| US-16 AC7-005 | Alta | Un incidente generado al corregir el check-out no se avisa |
| US-01 AC5-012 | Media | Varios intentos fallidos simultáneos se cuentan como uno y la cuenta no se bloquea al quinto |
| US-03 AC3-002 | Media | El recordatorio es de texto plano y sin los dos botones |
| US-04 AC1-005 | Media | El plazo configurado se cuenta en días corridos |
| US-04 AC4-002 | Media | Cambiar un bloque de la jornada no registra quién ni cuándo |
| US-05 AC1-005 | Media | Un identificador de área no numérico responde `500` |
| US-06 AC7-002 | Media | Mis solicitudes no explica que el bloque se asignó a otra solicitud; el correo sí |
| US-06 AC8-004 | Media | Mis solicitudes no dice desde cuándo se puede resolver la disputa |
| US-08 AC6-002 | Media | Desde `/admin/` se puede renombrar o borrar el grupo Administrador |
| US-12 AC3-008 | Media | Una sanción con término en la última fecha posible produce un error (`OverflowError`) |
| US-12 AC5-008 | Media | Un identificador de sanción no numérico produce un error (`ValueError`) |
| US-12 AC7-003 | Media | Una sanción creada en `/admin/` no avisa a la persona |
| US-13 AC3-003 | Media | El reporte no muestra las fotos: solo permite descargarlas |
| US-14 AC3-003 | Media | Las fechas `9999-12-31` y `0001-01-01` responden `500` |
| US-15 AC8-001 | Media | Lo escrito en el check-out se pierde al cerrar la pestaña, en vez de durar hasta el fin del día |
| US-15 AC8-003 | Media | La copia del check-out sigue en el navegador después de registrarlo |
| US-16 AC6-003 | Media | El autor puede cambiar un reporte ya enviado durante 10 minutos |
| US-16 AC6-004 | Media | Corregir la respuesta a «Sí» hace desaparecer un incidente enviado |
| US-16 AC6-006 | Media | Corregir el check-out a inasistencia hace desaparecer un incidente enviado |
| US-16 AC8-004 | Media | La copia del reporte de incidente sigue en el navegador después de registrarlo |
| US-17 AC1-011 | Media | Se acepta un bloqueo con el motivo interno `jornada` |
| US-17 AC1-012 | Media | Un bloqueo con un término muy lejano responde `500` |
| US-17 AC2-002 | Media | El panel del validador no distingue un bloque bloqueado |
| US-17 AC2-003 | Media | Los bloques del día omiten el bloqueado en vez de distinguirlo |
| US-17 AC5-004 | Media | Un identificador de bloqueo no numérico responde `500` |
| US-17 AC7-004 | Media | Con más de ocho bloqueos, el solicitante no lee el motivo del día |
| US-20 AC4-004 | Media | Una pregunta con el identificador de la foto final permite cerrar sin esa foto |
| US-02 AC7-002 | Baja | El calendario muestra sábado y domingo |
| US-03 AC1-002 | Baja | Los avisos salen también antes de las 08:00 |
| US-03 AC3-001 | Baja | El recordatorio no incluye el motivo de la reserva |
| US-08 AC4-006 | Baja | Una cuenta reactivada conserva el bloqueo por intentos fallidos |
| US-08 AC8-007 | Baja | Dos cargas simultáneas con el mismo correo nuevo: la segunda responde `500` |

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
- **2026-12-29. Actualización.** Entran US-06 AC7-002 y AC8-004, a pedido de QA: la lista pasa de 42 a 44. Los dos defectos existen desde `9cf198f` (PR #86), y sus casos se escribieron después de la decisión.
- **2026-12-29. Actualización.** Sale US-07 AC1-006, corregido: quedan 43.
- **2026-12-29. Actualización.** Sale US-11 AC4-005, corregido: quedan 42.
- **2026-12-29. Actualización.** Sale US-04 AC7-003: ADR-G-04 decidió marcar la solicitud que supera el máximo, que es lo que hace el sistema. La lista pasa de 42 a 41.
- **2026-12-29. Actualización.** Entran US-15 AC8-001 y AC8-003, y US-16 AC8-004: el respaldo del check-out existe desde `1d16fb9`, pero cumple a medias lo decidido en ADR-G-31. La lista pasa de 41 a 44.
- **2026-12-29. Actualización.** Consumo de las conclusiones de `485e6c5`. US-07 AC1-006 se corrigió en `f01cb60` y US-11 AC4-005, en `abe5dcb`. Entran dos casos nuevos: US-03 AC2-005 y US-08 AC8-007. US-15 AC8-001 y AC8-003 y US-16 AC8-004 reciben prioridad Media. La lista pasa de 44 a 46.
- **2026-12-29. Actualización.** Entra US-01 AC5-012, a pedido de QA: es el único caso sin la etiqueta que falla en PostgreSQL y habría frenado los pull requests. El defecto existe desde `b7b9a84`. La lista pasa de 46 a 47.

---

## ADR-G-39. Con qué número se cita un criterio en el código, los diagramas y los documentos

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | Ninguno cambia |
| Casos afectados | Ninguno |

**Contexto.** Los comentarios del código citaban criterios con una numeración distinta de la que tienen los documentos de casos (`docs/tests/us-*.md`), y los diagramas y documentos copiaron parte de esas citas. Había cuatro problemas:

- **Números que existen con otro contenido.** «US-08 AC6» respaldaba que una cuenta tenga varios roles, que es AC1; AC6 es la regla del último administrador.
- **Números que no existen:** US-03 AC6, US-05 AC4 y US-08 AC7, AC10 y AC11.
- **Referencias que nada del repositorio explica:** las tareas «T2» a «T9» de US-10, US-11 y US-12, y «RNF 1» y «RNF 2».
- **Decisiones que no están tomadas.** Se daba por decidido US-10 AC6, que sigue pendiente (ADR-10-02).

Quien seguía una de esas citas llegaba a otra regla o a ninguna.

**Opciones.**

1. **Manda el documento de casos.** Se corrigen las citas. Lo que no tiene criterio cita su ADR o solo la historia.
2. **Manda el código.** Se renumeran los criterios. Cambian las firmas de los casos y sus pruebas, y las mediciones ya hechas dejan de calzar.
3. **Se quitan los números** y se cita solo la historia. Se pierde el rastro de cada regla a su criterio.

**Propuesta.** Opción 1: el ciclo QA ya conserva la numeración del backlog en el documento de casos (qa-1, 5).

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1.

- Un criterio se cita con el número y el contenido que tiene en `docs/tests/us-*.md`. Si la cita está fuera de su historia, lleva la historia: `US-08 AC1`.
- Un comportamiento sin criterio cita su ADR. Si tampoco tiene ADR, cita solo la historia.
- No se citan tareas de Trello ni requisitos que no estén escritos en el repositorio. `docs/revision-us-11.md`, retirado el 2026-12-29, conservaba sus «T1» a «T6» porque los definía ahí mismo.
- Un comentario no da por decidido lo que su ADR tiene pendiente.

*Citas corregidas:*

| Historia | Qué respalda la cita | Decía | Dice |
| --- | --- | --- | --- |
| US-01 | Cambiar los intentos y minutos de bloqueo sin redesplegar | RNF 1 | Sin cita |
| US-02 | Toda solicitud se vincula a un área | US-05 AC4 | US-02 AC3 |
| US-03 | Alerta de las reservas por confirmar | AC4 | AC2 |
| US-03 | El recordatorio omite a quien ya confirmó | AC2 | AC1 |
| US-03 | Cancelar una reserva | AC6 | AC4 |
| US-03 | Aviso a quien aprobó la reserva cancelada | AC6 | ADR-03-03 |
| US-05 | Crear o editar un área | AC2 | AC1 |
| US-05 | Nota del área para el validador | AC4 | Solo la historia |
| US-05 | Registro de cambios de un área | AC6 | Solo la historia |
| US-07 | Las solicitudes que chocan se rechazan enteras | AC2, AC6 | AC3 |
| US-08 | Datos de una cuenta y correo para crear la contraseña | AC2, AC3 | AC1 y AC3 |
| US-08 | Varios roles en una cuenta | AC6 | AC1 |
| US-08 | Una puerta de ingreso por rol | AC4 | AC5 |
| US-08 | Solicitudes abiertas antes de desactivar una cuenta | AC5 | AC4 |
| US-08 | Ícono y color del rol, registro de cambios y cuenta técnica | AC7, AC10, AC11 | ADR-08-03 |
| US-10 | Formulario bloqueado, franja de aviso y Mis sanciones | T2, T3, T4 | AC2, AC3, AC4 |
| US-10 | Las reservas no cambian al levantar una sanción | US-12 AC6 | US-10 AC6 |
| US-11 | Motivo vacío, filtros, solo lectura y solicitud original | T6, T3, T5, T4 | AC2, AC3, AC4, AC5 |
| US-12 | Incidentes y listado por persona | T2, T3 | AC1 |
| US-12 | Filtros del listado | T4 | AC2 |
| US-12 | Aplicar una sanción, historial de la persona y levantarla | T5 a T7 | AC3 a AC5 |
| US-12 | Umbral para sancionar | T9 | AC8, ADR-12-01 |
| US-15 | Plazo para corregir un check-out | US-20 | US-15 AC4 |
| US-15 | Cancelar en la semana de la reserva cuenta como inasistencia | US-03 AC6 | US-15 AC6, ADR-G-05 |

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día. Solo cambian comentarios, documentos y diagramas, salvo la ayuda del comando `crear_administrador`, que citaba «US-08 AC11». Los tres criterios de US-08 que no existían se deciden en ADR-08-03.

---

## ADR-G-40. Tiempo máximo de respuesta en las pruebas de carga

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Propone | QA |
| Criterios | Ninguno fija un tiempo. Lo usan casos de US-01 AC3, US-02 AC5 y AC9, US-07 AC1, US-08 AC9, US-09 AC1, US-11 AC1 y US-15 AC3 |
| Casos afectados | US-01 AC3-008, US-02 AC5-008 y AC9-009, US-07 AC1-007, US-08 AC9-003, US-09 AC1-007, US-11 AC1-006 y US-15 AC3-006. Los casos de concurrencia no miden el tiempo (ADR-G-12) |

**Contexto.** Las pruebas de carga comprueban que un criterio se cumple igual con muchas personas a la vez o con muchos registros. También tienen que decir cuánto es demasiado esperar, y ningún criterio ni requisito del cliente lo dice.

La única referencia del proyecto es la revisión de salud del servidor del cliente (`docker-compose.produccion.yml`): abre la página de ingreso y tiene 5 segundos en total para terminar, 4 de ellos para que la página responda. Si no alcanza, cuenta como fallida.

**Opciones.**

1. **5 segundos por petición**, contando la espera en la cola del servidor. Es el plazo total de esa revisión.
2. **Un tiempo menor**, por ejemplo 2 segundos. Es más cercano a lo que espera una persona, pero nadie lo pidió y tendría más fallos por la velocidad del equipo que mide.
3. **Sin máximo.** Los casos solo comprueban que nada se pierde ni da error, y el tiempo queda en las métricas de la herramienta QA. Una página que tarda un minuto pasaría.

**Propuesta.** Opción 1: es el único plazo que ya existe en el proyecto.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1.

- Vale para cada petición por separado, no para el promedio. El tiempo corre desde que se envía hasta que llega la respuesta completa.
- El `5` va escrito en el guion y en la prueba, y la Nota del caso cita este ADR.
- Si el cliente fija otro tiempo, se cambia aquí y en todos los casos a la vez.

*Consecuencia.* Las pruebas corren en local con un servidor simulado (`src/oev/tests/servidor_simulado.py`): 1 CPU, un worker y 4 hilos. No imita la velocidad de la CPU del cliente, ni que la comparten PostgreSQL y el WordPress. Pasar no garantiza 5 segundos en el servidor real; fallar en un equipo más rápido sí es una señal clara. La excepción es la primera repetición de la herramienta QA, que mide la memoria y es más lenta: si solo falla esa, hay que mirar las otras antes de anotar un defecto.

**Historial.**

- **2026-12-29. Aceptado.** Se decidió al escribir las primeras pruebas de carga.
- **2026-12-29. Aplicado.** Los ocho casos comprueban los 5 segundos. Todavía no se han ejecutado: se miden en el ciclo QA siguiente.
- **2026-12-29. Actualización.** Los ocho casos se midieron en `485e6c5` y pasan: ninguna petición superó los 5 segundos.

