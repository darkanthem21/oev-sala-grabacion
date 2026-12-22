# Casos de uso

Sistema de gestión de horarios y uso de la sala de grabación.

> **Versión 0.3 (21-12-2026).** Cada caso de uso tiene un solo actor iniciador: una historia
> con más de uno se divide con una letra por actor (ADR-G-23). Así se dividen US-03, US-07,
> US-08, US-11, US-12 y US-15.
>
> **Versión 0.2 (20-12-2026).** Cada historia de usuario es un caso de uso (ADR-G-22). Este
> documento conserva lo que no está en otro lado: los actores, quién inicia cada historia y
> cómo se relacionan las historias. La especificación de cada caso de uso son los criterios y
> los casos de prueba de su historia, en `docs/tests/us-XX-<slug>.md`.
>
> La versión 0.1 (16-12-2026) tenía trece casos de uso derivados de las historias (CU-01 a
> CU-13), con fichas de Curso Normal y Cursos Alternos. Se reemplazaron por las historias: la
> correspondencia está en [Casos de uso de la versión 0.1](#casos-de-uso-de-la-versión-01).

## Contenido

1. [Cómo leer este documento](#cómo-leer-este-documento)
2. [Actores](#actores)
3. [Casos de uso](#casos-de-uso-1)
4. [Relaciones entre casos de uso](#relaciones-entre-casos-de-uso)
5. [Diagramas de casos de uso](#diagramas-de-casos-de-uso)
6. [Historias sin documento de casos](#historias-sin-documento-de-casos)
7. [Casos de uso de la versión 0.1](#casos-de-uso-de-la-versión-01)

## Cómo leer este documento

| Parte del caso de uso | Dónde está |
|---|---|
| Nombre e identificador | El número y el título de la historia (`US-XX`). Una historia con más de un actor iniciador se divide con una letra por actor: `US-03a` y `US-03b`, `US-07a` a `US-07c` (ADR-G-22 y ADR-G-23) |
| Actor iniciador | Uno por caso de uso, con el nombre del catálogo de [Actores](#actores). En la historia sin dividir y en la parte a, el del «Como», salvo US-03a (ADR-G-23) |
| Actores secundarios | Quienes reciben algo del caso de uso o participan sin iniciarlo, según los criterios y el código |
| Precondiciones, curso normal y cursos alternos | Los criterios de aceptación y los casos de prueba del documento de la historia |
| Relaciones | [Relaciones entre casos de uso](#relaciones-entre-casos-de-uso) |
| Decisiones | `docs/adr/adr-general.md` (dos o más historias) y `docs/adr/adr-us-XX-<slug>.md` (una historia) |

**Diagramas de secuencia.** Cada caso de uso cita los diagramas de secuencia de su historia,
en `docs/diagramas/us-XX/`, que el equipo de desarrollo hizo para documentar el código. Se
dibujaron en distintos momentos del proyecto, así que es probable que alguno no refleje del
todo el código más reciente. Sirven para entender el flujo. Ante una diferencia, mandan el
código y los casos de prueba de la historia.

## Actores

### ACT-01 Usuario registrado

| | | |
|---|---|---|
| **Actor** | Usuario registrado | **ACT-01** |
| **Descripción** | Cualquier persona con una cuenta en el sistema, sea cual sea su rol. | |
| **Características** | Se identifica con su correo y su contraseña. Entra por la «puerta» (dirección de ingreso) de uno de sus roles: `/solicitante/entrar/`, `/validacion/entrar/`, `/configuracion/entrar/` o `/apoyo/entrar/`. | |
| **Relaciones** | Generalización de ACT-02, ACT-03, ACT-04 y ACT-05: cada uno hereda sus casos de uso. | |
| **Referencias** | Inicia US-01. Recibe el correo de bienvenida de US-08a y el acceso a las pantallas de sus roles (US-08a y US-08b, AC5). | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

| Atributos | | |
|---|---|---|
| **Nombre** | **Descripción** | **Tipo** |
| correo | Identificador de ingreso. Único en el sistema, sin distinguir mayúsculas ni espacios laterales. | Texto (correo) |
| nombre | Nombre visible. Puede estar vacío: entonces se muestra el correo. | Texto |
| roles | Uno o más de: Solicitante, Validador, Administrador, Personal de apoyo. | Lista |
| activo | Si la cuenta puede entrar. Las cuentas se desactivan, no se borran. | Booleano |
| intentos fallidos | Intentos fallidos consecutivos y fin del bloqueo temporal, si lo hay. | Número, fecha y hora |

| Comentarios |
|---|
| La tarjeta de US-01 dice «Como usuario solicitante registrado», pero sus criterios y US-08 AC4 dan una puerta de ingreso por rol, con el mismo ingreso para todos. Por eso el iniciador de US-01 es este actor y no ACT-02. |

### ACT-02 Solicitante

| | | |
|---|---|---|
| **Actor** | Solicitante | **ACT-02** |
| **Descripción** | Docente o funcionario que pide la sala para grabar una actividad de su área académica. | |
| **Características** | Pertenece a una o más áreas académicas activas. Entra por `/solicitante/entrar/`. | |
| **Relaciones** | Especialización de ACT-01. Recibe los correos que entrega ACT-08. | |
| **Referencias** | Inicia US-02, US-03b, US-09 y US-10. Recibe el recordatorio de US-03a, la resolución de US-07a y US-07b, el aviso de su solicitud vencida (US-07c), la sanción de US-12a, el bloqueo de fechas y su motivo (US-17 AC2, AC3 y AC7) y el aviso cuando un cambio de la jornada (US-04) o un bloqueo de fechas (US-17 AC4) le quita la sala. | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

| Atributos | | |
|---|---|---|
| **Nombre** | **Descripción** | **Tipo** |
| áreas | Áreas académicas a las que pertenece. Al menos una activa para poder solicitar. | Lista |
| inasistencias | Reservas a las que no asistió, según el check-out. Las usa la administración para sancionar. | Número |

| Comentarios |
|---|
| Un docente que dicta en varios programas pertenece a varias áreas y elige con cuál pide la sala (US-05 AC2). |

### ACT-03 Validador

| | | |
|---|---|---|
| **Actor** | Validador | **ACT-03** |
| **Descripción** | Persona de la Oficina que revisa las solicitudes pendientes y las aprueba o rechaza. | |
| **Características** | Entra por `/validacion/entrar/`. | |
| **Relaciones** | Especialización de ACT-01. El Administrador (ACT-04) también resuelve solicitudes. | |
| **Referencias** | Inicia US-07a y US-11a. Recibe el aviso de US-03b cuando se cancela una reserva que aprobó. Ve los bloqueos de US-17 en su panel y no puede aprobar un bloque bloqueado (AC2 y AC3). | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

| Comentarios |
|---|
| Ninguna solicitud se aprueba sola: toda reserva pasa por un validador o un administrador (US-07 AC6). |

### ACT-04 Administrador

| | | |
|---|---|---|
| **Actor** | Administrador | **ACT-04** |
| **Descripción** | Persona de la Oficina que configura el sistema: reglas, jornada, áreas, cuentas, sanciones, fechas bloqueadas y el formulario de check-out. | |
| **Características** | Entra por `/configuracion/entrar/`. Siempre debe existir al menos uno activo. | |
| **Relaciones** | Especialización de ACT-01. Inicia US-07b, US-11b y US-15b, partes de historias de otro rol (ADR-G-23): resuelve solicitudes desde su pestaña Validación, porque el panel del validador es solo del rol Validador; consulta el historial y abre cada resolución; ve los bloques sin check-out. Solo el Superusuario (ACT-06) le da o le quita el rol (ADR-08-01). | |
| **Referencias** | Inicia US-04, US-05, US-08a, US-12a, US-17 y US-20, y también US-07b, US-11b y US-15b (AC7, ADR-G-20). | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

| Comentarios |
|---|
| La regla «solo el superusuario da o quita el rol de administrador» quedó aceptada en ADR-08-01. |

### ACT-05 Personal de apoyo

| | | |
|---|---|---|
| **Actor** | Personal de apoyo | **ACT-05** |
| **Descripción** | Personal técnico que recibe a los solicitantes en la sala y registra el check-out de cada bloque. | |
| **Características** | Entra por `/apoyo/entrar/`. Hoy todo el personal de apoyo ve todos los bloques del día. | |
| **Relaciones** | Especialización de ACT-01. | |
| **Referencias** | Inicia US-14, US-15a y US-12b: su check-out es el caso base de la sanción automática de US-12 (AC8). Ve los bloqueos de US-17 en los bloques del día (AC2) y recibe en el check-out la versión vigente del formulario de US-20 (AC3). | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

| Comentarios |
|---|
| Si los bloques se asignan a una persona de apoyo en específico sigue sin decidirse y no está en el modelo de datos (US-14 AC7). |

### ACT-06 Superusuario

| | | |
|---|---|---|
| **Actor** | Superusuario | **ACT-06** |
| **Descripción** | Cuenta técnica de soporte con acceso a la administración de Django. | |
| **Características** | Puede no tener ningún rol del sistema. Entra por `/soporte/entrar/`. Sin rol, no entra a ninguna pantalla de rol. | |
| **Relaciones** | Actor iniciador de US-08b, «Dar o quitar el rol de administrador», que solo él puede hacer (AC6, ADR-08-01). | |
| **Referencias** | US-08 AC5-006 y AC6-006. ADR-08-01. | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

### ACT-07 Planificador de tareas

| | | |
|---|---|---|
| **Actor** | Planificador de tareas | **ACT-07** |
| **Descripción** | Proceso externo que ejecuta tareas a una hora dada. Hoy es el contenedor de tareas de `docker-compose.yml`, que corre `recordar_confirmaciones` cada hora. | |
| **Características** | No es una persona. Inicia el caso de uso sin intervención humana. En los diagramas de secuencia aparece como «Servicio tareas». | |
| **Relaciones** | Actor iniciador de US-03a y de US-07c, «Vencer las solicitudes sin resolver» (AC6). | |
| **Referencias** | US-03a (US-03 AC1). US-07 AC6-003, que supone que el vencimiento corre en esta tarea (ADR-07-03, sin implementar). `docs/despliegue.md`. | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

### ACT-08 Servidor de correo

| | | |
|---|---|---|
| **Actor** | Servidor de correo | **ACT-08** |
| **Descripción** | Sistema externo que entrega los correos que genera el sistema. | |
| **Características** | El sistema le entrega el correo al confirmar la transacción que lo origina. | |
| **Relaciones** | Actor secundario de US-01, US-03a, US-03b, US-04, US-07a, US-07b, US-07c, US-08a, US-12a y US-17. | |
| **Referencias** | US-01 AC6 (contraseña), US-03 AC2 (recordatorio), US-03b (aviso de cancelación al validador), US-07 (resolución y solicitud vencida), US-08 (bienvenida), US-12 (sanción), US-04 y US-17 (aviso de la sala quitada). | |
| **Autor** | Equipo del proyecto | **Fecha** 21-12-2026 · **Versión** 0.3 |

## Casos de uso

| Caso de uso | Actor iniciador | Actores secundarios | Documento de casos | Diagramas de secuencia (`docs/diagramas/`) |
|---|---|---|---|---|
| US-01 Inicio de sesión | Usuario registrado | Servidor de correo | `us-01-inicio-de-sesion.md` | `us-01/`: ingreso, intento fallido y cuenta bloqueada |
| US-02 Solicitud de reserva | Solicitante | | `us-02-solicitud-de-reserva.md` | `us-02/`: elegir el área, elegir el horario, consultar los bloques, cambiar de mes, completar los datos y enviar la solicitud |
| US-03a Recordar la confirmación de las reservas | Planificador de tareas | Solicitante (recibe el recordatorio), Servidor de correo | `us-03-notificacion-para-confirmar-la-reserva.md`: AC1, AC2, AC3-001, AC3-002 y AC3-005 | `us-03/`: recordatorio |
| US-03b Confirmar o cancelar una reserva | Solicitante | Validador (recibe el aviso de cancelación: va a quien aprobó la reserva, que puede ser un administrador; US-03 no tiene criterio para ese aviso), Servidor de correo | `us-03-notificacion-para-confirmar-la-reserva.md`: AC3-003, AC3-004, AC3-005 y AC4 | `us-03/`: confirmar la asistencia y cancelar la reserva |
| US-04 Panel de administrador | Administrador | Solicitante (aviso si un cambio de la jornada le quita la sala), Servidor de correo | `us-04-panel-de-administrador.md` | `us-04/`: ver las reglas, guardar los parámetros, guardar y quitar bloques, y ver el mes |
| US-05 Definición de áreas académicas | Administrador | | `us-05-definicion-de-areas-academicas.md` | `us-05/`: guardar y desactivar un área |
| US-07a Validar las solicitudes en el panel del validador | Validador | Solicitante (recibe la resolución), Servidor de correo | `us-07-panel-de-validacion.md`: AC1 a AC6 | `us-07/`: ver el panel y resolver con o sin tope |
| US-07b Validar las solicitudes desde el panel de administración | Administrador | Solicitante (recibe la resolución), Servidor de correo | `us-07-panel-de-validacion.md`: AC1 a AC6, desde la pestaña Validación (AC1-004, AC5-003) | `us-07/`: resolver con o sin tope |
| US-07c Vencer las solicitudes sin resolver | Planificador de tareas | Solicitante (recibe el aviso del vencimiento), Servidor de correo | `us-07-panel-de-validacion.md`: AC6-003 y AC6-005 | Sin diagrama de secuencia: no está implementado (ADR-07-03) |
| US-08a Gestionar las cuentas y sus roles | Administrador | Usuario registrado (recibe la bienvenida y el acceso de sus roles), Servidor de correo | `us-08-gestion-de-roles-y-usuarios.md`: AC1 a AC6 | `us-08/`: crear, desactivar y cargar cuentas, e ir al panel |
| US-08b Dar o quitar el rol de administrador | Superusuario | Usuario registrado (recibe el acceso del rol) | `us-08-gestion-de-roles-y-usuarios.md`: AC5 y AC6 (AC5-006, AC6-006) | Sin diagrama de secuencia: se hace en la administración de Django |
| US-09 Historial de solicitudes | Solicitante | | `us-09-historial-de-solicitudes-para-el-solicitante.md` | `us-09/`: ver mis solicitudes y retirar una solicitud |
| US-10 Historial de sanciones (solicitante) | Solicitante | | `us-10-historial-de-sanciones-para-el-solicitante.md` | `us-10/`: pedir la sala con una sanción vigente |
| US-11a Historial de resoluciones (validador) | Validador | | `us-11-historial-de-solicitudes-validador.md` | `us-11/`: ver el historial |
| US-11b Historial de resoluciones (administrador) | Administrador | | `us-11-historial-de-solicitudes-validador.md` | `us-11/`: ver el historial |
| US-12a Consultar los antecedentes y sancionar | Administrador | Solicitante (recibe la sanción), Servidor de correo | `us-12-historial-de-sanciones-administrador.md`: AC1 a AC7 | `us-12/`: ver el historial, aplicar y levantar una sanción |
| US-12b Sancionar al llegar al umbral de incidentes | Personal de apoyo (su check-out es el caso base) | | `us-12-historial-de-sanciones-administrador.md`: AC8 | Sin diagrama de secuencia: no está implementado (AC8 pendiente de definir) |
| US-14 Vista de bloques del personal de apoyo | Personal de apoyo | | `us-14-bloques-del-personal-de-apoyo.md` | `us-14/`: bloques del día. El check-out de `us-14/` es una referencia histórica, según `docs/diagramas.md` |
| US-15a Registrar el check-out de un bloque | Personal de apoyo | | `us-15-checkout-de-constancia.md`: AC1 a AC8 | El flujo vigente está en `us-20/`: editar el listado y registrar un check-out. `us-15/` guarda el prototipo anterior, como referencia histórica |
| US-15b Revisar los check-outs pendientes | Administrador | | `us-15-checkout-de-constancia.md`: AC7 (AC7-002 y AC7-003) | Sin diagrama de secuencia |
| US-17 Bloquear fechas de la sala | Administrador | Solicitante (ve el bloqueo y su motivo, y recibe el aviso si el bloqueo le quita la sala), Validador y Personal de apoyo (ven el bloqueo, AC2 y AC3), Servidor de correo | `us-17-restringir-bloques.md` | `us-17/`: bloquear, levantar y ver la semana |
| US-20 Modificar el formulario de check-out | Administrador | Personal de apoyo (recibe la versión vigente en el check-out, AC3) | `us-20-modificar-el-formulario-de-check-out.md` | `us-20/`: editar el listado, la asistencia y el historial en PDF |

Los documentos de casos están en `docs/tests/`. Las partes de una historia dividida comparten
su documento de casos, sus pruebas, su marcador y su CSV: US-03a y US-03b usan los de US-03,
con el marcador `us03`, y así las demás. La división vale solo en este documento y en sus
diagramas (ADR-G-22 y ADR-G-23).

## Relaciones entre casos de uso

| Relación | Origen | Destino | Cuándo |
|---|---|---|---|
| Precondición | US-01 Inicio de sesión | US-03b Confirmar o cancelar una reserva | Abrir la reserva pide una sesión de solicitante. El enlace del recordatorio se abre sin sesión: se pide ingresar y se vuelve a la acción (US-03 AC3-003). Desde la alerta, la sesión ya está abierta |
| Precondición | US-03a Recordar la confirmación | US-03b Confirmar o cancelar | El recordatorio habilita la confirmación y trae los botones de la acción. El solicitante también puede confirmar o cancelar desde la alerta de la plataforma (US-03 AC2), que aparece tras el recordatorio |
| `<<extend>>` | US-15a Registrar el check-out de un bloque | US-14 Vista de bloques | Desde la lista del día, en un bloque terminado sin check-out |
| `<<extend>>` | US-12b Sancionar al llegar al umbral de incidentes | US-15a Registrar el check-out de un bloque | Cuando el check-out lleva al solicitante al número de incidentes que gatilla una sanción, el sistema lo sanciona sin el administrador (US-12 AC8, pendiente de definir; así lo plantea el caso AC8-001) |
| `<<extend>>` | US-10 Historial de sanciones (solicitante) | US-02 Solicitud de reserva | Con una sanción vigente, el formulario de solicitud se muestra bloqueado, con el motivo y la fecha en que se habilita (US-10 AC2) |
| Dependencia | US-15a Registrar el check-out de un bloque | US-20 Modificar el formulario de check-out | El check-out muestra la versión vigente del formulario. Mientras el administrador no la cambie, es el listado inicial (US-15 AC1), así que US-20 no es precondición de US-15. US-20 AC3 a AC5 fijan reglas del check-out: versión vigente, campos obligatorios, observaciones, imagen de integridad y asistencia. Conflicto entre ambas: ADR-G-15 |

Los diagramas usan solo las relaciones de UML entre casos de uso: `<<include>>`, `<<extend>>`
y la generalización. Una precondición o una dependencia entre historias no es una relación de
UML, así que se escribe como nota en el diagrama: la precondición dice qué tiene que haber
ocurrido antes, y la dependencia, qué usa una historia de otra. La nota de US-03b nombra a
US-01, pero el diagrama no dibuja su caso de uso.

US-08 no se relaciona con US-01. El correo de bienvenida manda un enlace firmado de Django
(`/clave/<uid>/<token>/`) y no pasa por «¿Olvidaste tu contraseña?». Si el enlace vence, la
persona pide el cambio de contraseña de US-01 AC6, pero esa es otra interacción suya, no parte
de US-08. Con ADR-01-01, el cambio de contraseña de US-01 pasa a un código de 6 dígitos;
ningún ADR dice si el correo de bienvenida también pasa al código.

Levantar una sanción es de US-12a (lo hace el administrador). Su diagrama en
`docs/diagramas.md` está titulado «US-10 y US-12» porque el solicitante ve el resultado en
US-10.

## Diagramas de casos de uso

Un diagrama por caso de uso, en `docs/tests/diagramas/`. El rectángulo es la historia y
adentro están los casos de uso con los que interactúan sus actores; debajo de cada uno, en
gris, los criterios que lo respaldan. Todo criterio de la historia respalda al menos un caso de
uso de su diagrama. Los casos de uso en blanco son de otra historia: están
dentro del rectángulo porque esta historia los extiende.

- **Actores.** Los que inician algún caso de uso están a la izquierda, con la flecha hacia el
  caso de uso. Cada diagrama tiene uno solo (ADR-G-23): por eso el administrador que resuelve
  está en US-07b, el planificador que vence las solicitudes en US-07c y el superusuario que da
  el rol en US-08b. Los que solo reciben algo (un correo, un aviso, una alerta, el acceso o una versión
  del formulario) están a la derecha, con la flecha desde el caso de uso.
- **Actores apilados.** Dos o más actores secundarios que reciben de los mismos casos de uso
  se dibujan como un solo actor, con un nombre por línea debajo, para que las flechas no se
  crucen: Solicitante y Servidor de correo en US-04, US-07a, US-07b, US-07c y US-12a;
  Validador y Servidor de correo en US-03b; Validador y Personal de apoyo en US-17. Si uno
  recibe de un caso de uso más que el otro, van por separado.
- **Extensiones.** Un caso de uso que extiende a otro (`<<extend>>`) no tiene actor propio:
  el actor se asocia con el caso base, aunque sea de otra historia (US-10, US-12b y US-15a).
- **Relaciones entre historias.** Un `<<extend>>` aparece en el diagrama de la historia que
  extiende (US-10, US-12b y US-15a), con el caso base en blanco, en la misma columna que el caso que lo
  extiende. Las precondiciones y las dependencias
  aparecen como notas, en los diagramas de las dos historias: US-03a y US-03b, US-15a y US-20.
- **Notas.** Explican lo que no es un caso de uso ni una relación de UML: las precondiciones,
  las dependencias y la lectura de algunos criterios, como el supuesto del vencimiento de
  US-07 AC6 o la rehabilitación de US-10 AC5. Una nota no reemplaza al caso de uso: el
  criterio que explica está también bajo un caso de uso.

Cada imagen se compila desde su `.puml`, con el estilo de `docs/tests/diagramas/estilo.iuml`
(mismas fuentes y colores que los diagramas de secuencia del proyecto):

```sh
plantuml -tpng docs/tests/diagramas/*.puml
```

Los elementos con el estereotipo `<<oculto>>` (definido en `estilo.iuml`) son separadores
invisibles: sirven solo para ubicar los demás en filas y columnas, por ejemplo para que ningún
actor quede a la altura del título o para que la caja alcance a todos los elementos de un lado.
No son casos de uso. Igual que `<<externo>>`, es un estereotipo de estilo: no se muestra en la
imagen.

### US-01 Inicio de sesión

![US-01 Inicio de sesión](diagramas/us-01.png)

### US-02 Solicitud de reserva

![US-02 Solicitud de reserva](diagramas/us-02.png)

### US-03a Recordar la confirmación de las reservas

![US-03a Recordar la confirmación de las reservas](diagramas/us-03a.png)

### US-03b Confirmar o cancelar una reserva

![US-03b Confirmar o cancelar una reserva](diagramas/us-03b.png)

### US-04 Panel de administrador

![US-04 Panel de administrador](diagramas/us-04.png)

### US-05 Definición de áreas académicas

![US-05 Definición de áreas académicas](diagramas/us-05.png)

### US-07a Validar las solicitudes en el panel del validador

![US-07a Validar las solicitudes en el panel del validador](diagramas/us-07a.png)

### US-07b Validar las solicitudes desde el panel de administración

![US-07b Validar las solicitudes desde el panel de administración](diagramas/us-07b.png)

### US-07c Vencer las solicitudes sin resolver

![US-07c Vencer las solicitudes sin resolver](diagramas/us-07c.png)

### US-08a Gestionar las cuentas y sus roles

![US-08a Gestionar las cuentas y sus roles](diagramas/us-08a.png)

### US-08b Dar o quitar el rol de administrador

![US-08b Dar o quitar el rol de administrador](diagramas/us-08b.png)

### US-09 Historial de solicitudes

![US-09 Historial de solicitudes](diagramas/us-09.png)

### US-10 Historial de sanciones (solicitante)

![US-10 Historial de sanciones (solicitante)](diagramas/us-10.png)

### US-11a Historial de resoluciones (validador)

![US-11a Historial de resoluciones (validador)](diagramas/us-11a.png)

### US-11b Historial de resoluciones (administrador)

![US-11b Historial de resoluciones (administrador)](diagramas/us-11b.png)

### US-12a Consultar los antecedentes y sancionar

![US-12a Consultar los antecedentes y sancionar](diagramas/us-12a.png)

### US-12b Sancionar al llegar al umbral de incidentes

![US-12b Sancionar al llegar al umbral de incidentes](diagramas/us-12b.png)

### US-14 Vista de bloques del personal de apoyo

![US-14 Vista de bloques del personal de apoyo](diagramas/us-14.png)

### US-15a Registrar el check-out de un bloque

![US-15a Registrar el check-out de un bloque](diagramas/us-15a.png)

### US-15b Revisar los check-outs pendientes

![US-15b Revisar los check-outs pendientes](diagramas/us-15b.png)

### US-17 Bloquear fechas de la sala

![US-17 Bloquear fechas de la sala](diagramas/us-17.png)

### US-20 Modificar el formulario de check-out

![US-20 Modificar el formulario de check-out](diagramas/us-20.png)

## Historias sin documento de casos

Todas las historias de la tabla de [Casos de uso](#casos-de-uso-1) tienen su documento de casos
en `docs/tests/`. Una historia sin documento de casos no tiene diagrama: su diagrama se dibuja
cuando el documento existe, con un caso de uso por cada parte de la historia y todos sus
criterios bajo esos casos.

## Casos de uso de la versión 0.1

| Versión 0.1 | Versión 0.3 |
|---|---|
| CU-01 Iniciar sesión | US-01 |
| CU-02 Restablecer la contraseña | US-01 (AC6) |
| CU-03 Solicitar una reserva | US-02 |
| CU-04 Solicitar un horario en un rango de fechas | US-02 |
| CU-05 Recordar la confirmación de las reservas | US-03a |
| CU-06 Confirmar o cancelar una reserva | US-03b |
| CU-07 Configurar las reglas de reserva | US-04 |
| CU-08 Configurar la jornada de bloques | US-04 |
| CU-09 Gestionar las áreas académicas | US-05 |
| CU-10 Gestionar las cuentas de usuario | US-08a |
| CU-11 Validar las solicitudes | US-07a y US-07b |
| CU-12 Consultar los bloques del día | US-14 |
| CU-13 Registrar el check-out de un bloque | US-15a |

Los seis temas abiertos de la versión 0.1 siguen en sus ADR: ADR-G-01 (cuenta desactivada),
ADR-02-02 (rango de fechas con días no disponibles), ADR-G-04 y ADR-G-06 (límites y
parámetros), ADR-08-01 (quién administra a los administradores), ADR-14-01 (asignación de los
bloques al personal de apoyo) y ADR-15-03 (edición del check-out).
