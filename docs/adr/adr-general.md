# Decisiones generales (dos o más historias)

Registro de decisiones (ADR) que involucran a dos o más historias de usuario: la causa está en una y la repercusión en otra, o dos criterios piden cosas opuestas. Las decisiones que caben en una sola historia están en `adr-us-XX-<slug>.md`, en esta misma carpeta.

| Campo | Valor |
| --- | --- |
| Fecha | 2026-12-17 |
| Estados | **Propuesto** (en discusión), **Aceptado** (decidido, con tareas pendientes), **Aplicado** (criterio, casos y código ya ajustados), **Reemplazado** (lo sustituye otro ADR) |

Tipos de decisión (campo **Tipo** de cada ADR):

| Tipo | Qué tienen en común |
| --- | --- |
| Conflicto | Dos criterios, o un criterio y el sistema, piden cosas opuestas, o un caso quedó desactualizado por otra historia; algún caso falla o queda pendiente hasta decidir |
| Criterio abierto | El criterio es una pregunta, está pendiente o le falta información para escribir un oráculo; sus casos están pendientes |
| Valor sin criterio | Los casos usan un número que el criterio no da (lo tomaron del código o de una decisión anterior); cambiarlo cambia el oráculo |
| Interpretación | El criterio admite más de una lectura y los casos eligieron una |
| Alcance de las pruebas | No es una duda del criterio, sino de lo que pytest puede asegurar con el diseño actual |

Cómo cerrar un ADR:

1. Escribir la opción elegida en **Decisión**, con la fecha y quién decidió, y pasar el estado a **Aceptado**.
2. Ajustar el criterio en el backlog y en el `.md` de la historia; ajustar los casos con el mismo texto en el `.md` y en el `.py` (ciclo QA, qa-2, 5.4).
3. Pasar el estado a **Aplicado** cuando el criterio, los casos y el código estén ajustados. Los casos tocados se miden en el ciclo QA siguiente (ciclo QA, qa-5, 4.3).

> **Nota para quien mantenga estos archivos.** La herramienta QA recorre todos los `.md` del proyecto. Estos archivos no usan los encabezados de historia, criterios o casos de prueba, ni encabezados de caso con corchetes, ni la negrita de la firma de implementación, para que no los tome como documentos de historia. Los casos se nombran como `US-01 AC4-007`.

| ADR | Decisión | Historias | Tipo |
| --- | --- | --- | --- |
| ADR-G-01 | Mensaje al ingresar con una cuenta desactivada | US-01, US-08 | Conflicto |
| ADR-G-03 | Bloques exclusivos por área: dónde se prueban | US-02, US-05 | Conflicto |
| ADR-G-04 | Solicitud que supera un límite: rechazo o marca | US-04, US-02, US-07 | Conflicto |
| ADR-G-05 | Qué cuenta como inasistencia | US-15, US-03, US-10/US-12 | Conflicto |
| ADR-G-06 | Otros parámetros configurables | US-04, US-02, US-07 | Criterio abierto |
| ADR-G-07 | Límite de bloques por oficina y por persona | US-04, US-02, US-05 | Criterio abierto |
| ADR-G-08 | Términos vacíos y evidencia de la aceptación | US-02, US-04 | Criterio abierto |
| ADR-G-09 | Plazo de confirmación: fijo o configurable | US-03, US-04 | Valor sin criterio |
| ADR-G-10 | Puerta de ingreso frente a roles de la cuenta | US-01, US-08 | Interpretación |
| ADR-G-11 | Qué es la prioridad de una solicitud | US-02, US-05, US-07 | Interpretación |
| ADR-G-12 | Concurrencia en las pruebas | US-02, US-03, US-07, US-08 | Alcance de las pruebas |
| ADR-G-13 | Pruebas de comportamiento en el navegador | US-01, US-07, US-15 | Alcance de las pruebas |
| ADR-G-14 | Textos de funcionalidades no implementadas | US-01, US-02 | Alcance de las pruebas |
| ADR-G-15 | Ítems mínimos del listado de check-out | US-15, US-20 | Alcance de las pruebas |
| ADR-G-16 | Duración y configuración del bloqueo temporal | US-01, US-04 | Valor sin criterio |
| ADR-G-17 | Intentos de ingreso de una cuenta desactivada | US-01, US-08 | Interpretación |
| ADR-G-18 | Cambios de la jornada frente a solicitudes ya enviadas | US-04, US-17 | Conflicto |
| ADR-G-19 | Qué vista es el registro de las resoluciones | US-07, US-11 | Interpretación |
| ADR-G-20 | Dónde ve el administrador los bloques sin check-out | US-15, US-14 | Criterio abierto |
| ADR-G-21 | Cómo muestra el historial del solicitante una inasistencia | US-15, US-09 | Criterio abierto |
| ADR-G-22 | Una historia, un caso de uso: división de US-03 | Todas; divide US-03 | Interpretación |
| ADR-G-23 | Un actor iniciador por caso de uso: división de las historias | Todas; divide US-07, US-08, US-11, US-12 y US-15 | Interpretación |
| ADR-G-24 | Lo que un criterio deja abierto no va en los diagramas de casos de uso | Todas; retira US-12b | Interpretación |

ADR-G-02 afecta solo a US-15 y pasó a `adr-us-15-checkout-de-constancia.md` como ADR-15-03. ADR-G-15 estuvo allí como ADR-15-04 y volvió a este registro con su número original al contar US-20 otra vez como historia (ADR-G-22): involucra a US-15 y a US-20. Los números ADR-G-02 y ADR-15-04 no se reutilizan.

---

## ADR-G-01. Mensaje al ingresar con una cuenta desactivada

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-01 AC4, US-08 AC4 |
| Casos afectados | US-01 AC4-007, US-08 AC4-002 |

**Contexto.** US-01 AC4 pide un mensaje de error genérico para cualquier fallo de ingreso, para no revelar qué correos tienen cuenta. US-08 AC4 pide que quien está desactivado "ve un mensaje de cuenta desactivada". Hoy la puerta responde el mensaje genérico y US-01 AC4-007 lo exige.

**Opciones.**

1. **Manda US-01.** Se reescribe US-08 AC4 sin el mensaje de cuenta desactivada. US-08 AC4-002 verifica el mensaje genérico y deja de estar pendiente. No hay cambios de código.
2. **Manda US-08.** La puerta muestra "cuenta desactivada" solo si la contraseña es correcta. Cambia el oráculo de US-01 AC4-007 y se acepta que una contraseña correcta revele el estado de la cuenta. Requiere cambiar `personas/views.py`.
3. **Mensaje genérico en la puerta y aviso por correo.** Al intentar ingresar con una cuenta desactivada y la contraseña correcta, se envía un correo a esa cuenta. Se reescribe US-08 AC4; US-01 no cambia. Requiere código nuevo y un caso nuevo en US-08.

**Propuesta de QA.** Opción 1. Es la única que no abre una vía para saber qué cuentas existen y no requiere código.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-03. Bloques exclusivos por área: dónde se prueban

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-02 AC4 y AC7, US-05 AC6 |
| Casos afectados | US-02 AC4-007 y AC7-003 (pendientes de implementación); US-05 AC6-002 a AC6-004 |

**Contexto.** US-02 AC4 pide que la selección de área sea "consistente con la disponibilidad-exclusividad de los bloques" y US-02 AC7 habla de "bloques disponibles según su rol seleccionado". US-05 AC6 implementó después los bloques reservados para algunas áreas (`Bloque.areas`) y los prueba. US-02 AC4-007 y AC7-003 siguen marcados como pendientes con notas que ya no son ciertas: "el sistema no tiene bloques exclusivos por área" y "los bloques no se habilitan por área o rol".

**Opciones.**

1. **Implementar los casos de US-02.** US-02 AC4-007 y AC7-003 se escriben con la funcionalidad actual. Hay dos historias probando lo mismo desde el asistente; un defecto falla en ambas.
2. **Darlos por cubiertos en US-05.** Se retiran US-02 AC4-007 y AC7-003 y se anota en US-02 que la exclusividad la prueba US-05 AC6. Hay que aclarar también que "rol" en US-02 AC7 se refiere al área elegida.

**Propuesta de QA.** Opción 2, aclarando en US-02 AC7 que "rol" se refiere al área elegida. Evita casos duplicados.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-04. Solicitud que supera un límite: rechazo o marca

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-04 AC6 y AC7; repercute en US-02 (asistente) y US-07 (panel del validador) |
| Casos afectados | US-04 AC6-001 (`decision_pendiente`), US-04 AC7-003 (hoy falla), US-04 AC7-001 (pendiente de implementación) |

**Contexto.** El panel de Reglas dice que una solicitud que supera el tope mensual o el máximo de bloques "llega marcada al validador". US-04 AC7-003 pide rechazarla en el servidor. Hoy el asistente acepta más bloques que el máximo y la marca no existe.

**Opciones.**

1. **Rechazar en el servidor.** El asistente de US-02 no deja avanzar e informa el límite. US-04 AC7-003 y AC6-001 verifican el rechazo. Cambia el texto del panel de Reglas.
2. **Aceptar y marcar.** La solicitud se registra con una marca que el validador ve en su panel (US-07). Hay que agregar un caso en US-07 (la marca se muestra) y reescribir US-04 AC7-003.
3. **Mixto.** El máximo de bloques por solicitud se rechaza (es un límite del formulario) y el tope mensual se marca (es una decisión del validador).

**Propuesta de QA.** Opción 3: el máximo por solicitud es un dato del formulario y el tope mensual depende de criterio humano. Requiere decidir antes ADR-G-07.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-05. Qué cuenta como inasistencia

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-15 AC6; repercute en US-03 (no confirmar a tiempo) y en las sanciones (US-10/US-12, sin documento de casos) |
| Casos afectados | US-15 AC6-001, AC6-003 y AC6-004 (hoy fallan), AC6-002 (asistencia sin inasistencia, pasa) |

**Contexto.** US-15 AC6 dice que la ausencia marcada en el check-out queda como inasistencia. Hoy el sistema solo cuenta como inasistencia la reserva no confirmada a tiempo y la cancelada en su semana (`Solicitud.objects.inasistencias()`), así que la ausencia del check-out no suma y no llega a las sanciones. Ningún criterio dice si se cuenta por reserva o por bloque. Al aplicar la decisión hay que ajustar también `docs/uso.md` (sección del check-out): dice "Registrar inasistencia no aplica sanciones automáticas en este flujo", y se puede leer como que la ausencia no cuenta para las sanciones. Tiene que decir que sí cuenta como inasistencia, aunque la sanción no sea automática.

**Opciones.**

1. **Lista cerrada y conteo por reserva.** Cuentan la ausencia en el check-out, no confirmar a tiempo y cancelar en la misma semana; una reserva de varios bloques es una sola inasistencia. Coincide con US-15 AC6-004.
2. **Igual, pero por bloque.** Una reserva de 3 bloques con ausencia suma 3. Cambia el oráculo de US-15 AC6-004 y endurece las sanciones.
3. **Solo el check-out.** No confirmar a tiempo deja de ser inasistencia. Cambia las sanciones actuales.

**Propuesta de QA.** Opción 1. Conviene documentar también US-10/US-12 para que la regla quede con casos propios.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-06. Otros parámetros configurables

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-04 AC6 (pregunta abierta); repercute en US-02 (al solicitar) y US-07 (al resolver) |
| Casos afectados | US-04 AC6-001 a AC6-003 (`decision_pendiente`) |

**Contexto.** US-04 AC6 dice: "¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes." El tope por usuario existe en Reglas (por defecto 8) pero no se aplica (ADR-G-04). Los otros dos no existen.

**Opciones.** Decidir para cada candidato si entra, con qué valor por defecto y dónde se aplica:

| Candidato | Si entra, se aplica en | Caso |
| --- | --- | --- |
| Tope de reservas por usuario | Asistente de US-02 o panel de US-07 (ADR-G-04) | US-04 AC6-001 |
| Duración mínima de una reserva | Asistente de US-02 (mínimo de bloques) | US-04 AC6-002 |
| Periodicidad de resolución | Panel de US-07 (plazo para resolver) | US-04 AC6-003 |

Un candidato que no entre se retira de AC6 junto con su caso.

**Propuesta de QA.** Cerrar AC6 con la lista que el cliente confirme y reescribirlo como criterio, no como pregunta.

**Decisión.** Pendiente.

---

## ADR-G-07. Límite de bloques por oficina y por persona

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-04 AC7; repercute en US-02 (al solicitar) y US-05 (si "oficina" es el área académica) |
| Casos afectados | US-04 AC7-001 y AC7-002 (pendientes de implementación), AC7-003 (hoy falla) |

**Contexto.** US-04 AC7 dice solo "limite de bloques por oficina y persona". Los casos interpretaron "oficina" como área académica y escribieron tres límites: por persona al mes (AC7-001), por área (AC7-002) y por solicitud (AC7-003). El criterio no da el período ni qué pasa al superarlo (ADR-G-04).

**Decisiones necesarias.**

1. Qué es una "oficina": el área académica (US-05) u otra unidad.
2. En qué período se cuenta cada límite: mes, semana o solicitud.
3. Si cuentan las solicitudes pendientes o solo las aceptadas.

**Propuesta de QA.** Oficina = área académica; límites por mes calendario contando pendientes y aceptadas, para que no se pueda saturar la bandeja del validador.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-08. Términos vacíos y evidencia de la aceptación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-02 AC10, US-04 AC5 |
| Casos afectados | US-02 AC10-007 (pendiente de implementación), US-04 AC5-001 a AC5-004. US-02 AC10-006, que nombran el contexto y las opciones, se retiró en `5027214`; hoy los términos vacíos los prueba US-04 AC5-004 |

**Contexto.** US-02 AC10 dice que la solicitud solo se ingresa si se aceptaron los términos. Si el administrador deja vacío el texto (US-04 AC5), hoy el asistente ofrece la casilla y registra la solicitud. US-02 AC10-006 pide "un comportamiento definido" y, mientras no se decida, espera que no se ofrezca la casilla ni se registre la solicitud; por eso falla. Tampoco está decidido si se guarda constancia de la aceptación y de la versión aceptada.

**Opciones para el texto vacío.**

1. **El panel no deja guardar términos vacíos** (US-04 AC5). Se agrega un caso en US-04 AC5 y US-02 AC10-006 deja de poder darse.
2. **El asistente bloquea las solicitudes mientras estén vacíos** (US-02 AC10). US-02 AC10-006 verifica el bloqueo.

**Opciones para la evidencia.** (a) Guardar en cada solicitud la fecha de aceptación y la versión de los términos; (b) no guardar nada y retirar US-02 AC10-007.

**Propuesta de QA.** Opción 1 y evidencia (a): impedir el error en su origen y dejar trazabilidad de qué aceptó cada solicitante.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-09. Plazo de confirmación: fijo o configurable

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Valor sin criterio |
| Criterios | US-03 AC1 ("a dos días"), US-04 AC1 ("el plazo de confirmación previa" es configurable) |
| Casos afectados | US-03 AC1-001 a AC1-006, US-04 AC1-005 |

**Contexto.** US-03 AC1 fija "a dos días". US-04 AC1 pide que el plazo de confirmación previa sea configurable, y los casos de US-03 usan 2 como valor por defecto de ese parámetro (US-03 AC1-006).

**Opciones.**

1. **Configurable, 2 por defecto.** Se reescribe US-03 AC1 como "a la distancia configurada (2 días por defecto)". Es lo que hacen hoy los casos y el código.
2. **Fijo en 2.** Se quita el parámetro del panel y US-04 AC1-005; US-03 AC1-006 deja de tener sentido.

**Propuesta de QA.** Opción 1.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-10. Puerta de ingreso frente a roles de la cuenta

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-01 AC3 ("panel principal de reservas"), US-08 AC5 (acceso según el rol) |
| Casos afectados | US-01 AC3-006, AC3-007; US-08 AC5-003, AC5-005 |

**Contexto.** Cada rol tiene su propia puerta de ingreso. Los casos suponen que una cuenta con varios roles va al panel de la puerta por la que entró (US-01 AC3-007) y que no puede ingresar por la puerta de un rol que no tiene (US-08 AC5-005). US-01 AC3 solo habla del solicitante.

**Decisiones necesarias.**

1. Confirmar que la puerta manda sobre los roles al ingresar.
2. Qué ve en la raíz `/` una cuenta con varios roles: el panel del primer rol, un selector de paneles u otro.

**Propuesta de QA.** Confirmar la regla actual y escribirla en US-08 AC5, que es el criterio de acceso por rol; US-01 AC3 queda solo para el solicitante.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-11. Qué es la prioridad de una solicitud

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-02 AC3 ("prioridad de la solicitud"); repercute en US-05 (las áreas tienen prioridad) y US-07 AC2 (orden de las solicitudes en competencia) |
| Casos afectados | US-02 AC3-009, US-07 AC2-004 |

**Contexto.** US-02 AC3 nombra la "prioridad de la solicitud" sin decir de dónde sale. Los casos suponen que es la prioridad del área académica de la solicitud y que sirve para ordenar las solicitudes en competencia y sugerir cuál aprobar.

**Opciones.**

1. **Sale del área.** Confirmar y escribirlo en US-02 AC3 y en US-05 (la prioridad como dato del área).
2. **La elige el solicitante.** Hay que agregar el campo al asistente y reescribir US-02 AC3-009 y US-07 AC2-004.
3. **Combina área y otro dato** (cargo, tipo de actividad). Hay que definir la fórmula.

**Propuesta de QA.** Opción 1: es lo implementado y evita que cada solicitante se asigne la máxima prioridad.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-12. Concurrencia en las pruebas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Criterios | US-02 AC5, US-03 AC4, US-07 AC3, US-08 AC2 y AC6 |
| Casos afectados | US-02 AC5-007 (con hilos), US-03 AC4-005, US-07 AC3-003, US-08 AC2-004, US-08 AC6-004, US-15 AC4-002 |

**Contexto.** Los casos de "dos acciones a la vez" las reproducen en secuencia: el segundo actor usa la pantalla de antes. El código bloquea filas en la base (`SELECT … FOR UPDATE`), pero las pruebas no fuerzan el choque real. El doble envío simultáneo del paso 3 de US-02 lo cubre AC5-007 con hilos. De `8d11c4c` a `50acfac` fallaba de forma intermitente: dos envíos simultáneos registraban dos solicitudes. Desde `63c714a` (PR #60, auditoría de US-10) pasa siempre, porque `guardar_solicitud_completa` bloquea la cuenta (`Usuario.objects.select_for_update()`) para que una sanción y un envío no se crucen, y ese bloqueo también serializa dos envíos de la misma cuenta. La protección depende de esa línea: si se quita, la carrera vuelve y solo AC5-007 la detecta (en PostgreSQL; en SQLite se salta). Conviene un comentario en el código que diga que el bloqueo también protege US-02 AC5. Con concurrencia real en US-08 AC6-004, cada transacción bloquea a un administrador y espera al otro: PostgreSQL podría cortarlo como *deadlock*, con un error 500 en vez del mensaje; probarlo requiere la opción 2.

**Opciones.**

1. **Aceptar la simulación en secuencia** y dejarlo escrito en las notas de cada caso (ya lo está).
2. **Agregar pruebas con hilos** (`TransactionTestCase`) para los casos de concurrencia y un caso nuevo en US-02 AC5. Son más lentas y no se miden con la herramienta igual que las demás (no usan la transacción de cada test).

**Propuesta de QA.** Opción 1 para los casos actuales y un caso con hilos solo para el doble envío de US-02 (AC5-007), cuya protección depende de un bloqueo escrito para otra historia.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-13. Pruebas de comportamiento en el navegador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Criterios | US-01 AC2, US-07 AC1 y AC2, US-15 AC8 |
| Casos afectados | US-01 AC2-002; US-07 AC1-001, AC2-001 a AC2-005; US-14 AC5-001 (comprueba la clase `cancelada`, no el tachado); US-15 AC8-001 a AC8-004 |

**Contexto.** Parte del comportamiento lo dibuja el navegador (Alpine): el agrupamiento y el orden del panel del validador, el control de mostrar contraseña y, cuando exista, el respaldo del check-out sin conexión. pytest verifica los datos que entrega el servidor, no lo que ve el usuario.

**Opciones.**

1. **Aceptar el contrato de datos** como cobertura y dejar US-15 AC8 como manual.
2. **Incorporar una herramienta de navegador** (por ejemplo Playwright) para estos casos. Requiere decidir cómo se miden con la herramienta QA, que hoy trabaja con pytest y sus fases.

**Propuesta de QA.** Opción 1 hasta que se implemente US-15 AC8, que no tiene alternativa; entonces evaluar la opción 2.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-14. Textos de funcionalidades no implementadas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Criterios | US-01 AC7, US-02 AC8 |
| Casos afectados | US-01 AC7-001 a AC7-008, US-02 AC8-001 a AC8-008 |

**Contexto.** Estos casos se escribieron antes de que existan las pantallas: sus oráculos dicen "se rechaza" o "se acepta" sin el texto exacto del mensaje. El ciclo QA pide literales en las aserciones (qa-1, 8.4).

**Opciones.**

1. **Quien implementa la funcionalidad escribe los literales** en el caso (`.md` y `.py`) en el mismo pull request, antes de medir.
2. **QA define los textos ahora** y la implementación los usa tal cual.

**Propuesta de QA.** Opción 1, con revisión de QA en el pull request.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-15. Ítems mínimos del listado de check-out

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Criterios | US-15 AC1 (ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad); US-20 AC1 (el administrador crea el formulario y agrega, edita o elimina sus ítems) |
| Casos afectados | US-15 AC1-002 |

**Contexto.** US-15 AC1 fija los ítems del checklist. US-20 AC1 deja que el administrador cambie el listado, y US-15 AC1-002 prueba solo el listado por defecto. Hoy nada impide publicar un listado sin esos ítems. US-20 AC4 y AC5 sí fijan lo que el administrador no puede quitar: las observaciones, la imagen de integridad de la sala y la asistencia de los solicitantes.

**Opciones.**

1. **El sistema exige los ítems mínimos** al publicar un listado. Se agrega un caso (en US-20 o en US-15 AC1).
2. **Basta con el listado por defecto.** Se reescribe US-15 AC1: los ítems son los del listado inicial y el administrador puede cambiarlos.

**Propuesta de QA.** Opción 2, si el cliente acepta que el listado es responsabilidad del administrador; si no, opción 1.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-16. Duración y configuración del bloqueo temporal

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Valor sin criterio |
| Criterios | US-01 AC5; repercute en US-04 AC1 y AC2 (los parámetros se editan en el panel de Reglas) |
| Casos afectados | US-01 AC5-001 a AC5-011, US-04 AC2-002 |

**Contexto.** US-01 AC5 dice "bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos", sin decir cuánto dura el bloqueo. El sistema bloquea 15 minutos y los dos valores (intentos y minutos) se configuran en el panel de Reglas de US-04. US-01 AC5-011 verifica que se respetan los valores configurados y US-04 AC2-002 que se pueden editar.

**Opciones.**

1. **5 intentos y 15 minutos como valores por defecto, configurables.** Se reescribe US-01 AC5 con la duración y se aclara que son valores por defecto. Es lo implementado.
2. **5 intentos fijos, como dice el criterio.** Se quitan los dos parámetros del panel de Reglas; US-01 AC5-011 deja de tener sentido y US-04 AC2-002 pierde esos dos campos.

**Propuesta de QA.** Opción 1.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-G-17. Intentos de ingreso de una cuenta desactivada

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Criterios | US-01 AC5 (bloqueo tras 5 intentos fallidos), US-08 AC4 (cuenta desactivada) |
| Casos afectados | US-01 AC4-007; US-08 AC4-006 (hoy falla) |

**Contexto.** Hoy cada intento de ingreso de una cuenta desactivada cuenta como fallido, aunque la contraseña sea correcta: suma `intentos_fallidos` y, al quinto, fija `bloqueado_hasta`. Ningún criterio dice si debe ser así. La consecuencia está en US-08: reactivar la cuenta no limpia ese bloqueo, y el aviso del panel ("Puede volver a entrar con su contraseña.") es falso hasta que el bloqueo vence (Observación QA de US-08 AC4-006, Baja). US-01 AC4-007 no comprueba hoy qué pasa con el contador de una cuenta desactivada. Viene de la auditoría de US-01 y US-08 en `d9c19fc`.

**Opciones.**

1. **No acumula.** La puerta no cuenta los intentos de una cuenta desactivada. US-01 AC4-007 agrega esa aserción. La puerta hace distinto trabajo según el estado de la cuenta, que es la misma clase de diferencia de ADR-01-06.
2. **Acumula, y reactivar la limpia.** Al reactivar se ponen en 0 `intentos_fallidos` y `bloqueado_hasta`. US-01 AC4-007 afirma que acumula.

Con cualquiera de las dos se agrega a US-08 AC4 el caso de D-2: la cuenta recibe 5 intentos con su clave mientras está desactivada y, después de reactivarla, entra con su clave.

**Propuesta de QA.** Opción 2: la puerta trata igual a todas las cuentas, como pide ADR-G-01, y el aviso de US-08 queda cierto.

**Decisión.** Pendiente.

---

## ADR-G-18. Cambios de la jornada frente a solicitudes ya enviadas

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-04 AC3 ("no deben invalidar las ya enviadas"), US-17 AC4 (pedidos que quedan sin sala) |
| Casos afectados | US-04 AC3-002 |

**Contexto.** US-04 AC3 dice que los cambios del panel "deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas". Al quitar o cambiar un bloque con pedidos encima, el sistema hace lo mismo que un bloqueo de US-17 AC4: primero muestra la lista de afectadas sin guardar nada y, al confirmar, rechaza las pendientes, cancela las aprobadas y avisa por correo (`agenda/views.py`, `editar_bloque`). Lo hace a propósito. El caso de uso CU-08 (curso 3a) solo dice que las solicitudes conservan su horario. Hoy US-04 AC3-002 certifica el rechazo de la pendiente: el test pasa, pero contra la letra de US-04 AC3. US-17 no tiene documento de casos. Viene de la auditoría de US-04 en `d9c19fc`.

**Opciones.**

1. **Manda US-04 AC3.** Las solicitudes ya enviadas conservan su horario y siguen su curso; el bloque queda vivo para esas fechas. Cambia el código de `agenda` y US-04 AC3-002 exige que la pendiente siga en revisión.
2. **Manda US-17 AC4.** Se reescribe US-04 AC3: los cambios se aplican a las solicitudes nuevas y, si dejan sin sala a solicitudes enviadas, el administrador las ve antes de confirmar; al confirmar, las pendientes se rechazan y las aprobadas se cancelan, con aviso. US-04 AC3-002 queda como está y se reescribe CU-08 (curso 3a).

**Propuesta de QA.** Opción 2: es lo implementado, el administrador ve a quién afecta antes de confirmar y los solicitantes reciben aviso. Con la opción 1 quedarían reservas en un horario que la sala ya no ofrece.

**Decisión.** Opción 2 - Aceptada (registrada el 2026-12-22). Es una decisión posterior al kickoff, que se añadió tras conversaciones con el cliente: por eso ningún criterio de US-04 ni de US-17 dice que se cancele una reserva. Vale para las dos historias:

- **US-04.** Cambiar el horario de un bloque o quitarlo de la jornada, con solicitudes encima, se hace en dos tiempos: el administrador ve primero las solicitudes afectadas y, al confirmar, las pendientes se rechazan, las aprobadas se cancelan y cada solicitante recibe un aviso por correo.
- **US-17.** Un bloqueo que afecta reservas aprobadas se advierte antes de confirmar (AC4) y, al confirmar, las reservas afectadas se cancelan y cada solicitante recibe un aviso por correo.

Queda pendiente reescribir US-04 AC3 y US-17 AC4 en el backlog y en sus documentos de casos. Los diagramas de casos de uso citan este ADR donde muestran la cancelación (ADR-G-24).

---

## ADR-G-19. Qué vista es el registro de las resoluciones

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Criterios | US-07 AC5 ("Cada resolución debe quedar registrada con el validador, la hora y el motivo."); el historial de validación es de US-11 |
| Casos afectados | US-07 AC5-006 |

**Contexto.** US-07 AC5-006 lee la resolución en el historial de validación (`/validacion/historial/`), que es la vista de US-11. El panel de US-07 también muestra las resueltas, pero solo las del día. Si "el registro" de AC5 es el panel, el caso prueba otra historia y un cambio del historial bajaría la salud de US-07. US-11 no tiene documento de casos. Viene de la auditoría de US-07 en `d9c19fc`.

**Opciones.**

1. **El registro es el historial de US-11.** Se escribe en US-07 AC5. AC5-006 queda como está, y la prueba de la vista misma (filtros, orden, permisos) queda para US-11.
2. **El registro es el panel de US-07.** AC5-006 afirma las resueltas del panel y deja el historial a US-11.

**Propuesta de QA.** Opción 1: el panel solo muestra lo resuelto en el día, y el historial es el único lugar donde la resolución queda a la vista después.

**Decisión.** Pendiente.

---

## ADR-G-20. Dónde ve el administrador los bloques sin check-out

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-15 AC7 ("para el personal técnico y el administrador"); US-14 AC1 y AC7 (el panel de bloques es del personal de apoyo) |
| Casos afectados | US-15 AC7-002 (hoy falla), AC7-003 |

**Contexto.** US-15 AC7 pide que un bloque sin check-out quede señalado como pendiente también para el administrador. El panel de bloques `/apoyo/` exige el rol de apoyo y lleva al administrador a `/apoyo/entrar/`; el historial de check-out solo lista los registrados, y ninguna otra vista del administrador muestra los pendientes (Nota de US-15 AC7-002, que queda como `posible_falso_positivo` hasta esta decisión). Hoy AC7-002 acepta cualquier "Pendiente" de dos páginas, y AC7-003 verifica la parte del administrador por la presencia del bloque en el historial. Viene de la auditoría de US-15 en `d9c19fc`.

**Opciones.**

1. **El administrador entra al panel de bloques de US-14.** Se escribe en US-14 (ADR-14-01 habla solo del personal de apoyo) y se prueba ahí su acceso. US-15 AC7-002 y AC7-003 se reescriben sobre la fila del bloque y su marca literal.
2. **Una vista del administrador muestra los pendientes**, por ejemplo el historial de check-out con los bloques terminados sin registro. US-14 no cambia; hay que definir la vista y la marca.

**Propuesta de QA.** Opción 1: reutiliza una vista que ya muestra la marca "Pendiente" y que US-14 ya prueba. US-15 AC7-002 queda como `posible_falso_positivo`: si la decisión confirma una de las vistas que revisa el caso, es un defecto real (Alta) y pasa a la Observación QA; si elige otra, cambia su oráculo.

**Decisión.** Pendiente.

---

## ADR-G-21. Cómo muestra el historial del solicitante una inasistencia

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-15 AC6 ("la reserva debe quedar registrada como inasistencia en el historial del solicitante"); el historial es Mis solicitudes (US-09) |
| Casos afectados | US-15 AC6-001 (hoy falla) |

**Contexto.** El historial del solicitante (`?vista=anteriores` de Mis solicitudes, US-09) dice "Confirmada" para una reserva a la que no asistió. US-15 AC6-001 verifica la inasistencia en la API del modelo (`Solicitud.objects.inasistencias()`), y hoy falla porque la ausencia del check-out no cuenta (ADR-G-05). Falta el oráculo visible que nombra el criterio, y para escribirlo hace falta el texto. US-09 no tiene documento de casos. Viene de la auditoría de US-15 en `d9c19fc`.

**Opciones.**

1. **Una sola etiqueta**, por ejemplo "Inasistencia", para las tres causas de ADR-G-05.
2. **Una etiqueta por causa**: la ausencia en el check-out, la reserva no confirmada a tiempo y la cancelada en su semana. El solicitante sabe además por qué cuenta.

**Propuesta de QA.** Opción 2, con el texto que escriba quien corrija AC6-001 y revise QA, como en ADR-G-14. US-15 AC6-001 suma el oráculo de la ausencia y las otras dos causas quedan para US-09 cuando tenga casos.

**Decisión.** Pendiente.

---

## ADR-G-22. Una historia, un caso de uso: división de US-03

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-03 AC1 a AC4; vale para todas las historias de `docs/tests/casos-de-uso.md` |
| Casos afectados | Ninguno: el documento de casos de US-03, sus pruebas, su marcador y su CSV no cambian |

**Contexto.** El documento de casos de uso trataba los casos de uso como una capa aparte (CU-01 a CU-13), derivada de las historias después del diseño. Sus fichas repetían los criterios y los casos de prueba, y quedaron atrasadas respecto de ellos. Se decidió que cada historia sea un caso de uso y que el documento conserve solo lo que no está en otro lado: los actores, quién inicia cada historia y cómo se relacionan las historias. La especificación de cada caso de uso son los criterios y los casos de prueba de su historia.

Un caso de uso tiene un solo actor iniciador, que persigue un objetivo. US-03 tiene dos. La tarea programada inicia el recordatorio (AC1 y AC2) y el solicitante inicia la confirmación o la cancelación (AC4). AC3 tiene una parte de cada uno: el mensaje lo envía el recordatorio, y sus botones los usa el solicitante.

**Opciones.**

1. **Un caso de uso con dos iniciadores.** US-03 queda entera, con el Planificador de tareas y el Solicitante como iniciadores. Sería el único caso de uso con dos objetivos.
2. **Dividir US-03 en el documento de casos de uso**, con el número de la historia y una letra:
   - **US-03a. Recordar la confirmación de las reservas.** La inicia el Planificador de tareas. Abarca AC1, AC2 y la parte de AC3 sobre el mensaje: AC3-001, AC3-002 y AC3-005.
   - **US-03b. Confirmar o cancelar una reserva.** La inicia el Solicitante. Abarca la parte de AC3 sobre los botones (AC3-003 y AC3-004) y AC4.
   - AC3-005 protege el mensaje y también las páginas de la acción: lo citan las dos.

   La historia del backlog, su documento de casos y sus pruebas no se dividen.

**Propuesta de QA.** Opción 2, como regla para todas las historias:

- Cada historia es un caso de uso con un solo actor iniciador. Si tiene dos, se divide en el documento de casos de uso con el número de la historia y una letra (a, b…). Se conserva el número para que la trazabilidad con el documento de casos, las pruebas y el CSV de la historia no cambie.
- Dos historias de actores distintos que dependen una de otra no se fusionan: la dependencia se anota como precondición. Es el caso de US-20, donde el administrador define el formulario, y US-15, donde el personal de apoyo lo completa.
- Un rol al que el sistema le deja hacer parte de lo que hace otro no es un segundo iniciador: se anota como participación en la ficha de su actor. Es el caso del Administrador, que resuelve solicitudes y consulta su historial (US-07 y US-11) aunque el panel del validador es solo del rol Validador.

**Decisión.** Propuesta de QA - Aceptada (2026-12-20).

> El tercer punto de la propuesta (un rol que hace parte de lo que hace otro no es un segundo iniciador) lo reemplaza ADR-G-23.

---

## ADR-G-23. Un actor iniciador por caso de uso: división de las historias

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-07, US-08, US-11, US-12 y US-15; vale para todas las historias de `docs/tests/casos-de-uso.md` |
| Casos afectados | Ninguno: los documentos de casos, las pruebas, los marcadores y los CSV de las historias no cambian |

**Contexto.** ADR-G-22 dividió US-03 porque tenía dos actores iniciadores. Pero dejó como participante, sin división, al rol que hace parte de lo que hace otro: el Administrador que resuelve solicitudes (US-07) y consulta su historial (US-11). Al cubrir todos los criterios en los diagramas aparecieron más historias con dos o tres actores que inician casos de uso:

- US-07: el Validador, el Administrador (desde su pestaña Validación) y el Planificador de tareas (el vencimiento de AC6).
- US-08: el Administrador y el Superusuario (el rol de administrador, AC6).
- US-11: el Validador y el Administrador.
- US-12: el Administrador y el Personal de apoyo (el check-out que gatilla la sanción automática, AC8).
- US-15: el Personal de apoyo y el Administrador (los bloques pendientes, AC7).

Un diagrama con varios iniciadores no dice qué hace cada uno: el lector tiene que seguir las flechas para saber qué casos de uso son de quién.

**Opciones.**

1. **Mantener ADR-G-22 tal cual.** Se divide solo la historia con dos objetivos distintos (US-03); los demás iniciadores se dibujan juntos y se anotan como participación.
2. **Un actor iniciador por caso de uso.** Toda historia con más de un actor iniciador se divide con una letra por actor (a, b, c…), como US-03.

**Decisión.** Opción 2 - Aceptada (2026-12-21), a pedido del equipo, porque es más clara:

- Cada caso de uso (`US-XX` o `US-XXa`) y su diagrama tienen un solo actor iniciador. Una historia con más de uno se divide con una letra por actor. La letra a es del actor del «Como»; en US-03 es del Planificador de tareas, porque su recordatorio es precondición de US-03b (ADR-G-22).
- Los actores que solo reciben algo (un correo, un aviso, un acceso) no cuentan: siguen a la derecha del diagrama de la parte que se lo entrega.
- Cada parte repite los casos de uso que comparte con otra: US-07a y US-07b tienen los mismos casos, cada uno con su actor. Entre todas las partes de una historia se cubren todos sus criterios.
- Un `<<extend>>` sobre el caso de uso de otra historia cuenta como iniciador al actor del caso base. Así, la sanción automática de US-12 (AC8) es US-12b, del Personal de apoyo.
- La división vale solo en `docs/tests/casos-de-uso.md` y en sus diagramas, igual que en ADR-G-22: el documento de casos, las pruebas, el marcador y el CSV siguen siendo de la historia entera.

Divisiones:

| Historia | Partes |
| --- | --- |
| US-03 | US-03a Planificador de tareas; US-03b Solicitante (ADR-G-22) |
| US-07 | US-07a Validador; US-07b Administrador; US-07c Planificador de tareas |
| US-08 | US-08a Administrador; US-08b Superusuario |
| US-11 | US-11a Validador; US-11b Administrador |
| US-12 | US-12a Administrador; US-12b Personal de apoyo |
| US-15 | US-15a Personal de apoyo; US-15b Administrador |

> ADR-G-24 retira US-12b: la sanción automática sale de US-12 AC8, que es una pregunta abierta (ADR-12-01). US-12 queda con un solo actor iniciador y no se divide.

---

## ADR-G-24. Lo que un criterio deja abierto no va en los diagramas de casos de uso

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | Vale para todas las historias de `docs/tests/casos-de-uso.md`; retira US-12b (US-12 AC8) |
| Casos afectados | Ninguno: los documentos de casos, las pruebas, los marcadores y los CSV de las historias no cambian |

**Contexto.** La auditoría de los diagramas de casos de uso del 2026-12-22 encontró casos de uso y actores que ningún criterio respalda, o que eligen una opción de un criterio abierto:

- US-03b: el aviso al validador que aprobó una reserva que se cancela. Solo lo pide el caso US-03 AC4-002.
- US-04 y US-17: la cancelación de las reservas que un cambio de la jornada o un bloqueo deja sin sala (ADR-G-18).
- US-04: AC6 (otros parámetros) bajo «Configurar los parámetros», con AC6 como pregunta abierta (ADR-G-06).
- US-07a y US-07b: el aviso al solicitante cuya solicitud se aprueba. Solo lo pide el caso US-07 AC4-005.
- US-08a: la carga de cuentas desde una planilla, sin criterio (ADR-08-03).
- US-10: «Confirmar una reserva aprobada antes de la sanción», que elige la lectura del 20/10 de AC6, pendiente con el cliente.
- US-12b: la sanción automática al llegar al umbral de incidentes. AC8 es una pregunta, y que la sanción sea automática sale del supuesto del caso AC8-001.

**Decisión.** Aceptada (2026-12-22), a pedido del equipo:

- El diagrama dice solo lo que dicen los criterios. Lo que un criterio deja abierto (una pregunta, un pendiente con el cliente, dos lecturas posibles) no es un caso de uso ni un actor: el diagrama lo nombra en una nota que apunta al ADR con la ambigüedad.
- Lo mismo con las incompletitudes: un comportamiento que ningún criterio pide, aunque lo pida un caso de prueba o esté en el código, va en una nota que apunta a su ADR.
- Si el ADR no existe, se crea.
- Un ADR aceptado que agrega o cambia un comportamiento antes de que se reescriba el criterio, como una decisión posterior al kickoff acordada con el cliente, sí respalda un caso de uso: el caso cita en gris el ADR en lugar del criterio.
- US-12b se retira: su único criterio era AC8. US-12 vuelve a ser un solo caso de uso, del Administrador (ADR-G-23).

| Diagrama | Qué cambia | ADR |
| --- | --- | --- |
| US-03b | Salen el Validador y el Servidor de correo (aviso de la cancelación) | ADR-03-03 (nuevo, propuesto) |
| US-04 | La cancelación por un cambio de la jornada cita el ADR. AC6 y el registro de la jornada pasan a notas | ADR-G-18 (aceptado), ADR-G-06, ADR-04-01 |
| US-07a, US-07b | Sale la flecha del aviso desde «Aprobar una solicitud» | ADR-07-04 (nuevo, propuesto) |
| US-08a | La carga desde una planilla cita el ADR | ADR-08-04 (nuevo, aceptado) |
| US-10 | Sale «Confirmar una reserva aprobada antes de la sanción» | ADR-10-02 (nuevo, propuesto) |
| US-12 | Sale US-12b; AC8 pasa a una nota | ADR-12-01 (nuevo, propuesto) |
| US-17 | La cancelación de las reservas afectadas cita el ADR | ADR-G-18 (aceptado) |
