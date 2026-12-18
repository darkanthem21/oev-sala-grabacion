# Documentación de Pruebas: US-08: Gestión de roles y usuarios

## Historia de Usuario
> **Como** administrador del sistema,
<br>
> **Quiero** crear, editar, desactivar y reactivar cuentas de usuario, y asignarles uno o más roles,
<br>
> **Para** que cada persona acceda solo a las pantallas y acciones que sus roles permitan.

---

**Ruta Implementación:** `src/personas/tests/test_gestion_de_usuarios.py`

## Criterios de Aceptación
- **AC1: Creación de usuarios con uno o más roles:** El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla.
  - **[001]:** Presencia, semántica y accesibilidad del formulario de cuenta (garantizar que el formulario ofrece el nombre, el correo y la elección de roles con etiquetas vinculadas a sus campos, y marca como obligatorios los datos exigidos)
  - **[002]:** Creación de un usuario con un rol (confirmar el flujo principal en que el administrador crea una cuenta activa con nombre, correo y un rol, y la persona recibe el correo para crear su contraseña)
  - **[003]:** Creación de un usuario con varios roles (verificar que una cuenta puede crearse con más de un rol a la vez y que obtiene el acceso de cada uno)
  - **[004]:** Creación sin nombre, sin correo válido o sin rol (asegurar que se rechaza la cuenta si falta el nombre, el correo no es válido o no se elige ningún rol, indicando cada error junto a su campo y sin guardar nada)
  - **[005]:** Rol inexistente o reservado en un envío manipulado (impedir que se asigne un rol que no existe, o el de administrador por quien no está autorizado a darlo, aunque se altere el formulario)
  - **[006]:** Gestión de cuentas restringida al administrador (impedir que usuarios sin sesión o sin el rol Administrador vean, creen o editen cuentas, aun enviando la petición directamente)
- **AC2: Correo único en el sistema:** El correo ingresado en la creación debe ser único en el sistema, si ya existe, la creación se rechaza con un mensaje que lo indique al administrador.
  - **[001]:** Correo ya registrado (asegurar que crear una cuenta con un correo existente se rechaza con un mensaje que lo indique y sin crear la cuenta)
  - **[002]:** Correo repetido con otra capitalización o con espacios (verificar que el correo se compara sin distinguir mayúsculas ni espacios laterales, de modo que no existan dos cuentas para la misma dirección)
  - **[003]:** Correo de una cuenta desactivada (comprobar que el correo de una cuenta desactivada también se considera en uso)
  - **[004]:** Creaciones simultáneas con el mismo correo (garantizar que dos envíos a la vez con el mismo correo dejan una sola cuenta y el otro recibe el mensaje de correo en uso)
- **AC3: Edición de usuarios:** El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2.
  - **[001]:** Edición de nombre, correo y roles (confirmar que el administrador puede cambiar estos datos de una cuenta existente y que quedan guardados)
  - **[002]:** Edición con datos inválidos (asegurar que al editar se aplican las mismas validaciones de la creación: nombre obligatorio, correo válido y al menos un rol)
  - **[003]:** Cambio de correo a uno ya en uso (verificar que no se puede cambiar el correo al de otra cuenta, mientras que conservar el propio no se considera duplicado)
  - **[004]:** Cambio de roles y acceso resultante (comprobar que al quitar o agregar un rol la persona pierde o gana el acceso correspondiente en su siguiente acción)
  - **[005]:** Guardado sin cambios (verificar que guardar una cuenta sin modificar nada no altera la cuenta ni registra cambios)
- **AC4: Desactivación de cuentas sin pérdida de historial:** Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones.
  - **[001]:** Desactivación y reactivación de una cuenta (confirmar que el administrador desactiva una cuenta sin eliminarla y que al reactivarla vuelve a entrar con su contraseña, sus roles y sus áreas)
  - **[002]:** Ingreso con una cuenta desactivada (verificar que una cuenta desactivada no puede iniciar sesión por ninguna puerta y que ve el mensaje genérico de error de ingreso, sin revelar que la cuenta existe)
  - **[003]:** Pérdida del acceso con sesión abierta (asegurar que quien tenía una sesión abierta al ser desactivado pierde el acceso en su siguiente acción y es dirigido al ingreso)
  - **[004]:** Conservación de reservas e historial (comprobar que las solicitudes y reservas pasadas de la cuenta desactivada se conservan sin cambios y siguen apareciendo en el historial de validación, las sanciones y los reportes)
  - **[005]:** Imposibilidad de eliminar una cuenta (garantizar que una cuenta no puede borrarse desde el panel ni desde la administración de Django)
- **AC5: Acceso a pantallas según el rol:** Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación.
  - **[001]:** Acceso a las pantallas de cada rol (confirmar que cada rol accede a las suyas: el solicitante al asistente y sus solicitudes, el validador al panel de validación, el personal de apoyo a sus bloques y el administrador al panel de administración)
  - **[002]:** Bloqueo de pantallas ajenas al rol (verificar que un usuario autenticado no accede a las pantallas de un rol que no tiene, aun escribiendo la dirección, y es redirigido sin ver datos)
  - **[003]:** Usuario con varios roles (asegurar que quien tiene más de un rol accede a las pantallas de todos ellos y a ninguna otra)
  - **[004]:** Acciones protegidas por rol (impedir que un usuario sin el rol correspondiente ejecute acciones por envío directo, como aprobar una solicitud, registrar un check-out o cambiar parámetros)
  - **[005]:** Ingreso por la puerta de un rol que no se tiene (comprobar que una cuenta no puede iniciar sesión por la puerta de un rol que no posee)
  - **[006]:** Cuenta técnica sin rol (verificar que una cuenta de soporte sin roles accede solo a la administración de Django y a ninguna pantalla de rol)
- **AC6: Al menos un administrador activo:** Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo.
  - **[001]:** Desactivación del último administrador (asegurar que el sistema rechaza desactivar al único administrador activo con un mensaje claro y que la cuenta sigue activa)
  - **[002]:** Retiro del rol al último administrador (verificar que tampoco se puede quitar el rol de administrador al único administrador activo, desde el panel ni desde la administración de Django)
  - **[003]:** Desactivación de un administrador cuando queda otro activo (comprobar que, si queda otro administrador activo, la desactivación sí se permite)
  - **[004]:** Bajas simultáneas de administradores (garantizar que si los dos únicos administradores se desactivan entre sí al mismo tiempo, al menos uno queda activo)
  - **[005]:** Autodesactivación y retiro del propio rol (impedir que un administrador desactive su propia cuenta o se quite a sí mismo el rol de administrador)
  - **[006]:** Asignación y retiro del rol de administrador (verificar que solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_presencia_y_semantica_del_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Superusuario de soporte con sesión iniciada en el cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/usuarios/nueva/` y parsear el formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` con el título `"Nueva cuenta"`.
    - La etiqueta `"Nombre"` contiene el `<input name="first_name">` con atributo `required`.
    - La etiqueta `"Correo"` contiene el `<input name="email">` con `type="email"` y atributo `required`.
    - El grupo `"Roles"` ofrece una casilla `name="roles"` por rol, cada una dentro de su etiqueta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el superusuario creado en base de datos.
    - ===================

#### Notas:
>

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_creacion_con_un_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador (`admin@uach.cl`) con sesión iniciada y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/usuarios/nueva/` con nombre `"Vera"`, correo `validador@uach.cl` y el rol Validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta final retorna `200 OK` con el aviso `"Creaste la cuenta de Vera Prueba. Le llegará un correo a validador@uach.cl para crear su contraseña."`.
    - La cuenta queda activa, con nombre `"Vera"` y solo el rol Validador.
    - Sale un correo a `validador@uach.cl` para crear la contraseña.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_creacion_con_varios_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación de una cuenta con los roles Validador y Solicitante y el área `"Decanatura"`.
    - Con la sesión de la cuenta nueva, realizar `GET` a `/validador/` y a `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La cuenta tiene exactamente los roles Validador y Solicitante.
    - Ambas pantallas responden `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_creacion_con_datos_faltantes`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación sin nombre, con el correo `"no-es-correo"` y sin roles, y parsear la respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el formulario.
    - Indica `"Escribe el nombre."`, `"Ese correo no es válido."` y `"Elige al menos un rol."`.
    - No se creó ninguna cuenta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================

#### Notas:
>

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_rol_inexistente_o_reservado`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador sin superusuario, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación con el rol `"Dueño"` (inexistente).
    - Enviar la creación con el rol Administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos envíos retornan `200 OK` con el formulario y un error en los roles.
    - No se creó ninguna de las dos cuentas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================

#### Notas:
>

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_gestion_restringida_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"`, un cliente sin sesión y un solicitante y un validador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/usuarios/` y a `/configuracion/usuarios/nueva/` con cada cliente.
    - Enviar la creación de una cuenta con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición redirige con `302` al ingreso de administración `/configuracion/entrar/`.
    - No se creó ninguna cuenta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_correo_ya_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y una cuenta existente `validador@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación de otra cuenta con el correo `validador@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
    - Sigue existiendo una sola cuenta con ese correo, sin cambios.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_correo_con_mayusculas_o_espacios`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y una cuenta existente `validador@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación con `"VALIDADOR@UACH.CL"` y con `"  validador@uach.cl  "`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos envíos retornan `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
    - Sigue existiendo una sola cuenta para esa dirección.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_correo_de_una_cuenta_desactivada`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y una cuenta desactivada `antigua@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación de una cuenta con el correo `antigua@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el error `"Ya hay una cuenta con ese correo."`.
    - La cuenta desactivada sigue siendo la única con ese correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_creaciones_simultaneas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador y formulario válido para `nueva@uach.cl` (ya pasó la revisión de correo único).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Registrar la cuenta `nueva@uach.cl` como lo haría el otro envío que ganó la carrera.
    - Guardar el formulario validado con el servicio de cuentas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El segundo guardado se rechaza con `"Ya hay una cuenta con ese correo."` en el correo.
    - Queda una sola cuenta con ese correo: la del primer envío.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> La carrera se reproduce de forma determinista: el formulario ya pasó la revisión de correo único cuando el otro envío guarda la cuenta. Así se prueba la red de seguridad de `services.guardar_usuario` (captura del `IntegrityError` del índice único) sin depender de hilos.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_edicion_de_nombre_correo_y_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro"`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/usuarios/<id>/` con nombre `"Pablo"`, correo `pablo@uach.cl` y el rol Validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"Guardaste la cuenta de Pablo Prueba."`.
    - La cuenta queda con el nombre, el correo y el rol nuevos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_edicion_con_datos_invalidos`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro"`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la edición sin nombre, con el correo `"no-es-correo"` y sin roles.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con `"Escribe el nombre."`, `"Ese correo no es válido."` y `"Elige al menos un rol."`.
    - La cuenta conserva su nombre, su correo y su rol.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_cambio_a_un_correo_en_uso`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y cuentas `apoyo@uach.cl` y `validador@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la edición de `apoyo@uach.cl` con el correo `VALIDADOR@uach.cl`.
    - Enviar la edición de `apoyo@uach.cl` conservando su correo y cambiando el apellido.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El correo en uso retorna `200 OK` con `"Ya hay una cuenta con ese correo."`.
    - Conservar el propio correo no es duplicado: redirige con `302` y guarda el apellido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_cambio_de_roles_y_acceso`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - Validador `pedro@uach.cl` con sesión iniciada en su propio cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` como Pedro antes del cambio.
    - Cambiar su rol de Validador a Personal de apoyo desde el panel.
    - Realizar de nuevo `GET` a `/validador/` y `GET` a `/apoyo/` con la misma sesión.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes del cambio `/validador/` responde `200 OK`.
    - Después, `/validador/` redirige con `302` a `/validacion/entrar/`.
    - Y `/apoyo/` responde `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_guardado_sin_cambios`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y cuenta de apoyo `apoyo@uach.cl` (`"Pedro Prueba"`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la edición con los mismos datos de la cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"No había nada que cambiar."`.
    - No se agregó ningún registro de cambio para la cuenta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_desactivacion_y_reactivacion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante `rosa@uach.cl` (`"Rosa Prueba"`) con esa área.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=desactivar` a `/configuracion/usuarios/<id>/`.
    - Enviar `accion=reactivar` e intentar ingresar con su clave por `/solicitante/entrar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Desactivar avisa `"Desactivaste la cuenta de Rosa Prueba. Ya no puede entrar; su historial se conserva."`.
    - La cuenta sigue existiendo, desactivada.
    - Reactivar avisa `"Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña."`.
    - La cuenta reactivada conserva su rol y su área, y entra con su clave (`204` con `HX-Redirect`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_ingreso_con_cuenta_desactivada`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante desactivado `rosa@uach.cl` con validador desactivado `vera@uach.cl`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar sus credenciales correctas a `/solicitante/entrar/` y a `/validacion/entrar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La puerta responde `200 OK` sin crear sesión.
    - El mensaje es el genérico `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."`, sin mencionar la desactivación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
> Manda US-01 AC4 (ADR-G-01): la cuenta desactivada recibe el mismo mensaje que cualquier error de ingreso, para que una contraseña correcta no revele el estado de la cuenta.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_perdida_del_acceso_con_sesion_abierta`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante `rosa@uach.cl` con sesión abierta en su propio cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` con la sesión abierta.
    - Desactivar la cuenta desde el panel y repetir la misma petición.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes de desactivarla, la página responde `200 OK`.
    - En la acción siguiente redirige con `302` a `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_conservacion_de_reservas_e_historial`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante `rosa@uach.cl` con una solicitud rechazada por el administrador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desactivar la cuenta desde el panel.
    - Realizar `GET` al historial de validación y a las sanciones de la cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud sigue registrada con su estado y su motivo, sin cambios.
    - El historial de validación la sigue mostrando con el nombre de su solicitante.
    - La ficha de sanciones de la cuenta sigue disponible (`200 OK`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_imposibilidad_de_eliminar_una_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Superusuario con sesión iniciada y cuenta de apoyo `apoyo@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` y `POST` a `/admin/personas/usuario/<id>/delete/`.
    - Enviar `accion=eliminar` a `/configuracion/usuarios/<id>/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La administración de Django responde `403 Forbidden` al borrado.
    - El panel responde `400 Bad Request`.
    - La cuenta sigue existiendo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_acceso_a_las_pantallas_de_cada_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a las pantallas de su rol con cada cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada pantalla de su rol responde `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_bloqueo_de_pantallas_ajenas`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a las pantallas de los otros roles con cada cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada pantalla ajena redirige con `302` al ingreso de su puerta, sin mostrar datos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
> El administrador también entra al historial de validación (decisión del 04/10: el administrador valida), por eso esa pantalla no se cuenta como ajena para él.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_usuario_con_varios_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y cuenta con los roles Validador y Solicitante, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a las pantallas de todos los roles.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las pantallas de Validador y de Solicitante responden `200 OK`.
    - Las de Personal de apoyo y Administrador redirigen con `302`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_acciones_protegidas_por_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante con una solicitud pendiente.
    - Cuentas de Solicitante y de Personal de apoyo con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la aprobación de la solicitud como solicitante y como personal de apoyo.
    - Enviar un cambio de parámetros a `/configuracion/reglas/` como personal de apoyo.
    - Enviar un check-out como solicitante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las acciones redirigen con `302` al ingreso de la puerta que corresponde.
    - La solicitud sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, las cuentas y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_ingreso_por_la_puerta_de_otro_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"`, solicitante `rosa@uach.cl` y un cliente sin sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar sus credenciales correctas a `/validacion/entrar/`, `/apoyo/entrar/` y `/configuracion/entrar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada puerta responde `200 OK` con el mensaje genérico de credenciales y sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP.
    - Eliminar la cuenta y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_cuenta_tecnica_sin_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta técnica `tecnica@uach.cl` con `is_staff` y sin roles, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/admin/` y a la pantalla principal de cada rol.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La administración de Django responde `200 OK`.
    - Ninguna pantalla de rol la deja pasar: todas redirigen con `302`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta técnica.
    - ===================

#### Notas:
>

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_desactivacion_del_ultimo_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Único administrador activo `admin@uach.cl` y superusuario de soporte sin el rol.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desactivar al administrador con el servicio de cuentas, a nombre del superusuario.
    - Desactivarlo guardando la cuenta directamente, como lo haría la administración de Django.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos caminos se rechazan con `"Tiene que quedar al menos un administrador activo."`.
    - El administrador sigue activo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> Desde el panel no se llega a este caso: solo un administrador abre el panel, y si es el único, lo frena antes la regla de no desactivarse a sí mismo. La regla del último administrador la sostienen el modelo (`Usuario.save`) y el servicio, que son los caminos de la administración de Django y del shell.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_retiro_del_rol_al_ultimo_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Único administrador activo `admin@uach.cl` y el grupo Administrador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Quitarle el grupo desde la cuenta, vaciar sus grupos y sacarlo desde el grupo, como la administración de Django.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres caminos se rechazan con `"Tiene que quedar al menos un administrador activo."`.
    - La cuenta conserva el rol de administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar la cuenta creada en base de datos.
    - ===================

#### Notas:
> Igual que AC6-001: el retiro del rol lo frena la señal `m2m_changed` en los dos sentidos de la relación, que es lo que usa la administración de Django.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_desactivacion_con_otro_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador `admin2@uach.cl` (`"Berta Admin"`) y superusuario administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=desactivar` para `admin2@uach.cl` desde el panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"Desactivaste la cuenta de Berta Admin. Ya no puede entrar; su historial se conserva."`.
    - `admin2@uach.cl` queda desactivado y el superusuario sigue activo como administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_bajas_simultaneas_de_administradores`

1. **Setup (Precondiciones):**
    - ===================
    - Únicos administradores activos: los superusuarios `soporte@uach.cl` y `soporte2@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - `soporte@uach.cl` desactiva a `soporte2@uach.cl` con el servicio de cuentas.
    - `soporte2@uach.cl`, con la vista que tenía antes, desactiva a `soporte@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera baja se aplica.
    - La segunda se rechaza con `"Tiene que quedar al menos un administrador activo."`.
    - Queda exactamente un administrador activo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> La simultaneidad se reproduce en secuencia: el segundo administrador actúa con la vista que tenía antes. En producción `impedir_quedar_sin_administrador` bloquea las filas (`SELECT … FOR UPDATE`) para que dos bajas a la vez se esperen.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_autodesactivacion_y_retiro_del_propio_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Superusuario con el rol de administrador (`soporte@uach.cl`) y otro administrador activo, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=desactivar` para su propia cuenta.
    - Enviar la edición de su propia cuenta sin el rol Administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Desactivarse avisa `"No puedes desactivar tu propia cuenta."`.
    - Quitarse el rol retorna `200 OK` con `"No puedes quitarte a ti mismo el rol de administrador."`.
    - La cuenta sigue activa y con el rol de administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_asignacion_del_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador sin superusuario (`admin@uach.cl`), otro administrador (`admin2@uach.cl`) y un superusuario, cada uno con su sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como `admin@uach.cl`, leer las casillas de rol del formulario de cuenta nueva.
    - Como `admin@uach.cl`, enviar la edición de la cuenta de `admin2@uach.cl`.
    - Como superusuario, crear la cuenta `jefa@uach.cl` con el rol Administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Al administrador que no es superusuario no se le ofrece el rol Administrador.
    - La cuenta de otro administrador no cambia y el formulario lo explica con `"Solo el superusuario cambia la cuenta de otro administrador."`.
    - El superusuario sí crea una cuenta con el rol Administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> Regla vigente mientras se discute el AC6: solo el superusuario da o quita el rol de administrador y cambia la cuenta de otro administrador.
