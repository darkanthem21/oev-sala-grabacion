# Casos de uso

Sistema de gestión de horarios y uso de la sala de grabación.

> **Versión 0.6 (29-12-2026).** Se agrega US-06, que ya tiene documento de casos, dividida en
> US-06a, US-06b y US-06c. La alerta de US-03 AC2 pasa a US-03b, porque no depende del
> recordatorio (ADR-03-04). US-04 y US-08a citan los criterios que ya se escribieron (US-04 AC3,
> US-08 AC8 y AC9) en lugar de sus ADR. La tabla de casos de uso nombra los diagramas de
> secuencia vigentes. Ante una diferencia con el código, mandan los criterios y los ADR.
>
> **Versión 0.5 (27-12-2026).** Se agregan US-13, US-16, US-18 y US-19, que ya tienen documento
> de casos. US-17 cita solo su AC4, que ahora dice que las reservas se cancelan. US-12, US-15a y
> US-20 suman notas por las historias nuevas y por ADR posteriores a la versión 0.4 (ADR-G-29,
> ADR-G-30, ADR-G-31 y ADR-G-35).
>
> **Versión 0.4 (22-12-2026).** Un diagrama dice solo lo que dicen los criterios: lo que un
> criterio deja abierto, o un comportamiento que ningún criterio pide, va en una nota que
> apunta a su ADR (ADR-G-24). Por eso US-12b se retira y US-12 vuelve a ser un solo caso de
> uso.
>
> **Versión 0.3 (21-12-2026).** Cada caso de uso tiene un solo actor iniciador: una historia
> con más de uno se divide con una letra por actor (ADR-G-22). Así se dividen US-03, US-07,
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
| Nombre e identificador | El número y el título de la historia (`US-XX`). Una historia con más de un actor iniciador se divide con una letra por actor: `US-03a` y `US-03b`, `US-06a` a `US-06c` (ADR-G-22) |
| Actor iniciador | Uno por caso de uso, con el nombre del catálogo de [Actores](#actores). En la historia sin dividir y en la parte a, el del «Como», salvo US-03a (ADR-G-22) |
| Actores secundarios | Quienes reciben algo del caso de uso o participan sin iniciarlo, según los criterios o un ADR aceptado (ADR-G-24) |
| Precondiciones, curso normal y cursos alternos | Los criterios de aceptación y los casos de prueba del documento de la historia |
| Relaciones | [Relaciones entre casos de uso](#relaciones-entre-casos-de-uso) |
| Decisiones | `docs/adr/adr-general.md` (dos o más historias), `docs/adr/adr-us-XX-<slug>.md` (una historia) y `docs/adr/adr-pruebas.md` (casos ajustados porque cambió el sistema) |

**Diagramas de secuencia.** Cada caso de uso cita los diagramas de secuencia de su historia,
en `docs/diagramas/us-XX/`, junto a los de casos de uso. Los de secuencia se dibujan desde el
código y dicen lo que hace hoy ([Diagramas](../diagramas.md#comportamiento)). Los de casos de
uso dicen lo que piden las historias.

**Ante una diferencia.** Mandan los criterios de la historia y sus ADR aceptados, no el código:
si el código hace otra cosa, es un defecto o algo sin implementar, y se registra en los casos
de prueba o en un ADR.

## Actores

### ACT-01 Usuario registrado

| | | |
|---|---|---|
| **Actor** | Usuario registrado | **ACT-01** |
| **Descripción** | Cualquier persona con una cuenta en el sistema, sea cual sea su rol. | |
| **Características** | Se identifica con su correo y su contraseña. Entra por la «puerta» (dirección de ingreso) de uno de sus roles: `/solicitante/entrar/`, `/validacion/entrar/`, `/configuracion/entrar/` o `/apoyo/entrar/`. | |
| **Relaciones** | Generalización de ACT-02, ACT-03, ACT-04 y ACT-05: cada uno hereda sus casos de uso. | |
| **Referencias** | Inicia US-01. Recibe el correo de bienvenida de US-08a y el acceso a las pantallas de sus roles (US-08a y US-08b, AC5). | |
| **Autor** | Equipo del proyecto | **Fecha** 22-12-2026 · **Versión** 0.4 |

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
| **Referencias** | Inicia US-02, US-03b, US-06b, US-09 y US-10. Recibe el recordatorio de US-03a, el rechazo de una disputa (US-06a), la resolución de US-07a y US-07b, el aviso de su solicitud vencida (US-07c), la sanción de US-12, también si se aplica desde un reporte (US-13 AC5), el bloqueo de fechas y su motivo (US-17 AC2, AC3 y AC7) y el aviso cuando un cambio de la jornada (US-04 AC3) o un bloqueo de fechas (US-17 AC4) le quita la sala. | |
| **Autor** | Equipo del proyecto | **Fecha** 29-12-2026 · **Versión** 0.6 |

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
| **Referencias** | Inicia US-06a, US-07a y US-11a. Ve el nuevo orden de las disputas cuando cambia la prioridad de un área (US-06c). El aviso cuando se cancela una reserva que aprobó (US-03b) no tiene criterio (ADR-03-03). Ve los bloqueos de US-17 en su panel y no puede aprobar un bloque bloqueado (AC2 y AC3). | |
| **Autor** | Equipo del proyecto | **Fecha** 29-12-2026 · **Versión** 0.6 |

| Comentarios |
|---|
| Ninguna solicitud se aprueba sola: toda reserva pasa por un validador o un administrador (US-07 AC6). |

### ACT-04 Administrador

| | | |
|---|---|---|
| **Actor** | Administrador | **ACT-04** |
| **Descripción** | Persona de la Oficina que configura el sistema: reglas, jornada, áreas, cuentas, sanciones, fechas bloqueadas y el formulario de check-out. También revisa los reportes de incidentes y consulta y exporta la ocupación de la sala. | |
| **Características** | Entra por `/configuracion/entrar/`. Siempre debe existir al menos uno activo. | |
| **Relaciones** | Especialización de ACT-01. Inicia US-06c, US-07b, US-11b y US-15b, partes de historias de otro rol (ADR-G-22): define la prioridad de las áreas; resuelve solicitudes desde su pestaña Validación, porque el panel del validador es solo del rol Validador; consulta el historial y abre cada resolución; ve los bloques sin check-out. Solo el Superusuario (ACT-06) le da o le quita el rol (ADR-08-01). | |
| **Referencias** | Inicia US-04, US-05, US-08a, US-12, US-13, US-17, US-18, US-19 y US-20, y también US-06c, US-07b, US-11b y US-15b (AC7, ADR-G-20). Recibe el reporte de cada incidente y su aviso (US-16 AC5 y AC7). | |
| **Autor** | Equipo del proyecto | **Fecha** 29-12-2026 · **Versión** 0.6 |

| Comentarios |
|---|
| La regla «solo el superusuario da o quita el rol de administrador» quedó aceptada en ADR-08-01. |

### ACT-05 Personal de apoyo

| | | |
|---|---|---|
| **Actor** | Personal de apoyo | **ACT-05** |
| **Descripción** | Personal técnico que recibe a los solicitantes en la sala y registra el check-out de cada bloque, con el reporte de cada incidente. | |
| **Características** | Entra por `/apoyo/entrar/`. Todo el personal de apoyo ve todos los bloques del día (US-14 AC7). | |
| **Relaciones** | Especialización de ACT-01. | |
| **Referencias** | Inicia US-14, US-15a y US-16. Si puede abrir también los reportes del administrador está abierto (US-13, ADR-13-03). Si su check-out puede gatillar una sanción sin el administrador está abierto (US-12 AC8, ADR-12-01). Ve los bloqueos de US-17 en los bloques del día (AC2) y recibe en el check-out la versión vigente del formulario de US-20 (AC3). | |
| **Autor** | Equipo del proyecto | **Fecha** 27-12-2026 · **Versión** 0.5 |

| Comentarios |
|---|
| Los bloques no se asignan a una persona de apoyo en específico (US-14 AC7, ADR-14-01). |

### ACT-06 Superusuario

| | | |
|---|---|---|
| **Actor** | Superusuario | **ACT-06** |
| **Descripción** | Cuenta técnica de soporte con acceso a la administración de Django. | |
| **Características** | Puede no tener ningún rol del sistema. Entra por `/soporte/entrar/`. Sin rol, no entra a ninguna pantalla de rol. | |
| **Relaciones** | Actor iniciador de US-08b: da o quita el rol de administrador y edita la cuenta de otro administrador, que solo él puede hacer (AC6, ADR-08-01). | |
| **Referencias** | US-08 AC5-006 y AC6-006. ADR-08-01. En `/admin/` también puede acortar una sanción sin pasar por US-12: si debe poder está abierto (ADR-12-02). | |
| **Autor** | Equipo del proyecto | **Fecha** 27-12-2026 · **Versión** 0.5 |

### ACT-07 Planificador de tareas

| | | |
|---|---|---|
| **Actor** | Planificador de tareas | **ACT-07** |
| **Descripción** | Proceso externo que ejecuta tareas a una hora dada. Hoy es el contenedor de tareas de `docker-compose.yml`, que corre `recordar_confirmaciones` cada hora. | |
| **Características** | No es una persona. Inicia el caso de uso sin intervención humana. En los diagramas de secuencia aparece como «Servicio tareas». | |
| **Relaciones** | Actor iniciador de US-03a y de US-07c, «Vencer las solicitudes sin resolver» (AC6). | |
| **Referencias** | US-03a (US-03 AC1). US-07 AC6-003, que supone que el vencimiento corre en esta tarea (ADR-07-03, sin implementar). `docs/despliegue.md`. | |
| **Autor** | Equipo del proyecto | **Fecha** 22-12-2026 · **Versión** 0.4 |

### ACT-08 Servidor de correo

| | | |
|---|---|---|
| **Actor** | Servidor de correo | **ACT-08** |
| **Descripción** | Sistema externo que entrega los correos que genera el sistema. | |
| **Características** | El sistema le entrega el correo al confirmar la transacción que lo origina. | |
| **Relaciones** | Actor secundario de US-01, US-03a, US-04, US-06a, US-07a, US-07b, US-07c, US-08a, US-12, US-13 (por la sanción de US-12) y US-17. | |
| **Referencias** | US-01 AC6 (contraseña), US-03 AC2 (recordatorio), US-06 AC7 (rechazo de una disputa), US-07 (rechazo y solicitud vencida), US-08 AC1 y AC9 (bienvenida), US-12 (sanción), US-04 AC3 y US-17 AC4 (aviso de la sala quitada, ADR-G-18). Sin criterio: el aviso de la cancelación a quien aprobó la reserva (ADR-03-03) y el de la aprobación (ADR-07-04). Sin canal definido: el aviso de un incidente al administrador (US-16 AC7, ADR-16-01). | |
| **Autor** | Equipo del proyecto | **Fecha** 29-12-2026 · **Versión** 0.6 |

## Casos de uso

| Caso de uso | Actor iniciador | Actores secundarios | Documento de casos | Diagramas de secuencia (`docs/diagramas/`) |
|---|---|---|---|---|
| US-01 Inicio de sesión | Usuario registrado | Servidor de correo | `us-01-inicio-de-sesion.md` | `us-01/`: ingreso, intento fallido y cuenta bloqueada |
| US-02 Solicitud de reserva | Solicitante | | `us-02-solicitud-de-reserva.md` | `us-02/`: elegir el área, elegir el horario, consultar los bloques, cambiar de mes, completar los datos y enviar la solicitud |
| US-03a Recordar la confirmación de las reservas | Planificador de tareas | Solicitante (recibe el recordatorio), Servidor de correo | `us-03-notificacion-para-confirmar-la-reserva.md`: AC1, AC2-001, AC3-001, AC3-002 y AC3-005 | `us-03/`: recordatorio |
| US-03b Confirmar o cancelar una reserva | Solicitante | Ninguno. El aviso de la cancelación a quien aprobó la reserva no tiene criterio (ADR-03-03) | `us-03-notificacion-para-confirmar-la-reserva.md`: AC2-002 a AC2-004 (la alerta), AC3-003, AC3-004, AC3-005 y AC4 | `us-03/`: confirmar la asistencia y cancelar la reserva |
| US-04 Panel de administrador | Administrador | Solicitante (aviso si un cambio de la jornada le quita la sala, AC3), Servidor de correo | `us-04-panel-de-administrador.md`. AC6 está abierto (ADR-G-06) | `us-04/`: ver las reglas, guardar los parámetros, guardar y quitar bloques, y ver el mes |
| US-05 Definición de áreas académicas | Administrador | | `us-05-definicion-de-areas-academicas.md` | `us-05/`: guardar y desactivar un área |
| US-06a Resolver las solicitudes en disputa | Validador | Solicitante (recibe el rechazo, con un motivo que explica que el bloque se asignó a otra solicitud, AC7), Servidor de correo | `us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md`: AC2 a AC7 | `us-06/`: comparar las prioridades. La resolución está en `us-07/`: resolver con tope |
| US-06b Consultar la disputa de una solicitud | Solicitante | | `us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md`: AC2, AC3, AC8 y AC9. El detalle de la disputa (AC8) está pendiente de implementación: hoy se avisa que la hay y hasta cuándo se puede pedir el bloque. Si se nombra a los demás lo decide ADR-06-02 | `us-06/`: ver que un horario está en disputa |
| US-06c Definir la prioridad de las áreas | Administrador | Validador (ve el nuevo orden de las disputas abiertas) | `us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md`: AC1 | Sin diagrama propio: la prioridad se guarda con el área, en `us-05/`: guardar un área |
| US-07a Validar las solicitudes en el panel del validador | Validador | Solicitante (recibe el rechazo y su motivo; el aviso de la aprobación no tiene criterio, ADR-07-04), Servidor de correo | `us-07-panel-de-validacion.md`: AC1 a AC6 | `us-07/`: ver el panel y resolver con o sin tope |
| US-07b Validar las solicitudes desde el panel de administración | Administrador | Solicitante (recibe el rechazo y su motivo; el aviso de la aprobación no tiene criterio, ADR-07-04), Servidor de correo | `us-07-panel-de-validacion.md`: AC1 a AC6, desde la pestaña Validación (AC1-004, AC5-003) | `us-07/`: resolver con o sin tope |
| US-07c Vencer las solicitudes sin resolver | Planificador de tareas | Solicitante (recibe el aviso del vencimiento), Servidor de correo | `us-07-panel-de-validacion.md`: AC6-003 y AC6-005 | Sin diagrama de secuencia: no está implementado (ADR-07-03) |
| US-08a Gestionar las cuentas y sus roles | Administrador | Usuario registrado (recibe la bienvenida y el acceso de sus roles), Servidor de correo | `us-08-gestion-de-roles-y-usuarios.md`: AC1 a AC6, y AC8 y AC9 (la carga desde una planilla) | `us-08/`: crear, desactivar y cargar cuentas, e ir al panel |
| US-08b Dar o quitar el rol de administrador | Superusuario | Usuario registrado (recibe el acceso del rol) | `us-08-gestion-de-roles-y-usuarios.md`: AC5 y AC6 (AC5-006, AC6-006), también editar la cuenta de otro administrador | Sin diagrama de secuencia: se hace en la administración de Django |
| US-09 Historial de solicitudes | Solicitante | | `us-09-historial-de-solicitudes-para-el-solicitante.md` | `us-09/`: ver mis solicitudes y retirar una solicitud |
| US-10 Historial de sanciones (solicitante) | Solicitante | | `us-10-historial-de-sanciones-para-el-solicitante.md`: AC1 a AC5. AC6 está pendiente con el cliente (ADR-10-02) | `us-10/`: pedir la sala con una sanción vigente |
| US-11a Historial de resoluciones (validador) | Validador | | `us-11-historial-de-solicitudes-validador.md` | `us-11/`: ver el historial |
| US-11b Historial de resoluciones (administrador) | Administrador | | `us-11-historial-de-solicitudes-validador.md` | `us-11/`: ver el historial |
| US-12 Historial de sanciones (administrador) | Administrador | Solicitante (recibe la sanción), Servidor de correo | `us-12-historial-de-sanciones-administrador.md`: AC1 a AC7. AC8 está abierto (ADR-12-01) | `us-12/`: ver el historial, aplicar y levantar una sanción |
| US-13 Revisar reportes de incidentes (administrador) | Administrador | Solicitante (recibe la sanción de US-12), Servidor de correo | `us-13-revisar-reportes-de-incidentes-administrador.md`. Los filtros (AC4), la sanción desde el reporte (AC5) y su vínculo (AC7) no están implementados | `us-13/`: revisar las incidencias |
| US-14 Vista de bloques del personal de apoyo | Personal de apoyo | | `us-14-bloques-del-personal-de-apoyo.md` | `us-14/`: ver los bloques del día y entrar al check-out |
| US-15a Registrar el check-out de un bloque | Personal de apoyo | | `us-15-checkout-de-constancia.md`: AC1 a AC8 | `us-14/`: entrar al check-out y registrar la asistencia. `us-15/`: completar el checklist de cierre. `us-20/`: corregir un check-out |
| US-15b Revisar los check-outs pendientes | Administrador | | `us-15-checkout-de-constancia.md`: AC7 (AC7-002 y AC7-003) | Sin diagrama de secuencia |
| US-16 Generar reporte de incidentes (personal de apoyo) | Personal de apoyo | Administrador (recibe el reporte y el aviso; el canal del aviso está abierto, ADR-16-01) | `us-16-generar-reporte-de-incidentes-pa.md`. El tipo de incidente (AC3), el aviso (AC7) y el respaldo sin conexión (AC8) no están implementados | `us-16/`: ver las incidencias de un check-out. El reporte se envía con el check-out, en `us-15/`: completar el checklist de cierre |
| US-17 Bloquear fechas de la sala | Administrador | Solicitante (ve el bloqueo y su motivo, y recibe el aviso si el bloqueo le quita la sala, AC4), Validador y Personal de apoyo (ven el bloqueo, AC2 y AC3), Servidor de correo | `us-17-restringir-bloques.md` | `us-17/`: bloquear, levantar y ver la semana |
| US-18 Indicador visual de ocupación | Administrador | | `us-18-indicador-visual-de-ocupacion.md`: AC1 a AC7. AC8 está abierto (ADR-G-33) | Sin diagrama de secuencia: no está implementado |
| US-19 Exportar calendario y métricas | Administrador | | `us-19-exportar-calendario-y-metricas.md`: AC1 a AC6. AC7 está abierto (ADR-19-04) | Sin diagrama de secuencia: no está implementado |
| US-20 Modificar el formulario de check-out | Administrador | Personal de apoyo (recibe la versión vigente en el check-out, AC3) | `us-20-modificar-el-formulario-de-check-out.md` | `us-20/`: editar el listado, corregir un check-out y consultar el historial y su PDF |

Los documentos de casos están en `docs/tests/`. Las partes de una historia dividida comparten
su documento de casos, sus pruebas, su marcador y su CSV: US-03a y US-03b usan los de US-03,
con el marcador `us03`, y así las demás. La división vale solo en este documento y en sus
diagramas (ADR-G-22).

## Relaciones entre casos de uso

| Relación | Origen | Destino | Cuándo |
|---|---|---|---|
| Precondición | US-01 Inicio de sesión | US-03b Confirmar o cancelar una reserva | Abrir la reserva pide una sesión de solicitante. El enlace del recordatorio se abre sin sesión: se pide ingresar y se vuelve a la acción (US-03 AC3-003). Desde la alerta, la sesión ya está abierta |
| Dependencia | US-03b Confirmar o cancelar una reserva | US-03a Recordar la confirmación | El correo del recordatorio trae los botones que abren la reserva (US-03 AC3). No es una precondición: la alerta de la plataforma (AC2) aparece cuando la reserva entra al plazo de confirmación, aunque el correo falle o la tarea esté detenida (ADR-03-04), y desde ella también se confirma o se cancela |
| `<<extend>>` | US-06b Consultar la disputa de una solicitud | US-09 Historial de solicitudes | En Mis solicitudes, cuando otra solicitud pendiente pide alguno de los mismos bloques en la misma fecha (US-06 AC2 y AC8) |
| Dependencia | US-06a Resolver las solicitudes en disputa | US-07a Validar las solicitudes en el panel del validador | La disputa se ve y se resuelve en el panel de US-07, que muestra juntas las solicitudes que compiten, ordenadas por la prioridad de su área (US-07 AC2), y rechaza a las demás al aprobar una (US-07 AC3). US-06 agrega el desempate por hora de envío y el corte (AC4), la advertencia y la confirmación antes del corte (AC5) y el motivo que explica la asignación (AC7) |
| Dependencia | US-06a Resolver las solicitudes en disputa | US-06c Definir la prioridad de las áreas | Las disputas se ordenan por la prioridad vigente de cada área (US-06 AC4). Un cambio se refleja de inmediato en las que están abiertas (US-06 AC1) |
| Dependencia | US-06c Definir la prioridad de las áreas | US-05 Definición de áreas académicas | La prioridad es un dato del área y se edita en su formulario (US-05 AC1) |
| Dependencia | US-06a y US-06b | US-04 Panel de administrador | El corte de cada fecha se calcula con los parámetros del plazo para pedir. Si el administrador los cambia, el corte cambia con ellos (US-06 AC3) |
| `<<extend>>` | US-15a Registrar el check-out de un bloque | US-14 Vista de bloques | Desde la lista del día, en un bloque terminado sin check-out |
| `<<extend>>` | US-16 Generar reporte de incidentes | US-15a Registrar el check-out de un bloque | Al marcar un ítem del checklist como problema. El check-out no se cierra con el reporte incompleto (US-16 AC1 y AC4). La descripción y la foto del reporte son las que US-15 AC3 pide por cada ítem incumplido |
| `<<extend>>` | US-19 Exportar calendario y métricas | US-18 Indicador visual de ocupación | Desde los indicadores en pantalla, con sus filtros (US-19 AC1 y AC3). El calendario se exporta aparte |
| `<<include>>` | US-13 Revisar reportes de incidentes | US-12 Historial de sanciones (administrador) | Sancionar desde el reporte (US-13 AC5) es aplicar una sanción de US-12: se registra y se avisa al solicitante igual (US-12 AC6 y AC7) |
| Precondición | US-16 Generar reporte de incidentes | US-13 Revisar reportes de incidentes | El administrador revisa los reportes que el personal de apoyo envió con el check-out |
| `<<extend>>` | US-10 Historial de sanciones (solicitante) | US-02 Solicitud de reserva | Con una sanción vigente, el formulario de solicitud se muestra bloqueado, con el motivo y la fecha en que se habilita (US-10 AC2) |
| Dependencia | US-15a Registrar el check-out de un bloque | US-20 Modificar el formulario de check-out | El check-out muestra la versión vigente del formulario. Mientras el administrador no la cambie, es el listado inicial (US-15 AC1), así que US-20 no es precondición de US-15. US-20 AC3 a AC5 fijan reglas del check-out: versión vigente, campos obligatorios, observaciones, imagen de integridad y asistencia. Conflicto entre ambas: ADR-G-15 |
| Dependencia | US-12 Historial de sanciones (administrador) | US-16 Generar reporte de incidentes | El listado y el detalle de US-12 cuentan los incidentes reportados en el check-out (US-12 AC1 y AC4). Qué cuenta como un incidente está abierto (ADR-G-29) |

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

Levantar una sanción es de US-12 (lo hace el administrador). Su diagrama en
`docs/diagramas.md` está titulado «US-10 y US-12» porque el solicitante ve el resultado en
US-10.

## Diagramas de casos de uso

Un diagrama por caso de uso, en `docs/diagramas/us-XX/casos-de-uso.puml`, la carpeta de su
historia. Si la historia está dividida, el archivo lleva la letra de la parte: US-03a es
`us-03/casos-de-uso-a.puml`. El rectángulo es la historia y
adentro están los casos de uso con los que interactúan sus actores; debajo de cada uno, en
gris, los criterios que lo respaldan. Todo criterio de la historia respalda al menos un caso de
uso de su diagrama, salvo el que está abierto. Los casos de uso en blanco son de otra historia:
están dentro del rectángulo porque esta historia los extiende o los
incluye.

- **Lo abierto y lo que falta (ADR-G-24).** El diagrama dice solo lo que dicen los criterios.
  Lo que un criterio deja abierto (una pregunta, un pendiente con el cliente, dos lecturas
  posibles) no es un caso de uso ni un actor: va en una nota que apunta al ADR con la
  ambigüedad. Lo mismo con un comportamiento que ningún criterio pide, aunque lo pida un caso
  de prueba o esté en el código. Si el ADR no existe, se crea. Son las notas de US-03b
  (ADR-03-03), US-04 (ADR-G-06 y ADR-04-01), US-07a y US-07b (ADR-07-04), US-10 (ADR-10-02),
  US-12 (ADR-12-01 y ADR-G-29), US-13 (ADR-13-02, ADR-13-03, ADR-G-29 y ADR-G-30), US-15a
  (ADR-G-30 y ADR-G-31), US-15b (ADR-G-20), US-16 (ADR-16-01, ADR-G-29, ADR-G-30 y ADR-G-31),
  US-18 (ADR-G-33), US-19 (ADR-19-03 y ADR-19-04) y US-20 (ADR-G-35).
- **ADR abiertos sin nota.** Los que solo fijan un detalle de un caso de uso ya dibujado (un
  cálculo, un campo, un formato) quedan en el documento de su historia. En las historias nuevas
  son ADR-13-01 (qué filtran la fecha y el área), ADR-13-04 (ver o descargar la evidencia),
  ADR-G-32 (cálculo de los indicadores), ADR-19-01 (contenido del calendario) y
  ADR-19-02 (qué es «en pantalla»).
- **Lo que todavía no está implementado.** Se dibuja igual: el diagrama dice lo que piden los
  criterios, no lo que hace hoy el código. La tabla de [Casos de uso](#casos-de-uso-1) dice qué
  falta en US-06b, US-07c, US-13, US-16, US-18 y US-19.
- **Decisiones posteriores a los criterios.** Un ADR aceptado que agrega o cambia un
  comportamiento antes de que se reescriba el criterio sí respalda un caso de uso, y el caso
  cita en gris el ADR en lugar del criterio. Cuando el criterio se reescribe, el caso vuelve a
  citar el criterio. Hoy ninguno cita un ADR: ya se escribieron los de la cancelación de las
  reservas que se quedan sin sala (US-04 AC3 y US-17 AC4, ADR-G-18) y los de la carga de cuentas
  desde una planilla (US-08 AC8 y AC9, ADR-08-03).
- **Actores.** Los que inician algún caso de uso están a la izquierda, con la flecha hacia el
  caso de uso. Cada diagrama tiene uno solo (ADR-G-22): por eso el administrador que resuelve
  está en US-07b, el planificador que vence las solicitudes en US-07c y el superusuario que da
  el rol en US-08b. Los que solo reciben algo (un correo, un aviso, una alerta, el acceso o una versión
  del formulario) están a la derecha, con la flecha desde el caso de uso.
- **Actores apilados.** Dos o más actores secundarios que reciben de los mismos casos de uso
  se dibujan como un solo actor, con el icono de dos personas (`<$varios>`, definido en
  `estilo.iuml`) y un nombre por línea debajo, para que las flechas no se crucen:
  Solicitante y Servidor de correo en US-03a, US-04, US-06a, US-07a, US-07b, US-07c, US-12 y US-13; Validador y
  Personal de apoyo en US-17. Si uno recibe de un
  caso de uso más que el otro, van por separado.
- **Extensiones.** Un caso de uso que extiende a otro (`<<extend>>`) no tiene actor propio:
  el actor se asocia con el caso base, aunque sea de otra historia (US-06b, US-10, US-15a, US-16 y US-19).
- **Relaciones entre historias.** Un `<<extend>>` aparece en el diagrama de la historia que
  extiende (US-06b, US-10, US-15a, US-16 y US-19), con el caso base en blanco, en la misma columna que el
  caso que lo extiende. Un `<<include>>` aparece en el de la historia que incluye (US-13), con el
  caso incluido en blanco. Las precondiciones y las dependencias
  aparecen como notas, en los diagramas de las dos historias: US-03a y US-03b, US-15a y US-20,
  US-16 y US-13, US-16 y US-12. Las de US-06 con US-04, US-05 y US-07 van solo en los diagramas
  de US-06, que es la historia que usa a las otras.
- **Notas.** Explican lo que no es un caso de uso ni una relación de UML: las precondiciones,
  las dependencias y la lectura de algunos criterios, como el supuesto del vencimiento de
  US-07 AC6 o la rehabilitación de US-10 AC5, y lo que apunta a un ADR (ADR-G-24). Una nota
  no reemplaza al caso de uso: el criterio que explica está también bajo un caso de uso, salvo
  el criterio abierto, que solo está en su nota.

Cada imagen se compila desde su `.puml`, con el estilo común de `docs/diagramas/estilo.iuml`
y su procedimiento `$casos_de_uso()` (ver [Diagramas](../diagramas.md#el-estilo-común-estiloiuml)):

```sh
plantuml -Playout=smetana -tpng docs/diagramas/us-*/casos-de-uso*.puml
```

`-Playout=smetana` usa el motor de disposición que trae PlantUML. Las imágenes están compiladas
con él (PlantUML 1.2026.10): con Graphviz los elementos quedan en otras posiciones.

Los elementos con el estereotipo `<<oculto>>` (definido en `estilo.iuml`) son separadores
invisibles: sirven solo para ubicar los demás en filas y columnas, por ejemplo para que ningún
actor quede a la altura del título o para que la caja alcance a todos los elementos de un lado.
No son casos de uso. Igual que `<<externo>>`, es un estereotipo de estilo: no se muestra en la
imagen.

### US-01 Inicio de sesión

![US-01 Inicio de sesión](../diagramas/us-01/casos-de-uso.png)

### US-02 Solicitud de reserva

![US-02 Solicitud de reserva](../diagramas/us-02/casos-de-uso.png)

### US-03a Recordar la confirmación de las reservas

![US-03a Recordar la confirmación de las reservas](../diagramas/us-03/casos-de-uso-a.png)

### US-03b Confirmar o cancelar una reserva

![US-03b Confirmar o cancelar una reserva](../diagramas/us-03/casos-de-uso-b.png)

### US-04 Panel de administrador

![US-04 Panel de administrador](../diagramas/us-04/casos-de-uso.png)

### US-05 Definición de áreas académicas

![US-05 Definición de áreas académicas](../diagramas/us-05/casos-de-uso.png)

### US-06a Resolver las solicitudes en disputa

![US-06a Resolver las solicitudes en disputa](../diagramas/us-06/casos-de-uso-a.png)

### US-06b Consultar la disputa de una solicitud

![US-06b Consultar la disputa de una solicitud](../diagramas/us-06/casos-de-uso-b.png)

### US-06c Definir la prioridad de las áreas

![US-06c Definir la prioridad de las áreas](../diagramas/us-06/casos-de-uso-c.png)

### US-07a Validar las solicitudes en el panel del validador

![US-07a Validar las solicitudes en el panel del validador](../diagramas/us-07/casos-de-uso-a.png)

### US-07b Validar las solicitudes desde el panel de administración

![US-07b Validar las solicitudes desde el panel de administración](../diagramas/us-07/casos-de-uso-b.png)

### US-07c Vencer las solicitudes sin resolver

![US-07c Vencer las solicitudes sin resolver](../diagramas/us-07/casos-de-uso-c.png)

### US-08a Gestionar las cuentas y sus roles

![US-08a Gestionar las cuentas y sus roles](../diagramas/us-08/casos-de-uso-a.png)

### US-08b Dar o quitar el rol de administrador

![US-08b Dar o quitar el rol de administrador](../diagramas/us-08/casos-de-uso-b.png)

### US-09 Historial de solicitudes

![US-09 Historial de solicitudes](../diagramas/us-09/casos-de-uso.png)

### US-10 Historial de sanciones (solicitante)

![US-10 Historial de sanciones (solicitante)](../diagramas/us-10/casos-de-uso.png)

### US-11a Historial de resoluciones (validador)

![US-11a Historial de resoluciones (validador)](../diagramas/us-11/casos-de-uso-a.png)

### US-11b Historial de resoluciones (administrador)

![US-11b Historial de resoluciones (administrador)](../diagramas/us-11/casos-de-uso-b.png)

### US-12 Historial de sanciones (administrador)

![US-12 Historial de sanciones (administrador)](../diagramas/us-12/casos-de-uso.png)

### US-13 Revisar reportes de incidentes (administrador)

![US-13 Revisar reportes de incidentes (administrador)](../diagramas/us-13/casos-de-uso.png)

### US-14 Vista de bloques del personal de apoyo

![US-14 Vista de bloques del personal de apoyo](../diagramas/us-14/casos-de-uso.png)

### US-15a Registrar el check-out de un bloque

![US-15a Registrar el check-out de un bloque](../diagramas/us-15/casos-de-uso-a.png)

### US-15b Revisar los check-outs pendientes

![US-15b Revisar los check-outs pendientes](../diagramas/us-15/casos-de-uso-b.png)

### US-16 Generar reporte de incidentes (personal de apoyo)

![US-16 Generar reporte de incidentes (personal de apoyo)](../diagramas/us-16/casos-de-uso.png)

### US-17 Bloquear fechas de la sala

![US-17 Bloquear fechas de la sala](../diagramas/us-17/casos-de-uso.png)

### US-18 Indicador visual de ocupación

![US-18 Indicador visual de ocupación](../diagramas/us-18/casos-de-uso.png)

### US-19 Exportar calendario y métricas

![US-19 Exportar calendario y métricas](../diagramas/us-19/casos-de-uso.png)

### US-20 Modificar el formulario de check-out

![US-20 Modificar el formulario de check-out](../diagramas/us-20/casos-de-uso.png)

## Historias sin documento de casos

Todas las historias de la tabla de [Casos de uso](#casos-de-uso-1) tienen su documento de casos
en `docs/tests/`. Una historia sin documento de casos no tiene diagrama: su diagrama se dibuja
cuando el documento existe, con un caso de uso por cada parte de la historia y todos sus
criterios bajo esos casos.

Hoy no queda ninguna en ese caso. La última fue US-06, que tiene documento de casos desde la
versión 0.6.

## Casos de uso de la versión 0.1

| Versión 0.1 | Versión 0.6 |
|---|---|
| CU-01 Iniciar sesión | US-01 |
| CU-02 Restablecer la contraseña | US-01 (AC6) |
| CU-03 Solicitar una reserva | US-02 |
| CU-04 Solicitar un horario en un rango de fechas | US-02 |
| CU-05 Recordar la confirmación de las reservas | US-03a (el recordatorio) y US-03b (la alerta de la plataforma) |
| CU-06 Confirmar o cancelar una reserva | US-03b |
| CU-07 Configurar las reglas de reserva | US-04 |
| CU-08 Configurar la jornada de bloques | US-04 |
| CU-09 Gestionar las áreas académicas | US-05 |
| CU-10 Gestionar las cuentas de usuario | US-08a |
| CU-11 Validar las solicitudes | US-06a, US-07a y US-07b |
| CU-12 Consultar los bloques del día | US-14 |
| CU-13 Registrar el check-out de un bloque | US-15a |

Los seis temas abiertos de la versión 0.1 tienen su ADR. Están decididos ADR-G-01 (cuenta
desactivada), ADR-02-02 (rango de fechas con días no disponibles), ADR-G-04 (límites), ADR-08-01
(quién administra a los administradores), ADR-14-01 (asignación de los bloques al personal de
apoyo) y ADR-G-30 (edición del check-out). Sigue abierto ADR-G-06 (parámetros). ADR-G-30 tiene
una parte otra vez en discusión: la corrección de un check-out con un incidente ya enviado.
