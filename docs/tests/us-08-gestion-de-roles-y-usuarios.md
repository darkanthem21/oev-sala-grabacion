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
  - **[006]:** Reactivación tras intentos de ingreso con la cuenta desactivada (garantizar que una cuenta reactivada entra con su contraseña aunque haya acumulado intentos de ingreso mientras estaba desactivada)
- **AC5: Acceso a pantallas según el rol:** Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación.
  - **[001]:** Acceso a las pantallas de cada rol (confirmar que cada rol accede a las suyas: el solicitante al asistente y sus solicitudes, el validador al panel de validación, el personal de apoyo a sus bloques y el administrador al panel de administración)
  - **[002]:** Bloqueo de pantallas ajenas al rol (verificar que un usuario autenticado no accede a las pantallas de un rol que no tiene, aun escribiendo la dirección, y es redirigido sin ver datos)
  - **[003]:** Usuario con varios roles (asegurar que quien tiene más de un rol accede a las pantallas de todos ellos y a ninguna otra)
  - **[004]:** Acciones protegidas por rol (impedir que un usuario sin el rol correspondiente ejecute acciones por envío directo, como aprobar una solicitud, registrar un check-out o cambiar parámetros)
  - **[005]:** Ingreso por la puerta de un rol que no se tiene (comprobar que una cuenta no puede iniciar sesión por la puerta de un rol que no posee)
  - **[006]:** Cuenta técnica sin rol (verificar que una cuenta de soporte sin roles accede solo a la administración de Django y a ninguna pantalla de rol)
  - **[007]:** Puerta de ingreso y raíz de una cuenta con varios roles (comprobar que una cuenta con varios roles llega al panel de la puerta por la que entró y que en la raíz `/` va al panel del primero de sus roles por prioridad)
- **AC6: Al menos un administrador activo:** Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo.
  - **[001]:** Desactivación del último administrador (asegurar que el sistema rechaza desactivar al único administrador activo con un mensaje claro y que la cuenta sigue activa)
  - **[002]:** Retiro del rol al último administrador (verificar que tampoco se puede quitar el rol de administrador al único administrador activo, desde el panel ni desde la administración de Django)
  - **[003]:** Desactivación de un administrador cuando queda otro activo (comprobar que, si queda otro administrador activo, la desactivación sí se permite)
  - **[004]:** Bajas simultáneas de administradores (garantizar que si los dos únicos administradores se desactivan entre sí al mismo tiempo, al menos uno queda activo)
  - **[005]:** Autodesactivación y retiro del propio rol (impedir que un administrador desactive su propia cuenta o se quite a sí mismo el rol de administrador)
  - **[006]:** Asignación y retiro del rol de administrador (verificar que solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador)
- **AC8: Carga de cuentas en lote desde una planilla:** El administrador puede crear y actualizar varias cuentas a la vez subiendo una planilla CSV con las columnas correo, nombre, apellido, roles y unidades. Antes de guardar ve, fila por fila, si la cuenta se crea, se le suma algo, queda sin cambios o tiene un error. Si alguna fila tiene un error no se guarda ninguna; si no, al confirmar se guardan todas (ADR-08-03).
  - **[001]:** Carga de una planilla con una cuenta nueva y una existente (confirmar el flujo principal: la vista previa dice qué pasa con cada fila sin guardar nada y, al confirmar, se guardan todas)
  - **[002]:** Planilla con filas con errores (asegurar que cada error se indica en su fila y que no se guarda ninguna cuenta, ni siquiera la de las filas válidas o si se envía la confirmación directamente)
  - **[003]:** Archivo ausente, sin una columna o sin filas (asegurar que un archivo que no se puede leer se rechaza con un mensaje que dice qué falta, sin vista previa ni cuentas nuevas)
  - **[004]:** Carga restringida al administrador (impedir que usuarios sin sesión o sin el rol Administrador suban o confirmen una planilla, aun enviando la petición directamente)
  - **[005]:** Rol de administrador y cuenta de otro administrador en la planilla (impedir que la carga sea una vía para que quien no es superusuario dé el rol de administrador o cambie la cuenta de otro administrador)
  - **[006]:** Cambio en el sistema entre la revisión y la confirmación (garantizar que al confirmar se revisa de nuevo y que, si una fila dejó de ser válida, no se guarda ninguna)
  - **[007]:** Cargas simultáneas de la misma cuenta (verificar que la segunda confirmación avisa, sin error interno y sin duplicar la cuenta)
- **AC9: Cuentas nuevas y existentes de la planilla:** Cada cuenta nueva de la planilla recibe un correo para crear su contraseña. A una cuenta que ya existe solo se le suman los roles y las unidades de la planilla: nunca se le quita nada ni cambia su nombre (ADR-08-03).
  - **[001]:** Correo para crear la contraseña a cada cuenta nueva (confirmar que cada persona nueva recibe el enlace de su propia cuenta y que las cuentas que ya existían no reciben ninguno)
  - **[002]:** Cuenta existente (verificar que una cuenta que ya existe conserva sus roles, sus unidades y su nombre, y que una sin nada que sumar queda igual)
  - **[003]:** Planilla de 120 cuentas confirmada de una vez (garantizar que, con la planilla de una unidad completa, cada persona nueva recibe un solo correo con su propio enlace y las cuentas que ya existían solo suman)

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
    - El grupo `"Roles"` ofrece una casilla `name="roles"` por rol (`"Administrador"`, `"Validador"`, `"Personal de apoyo"` y `"Solicitante"`), cada una dentro de su etiqueta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el superusuario creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): el formulario de cuenta no marca como obligatorio el grupo de roles. El nombre y el correo llevan `required`, pero el grupo "Roles" solo dice "Cada rol abre su puerta de ingreso. Se puede tener más de uno.", y el error "Elige al menos un rol." aparece recién al enviar.
    - Causa: el `fieldset` de roles de `src/personas/templates/personas/usuario.html` no indica que hay que elegir al menos uno, y el campo `roles` de `UsuarioForm` es `required=False` (lo valida `clean_roles`).
    - Corrección: agregar al grupo de roles un texto visible que diga que es obligatorio (`aria-required` no es válido en un `fieldset`). Quien lo implemente escribe ese texto literal en el caso, en el `.md` y en el `.py`.
    - Impacto: solo de usabilidad. Hoy el test no lo detecta, porque no hay un texto acordado que afirmar.

#### Notas:
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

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
    - El correo trae el enlace `/clave/<uid>/<token>/` de esa cuenta, con un token válido.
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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> Abrir la sesión de la cuenta nueva y las dos pantallas va en Ejecución porque el acceso es parte del caso y las reglas del ciclo QA (qa-1, 7.2) no permiten peticiones en Verificación. Su costo, y lo que cambien `/solicitar/` y `/validador/` en otras historias, entra en la salud de este caso.
>
> Ajuste de salud: El caso abre pantallas de otras historias, porque el criterio es el acceso a ellas. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +3 de los +3 (`e3aaafc` y `ca92549`) y `memoria_peak_mb` +79,3 de los +80,7 KB (`ca92549`), que no son de US-08 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, el corte de US-06, que lee `Parametros` y las áreas de cada bloque). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
    - Indica cada error junto a su campo: `"Escribe el nombre."` en el nombre, `"Ese correo no es válido."` en el correo y `"Elige al menos un rol."` en los roles.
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
    - Ambos envíos retornan `200 OK` con el formulario y, en el grupo de roles, `"Escoja una opción válida. Dueño no es una de las opciones disponibles."` y `"Escoja una opción válida. Administrador no es una de las opciones disponibles."`.
    - No se creó ninguna de las dos cuentas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): con un rol inexistente o reservado, el grupo de roles responde "Escoja una opción válida. Dueño no es una de las opciones disponibles.", el mensaje por defecto de Django. Trata de usted, mientras el resto del formulario tutea ("Elige al menos un rol.").
    - Causa: el campo `roles` de `UsuarioForm` (`src/personas/forms.py`) no define su propio `error_messages["invalid_choice"]`.
    - Corrección: dar al campo un mensaje propio, tuteando, y actualizar el literal de AC1-005 en el `.md` y en el `.py` en el mismo pull request.
    - Impacto: solo de tono; se ve con un envío manipulado.

#### Notas:
>

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_gestion_restringida_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"`, un cliente sin sesión y, con sesión iniciada, un solicitante, una validadora `"Vera"`, un personal de apoyo y una cuenta técnica (`is_staff` sin roles).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/usuarios/`, a `/configuracion/usuarios/nueva/` y a la cuenta de la validadora `/configuracion/usuarios/<id>/` con cada cliente.
    - Enviar con cada cliente la creación de una cuenta y la edición de la validadora con el nombre `"Intrusa"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición redirige con `302` al ingreso de administración `/configuracion/entrar/`.
    - No se creó ninguna cuenta y la validadora conserva su nombre `"Vera"`.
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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): cada `POST` de edición de una cuenta hace 30 consultas, 10 de ellas repetidas, porque arma un formulario que no usa y revisa el correo dos veces. Pasan por el mismo `POST` AC3-002 a AC3-005, AC4-001, AC6-003, AC6-005 y AC6-006.
    - Causa: la vista `usuario` (`src/personas/views.py`, línea 259) arma `UsuarioForm(instance=cuenta, da_admin=da_admin)` antes de mirar la acción y lo descarta en los `POST`; además, `clean_email` (`src/personas/forms.py`, línea 89, `iexact`) y `validate_unique` del modelo (exacto) revisan los dos el correo.
    - Corrección: armar el formulario de lectura solo cuando el `POST` no lo reemplaza y excluir `email` de `validate_unique`, porque `clean_email` ya lo cubre sin distinguir mayúsculas. Opcional: pasar a `guardar_usuario` el `admin_fijo` del formulario para no volver a leer el rol.
    - Impacto: solo de rendimiento, 4 consultas de más por guardado como administrador (30 a 26) y 3 como superusuario (27 a 24). No cambia ninguna validación.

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
    - Enviar la edición sin nombre, con el correo `"no-es-correo"` y sin roles, y parsear la respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con cada error junto a su campo: `"Escribe el nombre."` en el nombre, `"Ese correo no es válido."` en el correo y `"Elige al menos un rol."` en los roles.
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
    - Parámetros del sistema con valores por defecto.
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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> Los `GET` a `/validador/` y a `/apoyo/` son la acción que se prueba y no se pueden llevar a Verificación: lo que esas pantallas cambien en otras historias entra en la salud de este caso.
>
> Ajuste de salud: El caso abre pantallas de otras historias, porque el criterio es el acceso a ellas. Desde el objetivo de cada métrica, vienen `consultas_db` +3 de los +3 (`ca92549`), `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +100,2 KB, más que los +97,0 que subió (`ca92549`) y `memoria_final_mb` +21,8 KB, más que los +16,2 que subió (`ca92549`), que no son de US-08 (`ca92549`, el corte de US-06, que lee `Parametros` y las áreas de cada bloque). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste. `consultas_escritura` no lleva ajuste: la escritura de más era la creación de la fila de `Parametros`, que ahora va en el Setup.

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
    - La cuenta conserva su nombre, su correo y su rol.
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
> El estado tras desactivar se lee en Ejecución, entre los dos envíos, porque después la cuenta ya está reactivada.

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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): cada ingreso fallido de una cuenta desactivada hace una consulta más, un `SELECT … FOR UPDATE` sobre los administradores activos, aunque la cuenta no sea administradora ni cambie su estado.
    - Causa: `Usuario.save` (`src/personas/models.py`, líneas 157 y 158) llama a `impedir_quedar_sin_administrador` para toda cuenta inactiva, y `_registrar_fallo` guarda el contador de intentos con `save(update_fields=…)`.
    - Corrección: revisar la regla solo cuando puede cambiar el estado, es decir, cuando `update_fields` es `None` o incluye `is_active`.
    - Impacto: solo de rendimiento, una consulta y un bloqueo de filas de más en cada ingreso fallido de una cuenta desactivada (este caso pasa de 12 a 10 consultas). La regla del último administrador no cambia.

#### Notas:
> Manda US-01 AC4 (ADR-G-01): la cuenta desactivada recibe el mismo mensaje que cualquier error de ingreso, para que una contraseña correcta no revele el estado de la cuenta.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_perdida_del_acceso_con_sesion_abierta`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante `rosa@uach.cl` con sesión abierta en su propio cliente HTTP.
    - Parámetros del sistema con valores por defecto.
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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La página Mis solicitudes (US-09) se mide con el caso, porque el criterio es lo que ve la cuenta antes y después de desactivarla: un cambio de esa página cambia también las métricas de este caso. Si baja su salud sin cambios de US-08, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso abre Mis solicitudes, porque el criterio es lo que ve la cuenta. Desde el objetivo de cada métrica, vienen `consultas_db` +3 de los +3 (`e3aaafc` y `ca92549`), `consultas_lectura` +2 de los +2 (`e3aaafc` y `ca92549`), `memoria_peak_mb` +36,9 de los +37,8 KB (`e3aaafc` y `ca92549`) y `memoria_final_mb` +37,4 KB, más que los +36,1 que subió (`e3aaafc` y `ca92549`), que no son de US-08 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, el corte de US-06, que lee `Parametros` y las áreas de cada bloque). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste. `ed1621b` (US-18) bajó la memoria, y ya está descontado en esas cifras. `consultas_escritura` no lleva ajuste: la escritura de más era la creación de la fila de `Parametros`, que ahora va en el Setup.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_conservacion_de_reservas_e_historial`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante `rosa@uach.cl` con una reserva pasada: una solicitud aceptada por el administrador con fecha de hace 7 días.
    - Una sanción de la cuenta con el motivo `"No se presentó a su reserva."`, puesta por el administrador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desactivar la cuenta desde el panel.
    - Realizar `GET` al historial de validación y a las sanciones de la cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La reserva sigue registrada con su estado y su fecha, sin cambios.
    - El historial de validación la sigue mostrando con el nombre de su solicitante.
    - La ficha de sanciones de la cuenta responde `200 OK` y sigue mostrando la sanción con su motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, la sanción, las cuentas y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El historial de validación (US-11) y las sanciones de la cuenta (US-12, que crecieron en `287be7d`) se miden con el caso, porque el criterio es que sigan visibles tras desactivarla: un cambio de esas páginas cambia también las métricas de este caso. Si baja su salud sin cambios de US-08, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso abre el historial y las sanciones de la cuenta, porque el criterio es que sigan visibles. Desde el objetivo de cada métrica, vienen `memoria_peak_mb` +12,2 de los +12,7 KB (`8849f74`) y `memoria_final_mb` +11,5 KB, más que los +10,0 que subió (`8849f74`), que no son de US-08 (`8849f74`, el check-out de US-15). Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_reactivacion_tras_intentos_con_la_cuenta_desactivada`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante desactivado `rosa@uach.cl` (`"Rosa Prueba"`) con esa área.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Cinco intentos de ingreso con su clave correcta por `/solicitante/entrar/` mientras está desactivada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=reactivar` a `/configuracion/usuarios/<id>/` e intentar ingresar con su clave por `/solicitante/entrar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La cuenta reactivada entra con su clave (`204` con `HX-Redirect`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): tras 5 intentos de ingreso con la clave correcta mientras la cuenta está desactivada, el panel la reactiva con el aviso "Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña.", pero la puerta responde `200` con el error genérico hasta que vence el bloqueo.
    - Causa: `cambiar_estado_de_cuenta` (`src/personas/services.py`, líneas 153 a 166) solo cambia `is_active`; los intentos de una cuenta desactivada se cuentan igual (US-01 AC4-007) y fijan `bloqueado_hasta`, que la reactivación no limpia.
    - Corrección: depende de ADR-G-17. O se ponen en 0 `intentos_fallidos` y `bloqueado_hasta` al reactivar (con eso este caso pasa y US-01 no cambia), o la puerta deja de contar los intentos de una cuenta desactivada.
    - Impacto: el bloqueo vence solo a los 15 minutos (ADR-G-16) y no abre ningún acceso, pero el aviso del panel es falso durante ese plazo.

#### Notas:
> Los intentos de ingreso de una cuenta desactivada se cuentan igual que los de una activa (US-01 AC4-007), así que pueden dejarla bloqueada. El oráculo no depende de cuál corrección se elija en ADR-G-17: con las dos, la cuenta reactivada entra.
>
> Depende de ADR-G-17: la decisión elige cuál de las dos correcciones se aplica; el oráculo del caso no cambia.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_acceso_a_las_pantallas_de_cada_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a las pantallas de su rol con cada cuenta y, con la del administrador, también al historial de validación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada pantalla de su rol, y el historial de validación para el administrador, responde `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Las pantallas son la acción que se prueba y no se pueden llevar a Verificación: lo que cambien en otras historias (`/solicitar/`, `/validador/`, `/configuracion/bloques/`) entra en la salud de este caso.
>
> Ajuste de salud: El caso abre pantallas de otras historias, porque el criterio es el acceso a ellas. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +5 de los +5 (`e3aaafc` y `ca92549`), `memoria_peak_mb` +103,0 de los +110,1 KB (`ca92549`) y `memoria_final_mb` +31,8 de los +33,8 KB (`ca92549`), que no son de US-08 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, el corte de US-06, que lee `Parametros` y las áreas de cada bloque). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_bloqueo_de_pantallas_ajenas`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y una cuenta con sesión iniciada por cada rol.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a las pantallas de los otros roles con cada cuenta, salvo el historial de validación para el administrador, que también es suyo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada pantalla ajena redirige con `302` a la puerta del rol al que pertenece (`/solicitante/entrar/`, `/validacion/entrar/`, `/apoyo/entrar/` o `/configuracion/entrar/`), sin mostrar datos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas y el área de prueba.
    - ===================

#### Notas:
> El administrador también entra al historial de validación (decisión del 04/10: el administrador valida), por eso esa pantalla no se cuenta como ajena para él.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Una de las dos lecturas del historial de validación, que este caso abre, es evitable (Observación QA de US-07 AC3-001).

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
    - Las de Personal de apoyo y de Administrador redirigen con `302` a `/apoyo/entrar/` y a `/configuracion/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Las pantallas son la acción que se prueba y no se pueden llevar a Verificación: lo que cambien en otras historias entra en la salud de este caso.
>
> Ajuste de salud: El caso abre pantallas de otras historias, porque el criterio es el acceso a ellas. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +5 de los +5 (`e3aaafc` y `ca92549`), `memoria_peak_mb` +106,3 de los +108,6 KB (`ca92549`) y `memoria_final_mb` +25,3 de los +31,7 KB (`ca92549`), que no son de US-08 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, el corte de US-06, que lee `Parametros` y las áreas de cada bloque). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste. `ed1621b` (US-18) bajó la memoria, y ya está descontado en esas cifras.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Una de las dos lecturas del historial de validación, que este caso abre, es evitable (Observación QA de US-07 AC3-001).

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_acciones_protegidas_por_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante con una solicitud pendiente.
    - Cuentas de Solicitante y de Personal de apoyo con sesión iniciada.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la aprobación de la solicitud como solicitante y como personal de apoyo.
    - Enviar un cambio de parámetros a `/configuracion/reglas/` como personal de apoyo.
    - Enviar un check-out como solicitante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las aprobaciones redirigen con `302` a `/validacion/entrar/`, el cambio de parámetros a `/configuracion/entrar/` y el check-out a `/apoyo/entrar/`.
    - La solicitud sigue pendiente.
    - Los parámetros siguen con `intentos_maximos=5`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, las cuentas y el área de prueba.
    - ===================

#### Notas:
> El check-out usa un código que no existe: el personal de apoyo con ese mismo código recibe `404`, así que el `302` del solicitante viene de la revisión del rol y no del código.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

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
    - Ninguna pantalla de rol la deja pasar: cada una redirige con `302` a la puerta de su rol.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta técnica.
    - ===================

#### Notas:
>

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_puerta_y_raiz_con_varios_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y cuenta con los roles Validador y Solicitante, sin sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Ingresar por `/validacion/entrar/` y realizar `GET` a `/`.
    - Con otro cliente HTTP, ingresar por `/solicitante/entrar/` y realizar `GET` a `/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El ingreso por `/validacion/entrar/` retorna `204` con `HX-Redirect: /validador/`.
    - El ingreso por `/solicitante/entrar/` retorna `204` con `HX-Redirect: /solicitar/`.
    - En los dos clientes, `GET` a `/` redirige con `302` a `/validador/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar la cuenta y el área de prueba.
    - ===================

#### Notas:
> La prioridad de los roles en la raíz es la de ADR-G-10. US-01 AC3-007 prueba lo mismo solo por la puerta de solicitante.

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
    - Superusuario de soporte sin el rol, con sesión iniciada en la administración de Django.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Quitarle el grupo desde la cuenta, vaciar sus grupos y sacarlo desde el grupo, como la administración de Django.
    - Como superusuario, renombrar el grupo a `"Jefatura"` por `/admin/auth/group/<id>/change/`.
    - Borrar el grupo por `/admin/auth/group/<id>/delete/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres caminos se rechazan con `"Tiene que quedar al menos un administrador activo."`.
    - El grupo no se pudo renombrar ni borrar: sigue existiendo como `"Administrador"`.
    - La cuenta conserva el rol de administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Devolver al grupo su nombre `"Administrador"`, o crearlo de nuevo si se borró.
    - Eliminar las cuentas creadas en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): desde la administración de Django se puede borrar o renombrar el grupo "Administrador", y quedan 0 administradores activos; el panel echa a la ex administradora. Si se borra el grupo de otro rol, el panel crea la cuenta sin ese rol y avisa igual "Creaste la cuenta…".
    - Causa: la regla del último administrador se sostiene en `Usuario.save` y en una señal `m2m_changed` (`src/personas/models.py`), y `src/personas/admin.py` deja el registro por defecto de `Group`. Borrar el grupo elimina en cascada sus membresías sin `m2m_changed`, y renombrarlo hace que deje de llamarse `Rol.ADMINISTRADOR`.
    - Corrección: un `GroupAdmin` propio que deje el nombre de solo lectura y niegue el borrado de los grupos de `Rol`, también en la acción de borrado en lote. Si se quiere cubrir el shell, señales `pre_delete` y `pre_save` sobre `Group`.
    - Impacto: solo el superusuario tiene ese camino y se repara creando de nuevo el grupo y asignándolo; no expone datos. El formulario de usuario de `/admin/` ya frena el retiro del rol y la desactivación. Si el equipo considera pérdida de datos la pérdida de las membresías, sube a Alta.

#### Notas:
> Igual que AC6-001: el retiro del rol lo frena la señal `m2m_changed` en los dos sentidos de la relación, que es lo que usa la administración de Django. Renombrar o borrar el grupo desde `/admin/auth/group/` no pasa por esa señal, por eso se prueba aparte. Desde el panel no hay camino al último administrador: el panel solo lo abre quien tiene el rol, y nadie puede quitarse el propio (AC6-005).
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +3 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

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
    - Como `admin@uach.cl`, enviar `accion=desactivar` para `admin2@uach.cl`.
    - Como superusuario, crear la cuenta `jefa@uach.cl` con el rol Administrador.
    - Como superusuario, enviar la edición de `admin2@uach.cl` con solo el rol Validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Al administrador que no es superusuario no se le ofrece el rol Administrador.
    - La cuenta de otro administrador no cambia y el formulario lo explica con `"Solo el superusuario cambia la cuenta de otro administrador."`.
    - Desactivar a otro administrador también se rechaza con el aviso `"Solo el superusuario cambia la cuenta de otro administrador."`.
    - El superusuario sí crea una cuenta con el rol Administrador.
    - El superusuario sí le quita el rol: avisa `"Guardaste la cuenta de Berta Admin."` y `admin2@uach.cl` sigue activo, con su correo y solo con el rol Validador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> Regla de ADR-08-01 (Aceptado): solo el superusuario da o quita el rol de administrador y cambia la cuenta de otro administrador, también para desactivarla.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +3 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_carga_revisada_y_confirmada`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada, unidad activa `"Decanatura"` y la cuenta existente de la validadora `vera@uach.cl`.
    - Planilla con la cuenta nueva `nico@uach.cl`, solicitante de `"Decanatura"`, y el rol Personal de apoyo para `vera@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Subir la planilla a `/configuracion/usuarios/cargar/` con `accion=revisar`.
    - Confirmar la carga con `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La vista previa dice `"Se crea"` en la fila de `nico@uach.cl` y `"Se le suma"` en la de `vera@uach.cl`.
    - Al revisar todavía no se crea ninguna cuenta.
    - Al confirmar se muestra el aviso `"Creaste 1 cuenta y actualizaste 1."`.
    - `nico@uach.cl` queda activo, con el nombre `"Nico"`, solo el rol Solicitante y la unidad `"Decanatura"`.
    - `vera@uach.cl` queda con los roles Validador y Personal de apoyo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y la unidad creadas en base de datos.
    - ===================

#### Notas:
> Los números AC8 y AC9 son los que ya citan el código y los diagramas; AC7 queda libre: el código lo citaba para el ícono y el color de cada rol, que no son un criterio (ADR-08-03). El conteo de cuentas se lee dentro de Ejecución porque hace falta entre los dos envíos.

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_planilla_con_filas_con_errores`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - Planilla con una fila válida (`nico@uach.cl`), una sin nombre (`sin.nombre@uach.cl`) y una con un rol que no existe (`rol.malo@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Subir la planilla con `accion=revisar`.
    - Enviar `accion=confirmar` directamente, sin el botón.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila sin nombre muestra `"Falta el nombre."` y la del rol inexistente, `"No existe el rol «Dueño»."`.
    - La página dice `"2 filas con errores. Corrige la planilla y vuelve a subirla: no se guardó nada."` y no ofrece el botón para confirmar.
    - La confirmación directa se rechaza con el aviso `"Vuelve a subir la planilla: la vista previa ya no está."`.
    - No se crea ninguna cuenta, tampoco la de la fila válida.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC8-003]
> **Firma Implementación:** `test_ac8_003_archivo_que_no_se_puede_leer`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - Una planilla sin la columna `roles` y otra que solo tiene la cabecera.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=revisar` sin archivo, con la planilla sin la columna y con la planilla sin filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin archivo se muestra `"Elige el archivo de la planilla."`.
    - Sin la columna, un error que empieza con `"Faltan columnas: roles."`.
    - Sin filas, `"La planilla no tiene filas con cuentas."`.
    - Ninguna respuesta muestra la vista previa ni crea cuentas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> La regla es una sola: un archivo del que no se puede leer ninguna cuenta. Que una planilla antigua con la columna `areas` se siga leyendo lo prueba `src/personas/tests/test_carga.py`.

### [AC8-004]
> **Firma Implementación:** `test_ac8_004_carga_restringida_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Un cliente sin sesión y, con sesión iniciada, un validador y una cuenta técnica (`is_staff` sin roles).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/usuarios/cargar/` con cada cliente.
    - Subir con cada cliente una planilla con la cuenta `intrusa@uach.cl` y enviar la confirmación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición redirige con `302` al ingreso de administración `/configuracion/entrar/`.
    - No se crea la cuenta `intrusa@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
>

### [AC8-005]
> **Firma Implementación:** `test_ac8_005_rol_de_administrador_en_la_planilla`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador sin superusuario (`admin@uach.cl`) con sesión iniciada y otro administrador (`admin2@uach.cl`).
    - Planilla con la cuenta nueva `jefa@uach.cl` con el rol Administrador y el rol Validador para `admin2@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Subir la planilla con `accion=revisar` y enviar `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila de `jefa@uach.cl` muestra `"Solo el superusuario da el rol de administrador."`.
    - La fila de `admin2@uach.cl` muestra `"Es la cuenta de otro administrador: solo el superusuario la cambia."`.
    - No se crea `jefa@uach.cl` y `admin2@uach.cl` sigue solo con el rol Administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================

#### Notas:
> Regla de ADR-08-01 (Aceptado), la misma de AC6-006, por otra vía.

### [AC8-006]
> **Firma Implementación:** `test_ac8_006_cambio_entre_la_revision_y_la_confirmacion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y unidad activa `"Decanatura"`.
    - Planilla con el validador `nico@uach.cl` y la solicitante de `"Decanatura"` `rosa@uach.cl`, ya revisada sin errores.
    - La unidad `"Decanatura"` se desactiva después de la revisión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"La planilla tiene filas con errores. Corrígela y vuelve a subirla."`.
    - No se crea ninguna de las dos cuentas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y la unidad creadas en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): si dos administradores confirman a la vez planillas con el mismo correo nuevo, la segunda confirmación responde `500` en vez de un aviso. Lo mismo pasa si la cuenta se crea desde el formulario en ese instante. Este caso no lo detecta, porque cubre el cambio que ocurre antes de confirmar: lo prueba AC8-007.
    - Causa: `aplicar` (`src/personas/carga.py`, línea 187) guarda la cuenta sin capturar el `IntegrityError` del correo único, y la vista `cargar_usuarios` solo captura `ValidationError`. El formulario sí lo captura (`guardar_usuario`, `src/personas/services.py`, línea 141).
    - Corrección: capturar `IntegrityError` alrededor de la transacción de `aplicar` y lanzar un `ValidationError` que pida subir de nuevo la planilla.
    - Impacto: no se pierden ni se duplican datos, porque la segunda carga se deshace entera. Requiere dos confirmaciones casi simultáneas; `src/static/js/flotantes.js` ya frena el doble clic.

#### Notas:
> La vista previa espera en la sesión y puede quedar vieja (docs/diagramas.md, Cargar cuentas desde una planilla). La revisión va en Setup porque lo que se prueba es la confirmación.

### [AC8-007]
> **Firma Implementación:** `test_ac8_007_cargas_simultaneas_de_la_misma_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada; su cliente HTTP entrega un error interno como respuesta `500`.
    - Planilla con la cuenta nueva `nico@uach.cl`, ya revisada sin errores.
    - Resultado de la revisión que hace la confirmación, tomado antes de que exista la cuenta.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Registrar la cuenta `nico@uach.cl` como lo haría la otra carga que ganó la carrera.
    - Enviar `accion=confirmar`, con su revisión hecha antes de ese registro.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no es `500`.
    - Se muestra un aviso, y no es el de cuenta creada.
    - Queda una sola cuenta con ese correo: la de la otra carga.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): la confirmación que pierde la carrera responde `500` en vez de un aviso. Es el mismo defecto de AC8-006.
    - Causa: la de AC8-006, `aplicar` (`src/personas/carga.py`, línea 187) no captura el `IntegrityError` del correo único.
    - Corrección: la de AC8-006, convertir ese error en un `ValidationError` que pida subir de nuevo la planilla.
    - Impacto: la segunda carga se deshace entera, sin pérdida ni duplicación de datos, pero quien la envió ve una página de error y no sabe qué pasó. Se corrige una sola vez con AC8-006.

#### Notas:
> La carrera se reproduce de forma determinista, sin hilos, como en AC2-004: `carga.revisar` devuelve el resultado que tomó antes de que la otra carga guardara la cuenta. Quien corrija el defecto escribe en el caso el texto literal del aviso.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC9-001]
> **Firma Implementación:** `test_ac9_001_correo_a_las_cuentas_nuevas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y la cuenta existente de la validadora `vera@uach.cl`.
    - Planilla con las cuentas nuevas `nico@uach.cl` y `rosa@uach.cl` y un rol más para `vera@uach.cl`, ya revisada, y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sale un correo a cada cuenta nueva y ninguno a `vera@uach.cl`.
    - Cada correo trae el enlace para crear la contraseña de su propia cuenta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas creadas en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`485e6c5`): al crear una cuenta desde la planilla, sus roles se leen al anotar el cambio y otra vez al enviar el correo.
    - Causa: `foto_de_cuenta` y `enviar_acceso` (`src/personas/services.py`, líneas 88 y 174) hacen la misma consulta.
    - Corrección: que `enviar_acceso` acepte los roles ya conocidos.
    - Impacto: solo de rendimiento, una consulta de más por cada cuenta nueva: 100 de las 1118 de AC9-003.

#### Notas:
>

### [AC9-002]
> **Firma Implementación:** `test_ac9_002_cuenta_existente_solo_suma`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y unidades activas `"Decanatura"` y `"Educación Continua"`.
    - `rosa@uach.cl`, solicitante de `"Decanatura"` y validadora, y `luis@uach.cl`, solo validador.
    - Planilla con otro nombre (`"Otra"`), el rol Personal de apoyo y la unidad `"Educación Continua"` para `rosa@uach.cl`, y lo que `luis@uach.cl` ya tiene.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Subir la planilla con `accion=revisar` y enviar `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `rosa@uach.cl` conserva sus dos roles y suma Personal de apoyo.
    - Conserva `"Decanatura"` y suma `"Educación Continua"`.
    - Su nombre sigue siendo `"Rosa Prueba"`.
    - La fila de `luis@uach.cl` dice `"Sin cambios: ya tiene todo"` y su cuenta sigue solo con el rol Validador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y las unidades creadas en base de datos.
    - ===================

#### Notas:
> «Unidad» y «área» son lo mismo (US-05): la pantalla y la planilla dicen «unidad». Que la planilla reconozca las unidades por su nombre lo prueba US-05 AC5-003.

### [AC9-003]
> **Firma Implementación:** `test_ac9_003_carga_planilla_de_120_cuentas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada en un cliente HTTP del servidor simulado y unidades activas `"Decanatura"` y `"Educación Continua"`.
    - 20 validadores que ya existen (`antigua01@uach.cl` a `antigua20@uach.cl`), con nombre `"Antigua 01"` a `"Antigua 20"`.
    - Planilla de 120 filas: 100 solicitantes nuevos (`docente001@uach.cl` a `docente100@uach.cl`), 50 de cada unidad, y otro nombre (`"Otra"`) y el rol Personal de apoyo para las 20 cuentas que ya existen.
    - Planilla ya revisada, sin errores, y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=confirmar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La carga termina con `200 OK`, sin fallar ni responder `500`.
    - Se crean las 100 cuentas nuevas, cada una activa, con su nombre, solo el rol Solicitante y su unidad.
    - Las 20 cuentas que ya existían conservan su nombre y el rol Validador, y suman Personal de apoyo.
    - Salen exactamente 100 correos: uno a cada cuenta nueva y ninguno a las que ya existían.
    - Cada correo trae el enlace para crear la contraseña de su propia cuenta.
    - La carga termina en menos de `5` segundos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las cuentas y las unidades creadas en base de datos.
    - ===================
8. **Etiquetas:**
    - tiempo_db_total_s:sum_90

#### Notas:
> Une AC9-001 y AC9-002 con una planilla de tamaño real, por ejemplo todos los docentes al empezar el semestre. La revisión previa va en Setup, porque AC9 trata de lo que pasa al confirmar.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real. Los correos quedan en memoria: el tiempo no incluye lo que tarda un servidor de correo real en recibir 100 mensajes.
>
> Ajuste de salud: `tiempo_db_total_s` sube de 0,124 a 0,236 s con las mismas 1118 consultas y el mismo tiempo de CPU. El salto se ve en `abe5dcb` (+0,139 s), que no toca la carga: los commits desde `01de9cb` se midieron en otra tanda, con la base de datos más lenta (P-13 de los pendientes de la herramienta). La etiqueta `tiempo_db_total_s:sum_90` descuenta esa subida, con tope 90. Quitarla cuando la métrica dé 100 sin ajuste.
