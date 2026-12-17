# Especificación de casos de uso

Sistema de gestión de horarios y uso de la sala de grabación.

> **Borrador v0.1 (16-12-2026).** Estos casos de uso se derivaron de las historias de
> usuario y de sus criterios de aceptación (`docs/tests/us-*.md`). No guiaron el diseño:
> lo describen después, para relacionar los casos de prueba con los flujos de uso.
> Hay que revisarlos con el equipo y con el cliente antes de darlos por válidos.

El formato sigue la plantilla de *Casos de uso – UML* (M. Vega, LSI-UGR): una ficha por
actor y, por cada caso de uso, una ficha de especificación con Curso Normal, Cursos
Alternos, Otros datos y Comentarios. A cada caso de uso se agregó una tabla de
**trazabilidad**: qué casos de prueba ejercitan cada curso.

## Contenido

1. [Cómo leer este documento](#cómo-leer-este-documento)
2. [Actores](#actores)
3. [Resumen de casos de uso](#resumen-de-casos-de-uso)
4. [Diagrama de casos de uso](#diagrama-de-casos-de-uso)
5. [Especificación de casos de uso](#especificación-de-casos-de-uso), CU-01 a CU-13
6. [Matriz de trazabilidad general](#matriz-de-trazabilidad-general)
7. [Huecos y temas abiertos](#huecos-y-temas-abiertos)

## Cómo leer este documento

| Parte del caso de uso | De dónde sale |
|---|---|
| Actores | El «Como» de cada historia |
| Precondición | La preparación (Setup) común de los casos de prueba |
| Curso Normal | Los criterios de aceptación en su orden natural y los casos de prueba del flujo principal |
| Cursos Alternos | Los demás casos de prueba: rechazos, envíos manipulados, concurrencia, estados especiales |
| Postcondición | Lo que comprueba la Verificación de los casos del flujo principal |
| Referencias | Los criterios de aceptación (`US-XX ACn`) que el caso de uso abarca |

**Cómo se nombran los casos de prueba.** `US-02 AC3-011` es el caso `[AC3-011]` de la
historia US-02. Su descripción, sus pasos y la función de prueba que lo implementa
(«Firma Implementación») están en el documento de la historia, en `docs/tests/`. El
resultado de cada ejecución queda en el CSV de la historia (`docs/tests/1-us-XX.csv`).

**Estado.** El campo «Estado» de cada caso de uso resume la última ejecución local de sus
casos de prueba: US-01 y US-02 del 14 y 15-12-2026; las demás historias del 16-12-2026,
sobre PostgreSQL. Los casos **omitidos** tienen una decisión pendiente o una implementación
pendiente.

## Actores

### ACT-01 Usuario registrado

| | | |
|---|---|---|
| **Actor** | Usuario registrado | **ACT-01** |
| **Descripción** | Cualquier persona con una cuenta en el sistema, sea cual sea su rol. | |
| **Características** | Se identifica con su correo y su contraseña. Entra por la «puerta» (dirección de ingreso) de uno de sus roles. | |
| **Relaciones** | Generalización de ACT-02, ACT-03, ACT-04 y ACT-05: cada uno hereda sus casos de uso. | |
| **Referencias** | CU-01, CU-02. US-01, US-08 AC4 y AC5. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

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
| No aparece en ningún caso de uso como actor concreto, salvo en los de ingreso (CU-01 y CU-02), que son comunes a todos los roles. |

### ACT-02 Solicitante

| | | |
|---|---|---|
| **Actor** | Solicitante | **ACT-02** |
| **Descripción** | Docente o funcionario que pide la sala para grabar una actividad de su área académica. | |
| **Características** | Pertenece a una o más áreas académicas activas. Entra por `/solicitante/entrar/`. | |
| **Relaciones** | Especialización de ACT-01. Recibe los correos que envía ACT-08. | |
| **Referencias** | CU-03, CU-04, CU-05 (receptor), CU-06. US-02, US-03. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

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
| **Relaciones** | Especialización de ACT-01. El Administrador (ACT-04) también puede resolver solicitudes. | |
| **Referencias** | CU-11. US-07. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

| Comentarios |
|---|
| Ninguna solicitud se aprueba sola: toda reserva pasa por un validador o un administrador (US-07 AC6). |

### ACT-04 Administrador

| | | |
|---|---|---|
| **Actor** | Administrador | **ACT-04** |
| **Descripción** | Persona de la Oficina que configura el sistema: reglas, jornada, áreas y cuentas. | |
| **Características** | Entra por `/configuracion/entrar/`. Siempre debe existir al menos uno activo. | |
| **Relaciones** | Especialización de ACT-01. Puede actuar como Validador en CU-11. Solo el Superusuario (ACT-06) le da o le quita el rol. | |
| **Referencias** | CU-07, CU-08, CU-09, CU-10, CU-11, CU-12. US-04, US-05, US-08. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

| Comentarios |
|---|
| La regla «solo el superusuario da o quita el rol de administrador» está en discusión (US-08 AC6). |

### ACT-05 Personal de apoyo

| | | |
|---|---|---|
| **Actor** | Personal de apoyo | **ACT-05** |
| **Descripción** | Personal técnico que recibe a los solicitantes en la sala y registra el check-out de cada bloque. | |
| **Características** | Entra por `/apoyo/entrar/`. Hoy todo el personal de apoyo ve todos los bloques del día. | |
| **Relaciones** | Especialización de ACT-01. | |
| **Referencias** | CU-12, CU-13. US-14, US-15. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

| Comentarios |
|---|
| Si los bloques se asignan a una persona de apoyo en específico sigue sin decidirse y no está en el modelo de datos (US-14 AC7). |

### ACT-06 Superusuario

| | | |
|---|---|---|
| **Actor** | Superusuario | **ACT-06** |
| **Descripción** | Cuenta técnica de soporte con acceso a la administración de Django. | |
| **Características** | Puede no tener ningún rol del sistema. Sin rol, no entra a ninguna pantalla de rol. | |
| **Relaciones** | Actor secundario de CU-10: es quien da o quita el rol de Administrador. | |
| **Referencias** | CU-10. US-08 AC5-006 y AC6-006. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

### ACT-07 Planificador de tareas

| | | |
|---|---|---|
| **Actor** | Planificador de tareas | **ACT-07** |
| **Descripción** | Proceso externo que ejecuta tareas a una hora dada. Hoy es el contenedor de tareas de `docker-compose.yml`, que corre `recordar_confirmaciones` cada hora. | |
| **Características** | No es una persona. Inicia el caso de uso sin intervención humana. | |
| **Relaciones** | Actor iniciador de CU-05. | |
| **Referencias** | CU-05. US-03 AC1. `docs/despliegue.md`. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

### ACT-08 Servidor de correo

| | | |
|---|---|---|
| **Actor** | Servidor de correo | **ACT-08** |
| **Descripción** | Sistema externo que entrega los correos que genera el sistema. | |
| **Características** | El sistema le entrega el correo al confirmar la transacción que lo origina. | |
| **Relaciones** | Actor secundario de CU-02, CU-05, CU-10 y CU-11. | |
| **Referencias** | US-01 AC6, US-03 AC2, US-07 AC4, US-08 AC1. | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 · **Versión** 0.1 |

## Resumen de casos de uso

| Id | Caso de uso | Actor iniciador | Historias | Casos de prueba |
|---|---|---|---|---:|
| [CU-01](#cu-01-iniciar-sesión) | Iniciar sesión | Usuario registrado | US-01, US-08 | 43 |
| [CU-02](#cu-02-restablecer-la-contraseña) | Restablecer la contraseña | Usuario registrado | US-01 | 8 |
| [CU-03](#cu-03-solicitar-una-reserva) | Solicitar una reserva | Solicitante | US-02, US-05, US-07 | 67 |
| [CU-04](#cu-04-solicitar-un-horario-en-un-rango-de-fechas) | Solicitar un horario en un rango de fechas | Solicitante | US-02 | 8 |
| [CU-05](#cu-05-recordar-la-confirmación-de-las-reservas) | Recordar la confirmación de las reservas | Planificador de tareas | US-03 | 12 |
| [CU-06](#cu-06-confirmar-o-cancelar-una-reserva) | Confirmar o cancelar una reserva | Solicitante | US-03 | 9 |
| [CU-07](#cu-07-configurar-las-reglas-de-reserva) | Configurar las reglas de reserva | Administrador | US-04 | 25 |
| [CU-08](#cu-08-configurar-la-jornada-de-bloques) | Configurar la jornada de bloques | Administrador | US-04, US-05 | 10 |
| [CU-09](#cu-09-gestionar-las-áreas-académicas) | Gestionar las áreas académicas | Administrador | US-05 | 12 |
| [CU-10](#cu-10-gestionar-las-cuentas-de-usuario) | Gestionar las cuentas de usuario | Administrador | US-08, US-05 | 28 |
| [CU-11](#cu-11-validar-las-solicitudes) | Validar las solicitudes | Validador | US-07, US-02 | 29 |
| [CU-12](#cu-12-consultar-los-bloques-del-día) | Consultar los bloques del día | Personal de apoyo | US-14, US-15 | 30 |
| [CU-13](#cu-13-registrar-el-check-out-de-un-bloque) | Registrar el check-out de un bloque | Personal de apoyo | US-15 | 30 |

Dos casos de prueba ejercitan más de un caso de uso (US-03 AC3-005 y US-04 AC1-007): por eso
la última columna suma 311 y no 309.

### Relaciones entre casos de uso

| Relación | Origen | Destino | Punto de extensión o inclusión |
|---|---|---|---|
| `<<extend>>` | CU-02 Restablecer la contraseña | CU-01 Iniciar sesión | Paso 2: enlace «¿Olvidaste tu contraseña?» |
| `<<extend>>` | CU-04 Solicitar un horario en un rango | CU-03 Solicitar una reserva | Paso 8: el solicitante pide repetir el horario |
| `<<extend>>` | CU-13 Registrar el check-out | CU-12 Consultar los bloques del día | Paso 2: bloque terminado sin check-out |
| `<<include>>` | CU-10 Gestionar las cuentas de usuario | CU-02 Restablecer la contraseña | Paso 5: la cuenta nueva recibe el correo para crear su contraseña |
| `<<include>>` | CU-06 Confirmar o cancelar una reserva | CU-01 Iniciar sesión | Paso 2: el enlace se abre sin sesión |

CU-05 y CU-06 no se incluyen ni se extienden entre sí: CU-05 termina al enviar el
recordatorio, y CU-06 lo inicia el solicitante cuando quiere, desde el correo o desde la
alerta.

## Diagrama de casos de uso

Fuente PlantUML, para compilar con el estilo de `docs/diagramas/` (ver
`docs/diagramas.md`). Falta generar la imagen.

```plantuml
@startuml casos-de-uso
!include ../estilo.iuml
left to right direction

actor "Usuario registrado" as U
actor "Solicitante" as S
actor "Validador" as V
actor "Administrador" as A
actor "Personal de apoyo" as P
actor "Superusuario" as SU
actor "Planificador de tareas" as T
actor "Servidor de correo" as C

S -up-|> U
V -up-|> U
A -up-|> U
P -up-|> U

rectangle "Sala de grabación" {
  usecase "CU-01 Iniciar sesión" as CU01
  usecase "CU-02 Restablecer la contraseña" as CU02
  usecase "CU-03 Solicitar una reserva" as CU03
  usecase "CU-04 Solicitar un horario\nen un rango de fechas" as CU04
  usecase "CU-05 Recordar la confirmación\nde las reservas" as CU05
  usecase "CU-06 Confirmar o cancelar\nuna reserva" as CU06
  usecase "CU-07 Configurar las reglas\nde reserva" as CU07
  usecase "CU-08 Configurar la jornada\nde bloques" as CU08
  usecase "CU-09 Gestionar las áreas\nacadémicas" as CU09
  usecase "CU-10 Gestionar las cuentas\nde usuario" as CU10
  usecase "CU-11 Validar las solicitudes" as CU11
  usecase "CU-12 Consultar los bloques\ndel día" as CU12
  usecase "CU-13 Registrar el check-out\nde un bloque" as CU13
}

U --> CU01
U --> CU02
S --> CU03
S --> CU06
T --> CU05
A --> CU07
A --> CU08
A --> CU09
A --> CU10
A --> CU11
V --> CU11
P --> CU12
P --> CU13
CU05 --> S
CU10 <-- SU
CU02 --> C
CU05 --> C
CU10 --> C
CU11 --> C

CU02 .> CU01 : <<extend>>
CU04 .> CU03 : <<extend>>
CU13 .> CU12 : <<extend>>
CU10 .> CU02 : <<include>>
CU06 .> CU01 : <<include>>
@enduml
```

## Especificación de casos de uso

---

### CU-01 Iniciar sesión

| | | | |
|---|---|---|---|
| **Caso de Uso** | Iniciar sesión | | **CU-01** |
| **Actores** | Usuario registrado (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-01 AC1 a AC5; US-08 AC4-002, AC4-003 y AC5 | CU-02 (extiende), CU-06 (incluye) | |
| **Precondición** | El usuario tiene una cuenta activa con al menos un rol y no tiene sesión iniciada. | | |
| **Postcondición** | El usuario tiene una sesión con el acceso de sus roles y nada más, y está en el panel de su rol o en la pantalla que intentaba abrir. Si el ingreso falla, no hay sesión y el intento fallido queda contado. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Identificar al usuario para darle acceso solo a las pantallas y acciones de sus roles. |

| Resumen |
|---|
| El usuario abre la puerta de ingreso de su rol, escribe su correo y su contraseña, y el sistema lo deja entrar a su panel. Si las credenciales no corresponden, el sistema lo rechaza con un mensaje que no revela qué dato falló. Tras cinco fallos seguidos, bloquea la cuenta por un tiempo. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El usuario abre la puerta de ingreso de su rol, o una pantalla protegida. | **2** | Muestra el formulario con «Correo electrónico», «Contraseña» (oculta) y el botón «Iniciar sesión». |
| **3** | El usuario escribe su correo y su contraseña, y envía el formulario. | **4** | Normaliza el correo y comprueba la contraseña, que la cuenta esté activa, que tenga el rol de la puerta y que no esté bloqueada. |
| | | **5** | Crea la sesión y reinicia el contador de intentos fallidos. |
| | | **6** | Lleva al usuario a la pantalla que intentaba abrir o, si no había una, al panel de su rol. |
| **7** | El usuario usa las pantallas de su rol. | **8** | En cada pantalla y acción comprueba que el usuario tenga el rol que corresponde. |

| Cursos Alternos | |
|---|---|
| **1a** | El usuario entra por la ruta antigua `/login/`: el sistema lo lleva a la puerta actual sin perder la pantalla de destino. Volver a 2. |
| **1b** | El usuario ya tiene una sesión abierta, del mismo rol o de otro: el sistema no eleva sus privilegios y actúa de forma segura. |
| **2a** | El usuario pide mostrar la contraseña: se muestra solo en su navegador, sin exponerse en la comunicación con el servidor. |
| **2b** | El usuario olvidó su contraseña: sigue el enlace «¿Olvidaste tu contraseña?». Extensión: CU-02. |
| **3a** | El envío no trae el token anti-CSRF, se hace por GET o trae campos vacíos o un correo mal formado: el sistema lo rechaza de forma controlada, sin autenticar. Volver a 2. |
| **4a** | El correo no está registrado o la contraseña no coincide, incluso solo en mayúsculas: el sistema muestra el mismo mensaje genérico en ambos casos, conserva el correo, no devuelve la contraseña y cuenta el intento. Volver a 3. |
| **4b** | La cuenta está desactivada o no tiene el rol de la puerta: el sistema rechaza el ingreso sin revelar el estado ni los roles de la cuenta. |
| **4c** | Es el quinto intento fallido consecutivo: el sistema bloquea la cuenta por el tiempo configurado. El bloqueo es por cuenta, vive en el servidor y no se evade con variaciones del correo ni borrando cookies. |
| **4d** | La cuenta está bloqueada: el sistema rechaza el ingreso aunque la contraseña sea correcta, sin alargar el bloqueo con nuevos intentos. Al vencer el plazo, el acceso se restablece. |
| **4e** | Las credenciales traen caracteres especiales o intentos de inyección: el sistema las trata como texto y rechaza el ingreso sin fallar. |
| **6a** | El parámetro de retorno apunta a un sitio externo: el sistema lo ignora y lleva al panel del rol. |
| **6b** | El usuario tiene varios roles: el sistema respeta la puerta usada y, al entrar por la raíz, la jerarquía de roles. |
| **7a** | El usuario abre la pantalla, o envía directamente la acción, de un rol que no tiene: el sistema lo redirige sin mostrar datos ni ejecutar la acción. |
| **7b** | La cuenta se desactivó mientras tenía la sesión abierta: en su siguiente acción el sistema cierra el acceso y lo lleva al ingreso. |
| **7c** | El usuario cierra sesión: el sistema revoca la sesión por completo. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Por estimar con el cliente | **Rendimiento** | Por definir |
| **Importancia** | vital | **Urgencia** | alta |
| **Estado** | Implementado. Fallan US-01 AC1-003, AC2-004 y AC5-009. Omitido por decisión pendiente: US-08 AC4-002. | **Estabilidad** | alta |

| Comentarios |
|---|
| US-08 AC4 pide que una cuenta desactivada vea un mensaje de «cuenta desactivada», pero US-01 AC4 pide un mensaje genérico que no revele el estado de la cuenta. El caso US-08 AC4-002 está omitido hasta que el equipo decida cuál criterio prevalece. El acceso por rol (US-08 AC5) se modela aquí como regla del paso 8 y no como caso de uso propio, porque no lo inicia ningún actor. |

#### Trazabilidad CU-01

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Formulario de ingreso | US-01 | AC1-001, AC2-001 |
| 3–4 Envío y comprobación | US-01 | AC1-002, AC3-003 |
| 5–6 Sesión y destino | US-01 | AC3-001, AC3-002, AC3-004, AC5-006 |
| 7–8 Acceso según el rol | US-08 | AC5-001, AC5-002, AC5-003, AC5-004, AC5-005, AC5-006 |
| 1a Ruta antigua | US-01 | AC1-003 |
| 1b Sesión ya abierta | US-01 | AC3-006 |
| 2a Mostrar la contraseña | US-01 | AC2-002 |
| 3a Envío inválido | US-01 | AC1-002, AC2-004, AC4-005, AC4-006 |
| 4a Credenciales incorrectas | US-01 | AC1-004, AC2-003, AC4-001, AC4-002, AC4-003, AC4-004, AC4-009 |
| 4b Cuenta desactivada o sin el rol | US-01 | AC4-007 |
| 4b Cuenta desactivada o sin el rol | US-08 | AC4-002 |
| 4c Bloqueo tras cinco fallos | US-01 | AC5-001, AC5-002, AC5-007, AC5-008, AC5-009, AC5-010, AC5-011 |
| 4d Cuenta bloqueada | US-01 | AC5-003, AC5-004, AC5-005 |
| 4e Entradas maliciosas | US-01 | AC4-008 |
| 6a Retorno externo | US-01 | AC3-005 |
| 6b Varios roles | US-01 | AC3-007 |
| 7b Desactivación con sesión abierta | US-08 | AC4-003 |
| 7c Cierre de sesión | US-01 | AC3-002 |

---

### CU-02 Restablecer la contraseña

| | | | |
|---|---|---|---|
| **Caso de Uso** | Restablecer la contraseña | | **CU-02** |
| **Actores** | Usuario registrado (I), Servidor de correo | | |
| **Tipo** | Secundario, esencial | | |
| **Referencias** | US-01 AC6 | Extiende CU-01; lo incluye CU-10 | |
| **Precondición** | El usuario no tiene sesión iniciada. | | |
| **Postcondición** | Si el correo pertenece a una cuenta, la contraseña anterior queda reemplazada por la nueva y el enlace usado deja de servir. Si no pertenece, nada cambia. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Permitir que un usuario que olvidó su contraseña defina una nueva. |

| Resumen |
|---|
| Desde el ingreso, el usuario pide cambiar su contraseña indicando su correo. El sistema responde siempre con la misma confirmación y, si la cuenta existe, le envía un enlace temporal. Con ese enlace el usuario define una contraseña nueva y vuelve a ingresar. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El usuario elige «¿Olvidaste tu contraseña?» en el ingreso. | **2** | Muestra el formulario para escribir el correo y la opción de volver. |
| **3** | El usuario escribe su correo y lo envía. | **4** | Muestra una confirmación neutra, que no dice si el correo existe. |
| | | **5** | Envía al correo un enlace temporal de un solo uso. |
| **6** | El usuario abre el enlace y escribe dos veces la contraseña nueva. | **7** | Comprueba que coincidan y sean válidas, reemplaza la contraseña e invalida el enlace. |
| **8** | El usuario ingresa con la contraseña nueva. | **9** | Incluir (CU-01. Iniciar sesión). |

| Cursos Alternos | |
|---|---|
| **3a** | El correo no está registrado: el sistema muestra la misma confirmación neutra y no envía ningún correo. |
| **3b** | El correo está vacío o mal formado: el sistema lo rechaza en el servidor, sin enviar correos ni fallar. Volver a 3. |
| **3c** | La cuenta está bloqueada temporalmente o desactivada: el sistema actúa de forma coherente y segura con ese estado. |
| **6a** | Las contraseñas no coinciden o no son válidas, o el enlace venció, ya se usó o fue alterado: el sistema no cambia la contraseña e informa el motivo. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Por estimar con el cliente | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | moderada |
| **Estado** | Implementado. Pasan los 8 casos. | **Estabilidad** | alta |

| Comentarios |
|---|
| La misma mecánica sirve para que una cuenta recién creada defina su primera contraseña (CU-10, paso 5). |

#### Trazabilidad CU-02

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Acceso al formulario | US-01 | AC6-001, AC6-002 |
| 3–5 Solicitud con correo registrado | US-01 | AC6-003 |
| 6–9 Contraseña nueva e ingreso | US-01 | AC6-006 |
| 3a Correo no registrado | US-01 | AC6-004 |
| 3b Correo vacío o mal formado | US-01 | AC6-005 |
| 3c Cuenta bloqueada o desactivada | US-01 | AC6-008 |
| 6a Contraseña o enlace inválidos | US-01 | AC6-007 |

---

### CU-03 Solicitar una reserva

| | | | |
|---|---|---|---|
| **Caso de Uso** | Solicitar una reserva | | **CU-03** |
| **Actores** | Solicitante (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-02 AC1, AC3 a AC7, AC9 y AC10; US-05 AC2-002, AC3-001, AC3-002, AC6-002 a AC6-004; US-07 AC6-001 y AC6-002 | CU-04 (lo extiende), CU-08, CU-11 | |
| **Precondición** | El solicitante inició sesión (CU-01), pertenece al menos a un área activa y la jornada de bloques está configurada (CU-08). | | |
| **Postcondición** | Queda registrada una solicitud pendiente de validación, con su área, sus bloques, el motivo, los requerimientos, las personas en sala, la prioridad de su área y la aceptación de los términos. La solicitud aparece en la bandeja del validador (CU-11). | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Pedir uno o más bloques de la sala en una fecha, para una actividad de un área académica. |

| Resumen |
|---|
| El solicitante elige el área con que pide la sala, un día del calendario mensual y los bloques libres de ese día. Luego describe la actividad y quiénes estarán en la sala, acepta los términos y condiciones, y envía. La solicitud queda pendiente hasta que la resuelva un validador. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El solicitante inicia una solicitud. | **2** | Identifica las áreas activas del solicitante. Si tiene una sola, la fija y pasa a 5. |
| | | **3** | Si tiene varias, le pide elegir una antes de ver horarios. |
| **4** | El solicitante elige el área. | **5** | Muestra el calendario mensual, de lunes a viernes, con seleccionables solo los días que tienen bloques libres para esa área dentro del período permitido. |
| **6** | El solicitante navega entre meses y elige un día. | **7** | Lista los bloques del día habilitados para el área, con su horario y su estado. |
| **8** | El solicitante elige uno o más bloques. | **9** | Pide los datos de la actividad: motivo, requerimientos, cantidad de personas y nombre y correo de cada acompañante. |
| **10** | El solicitante completa los datos. | **11** | Valida los datos y muestra un resumen junto con los términos y condiciones vigentes, con la casilla de aceptación desmarcada. |
| **12** | El solicitante acepta los términos y envía. | **13** | Comprueba que el horario siga libre y registra, en una sola transacción, la solicitud pendiente con la prioridad de su área y la evidencia de la aceptación. |
| | | **14** | Muestra el número de la solicitud y su estado «en revisión». |

| Cursos Alternos | |
|---|---|
| **2a** | El solicitante no tiene ningún área activa: el sistema muestra un aviso en lugar del formulario y rechaza también los envíos directos. Fin. |
| **2b** | El área elegida se desactiva o se le retira a mitad del asistente: el sistema vuelve a identificar sus áreas y no permite enviar con la anterior. Volver a 2. |
| **3a** | El solicitante tiene una sola área e intenta abrir el selector o cambiar de área: el sistema no lo permite. |
| **4a** | El envío no trae área, o trae un área ajena o desactivada: el sistema lo rechaza y lo informa. Volver a 3. |
| **4b** | El solicitante cambia de área más adelante: el sistema descarta el día y los bloques elegidos, porque la disponibilidad depende del área. Volver a 5. |
| **6a** | Se pide por dirección o envío manipulado un día no seleccionable (fin de semana, pasado, fuera del período, sin bloques o con formato inválido): el sistema lo rechaza. |
| **7a** | Un bloque es exclusivo de otra área: no se ofrece, aunque el solicitante pertenezca a ambas áreas. |
| **8a** | El solicitante quiere el mismo horario en varias fechas. Extensión: CU-04. |
| **8b** | El envío no trae bloques, o trae bloques inexistentes, desactivados, de otro día, bloqueados, ya reservados o exclusivos de otra área: el sistema lo rechaza. Volver a 7. |
| **10a** | El motivo está vacío o es demasiado largo, los requerimientos superan su largo, o la cantidad de personas está fuera de rango o mal formada: el sistema rechaza el paso indicando el error. Volver a 10. |
| **10b** | La cantidad declarada no coincide con los acompañantes identificados, o un acompañante tiene datos incompletos, está repetido, coincide con el solicitante o excede el máximo: el sistema indica el problema. Volver a 10. |
| **10c** | Los datos traen código HTML o JavaScript: el sistema los muestra como texto. |
| **11a** | La administración dejó vacío el texto de los términos: el sistema no permite aceptar algo que no muestra. |
| **12a** | El envío no acepta los términos, o trae un valor manipulado («0», «false», vacío): el sistema lo trata como no aceptado y no registra nada. |
| **12b** | Se intenta saltar pasos o enviar sin completar los anteriores: el sistema lo impide. |
| **12c** | El envío trae campos de estado para registrar la solicitud aprobada: el sistema los ignora y la registra pendiente. |
| **13a** | El horario se ocupó, se bloqueó o salió de la jornada mientras se completaba el asistente: el sistema rechaza el envío. Volver a 5. |
| **13b** | El formulario se envía dos veces, o el solicitante ya tiene una solicitud pendiente para ese bloque y fecha: el sistema registra a lo más una. |
| **13c** | El registro falla a mitad: el sistema no deja solicitudes, bloques ni acompañantes a medias. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Por estimar con el cliente | **Rendimiento** | Por definir |
| **Importancia** | vital | **Urgencia** | alta |
| **Estado** | Implementado. Fallan US-02 AC3-001, AC3-006, AC3-010, AC6-003, AC7-002, AC7-004, AC9-006, AC10-004 y AC10-006. Omitidos: US-02 AC4-007, AC7-003 y AC10-007. | **Estabilidad** | moderada |

| Comentarios |
|---|
| Las fallas de AC3-001, AC3-006 y AC3-010 se deben a que el asistente no ofrece el campo de requerimientos. La prioridad (US-02 AC3-009) se fija aquí, pero se usa en CU-11 para ordenar las solicitudes en competencia. |

#### Trazabilidad CU-03

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–3 Identificación de áreas | US-02 | AC1-001, AC1-002, AC1-005, AC4-001 |
| 4 Elección del área | US-02 | AC4-002 |
| 4 Elección del área | US-05 | AC2-002 |
| 5 Calendario mensual | US-02 | AC7-001, AC7-002, AC7-003, AC7-006, AC9-001, AC9-002, AC9-003, AC9-004, AC9-005, AC9-006, AC9-007 |
| 5 Calendario mensual | US-05 | AC6-002 |
| 6–7 Día y bloques | US-02 | AC4-008, AC7-004, AC7-005 |
| 8–9 Bloques y datos pedidos | US-02 | AC3-001, AC3-003 |
| 10–11 Datos y resumen | US-02 | AC3-010, AC6-001, AC6-002, AC10-001, AC10-005 |
| 12–14 Envío y registro | US-02 | AC3-002, AC3-009, AC5-001, AC5-002, AC5-003, AC10-003, AC10-007 |
| 12–14 Envío y registro | US-07 | AC6-001 |
| 2a Sin áreas activas | US-02 | AC1-003 |
| 2a Sin áreas activas | US-05 | AC3-001 |
| 2b Área desactivada a mitad | US-02 | AC1-004 |
| 2b Área desactivada a mitad | US-05 | AC3-002 |
| 3a Una sola área | US-02 | AC4-006 |
| 4a Área ausente, ajena o desactivada | US-02 | AC4-003, AC4-004 |
| 4b Cambio de área | US-02 | AC4-005 |
| 4b Cambio de área | US-05 | AC6-004 |
| 6a Día no seleccionable | US-02 | AC9-008 |
| 7a Bloque exclusivo de otra área | US-02 | AC4-007 |
| 8b Bloques ausentes o manipulados | US-02 | AC3-004, AC3-008 |
| 8b Bloques ausentes o manipulados | US-05 | AC6-003 |
| 10a Datos de la actividad inválidos | US-02 | AC3-005, AC3-006, AC3-007 |
| 10b Personas en sala inválidas | US-02 | AC6-003, AC6-004, AC6-005, AC6-006 |
| 10c Caracteres maliciosos | US-02 | AC6-008 |
| 11a Términos vacíos | US-02 | AC10-006 |
| 12a Términos no aceptados | US-02 | AC10-002, AC10-004 |
| 12b Pasos saltados | US-02 | AC3-012 |
| 12c Aprobación forzada | US-07 | AC6-002 |
| 13a Horario ya no vigente | US-02 | AC3-011 |
| 13b Envíos duplicados | US-02 | AC5-005, AC5-006 |
| 13c Falla a mitad del registro | US-02 | AC5-004 |

---

### CU-04 Solicitar un horario en un rango de fechas

| | | | |
|---|---|---|---|
| **Caso de Uso** | Solicitar un horario en un rango de fechas | | **CU-04** |
| **Actores** | Solicitante (I) | | |
| **Tipo** | Opcional, esencial | | |
| **Referencias** | US-02 AC8 | Extiende CU-03 en el paso 8 | |
| **Precondición** | Las de CU-03. El solicitante ya eligió el área y uno o más bloques. | | |
| **Postcondición** | Queda una solicitud pendiente por cada fecha hábil del rango, todas con los mismos datos de la actividad, o ninguna si el rango no es válido. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Pedir el mismo horario en varias fechas de una vez, por ejemplo todas las semanas de un mes. |

| Resumen |
|---|
| En lugar de un solo día, el solicitante indica una fecha de inicio y una de término. El sistema calcula las fechas hábiles del rango y registra una solicitud por fecha, con los mismos datos. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El solicitante pide repetir el horario e indica la fecha de inicio y la de término. | **2** | Calcula las fechas hábiles del rango que corresponden al horario elegido, cruzando fines de semana y cambios de mes. |
| | | **3** | Muestra las fechas resultantes e indica en cuáles el horario no está disponible. |
| **4** | El solicitante completa los datos de la actividad y envía (CU-03, pasos 10 a 12). | **5** | Registra, en una sola transacción, una solicitud pendiente por fecha, con los mismos datos de la actividad. |

| Cursos Alternos | |
|---|---|
| **1a** | La fecha de término es anterior a la de inicio: el sistema rechaza el rango sin registrar nada. |
| **1b** | El rango empieza antes de la primera fecha pedible o termina después del máximo de anticipación: el sistema lo rechaza. |
| **1c** | El inicio y el término coinciden: equivale a una solicitud simple de esa fecha (CU-03). |
| **3a** | En alguna fecha el horario está reservado, bloqueado o fuera de la jornada: el sistema actúa de forma definida y lo informa. |
| **5a** | Falla una de las fechas, o el rango se reenvía: el sistema no deja solicitudes parciales ni duplicadas. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Por estimar con el cliente | **Rendimiento** | Por definir |
| **Importancia** | moderada | **Urgencia** | baja |
| **Estado** | No implementado. Los 8 casos están omitidos. | **Estabilidad** | baja |

| Comentarios |
|---|
| El paso 3a necesita una decisión: si una fecha del rango no está disponible, ¿se rechaza todo el rango o se registran solo las fechas libres? |

#### Trazabilidad CU-04

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–5 Rango válido | US-02 | AC8-001, AC8-006, AC8-008 |
| 1a Rango invertido | US-02 | AC8-002 |
| 1b Rango fuera del período | US-02 | AC8-003 |
| 1c Rango de un día | US-02 | AC8-005 |
| 3a Fechas no disponibles | US-02 | AC8-004 |
| 5a Falla parcial o reenvío | US-02 | AC8-007 |

---

### CU-05 Recordar la confirmación de las reservas

| | | | |
|---|---|---|---|
| **Caso de Uso** | Recordar la confirmación de las reservas | | **CU-05** |
| **Actores** | Planificador de tareas (I), Servidor de correo, Solicitante | | |
| **Tipo** | Secundario, real | | |
| **Referencias** | US-03 AC1, AC2-001, AC2-002, AC2-004, AC3-001 y AC3-002 | CU-06, CU-07 (plazo de confirmación) | |
| **Precondición** | Hay reservas aprobadas. El plazo de confirmación previa está configurado (CU-07). | | |
| **Postcondición** | Cada reserva aprobada sin confirmar cuya fecha entró en el plazo recibió un solo recordatorio, por correo y como alerta en la plataforma. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Pedir a cada solicitante que confirme o cancele su reserva antes de la fecha. |

| Resumen |
|---|
| El planificador ejecuta la tarea `recordar_confirmaciones`. El sistema busca las reservas aprobadas que entraron en el plazo de confirmación y aún no tienen recordatorio, envía a cada solicitante un correo con el resumen de su reserva y los botones para confirmar o cancelar, y deja una alerta en su panel. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El planificador ejecuta la tarea programada. | **2** | Lee el plazo de confirmación configurado y busca las reservas aprobadas, sin confirmar y sin recordatorio, cuya fecha está dentro del plazo. |
| | | **3** | Envía a cada solicitante, solo a él, un correo con la fecha, el horario, el área y el motivo de la reserva y los botones «Confirmar asistencia» y «Cancelar reserva». |
| | | **4** | Marca cada reserva como recordada. |
| **5** | El solicitante ingresa a la plataforma. | **6** | Le muestra una alerta con las reservas que tiene por confirmar, solo las suyas. |

| Cursos Alternos | |
|---|---|
| **1a** | La tarea se ejecuta varias veces el mismo día o en días seguidos: el sistema no recuerda dos veces la misma reserva. |
| **2a** | La reserva está a más días que el plazo, es de hoy o ya pasó: el sistema no la incluye. |
| **2b** | La solicitud está pendiente, rechazada o retirada, o la reserva ya está confirmada o cancelada: el sistema no la incluye. |
| **3a** | La tarea no corrió o un envío falló: la siguiente ejecución recuerda las reservas que siguen a tiempo, y no las que ya pasaron. |
| **3b** | Los datos de la reserva traen código HTML o JavaScript: el correo los muestra como texto. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Una ejecución por hora | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | moderada |
| **Estado** | Implementado. Fallan US-03 AC3-001 (el correo no incluye el motivo) y AC3-002 (el correo es texto plano, sin botones). | **Estabilidad** | alta |

| Comentarios |
|---|
| US-03 AC1 pide revisar «diariamente, a una cierta hora». Ejecutarla cada hora cumple, porque la marca del paso 4 impide recordar dos veces. |

#### Trazabilidad CU-05

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Búsqueda de reservas en plazo | US-03 | AC1-001, AC1-006 |
| 3 Correo con resumen y botones | US-03 | AC2-001, AC3-001, AC3-002 |
| 5–6 Alerta en la plataforma | US-03 | AC2-002, AC2-004 |
| 1a Ejecuciones repetidas | US-03 | AC1-004 |
| 2a Reservas fuera del plazo | US-03 | AC1-002 |
| 2b Estados que no se recuerdan | US-03 | AC1-003 |
| 3a Recuperación tras una falla | US-03 | AC1-005 |
| 3b Caracteres maliciosos | US-03 | AC3-005 |

---

### CU-06 Confirmar o cancelar una reserva

| | | | |
|---|---|---|---|
| **Caso de Uso** | Confirmar o cancelar una reserva | | **CU-06** |
| **Actores** | Solicitante (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-03 AC2-003, AC3-003 a AC3-005 y AC4 | CU-05, CU-01 (incluye), CU-11, CU-12 | |
| **Precondición** | El solicitante tiene una reserva aprobada dentro del plazo de confirmación. | | |
| **Postcondición** | La reserva queda confirmada; o queda cancelada y su horario vuelve a ofrecerse. La alerta de esa reserva desaparece. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Que el solicitante confirme que usará la sala o la libere si ya no la necesita. |

| Resumen |
|---|
| El solicitante abre uno de los botones del recordatorio o la alerta de su panel. El sistema le muestra la reserva y le pide confirmar la acción. Al confirmarla, la reserva queda confirmada o cancelada y el solicitante ve una página de éxito. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El solicitante pulsa «Confirmar asistencia» en el correo o en la alerta. | **2** | Si no hay sesión, incluir (CU-01. Iniciar sesión) y volver a esta reserva. Muestra el resumen de la reserva y un botón para confirmar la acción. |
| **3** | El solicitante confirma. | **4** | Cambia la reserva a «Confirmada» y muestra una página de éxito. |
| | | **5** | Quita la alerta de esa reserva. |

| Cursos Alternos | |
|---|---|
| **1a** | El solicitante pulsa «Cancelar reserva»: en 4 el sistema cancela la reserva, vuelve a ofrecer su horario y muestra una página de éxito. |
| **2a** | El enlace es de una reserva de otra persona: el sistema no permite confirmarla ni cancelarla. |
| **2b** | Un antivirus o la vista previa del correo abre el enlace: abrirlo no cambia nada; el cambio exige el paso 3. |
| **2c** | Los datos de la reserva traen código HTML o JavaScript: la página los muestra como texto. |
| **3a** | La reserva ya está confirmada o cancelada, o el plazo ya no corresponde: el sistema no cambia nada e informa por qué. |
| **3b** | Se confirma y se cancela la misma reserva a la vez: la reserva queda en un solo estado coherente. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Una vez por reserva aprobada | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | moderada |
| **Estado** | Implementado. Pasan los 9 casos. | **Estabilidad** | alta |

| Comentarios |
|---|
| Una cancelación libera el bloque para que el validador apruebe otra solicitud (CU-11, curso 7d), y el personal de apoyo deja de esperar ese bloque (CU-12, curso 2c). |

#### Trazabilidad CU-06

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Apertura del enlace | US-03 | AC3-003 |
| 3–5 Confirmación | US-03 | AC2-003, AC4-001 |
| 1a Cancelación | US-03 | AC4-002 |
| 2a Reserva ajena | US-03 | AC3-004 |
| 2b Apertura automática | US-03 | AC4-003 |
| 2c Caracteres maliciosos | US-03 | AC3-005 |
| 3a Acción repetida o fuera de plazo | US-03 | AC4-004 |
| 3b Acciones simultáneas | US-03 | AC4-005 |

---

### CU-07 Configurar las reglas de reserva

| | | | |
|---|---|---|---|
| **Caso de Uso** | Configurar las reglas de reserva | | **CU-07** |
| **Actores** | Administrador (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-04 AC1-004 a AC1-007, AC2, AC3-001, AC3-003, AC3-004, AC4 (salvo AC4-002), AC5, AC6 y AC7 | CU-03, CU-05, CU-08 | |
| **Precondición** | El administrador inició sesión. Existe una única configuración, con valores por defecto si nadie la ha cambiado. | | |
| **Postcondición** | Los valores nuevos rigen para las solicitudes nuevas. Las solicitudes ya enviadas no cambian. Cada parámetro cambiado tiene un registro con su autor, la fecha y los valores anterior y nuevo. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Ajustar las reglas de reserva y uso de la sala sin cambiar código. |

| Resumen |
|---|
| El administrador abre el panel de reglas, cambia uno o más parámetros (anticipación mínima, plazo de confirmación, límites de bloques, términos y condiciones) y guarda. El sistema valida los valores, los guarda, registra cada cambio y los aplica desde ese momento a las solicitudes nuevas. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El administrador abre el panel de reglas. | **2** | Muestra cada parámetro con su valor vigente y los últimos cambios registrados. |
| **3** | El administrador cambia uno o más parámetros y guarda. | **4** | Valida que cada valor esté en su rango y bien formado. |
| | | **5** | Guarda los valores y registra cada parámetro cambiado con quién, cuándo, el valor anterior y el nuevo. |
| | | **6** | Aplica los valores nuevos a las solicitudes nuevas; por ejemplo, recalcula la primera fecha pedible o el plazo del recordatorio (CU-05). |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre el panel no tiene sesión o no es administrador: el sistema no muestra ni guarda nada, aunque la petición se envíe directamente. |
| **2a** | El sistema es nuevo: cada parámetro tiene su valor por defecto. Si se intenta crear una segunda configuración, el sistema mantiene una sola vigente. |
| **3a** | El administrador guarda sin cambiar nada: el sistema lo informa y no agrega registros. |
| **3b** | El administrador cambia el texto de los términos: se guarda conservando saltos de línea y caracteres especiales, se muestra de inmediato al solicitar (CU-03, paso 11), y el código HTML o JavaScript se muestra como texto. |
| **4a** | Un valor es negativo, está fuera de rango o no es numérico: el sistema rechaza el guardado completo y no agrega registros. Volver a 3. |
| **5a** | Alguien intenta editar o borrar un registro de cambios, incluso desde la administración de Django: el sistema no lo permite. |
| **6a** | Se endurece la anticipación o se baja el límite de bloques: las solicitudes ya enviadas no se invalidan ni se alteran. |
| **6b** | Límites de bloques por persona, por oficina y por solicitud: el sistema los aplica a las solicitudes nuevas (pendiente de implementar y de decidir). |
| **6c** | Tope de reservas por usuario, duración mínima de una reserva y periodicidad de resolución (pendientes de definir). |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Ocasional, al ajustar las reglas | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | moderada |
| **Estado** | Implementado en parte. Omitidos por decisión pendiente: US-04 AC6-001 a AC6-003 y AC7-003. Omitidos por implementación pendiente: AC7-001 y AC7-002. | **Estabilidad** | baja |

| Comentarios |
|---|
| US-04 AC6 es una pregunta abierta del cliente. Los parámetros de tope mensual y de máximo de bloques por solicitud ya existen, pero hoy no se aplican. AC7-003 espera decidir si una solicitud que excede el límite se rechaza o llega marcada al validador. |

#### Trazabilidad CU-07

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Panel con valores vigentes | US-04 | AC2-001, AC4-006 |
| 3–5 Cambio, validación y registro | US-04 | AC1-004, AC1-005, AC2-002, AC4-001, AC4-003, AC5-001 |
| 6 Aplicación a solicitudes nuevas | US-04 | AC3-004, AC5-002 |
| 1a Acceso no autorizado | US-04 | AC1-007 |
| 2a Configuración única | US-04 | AC2-004 |
| 3a Guardado sin cambios | US-04 | AC2-003, AC4-004 |
| 3b Formato de los términos | US-04 | AC5-003 |
| 4a Valores inválidos | US-04 | AC1-006, AC4-004 |
| 5a Registro inmutable | US-04 | AC4-005 |
| 6a Solicitudes ya enviadas | US-04 | AC3-001, AC3-003 |
| 6b Límites de bloques | US-04 | AC7-001, AC7-002, AC7-003 |
| 6c Parámetros por definir | US-04 | AC6-001, AC6-002, AC6-003 |

---

### CU-08 Configurar la jornada de bloques

| | | | |
|---|---|---|---|
| **Caso de Uso** | Configurar la jornada de bloques | | **CU-08** |
| **Actores** | Administrador (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-04 AC1-001 a AC1-003, AC3-002 y AC4-002; US-05 AC6-001, AC6-005 a AC6-007 | CU-03, CU-07 | |
| **Precondición** | El administrador inició sesión. | | |
| **Postcondición** | La jornada semanal refleja el bloque agregado, cambiado o retirado, con sus áreas exclusivas si las tiene. El calendario de solicitud lo ofrece así a las solicitudes nuevas, y las ya enviadas conservan su horario. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Definir en qué bloques horarios se divide la jornada de la sala y cuáles quedan reservados para algunas áreas. |

| Resumen |
|---|
| El administrador abre la jornada semanal y agrega un bloque indicando el día, la hora de inicio, la de término y, si quiere, las áreas a las que queda reservado. El sistema valida el horario, guarda el bloque y lo ofrece desde ese momento al solicitar. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El administrador abre la jornada semanal. | **2** | Muestra los bloques de cada día con su horario y, si los tiene, la indicación «Solo …» con sus áreas. |
| **3** | El administrador agrega un bloque: día, hora de inicio, hora de término y, opcionalmente, una o más áreas activas. | **4** | Valida que el término sea posterior al inicio y que el bloque no se cruce con otro del mismo día. |
| | | **5** | Guarda el bloque, registra quién lo agregó y cuándo, y lo ofrece al solicitar a las áreas que corresponden. |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre la jornada no tiene sesión o no es administrador: el sistema no muestra ni guarda nada (ver CU-07, curso 1a). |
| **3a** | El administrador cambia el horario de un bloque o lo quita de la jornada: el calendario de solicitud lo refleja, y las solicitudes ya enviadas conservan el horario con que se pidieron. |
| **3b** | El administrador restringe un bloque que ya tiene solicitudes: las reservas aprobadas no cambian, y las solicitudes pendientes de otras áreas quedan para que el validador las resuelva. |
| **3c** | El bloque no tiene áreas o sus áreas están desactivadas: cualquier área puede pedirlo. |
| **3d** | El horario del bloque cambia solo en una semana: la restricción de áreas sigue vigente en todas las semanas. |
| **4a** | El horario no es válido: el sistema rechaza el bloque sin guardar cambios. Volver a 3. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Ocasional, al inicio de cada período | **Rendimiento** | Por definir |
| **Importancia** | vital | **Urgencia** | alta |
| **Estado** | Implementado. Falla US-04 AC4-002: los cambios en la jornada no quedan registrados. | **Estabilidad** | alta |

| Comentarios |
|---|
| Que un bloque exclusivo no se ofrezca ni se acepte para otra área se comprueba al solicitar: CU-03, cursos 7a y 8b. |

#### Trazabilidad CU-08

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–5 Agregar un bloque | US-04 | AC1-001, AC4-002 |
| 1–5 Agregar un bloque | US-05 | AC6-001 |
| 1a Acceso no autorizado | US-04 | AC1-007 |
| 3a Cambio o retiro de un bloque | US-04 | AC1-002, AC3-002, AC4-002 |
| 3b Restricción con solicitudes existentes | US-05 | AC6-006 |
| 3c Bloque sin áreas o con áreas desactivadas | US-05 | AC6-005 |
| 3d Restricción en todas las semanas | US-05 | AC6-007 |
| 4a Horario inválido | US-04 | AC1-003 |

---

### CU-09 Gestionar las áreas académicas

| | | | |
|---|---|---|---|
| **Caso de Uso** | Gestionar las áreas académicas | | **CU-09** |
| **Actores** | Administrador (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-05 AC1, AC2-005, AC3-003 a AC3-005, AC5-001 y AC5-002 | CU-03, CU-08, CU-10 | |
| **Precondición** | El administrador inició sesión. | | |
| **Postcondición** | El área queda creada, renombrada, desactivada o reactivada. Ningún área se borra y su historial se conserva. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Mantener la lista de áreas académicas con que se vinculan las cuentas y las solicitudes. |

| Resumen |
|---|
| El administrador consulta la lista de áreas y crea una nueva con su nombre, o renombra, desactiva o reactiva una existente. Un área desactivada deja de ofrecerse al solicitar, pero conserva sus solicitudes y sus usuarios. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El administrador abre la lista de áreas. | **2** | Muestra cada área con su estado y la cantidad de personas que pertenecen a ella. |
| **3** | El administrador crea un área indicando su nombre. | **4** | Valida que el nombre no esté vacío ni repetido, sin distinguir mayúsculas. |
| | | **5** | Registra el área activa, con su identificador, y la ofrece de inmediato en las cuentas, en el asistente de solicitud y en los filtros. |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre la lista no tiene sesión o no es administrador: el sistema no muestra ni cambia nada, aunque la petición se envíe directamente. |
| **2a** | El sistema es nuevo: no trae áreas fijas en el código; el administrador registra la lista real que confirme el cliente. |
| **3a** | El administrador renombra un área: se guarda sobre la misma área, que conserva su identificador, y las solicitudes que la usan muestran el nombre nuevo. |
| **3b** | El administrador desactiva un área: sigue en la lista marcada como inactiva, deja de ofrecerse al solicitar (CU-03, curso 2a), sus solicitudes siguen visibles y las pendientes pueden resolverse. Sus usuarios conservan la asociación y, al reactivarla, vuelven a pedir con ella. |
| **3c** | La acción se repite, es desconocida o apunta a un área inexistente: el sistema no cambia nada. |
| **3d** | Alguien intenta borrar un área, desde el panel o desde la administración de Django: el sistema no lo permite. |
| **4a** | El nombre está vacío, tiene solo espacios o repite otra área: el sistema no guarda nada y lo informa. Volver a 3. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Ocasional | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | moderada |
| **Estado** | Implementado. Pasan los 12 casos. | **Estabilidad** | alta |

| Comentarios |
|---|
| La asociación de usuarios a áreas (US-05 AC2) se hace al editar la cuenta, por eso está en CU-10. La lista real de áreas la confirma el cliente. |

#### Trazabilidad CU-09

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Lista de áreas | US-05 | AC2-005 |
| 3–5 Creación de un área | US-05 | AC1-001, AC5-001 |
| 1a Acceso no autorizado | US-05 | AC1-006 |
| 2a Sin áreas fijas en el código | US-05 | AC5-002 |
| 3a Renombrar | US-05 | AC1-002 |
| 3b Desactivar y reactivar | US-05 | AC1-004, AC3-003, AC3-005 |
| 3c Acción repetida o inválida | US-05 | AC1-005 |
| 3d Borrado | US-05 | AC3-004 |
| 4a Nombre inválido | US-05 | AC1-003 |

---

### CU-10 Gestionar las cuentas de usuario

| | | | |
|---|---|---|---|
| **Caso de Uso** | Gestionar las cuentas de usuario | | **CU-10** |
| **Actores** | Administrador (I), Superusuario, Servidor de correo | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-08 AC1 a AC3, AC4-001, AC4-004, AC4-005 y AC6; US-05 AC2-001, AC2-003, AC2-004 y AC5-003 | Incluye CU-02; CU-01, CU-09 | |
| **Precondición** | El administrador inició sesión. | | |
| **Postcondición** | La cuenta queda creada, editada, desactivada o reactivada, con al menos un rol, con un correo único y, si es solicitante, con al menos un área activa. Ninguna cuenta se borra y siempre queda al menos un administrador activo. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Dar a cada persona una cuenta con los roles y las áreas que le corresponden. |

| Resumen |
|---|
| El administrador crea una cuenta con el nombre, el correo, uno o más roles y, para un solicitante, sus áreas. El sistema la valida, la crea activa y envía a la persona un correo para crear su contraseña. Más adelante el administrador puede editar la cuenta, o desactivarla y reactivarla sin perder su historial. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El administrador elige crear una cuenta. | **2** | Muestra el formulario con nombre, correo, roles y áreas, con los datos obligatorios marcados. |
| **3** | El administrador escribe el nombre y el correo, elige uno o más roles y, si es solicitante, una o más áreas activas. | **4** | Valida que el nombre y el correo estén, que el correo sea válido y no esté en uso (sin distinguir mayúsculas ni espacios), que haya al menos un rol y que un solicitante tenga un área activa. |
| | | **5** | Crea la cuenta activa con el acceso de cada rol e incluir (CU-02. Restablecer la contraseña) para que la persona cree su contraseña. |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre la gestión no tiene sesión o no es administrador: el sistema no muestra ni cambia nada, aunque la petición se envíe directamente. |
| **1b** | Las cuentas se cargan desde una planilla: el sistema acepta solo áreas registradas en la base. |
| **3a** | El administrador edita una cuenta: puede cambiar nombre, correo, roles y áreas, con las validaciones del paso 4. Conservar el propio correo no es un duplicado. Al quitar o dar un rol, la persona pierde o gana ese acceso en su siguiente acción. Al quitar un área, conserva las demás y sus solicitudes ya enviadas no cambian. Guardar sin cambios no altera nada. |
| **3b** | El administrador desactiva una cuenta: no se elimina, sus solicitudes, reservas, sanciones y reportes se conservan, y la persona pierde el acceso (CU-01, curso 7b). Al reactivarla, vuelve a entrar con su contraseña, sus roles y sus áreas. |
| **3c** | Alguien intenta borrar una cuenta, desde el panel o desde la administración de Django: el sistema no lo permite. |
| **3d** | La acción dejaría sin administradores activos (desactivar al último, quitarle el rol, o dos bajas simultáneas), o el administrador intenta desactivarse o quitarse el rol a sí mismo: el sistema la rechaza con un mensaje claro. Si queda otro administrador activo, la desactivación se permite. |
| **3e** | Dar o quitar el rol de administrador, o editar la cuenta de otro administrador: solo lo hace el Superusuario. |
| **4a** | Falta el nombre, el correo no es válido o no hay roles: el sistema indica cada error junto a su campo y no guarda nada. Volver a 3. |
| **4b** | El envío trae un rol inexistente, o el de administrador sin autorización: el sistema lo rechaza. |
| **4c** | El correo ya está en uso, también por una cuenta desactivada, o dos creaciones simultáneas usan el mismo correo: queda una sola cuenta y el sistema informa que el correo está en uso. |
| **4d** | Una cuenta con el rol Solicitante queda sin áreas activas: el sistema no la guarda e informa el motivo. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Ocasional, al inicio de cada período | **Rendimiento** | Por definir |
| **Importancia** | vital | **Urgencia** | alta |
| **Estado** | Implementado. Pasan los 28 casos. | **Estabilidad** | moderada |

| Comentarios |
|---|
| US-08 AC6 sigue en discusión: quién puede crear administradores y si se puede quitar el rol. El curso 3e describe la regla vigente. Los casos de «último administrador» se prueban sobre el servicio y el modelo, porque el panel no permite llegar a esa situación. |

#### Trazabilidad CU-10

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Formulario de cuenta | US-08 | AC1-001 |
| 3–5 Creación | US-08 | AC1-002, AC1-003 |
| 3–5 Creación | US-05 | AC2-001 |
| 1a Acceso no autorizado | US-08 | AC1-006 |
| 1b Carga por planilla | US-05 | AC5-003 |
| 3a Edición | US-08 | AC3-001, AC3-002, AC3-003, AC3-004, AC3-005 |
| 3a Edición | US-05 | AC2-003 |
| 3b Desactivación y reactivación | US-08 | AC4-001, AC4-004 |
| 3c Borrado | US-08 | AC4-005 |
| 3d Al menos un administrador | US-08 | AC6-001, AC6-002, AC6-003, AC6-004, AC6-005 |
| 3e Rol de administrador | US-08 | AC6-006 |
| 4a Datos faltantes o inválidos | US-08 | AC1-004 |
| 4b Rol manipulado | US-08 | AC1-005 |
| 4c Correo en uso | US-08 | AC2-001, AC2-002, AC2-003, AC2-004 |
| 4d Solicitante sin áreas | US-05 | AC2-004 |

---

### CU-11 Validar las solicitudes

| | | | |
|---|---|---|---|
| **Caso de Uso** | Validar las solicitudes | | **CU-11** |
| **Actores** | Validador (I), Administrador, Servidor de correo, Solicitante | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-07 AC1 a AC5, AC6-003 y AC6-004; US-02 AC6-007 | CU-03, CU-06 | |
| **Precondición** | El validador o el administrador inició sesión. Hay solicitudes pendientes (CU-03). | | |
| **Postcondición** | Cada bloque y fecha tiene a lo más una solicitud aprobada. Cada resolución queda registrada con el validador, la hora y el motivo, y no se puede editar. Cada solicitante rechazado recibe el motivo. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Asignar cada bloque a una sola actividad y explicar a los demás solicitantes por qué no se les asignó. |

| Resumen |
|---|
| El validador revisa las solicitudes pendientes. Las que piden el mismo bloque en la misma fecha aparecen juntas, ordenadas por la prioridad de su área. Al aprobar una, el sistema rechaza las que compiten con ella, pide el motivo, lo registra y lo comunica a cada solicitante. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | El validador abre el panel de validación. | **2** | Lista las solicitudes pendientes con solicitante, área, fecha, bloques, motivo, cantidad y nombres de las personas en sala. |
| | | **3** | Agrupa las que piden un mismo bloque y fecha, las ordena por la prioridad de su área y sugiere la de mayor prioridad. |
| **4** | El validador aprueba una solicitud. | **5** | Pide el motivo para las solicitudes que compiten con ella. |
| **6** | El validador escribe el motivo. | **7** | Aprueba la solicitud y rechaza enteras las que piden alguno de sus bloques en esa fecha. Registra en cada una al validador, la hora del servidor, el motivo y la solicitud que obtuvo el bloque. |
| | | **8** | Envía a cada solicitante rechazado un correo con el motivo, que también ve en su historial. |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre el panel no tiene sesión o no es validador ni administrador: el sistema no muestra datos ni acepta resoluciones. |
| **2a** | Hay solicitudes de otra semana o de un bloque que ya salió de la jornada: el validador también puede llegar a ellas. |
| **2b** | Los motivos o nombres traen código HTML o JavaScript: el panel los muestra como texto. |
| **3a** | Una solicitud no compite con ninguna, o compite solo en otra fecha: se presenta sola. Si dos solicitudes comparten solo uno de sus bloques, aparecen en competencia indicando los otros bloques de cada una. |
| **4a** | El validador rechaza una solicitud: el motivo es obligatorio y tiene un largo mínimo. Sin motivo válido, el sistema no cambia la solicitud. |
| **4b** | Resuelve un administrador: la resolución queda registrada a su nombre. |
| **7a** | El bloque ya está aprobado para otra solicitud esa fecha, o dos validadores aprueban a la vez solicitudes que compiten: queda aprobada una sola. |
| **7b** | La solicitud ya fue resuelta por otro validador, o el solicitante la retiró: el sistema avisa y no cambia nada. |
| **7c** | La petición trae el validador o la hora: el sistema los ignora y usa la sesión y el reloj del servidor. |
| **7d** | Una reserva aprobada se cancela (CU-06): el bloque puede aprobarse de nuevo para otra solicitud de esa fecha. |
| **9a** | Alguien intenta editar o borrar una solicitud resuelta, desde el panel o desde la administración de Django: el sistema no lo permite. El historial de validación muestra cada resolución con su validador, su hora y su motivo. |
| **9b** | Una solicitud llega a su fecha sin resolverse: no pasa a aprobada por el paso del tiempo. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Por estimar con el cliente | **Rendimiento** | Por definir |
| **Importancia** | vital | **Urgencia** | alta |
| **Estado** | Implementado. Pasan los 29 casos. | **Estabilidad** | alta |

| Comentarios |
|---|
| Que ninguna solicitud quede aprobada sin validador (US-07 AC6) se prueba en parte al solicitar (CU-03, paso 13 y curso 12c) y en parte aquí (cursos 1a y 9b). |

#### Trazabilidad CU-11

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Lista de pendientes | US-07 | AC1-001, AC1-002 |
| 1–2 Lista de pendientes | US-02 | AC6-007 |
| 3 Solicitudes en competencia | US-07 | AC2-001, AC2-004 |
| 4–8 Aprobación y rechazo por competencia | US-07 | AC3-001, AC4-003, AC4-004, AC4-005, AC5-001, AC5-002 |
| 1a Acceso no autorizado | US-07 | AC1-004, AC6-004 |
| 2a Solicitudes fuera de la semana o la jornada | US-07 | AC1-003 |
| 2b Caracteres maliciosos | US-07 | AC1-005 |
| 3a Sin competencia o competencia parcial | US-07 | AC2-002, AC2-003, AC2-005 |
| 4a Rechazo con motivo | US-07 | AC4-001, AC4-002 |
| 4b Resolución del administrador | US-07 | AC5-003 |
| 7a Segunda aprobación o aprobaciones simultáneas | US-07 | AC3-002, AC3-003 |
| 7b Solicitud ya resuelta o retirada | US-07 | AC3-004 |
| 7c Datos de resolución no falsificables | US-07 | AC5-005 |
| 7d Bloque liberado | US-07 | AC3-005 |
| 9a Resolución inmutable y consultable | US-07 | AC5-004, AC5-006 |
| 9b Sin aprobación por el paso del tiempo | US-07 | AC6-003 |

---

### CU-12 Consultar los bloques del día

| | | | |
|---|---|---|---|
| **Caso de Uso** | Consultar los bloques del día | | **CU-12** |
| **Actores** | Personal de apoyo (I), Administrador | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-14 AC1 a AC7; US-15 AC7 | CU-13 (lo extiende), CU-06, CU-11 | |
| **Precondición** | La persona de apoyo inició sesión. | | |
| **Postcondición** | Ninguna: el caso de uso solo consulta. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Saber quiénes van a usar la sala cada día y qué bloques esperan su check-out. |

| Resumen |
|---|
| La persona de apoyo abre la lista de bloques del día. El sistema muestra, ordenados por hora, los bloques de las reservas aprobadas o confirmadas, con quién los pidió, para qué área, cuántas personas vienen y si ya tienen check-out. La persona puede consultar otros días. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | La persona de apoyo abre los bloques del día. | **2** | Lista, según la hora de Santiago, los bloques de hoy de las reservas aprobadas o confirmadas: uno por fila, ordenados por hora de inicio, con horario, solicitante, área, cantidad de personas, estado de la reserva y estado del check-out. |
| **3** | La persona elige otro día: el anterior, el siguiente, hoy o una fecha. | **4** | Lista los bloques de ese día, con el estado del check-out en los días pasados. |

| Cursos Alternos | |
|---|---|
| **1a** | Quien abre la vista no tiene sesión o no es personal de apoyo: el sistema lo lleva al ingreso del personal de apoyo. |
| **1b** | Un administrador consulta los bloques terminados sin check-out: el sistema se los muestra señalados como pendientes. |
| **2a** | El día no tiene reservas: el sistema muestra un aviso en lugar de una lista vacía. |
| **2b** | Hay solicitudes pendientes, rechazadas o retiradas: no se listan. Un bloque aparece en cuanto el validador aprueba su solicitud. |
| **2c** | La reserva se canceló, por el solicitante o por un bloqueo de la sala, o llegó a su día sin confirmar: el bloque desaparece o se marca así, sin ofrecer check-out. Si el bloque se aprueba después para otra solicitud, se muestra la reserva vigente. |
| **2d** | El solicitante no tiene nombre: se muestra su correo. Si los datos traen código HTML o JavaScript, se muestran como texto. |
| **2e** | El bloque ya terminó y no tiene check-out: se señala como pendiente, con la acción para hacerlo. Extensión: CU-13. Un bloque que no ha terminado, que está cancelado o sin confirmar no se señala. |
| **2f** | El bloque ya tiene check-out, registrado por cualquier persona de apoyo: se indica como completado, con acceso al registro. |
| **2g** | Dos personas de apoyo distintas ven exactamente los mismos bloques (supuesto vigente mientras no se decida la asignación). |
| **3a** | La fecha de la dirección está mal formada o no existe: el sistema muestra el día actual, sin error. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Varias veces al día | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | alta |
| **Estado** | Implementado. Falla US-15 AC7-002: el administrador no tiene una vista de los check-outs pendientes. | **Estabilidad** | moderada |

| Comentarios |
|---|
| El curso 2g depende de US-14 AC7, que sigue sin decidir. |

#### Trazabilidad CU-12

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Bloques de hoy | US-14 | AC1-001, AC1-002, AC1-003, AC2-001, AC2-002, AC4-001 |
| 3–4 Otros días | US-14 | AC3-001, AC3-002, AC3-004 |
| 1a Acceso no autorizado | US-14 | AC1-005 |
| 1b Pendientes para el administrador | US-15 | AC7-002 |
| 2a Día sin reservas | US-14 | AC1-004 |
| 2b Solicitudes no aprobadas | US-14 | AC4-002, AC4-003, AC4-004 |
| 2c Reservas canceladas o sin confirmar | US-14 | AC5-001, AC5-002, AC5-003, AC5-004 |
| 2d Sin nombre o con caracteres maliciosos | US-14 | AC2-003, AC2-004 |
| 2e Bloque pendiente de check-out | US-14 | AC6-002, AC6-003 |
| 2e Bloque pendiente de check-out | US-15 | AC7-001, AC7-004 |
| 2f Check-out completado | US-14 | AC6-001, AC6-004 |
| 2f Check-out completado | US-15 | AC7-003 |
| 2g Todos ven todos los bloques | US-14 | AC7-001 |
| 3a Fecha inválida | US-14 | AC3-003 |

---

### CU-13 Registrar el check-out de un bloque

| | | | |
|---|---|---|---|
| **Caso de Uso** | Registrar el check-out de un bloque | | **CU-13** |
| **Actores** | Personal de apoyo (I) | | |
| **Tipo** | Primario, esencial | | |
| **Referencias** | US-15 AC1 a AC6 y AC8 | Extiende CU-12 | |
| **Precondición** | La persona de apoyo inició sesión. El bloque pertenece a una reserva aprobada o confirmada y ya terminó. | | |
| **Postcondición** | El bloque tiene un único check-out, no editable, con las respuestas, las observaciones, la foto de evidencia, el autor y la hora. Si se marcó la ausencia, la reserva cuenta como inasistencia del solicitante. | | |
| **Autor** | Equipo del proyecto (borrador derivado) | **Fecha** 16-12-2026 | **Versión** 0.1 |

| Propósito |
|---|
| Dejar constancia del estado en que quedó la sala después de cada bloque. |

| Resumen |
|---|
| Al terminar un bloque, la persona de apoyo responde el checklist (asistencia, limpieza, sin daños, sin faltantes y puntualidad), escribe observaciones y adjunta una foto. El sistema guarda el registro asociado al bloque, con su autor y su hora, y si el solicitante no asistió le suma una inasistencia. |

| Curso Normal | | | |
|---|---|---|---|
| **1** | La persona de apoyo elige hacer el check-out de un bloque terminado (CU-12, curso 2e). | **2** | Muestra el checklist con asistencia, limpieza, sin daños, sin faltantes y puntualidad, el campo de observaciones y la opción de adjuntar una foto. |
| **3** | La persona responde cada ítem, escribe observaciones, adjunta una foto y envía. | **4** | Valida que todos los ítems obligatorios estén respondidos y que la foto sea una imagen válida dentro del tamaño permitido. |
| | | **5** | Guarda el check-out asociado al bloque y la fecha, con las preguntas tal como se respondieron, el autor de la sesión y la hora del servidor. |
| | | **6** | Si se marcó la ausencia, registra una inasistencia en el historial del solicitante, una sola por reserva aunque tenga varios bloques. |
| | | **7** | Deja de señalar el bloque como pendiente y muestra el registro con su autor y su hora. |

| Cursos Alternos | |
|---|---|
| **1a** | El bloque aún no termina: el sistema no abre ni acepta el check-out, aunque se use la dirección directa. |
| **1b** | La reserva está cancelada, sin confirmar o pendiente, o el bloque no existe: el sistema no ofrece el check-out. |
| **1c** | Quien lo intenta no tiene sesión o no es personal de apoyo: el sistema no abre ni acepta el checklist. |
| **3a** | Se corta la conexión mientras se llena el checklist: el navegador conserva las respuestas y se envían al volver la conexión, una sola vez. La copia local se borra después del envío. Si otra persona registró el check-out mientras tanto, el envío diferido se rechaza. |
| **4a** | Falta un ítem obligatorio o la asistencia, o una respuesta trae un valor o un ítem que no existe: el sistema indica cuáles y no registra nada. Volver a 3. |
| **4b** | Un ítem marcado como incumplido no trae observación ni foto: el sistema las exige. Volver a 3. |
| **4c** | El archivo no es una imagen, solo lo aparenta, o supera el tamaño máximo: el sistema lo rechaza con un mensaje claro. Volver a 3. |
| **5a** | El bloque ya tiene check-out, o llegan dos envíos a la vez: queda un solo registro. |
| **5b** | La petición trae el autor o la hora: el sistema los ignora y usa la sesión y el reloj del servidor. |
| **7a** | Alguien intenta editar el check-out enviado, incluso quien lo registró: el sistema no lo permite. |
| **7b** | Alguien sin sesión de apoyo o de administración intenta ver la foto: el sistema no la muestra. Las observaciones con código HTML o JavaScript se muestran como texto. |

| Otros datos | | | |
|---|---|---|---|
| **Frecuencia esperada** | Una vez por bloque reservado | **Rendimiento** | Por definir |
| **Importancia** | alta | **Urgencia** | alta |
| **Estado** | Implementado en parte. Fallan US-15 AC6-001, AC6-003 y AC6-004: la ausencia no se registra como inasistencia. Omitido por decisión pendiente: AC4-003. Omitidos por implementación pendiente: AC8-001 a AC8-004. | **Estabilidad** | moderada |

| Comentarios |
|---|
| El curso 7a choca con US-20, que permite al autor editar su check-out durante 10 minutos. El caso US-15 AC4-003 está omitido hasta resolverlo. El respaldo sin conexión (curso 3a) aún no está implementado. |

#### Trazabilidad CU-13

| Curso | Historia | Casos de prueba |
|---|---|---|
| 1–2 Checklist disponible | US-15 | AC1-001, AC1-002, AC3-001 |
| 3–5 Envío y registro | US-15 | AC2-001, AC3-001, AC4-001, AC4-004, AC5-001 |
| 6 Inasistencia | US-15 | AC6-001, AC6-002, AC6-003, AC6-004 |
| 7 Registro consultable | US-15 | AC5-003 |
| 1a Bloque no terminado | US-15 | AC1-003 |
| 1b Bloque que no corresponde | US-15 | AC1-004 |
| 1c Acceso no autorizado | US-15 | AC1-005 |
| 3a Corte de conexión | US-15 | AC8-001, AC8-002, AC8-003, AC8-004 |
| 4a Ítems faltantes o manipulados | US-15 | AC2-002, AC2-003, AC2-004 |
| 4b Ítem incumplido sin antecedentes | US-15 | AC2-005 |
| 4c Foto inválida | US-15 | AC3-002, AC3-003 |
| 5a Segundo envío | US-15 | AC4-002 |
| 5b Autor y hora no falsificables | US-15 | AC5-002 |
| 7a Registro no editable | US-15 | AC4-003 |
| 7b Evidencia restringida | US-15 | AC3-004, AC3-005 |

---

## Matriz de trazabilidad general

Qué casos de uso cubre cada criterio de aceptación. El detalle por curso está en la tabla
de trazabilidad de cada caso de uso.

| Historia | Criterio | Casos de uso |
|---|---|---|
| US-01 Inicio de sesión | AC1, AC2, AC3, AC4, AC5 | CU-01 |
| | AC6 | CU-02 |
| US-02 Solicitud de reserva | AC1, AC3, AC4, AC5, AC7, AC9, AC10 | CU-03 |
| | AC6 | CU-03, CU-11 (AC6-007) |
| | AC8 | CU-04 |
| US-03 Confirmación de la reserva | AC1, AC2 | CU-05, CU-06 (AC2-003) |
| | AC3 | CU-05, CU-06 |
| | AC4 | CU-06 |
| US-04 Panel de administrador | AC1 | CU-07, CU-08 |
| | AC2, AC5, AC6, AC7 | CU-07 |
| | AC3, AC4 | CU-07, CU-08 |
| US-05 Áreas académicas | AC1 | CU-09 |
| | AC2 | CU-03, CU-09, CU-10 |
| | AC3 | CU-03, CU-09 |
| | AC5 | CU-09, CU-10 |
| | AC6 | CU-03, CU-08 |
| US-07 Panel de validación | AC1 a AC5 | CU-11 |
| | AC6 | CU-03, CU-11 |
| US-08 Roles y usuarios | AC1, AC2, AC3, AC6 | CU-10 |
| | AC4 | CU-01, CU-10 |
| | AC5 | CU-01 |
| US-14 Bloques del personal de apoyo | AC1 a AC7 | CU-12 |
| US-15 Check-out de constancia | AC1 a AC6, AC8 | CU-13 |
| | AC7 | CU-12 |

Los 309 casos de prueba de las 9 historias documentadas quedan asignados al menos a un
curso de algún caso de uso.

## Huecos y temas abiertos

**Historias que este borrador no cubre.** Tienen implementación y pruebas, pero su
documentación todavía no sigue el formato de `docs/tests/us-*.md`, así que no se pudieron
trazar. Al migrarlas, darían estos casos de uso:

| Historia | Caso de uso probable |
|---|---|
| US-09 Historial de solicitudes | Consultar y retirar mis solicitudes (Solicitante) |
| US-10 y US-12 Sanciones | Consultar mis sanciones (Solicitante); Gestionar sanciones (Administrador) |
| US-11 Historial de resoluciones | Consultar el historial de validación (Administrador) |
| US-17 Bloquear fechas de la sala | Bloquear fechas de la sala (Administrador) |
| US-20 Listado configurable de check-out | Configurar el listado de check-out (Administrador); Consultar las faltas de integridad |

**Decisiones pendientes que afectan a los casos de uso.**

1. **Mensaje para una cuenta desactivada** (CU-01, curso 4b): US-08 AC4 pide decir que la cuenta está desactivada, y US-01 AC4 pide un mensaje genérico.
2. **Rango de fechas con días no disponibles** (CU-04, curso 3a): ¿se rechaza todo el rango o solo esas fechas?
3. **Otros parámetros y límites de bloques** (CU-07, cursos 6b y 6c): qué parámetros se agregan, y si una solicitud que excede un límite se rechaza o llega marcada al validador.
4. **Quién administra a los administradores** (CU-10, curso 3e).
5. **Asignación de bloques al personal de apoyo** (CU-12, curso 2g).
6. **Edición del check-out** (CU-13, curso 7a): no editable según US-15, editable 10 minutos según US-20.

**Funcionalidad descrita en los casos de uso que hoy falla o falta.** Se lista en el campo
«Estado» de CU-01, CU-03, CU-04, CU-05, CU-07, CU-08, CU-12 y CU-13.
