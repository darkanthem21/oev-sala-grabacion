# Documentación de Pruebas: US-01: Inicio de sesión

## Historia de Usuario
> **Como** usuario solicitante registrado,
<br>
> **Quiero** iniciar sesión en la plataforma usando mi correo electrónico y contraseña,
<br>
> **Para** acceder de forma segura a mi cuenta y gestionar mis reservas y solicitudes.

---

**Ruta Implementación:** `src/personas/tests/test_inicio_de_sesion.py`

## Criterios de Aceptación
- **AC1: Formulario de inicio de sesión:** La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión".
  - **[001]:** Visualización, semántica y accesibilidad del formulario (garantizar que la pantalla inicial presenta todos los elementos exigidos por el criterio, correctamente etiquetados y accesibles desde el primer ingreso)
  - **[002]:** Contrato de envío del formulario y protección CSRF activa (asegurar que el formulario puede enviarse de forma estándar y mediante teclado, y que el servidor rechaza envíos falsificados sin protección anti-CSRF)
  - **[003]:** Acceso desde ruta heredada y preservación de destino (garantizar compatibilidad con enlaces antiguos de ingreso sin perder la página a la que el usuario intentaba acceder)
  - **[004]:** Comportamiento visual del formulario tras un error (verificar que tras un fallo el formulario facilita la corrección inmediata sin obligar a reingresar el correo)
- **AC2: Ocultamiento de la contraseña:** El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●).
  - **[001]:** Enmascaramiento por defecto del campo de contraseña (garantizar que la contraseña permanezca oculta desde la carga inicial para protegerla ante observación directa)
  - **[002]:** Control opcional de visibilidad en cliente (asegurar que la opción de mostrar la contraseña inicie desactivada y opere solo localmente sin exponerse en la comunicación con el servidor)
  - **[003]:** No exposición de la contraseña tras un intento fallido (prevenir fugas de credenciales en pantalla o en la respuesta tras un error, incluso ante claves complejas o extensas)
  - **[004]:** Protección de credenciales en tránsito mediante envío POST (impedir que la contraseña pueda autenticarse o quedar expuesta en la dirección URL y en historiales de navegación)
- **AC3: Inicio de sesión exitoso:** Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas.
  - **[001]:** Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (confirmar el flujo principal donde un solicitante válido accede directamente a su espacio de reservas)
  - **[002]:** Creación, persistencia y cierre efectivo de la sesión (garantizar que la autenticación se mantiene en las vistas protegidas y se revoca por completo al cerrar sesión)
  - **[003]:** Normalización del correo electrónico al autenticarse (asegurar que diferencias de mayúsculas o espacios accidentales en el correo no impidan el acceso legítimo)
  - **[004]:** Redirección post-login al destino original solicitado (comprobar que un usuario interceptado en una vista privada regresa automáticamente al recurso que intentaba abrir tras autenticarse)
  - **[005]:** Protección contra redirección abierta (evitar que el parámetro de retorno pueda explotarse para desviar a usuarios autenticados hacia sitios externos maliciosos)
  - **[006]:** Acceso a la puerta de inicio de sesión con una sesión ya activa (verificar un comportamiento seguro y sin elevación de privilegios cuando ya existe una sesión abierta del mismo rol o de otro)
  - **[007]:** Redirección coherente para usuarios con múltiples roles (asegurar que el panel de destino respeta la puerta de entrada utilizada y la jerarquía de roles al entrar por la raíz)
- **AC4: Mensaje de error genérico:** Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico.
  - **[001]:** Contraseña incorrecta con correo registrado (confirmar que ante una clave errónea se rechaza el acceso y se informa el fallo sin revelar cuál campo fue incorrecto)
  - **[002]:** Sensibilidad a mayúsculas y minúsculas en la contraseña (garantizar que la validación de la clave distingue exactamente la capitalización sin filtrar pistas en el error)
  - **[003]:** Correo no registrado y combinación de credenciales incorrectas (verificar que el sistema rechaza cuentas inexistentes con el mismo aviso genérico que ante una clave errónea)
  - **[004]:** Prevención de enumeración de usuarios (asegurar que las respuestas entre cuentas existentes e inexistentes sean indistinguibles para impedir descubrir correos registrados)
  - **[005]:** Envío del formulario con campos vacíos o incompletos (garantizar que la validación en servidor rechaza entradas incompletas de forma segura si se eluden los controles del navegador)
  - **[006]:** Envío con correo electrónico de formato inválido (asegurar que correos mal formados son rechazados de manera controlada en servidor sin provocar fallos internos)
  - **[007]:** Cuenta desactivada o sin rol Solicitante con credenciales correctas (impedir que la pantalla de ingreso revele si una cuenta está inactiva o qué roles posee)
  - **[008]:** Robustez ante entradas maliciosas o caracteres especiales (proteger la autenticación y la vista frente a intentos básicos de inyección de código o consultas)
  - **[009]:** Reintento exitoso tras un intento fallido (verificar que un error aislado no deja la cuenta ni el formulario en un estado inconsistente que impida el acceso posterior)
- **AC5: Bloqueo temporal de la cuenta:** El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad.
  - **[001]:** Bloqueo temporal tras 5 intentos fallidos consecutivos (confirmar el flujo principal de seguridad que activa la restricción al alcanzar el umbral de fallos seguidos)
  - **[002]:** Valor límite inferior de intentos antes del bloqueo (verificar la frontera exacta asegurando que cuatro fallos seguidos aún permiten acceder al quinto intento válido)
  - **[003]:** Rechazo de credenciales correctas durante la vigencia del bloqueo (garantizar que el bloqueo impide efectivamente el ingreso mientras esté activo, incluso con la clave correcta)
  - **[004]:** Inmutabilidad del plazo ante intentos adicionales durante el bloqueo (prevenir ataques de denegación de servicio que busquen extender indefinidamente la sanción con nuevos fallos)
  - **[005]:** Expiración del bloqueo temporal y rehabilitación del acceso (validar la frontera temporal asegurando que el acceso sigue restringido antes del vencimiento y se restablece al cumplirse)
  - **[006]:** Reinicio del contador de intentos fallidos tras un ingreso exitoso (confirmar que el umbral aplica estrictamente a fallos consecutivos y no a errores acumulados en el tiempo)
  - **[007]:** Aislamiento del bloqueo por cuenta (asegurar que bloquear a un usuario no interfiere con el acceso legítimo de otras cuentas)
  - **[008]:** Persistencia del bloqueo en servidor entre sesiones distintas (garantizar que la restricción no puede evadirse borrando cookies o cambiando de navegador)
  - **[009]:** Prevención de evasión del bloqueo mediante variaciones del correo (evitar que diferencias de mayúsculas o espacios permitan eludir el conteo de fallos o el bloqueo vigente)
  - **[010]:** No filtración de existencia de cuentas ante múltiples intentos fallidos (mantener la protección contra enumeración incluso bajo intentos repetidos que superan el umbral de bloqueo)
  - **[011]:** Respeto a parámetros configurables de seguridad (comprobar que la política de bloqueo responde dinámicamente a las reglas configuradas por administración y no a valores fijos)
- **AC6: Solicitud de cambio de contraseña:** Se ofrece la posibilidad de solicitar un cambio de contraseña.
  - **[001]:** Visibilidad de la opción de cambio de contraseña (confirmar que cualquier usuario sin sesión puede encontrar fácilmente el acceso a la recuperación desde el inicio de sesión)
  - **[002]:** Navegación y estructura del formulario de solicitud (verificar que el flujo de recuperación está accesible y ofrece los controles necesarios para solicitar el restablecimiento y volver atrás)
  - **[003]:** Solicitud de cambio con un correo registrado (confirmar que una cuenta válida recibe el correo de recuperación mientras la interfaz muestra una confirmación neutra)
  - **[004]:** Solicitud de cambio con un correo no registrado (prevenir la enumeración de usuarios entregando la misma confirmación neutra sin emitir correos a direcciones inexistentes)
  - **[005]:** Validación de correo vacío o con formato inválido en la recuperación (asegurar que el servidor rechaza solicitudes mal formadas sin emitir avisos ni fallar)
  - **[006]:** Flujo completo de restablecimiento e inicio de sesión (validar de extremo a extremo que el cambio de clave reemplaza la contraseña anterior y habilita el acceso con la nueva)
  - **[007]:** Validación de nueva contraseña e integridad del enlace de recuperación (garantizar que el restablecimiento exige confirmación válida y que el enlace es seguro, temporal y de un solo uso)
  - **[008]:** Cambio de contraseña en cuentas con estado especial (asegurar un manejo coherente y seguro del flujo de recuperación para cuentas temporalmente bloqueadas y cuentas desactivadas)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_visualizar_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/`
    - y parsear la estructura HTML del formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - No muestra ningún mensaje de error de autenticación al cargar la vista por primera vez.
    - ===================
    - Existe el formulario de ingreso (`<form id="ingreso"...>`)
    - ===================
    - Existe un botón de envío `type="submit"`
    - con texto `"Iniciar sesión"`.
    - ===================
    - Existe `<label for="username">`
    - con texto `"Correo electrónico"`
    - vinculado al `<input id="username" name="username">`
    - el cual posee `type="email"`
    - atributo `required` y `autocomplete="username"`.
    - ===================
    - Existe `<label for="password">`
    - con texto `"Contraseña"`
    - vinculado al `<input id="password" name="password">`
    - el cual posee `type="password"`
    - atributo `required` y `autocomplete="current-password"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Sin observaciones.
    - ==============
    - 2) Mejoras para desarrollo:
    - ninguna.
    - ==============
8. **Etiquetas:**
    - sin_db

#### Notas:
>

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_contrato_envio_y_proteccion_csrf`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP estándar (`client`)
    - sin sesión autenticada para inspeccionar el formulario renderizado.
    - ===================
    - Cliente HTTP con validación CSRF estricta activada (`Client(enforce_csrf_checks=True)`)
    - sin sesión autenticada.
    - ===================
    - Grupo de rol `Solicitante` disponible en base de datos.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`)
    - con rol `Solicitante` asignado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/` con `client`
    - y parsear la estructura HTML del formulario.
    - ===================
    - Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"` omitiendo el token CSRF.
    - ===================
    - Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con las mismas credenciales y un `csrfmiddlewaretoken` inválido/manipulado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta `GET` retorna código HTTP `200 OK`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`).
    - El formulario envía por POST/HTMX hacia `/solicitante/entrar/` (`hx-post="/solicitante/entrar/"`).
    - El objetivo HTMX apunta al propio formulario (`hx-target="#ingreso"`).
    - El modo de intercambio HTMX reemplaza el formulario completo (`hx-swap="outerHTML"`).
    - ===================
    - Incluye `<input name="csrfmiddlewaretoken">` dentro del formulario
    - con `type="hidden"`
    - y atributo `value` no vacío.
    - ===================
    - Existe un botón de envío `type="submit"` que habilita el envío con la tecla Enter
    - con texto `"Iniciar sesión"`.
    - ===================
    - El `POST` sin token CSRF es rechazado por el servidor con HTTP `403 Forbidden`.
    - El `POST` con token CSRF inválido/manipulado es rechazado por el servidor con HTTP `403 Forbidden`.
    - En ninguno de los envíos rechazados se crea sesión autenticada (`"_auth_user_id"` ausente en la sesión del cliente).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP estándar (`client.cookies.clear()`).
    - Limpiar cookies del cliente HTTP con validación CSRF estricta (`cliente_csrf.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Sin observaciones.
    - ==============
    - 2) Mejoras para desarrollo:
    - Ninguna.
    - ==============
8. **Etiquetas:**
    - sin_db

#### Notas:
> Eleva el contrato de envío a prueba activa de seguridad, verificando en tiempo de ejecución el rechazo por `CsrfViewMiddleware` ante tokens ausentes o manipulados.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_redireccion_login_heredado_con_next`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Ruta heredada de inicio de sesión `/login/`.
    - Ruta de destino interna de prueba `/solicitar/mis-solicitudes/` resuelta dinámicamente.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/login/` sin seguir redirecciones.
    - ===================
    - Realizar una petición `GET` directa a `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`
    - y parsear la estructura HTML del formulario directo.
    - ===================
    - Realizar una petición `GET` a `/login/?next=/solicitar/mis-solicitudes/` siguiendo redirecciones (`follow=True`)
    - y parsear la estructura HTML del formulario redirigido.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `GET /login/` retorna redirección (`301` o `302`)
    - cuya cabecera `Location` apunta a `/solicitante/entrar/`.
    - ===================
    - `GET /solicitante/entrar/?next=/solicitar/mis-solicitudes/` retorna código HTTP `200 OK`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`) en la vista directa.
    - Incluye `<input name="next">` dentro del formulario directo
    - con `type="hidden"` en el formulario directo
    - y `value="/solicitar/mis-solicitudes/"` en el formulario directo.
    - ===================
    - `GET /login/?next=/solicitar/mis-solicitudes/` retorna código HTTP `200 OK` tras seguir redirecciones.
    - Existe una cadena de redirección desde `/login/` hacia `/solicitante/entrar/`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`) tras la redirección.
    - Incluye `<input name="next">` preservado tras la redirección
    - con `type="hidden"` en el formulario redirigido
    - y `value="/solicitar/mis-solicitudes/"` en el formulario redirigido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Omitido
7. **Observación QA (Comentario):**
    - Aun tengo que ver que hacer con los test que siempre fallaron.
8. **Etiquetas:**
    - sin_passed

#### Notas:
> Fiscaliza que la redirección heredada desde `/login/` no descarte la query string `?next=` al transferir hacia `/solicitante/entrar/`.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_conservacion_correo_y_foco_tras_error`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Grupo de rol `Solicitante` disponible en base de datos.
    - Usuario registrado activo (`solicitante@uach.cl`, clave válida `"ClaveSegura123"`)
    - con rol `Solicitante` asignado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta"`
    - y parsear la estructura HTML del formulario re-renderizado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - y muestra un bloque de error (`<p class="error">`) con texto no vacío.
    - ===================
    - Existe el formulario de ingreso (`<form id="ingreso"...>`).
    - ===================
    - Existe el campo `<input id="username" name="username">` en el formulario
    - conserva el valor ingresado (`value="solicitante@uach.cl"`)
    - y ya no posee el atributo `autofocus`.
    - ===================
    - Existe el campo `<input id="password" name="password">` en el formulario
    - y posee el atributo `autofocus` para trasladar el foco automáticamente tras el error.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Duplicadas 1: Parametros.cargar() se ejecuta dos veces en la misma petición fallida (en _registrar_fallo y en _con_error).
    - ==============
    - 2) Mejoras para desarrollo:
    - cargar Parametros una sola vez en entrar() y pasarlo a _registrar_fallo y _con_error (-1 SELECT por intento fallido).
    - ==============

#### Notas:
> Valida el contrato HTML que permite a HTMX reenfocar el campo de contraseña sin obligar al usuario a reescribir el correo.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_enmascaramiento_por_defecto_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/`
    - y parsear la estructura HTML del formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`).
    - ===================
    - Existe `<label for="password">`
    - vinculado al `<input id="password" name="password">`
    - el cual se renderiza con `type="password"` por defecto
    - y sin atributo `value` precargado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Sin observaciones.
    - ==============
    - 2) Mejoras para desarrollo:
    - Ninguna.
    - ==============
8. **Etiquetas:**
    - sin_db

#### Notas:
> Happy Path del criterio AC2: garantiza el enmascaramiento nativo del navegador desde el renderizado inicial del servidor.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_control_visibilidad_cliente_no_enviado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/`
    - y parsear la estructura HTML del formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`).
    - Existe un contenedor reactivo con estado inicial oculto (`x-data="{ ver: false }"`).
    - ===================
    - El `<input id="password">` enlaza su tipo al estado del cliente (`:type="ver ? 'text' : 'password'"`)
    - manteniendo `type="password"` por defecto.
    - ===================
    - Existe una etiqueta con texto `"Ver contraseña"`
    - que contiene un `<input type="checkbox">`
    - enlazado al estado del cliente (`x-model="ver"`)
    - sin atributo `checked` por defecto
    - y sin atributo `name`, por lo que su estado nunca se envía al servidor.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Sin observaciones.
    - ==============
    - 2) Mejoras para desarrollo:
    - Ninguna.
    - ==============
8. **Etiquetas:**
    - sin_db

#### Notas:
> Verifica que la opción de mostrar contraseña sea estrictamente del lado del cliente (Alpine.js) y no forme parte del payload HTTP.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_no_exposicion_contrasena_tras_error`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Contraseñas erróneas de prueba: estándar, con acentos y símbolos, y extensa de 128 caracteres.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Por cada contraseña de prueba, enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y esa contraseña
    - y parsear la estructura HTML del formulario re-renderizado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - sin cabecera `HX-Redirect`.
    - ===================
    - El `<input id="password" name="password">` se renderiza con `type="password"`
    - y sin atributo `value` con la clave enviada.
    - ===================
    - La contraseña no aparece en el cuerpo de la respuesta, ni cruda ni escapada en HTML.
    - La contraseña no aparece en las cabeceras de la respuesta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Consultas DB 0 (último 24, objetivo 18):
    - +1 SELECT por fallo desde b7b9a84 por la doble lectura de Parametros
    - +2 SAVEPOINT/RELEASE por cada Usuario.save() desde 2aa7fc9
    - La contraseña no se refleja en cuerpo, cabeceras ni value.
    - ==============
    - 2) Mejoras para desarrollo:
    - Cargar Parametros una vez por petición (ver AC1-004).
    - El update atómico de _registrar_fallo propuesto en AC5-001 elimina también los SAVEPOINT/RELEASE de cada fallo.
    - ==============

#### Notas:
> Previene fuga de credenciales en el DOM tras intentos fallidos, incluso con entradas con acentos, símbolos o longitudes elevadas. Son tres fallos, por debajo del umbral de bloqueo.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_proteccion_credenciales_envio_post`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveSegura123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `GET` a `/solicitante/entrar/?username=solicitante@uach.cl&password=ClaveSegura123`
    - y parsear la estructura HTML del formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` mostrando el formulario de ingreso
    - sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - La contraseña enviada por query string no se refleja en el HTML renderizado.
    - ===================
    - El formulario envía las credenciales por POST/HTMX (`hx-post="/solicitante/entrar/"`)
    - y declara `method="post"`, para que sin JavaScript la contraseña no viaje en la URL.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: no figura en el informe (skip -> sin_passed -> excluido); la salud global no refleja el hallazgo. Ejecutado sin la marca falla en una aserción (confirmado): el form id="ingreso" no declara method, así que sin JavaScript (htmx bloqueado o sin cargar) el navegador envía correo y contraseña por GET en la URL, donde quedan en el historial, en los logs del proxy y en la cabecera Referer.
    - 2) Mejoras para desarrollo: en personas/_formulario_ingreso.html agregar method="post" y action="{% url ruta %}". En entrar(), cuando la petición no traiga la cabecera HX-Request, responder 302 al destino en el éxito y renderizar login.html completo en el error (hoy responde 204 con HX-Redirect y solo el fragmento del formulario, que sin htmx no navega ni se ve bien).
8. **Etiquetas:**
    - sin_passed

#### Notas:
> Garantiza que las credenciales no puedan autenticarse ni exponerse a través de parámetros GET en la URL. Hallazgo esperado: `<form id="ingreso">` no declara `method`, así que sin JavaScript el navegador lo enviaría por GET (valor por defecto) con la contraseña en la URL.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.
    - Realizar `GET` a la URL indicada en la cabecera `HX-Redirect`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `POST` retorna código HTTP `204 No Content`
    - con cabecera `HX-Redirect: /solicitar/`.
    - Se crea la sesión autenticada del usuario (`_auth_user_id`).
    - El `GET` posterior a `/solicitar/` retorna código HTTP `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - ==============
    - 1) Salud informe vs. auditoría:
    - Ejecución 0 (0,483 -> 0,505 s; objetivo 0,49)
    - Consultas DB 0 y Lectura 0 (35 y 20 consultas)
    - Mem. 32/27
    - (No miden el login: medido en HEAD, 13 de las 35 consultas son el POST de ingreso y 22 el GET /solicitar/ de US-02, cuyo crecimiento explica las caídas; el POST de ingreso es estable en los demás casos (AC4-001: 0,460-0,464 s). Las variaciones son reales, pero pertenecen a la vista de US-02.
    - ==============
    - 2) Mejoras para desarrollo:
    - Ninguna en US-01.
    - Para coordinar con US-02: el GET /solicitar/ hace 22 consultas y es lo que crece en este caso.
    - ==============

#### Notas:
> Happy Path del criterio AC3. El inicio de sesión exitoso en este sistema utiliza HTMX respondiendo `204` + `HX-Redirect: /solicitar/`.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.
    - Navegar con `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` y `/solicitar/mis-sanciones/`.
    - ===================
    - Enviar `POST` a `/logout/`.
    - Intentar nuevamente `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Tras el login, las tres vistas protegidas del solicitante responden código HTTP `200 OK`.
    - ===================
    - `POST /logout/` retorna redirección `302`
    - hacia `/solicitante/entrar/`
    - y elimina `"_auth_user_id"` de la sesión del cliente.
    - ===================
    - Después del cierre de sesión, los accesos protegidos son rechazados con redirección `302`
    - con destino a la puerta `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (55 vs objetivo 54), Lectura 0 (39 vs 38) y T. DB total 0 (0,025 vs 0,019 s): de las 55 consultas solo 17 son de US-01 (13 del ingreso y 4 del cierre de sesión); 38 son vistas de US-02: /solicitar/ (22), mis-solicitudes (9) y mis-sanciones (7). T. DB total suma tiempos redondeados a 1 ms por consulta, así que sube con la cantidad de consultas. Ejecución ya es 100.
    - 2) Mejoras para desarrollo: ninguna en US-01.

#### Notas:
> En Django 5.2, `LogoutView` exige método `POST` para ejecutar el cierre de sesión.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_normalizacion_correo_al_autenticar`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`docente.prueba@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
    - Variantes del correo: mayúsculas totales, capitalización mixta y espacios laterales.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Por cada variante, enviar `POST` a `/solicitante/entrar/` con `password="ClaveValida123"`
    - registrar el usuario autenticado en la sesión
    - y cerrar sesión antes de la siguiente variante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada variante responde código HTTP `204 No Content`
    - con cabecera `HX-Redirect: /solicitar/`
    - y una sesión autenticada con el `pk` de `docente.prueba@uach.cl`.
    - ===================
    - El contador `intentos_fallidos` del usuario permanece en `0`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (64 -> 72 en 2aa7fc9: +2 SAVEPOINT/RELEASE por cada uno de los 4 ingresos, alrededor del UPDATE de last_login), T. DB total 29 (sigue a la cantidad de consultas) y Mem. 8/8 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Ejecución ya es 100. Auditoría: el ingreso acepta el correo con mayúsculas y espacios porque AuthenticationForm lo normaliza; ese mismo valor no se normaliza al contar fallos (ver AC5-009).
    - 2) Mejoras para desarrollo: ninguna propia; aplicar la normalización de AC5-009 para que el conteo de fallos use el mismo correo que autentica.

#### Notas:
> Evalúa insensibilidad a mayúsculas/minúsculas (`get_by_natural_key`) y tolerancia a espacios accidentales antes o después del correo.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_redireccion_post_login_con_next_valido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` sin sesión activa.
    - Seguir la URL de redirección hacia la puerta de ingreso
    - y parsear la estructura HTML del formulario.
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next="/solicitar/mis-solicitudes/"`.
    - Acceder con `GET` a la URL de la cabecera `HX-Redirect`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `GET` inicial retorna redirección `302`
    - hacia `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.
    - ===================
    - Existe el formulario de ingreso (`<form id="ingreso"...>`)
    - con `<input type="hidden" name="next" value="/solicitar/mis-solicitudes/">`.
    - ===================
    - El `POST` de login responde código HTTP `204 No Content`
    - con cabecera `HX-Redirect: /solicitar/mis-solicitudes/`.
    - El destino responde código HTTP `200 OK` con la sesión creada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (17 -> 22): +2 SAVEPOINT/RELEASE de Usuario.save() en 2aa7fc9 y crecimiento de la vista mis-solicitudes de US-02 (9 de las 22 consultas en HEAD). Mem. 54/82: crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login. Ejecución, Lectura y tiempos de BD ya puntúan 100.
    - 2) Mejoras para desarrollo: ninguna en US-01.

#### Notas:
> Valida flujos como enlaces de correo de confirmación o acceso directo a vistas internas del solicitante.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_proteccion_contra_redireccion_abierta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
    - Valores maliciosos para `next`: URL externa https, URL externa http, URL relativa al protocolo y esquema `javascript:`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Por cada valor malicioso, enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next=<valor_malicioso>`
    - y cerrar sesión antes del siguiente valor.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El inicio de sesión se completa con código HTTP `204 No Content`
    - y la cabecera `HX-Redirect` apunta al panel por defecto `/solicitar/`, descartando el destino externo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (60 -> 68: +2 SAVEPOINT/RELEASE por cada uno de los 4 ingresos), T. DB total 50 (sigue a la cantidad de consultas) y Mem. 0/0 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Duplicadas 12 vienen de repetir el mismo ingreso 4 veces (mismas lecturas de usuario, rol y sesión), no de un N+1. Auditoría: url_has_allowed_host_and_scheme descarta correctamente los destinos externos.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Prueba de seguridad contra vulnerabilidad Open Redirect (CWE-601). Valores: `https://sitio-malicioso.example/phishing`, `http://evil.com`, `//evil.com/steal` y `javascript:alert(1)`.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_acceso_login_con_sesion_activa`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario A activo con rol `Solicitante` y el área activa (`solicitante@uach.cl`).
    - Usuario B activo solo con rol `Validador` (`validador@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Escenario 1: autenticar al Usuario A (`client.force_login(usuario_a)`)
    - y realizar `GET` a `/solicitante/entrar/`, `/` y `/solicitar/`.
    - ===================
    - Escenario 2: cerrar sesión y autenticar al Usuario B (`client.force_login(usuario_b)`)
    - y realizar `GET` a `/solicitante/entrar/` y `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Escenario 1: `GET /solicitante/entrar/` responde de forma controlada (`200` o `302`)
    - y la sesión del Usuario A permanece íntegra.
    - Escenario 1: `GET /` redirige (`302`) a `/solicitar/`.
    - Escenario 1: `GET /solicitar/` responde código HTTP `200 OK`.
    - ===================
    - Escenario 2: `GET /solicitante/entrar/` responde código HTTP `200 OK` mostrando el formulario de ingreso.
    - Escenario 2: `GET /solicitar/` niega el acceso redirigiendo (`302`) a `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 5 (0,061 -> 0,080 s), Consultas DB 0, Lectura 14, T. DB total 0 y Mem. 24/26 no corresponden a la puerta de ingreso: medido en HEAD, de 69 consultas 34 son el inicio de sesión forzado del propio test, 25 son /solicitar/ (US-02), 5 la raíz y 4 el cierre de sesión; los GET a /solicitante/entrar/ hacen 0 consultas.
    - 2) Mejoras para desarrollo: definir con la PO qué debe pasar al abrir /solicitante/entrar/ con una sesión activa (hoy responde 200 y muestra el formulario; la alternativa es redirigir al panel del rol) y comunicarlo al QA para fijarlo en el test.

#### Notas:
> Considera la arquitectura de puertas separadas por rol definida en `src/oev/urls.py` y `docs/diagramas.md`.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_redireccion_coherente_multiples_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario multi-rol activo (`multirol@uach.cl`, clave `"ClaveValida123"`) con roles `Administrador`, `Validador` y `Solicitante`.
    - Usuario multi-rol activo (`val_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Validador` y `Solicitante`.
    - Usuario multi-rol activo (`apoyo_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Personal de apoyo` y `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Autenticar a cada usuario por `/solicitante/entrar/` mediante `POST`
    - solicitar `GET /` con la sesión creada
    - y cerrar sesión antes del siguiente usuario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres ingresos por `/solicitante/entrar/` responden `204` con `HX-Redirect: /solicitar/`.
    - ===================
    - `multirol@uach.cl` es redirigido (`302`) desde `/` a `/configuracion/bloques/`.
    - `val_sol@uach.cl` es redirigido (`302`) desde `/` a `/validador/`.
    - `apoyo_sol@uach.cl` es redirigido (`302`) desde `/` a `/apoyo/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (57 -> 63: +2 SAVEPOINT/RELEASE por cada uno de los 3 ingresos), T. DB total 20 (sigue a la cantidad de consultas) y Mem. 0/1 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Ejecución ya es 100. Auditoría: la puerta decide el destino al entrar y la raíz respeta la prioridad de roles de destino_tras_login().
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Fiscaliza la separación entre destino de puerta al autenticarse y prioridad de redirección desde la raíz `/`.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_contrasena_incorrecta_correo_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta999"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - sin cabecera `HX-Redirect`.
    - Muestra en `<p class="error">` el texto `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."` (`MENSAJE_GENERICO`).
    - ===================
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - El campo `intentos_fallidos` del usuario se incrementa de `0` a `1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (8 -> 10 en 2aa7fc9: SAVEPOINT/RELEASE de Usuario.save(); Lectura 4 y Escritura 2 constantes) y Mem. 0/0 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Ejecución, Verificación y tiempos de BD ya puntúan 100. Duplicadas 1: Parametros leído dos veces en la misma petición.
    - 2) Mejoras para desarrollo: cargar Parametros una vez por petición (ver AC1-004).

#### Notas:
> Happy Path del escenario de error de autenticación (AC4). `MENSAJE_GENERICO` es un literal del módulo de pruebas, no una constante del código bajo prueba.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_sensibilidad_mayusculas_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveMixta2026"`) con rol `Solicitante`.
    - Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"` y `"cLAVEmIXTA2026"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y cada variante de contraseña.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada intento retorna código HTTP `200 OK` sin cabecera `HX-Redirect`.
    - Cada intento muestra el mensaje de error genérico.
    - No se crea sesión autenticada en ninguno de los intentos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (18 -> 24: +2 SAVEPOINT/RELEASE por cada uno de los 3 fallos) y Mem. 5/2 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); el resto en 100. Duplicadas 9: 3 fallos repetidos más la doble lectura de Parametros en cada uno.
    - 2) Mejoras para desarrollo: cargar Parametros una vez por petición (ver AC1-004).

#### Notas:
> Confirma que, a diferencia del correo electrónico, la contraseña es estrictamente sensible a mayúsculas y minúsculas.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Caso A: enviar `POST` a `/solicitante/entrar/` con `username="inexistente@uach.cl"` y `password="ClaveCorrecta123"`.
    - Caso B: enviar `POST` a `/solicitante/entrar/` con `username="otro.inexistente@uach.cl"` y `password="CualquierClave123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos casos retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
    - Ambos casos muestran el mensaje de error genérico, sin indicar que el correo no existe.
    - No se crea sesión autenticada.
    - El contador `intentos_fallidos` del usuario existente permanece en `0`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: solo Mem. 0/0 bajo 100 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Este caso sirve de control: sin Usuario.save() en el flujo, Consultas DB se mantiene en 9 durante 34 commits, lo que confirma que los saltos de los demás casos vienen de Usuario.save() y no de más trabajo del login.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Complementa la cobertura de entradas no registradas antes de la comparación de enumeración de usuarios.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_prevencion_enumeracion_usuarios`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`registrado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="registrado@uach.cl"` y `password="ClaveErronea"`.
    - Enviar `POST` a `/solicitante/entrar/` con `username="noexiste@uach.cl"` y `password="ClaveErronea"`.
    - Normalizar ambas respuestas reemplazando el token CSRF y el valor reflejado del campo `username`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas respuestas tienen el mismo código HTTP `200`.
    - Ambas respuestas usan la plantilla `personas/_formulario_ingreso.html`
    - y carecen de cabecera `HX-Redirect`.
    - ===================
    - El mensaje de error es idéntico en ambas y corresponde al texto genérico.
    - El HTML normalizado de ambas respuestas es idéntico.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (11 -> 13: SAVEPOINT/RELEASE del fallo sobre la cuenta existente) y Mem. 0/2 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Auditoría: cuenta existente e inexistente reciben respuestas idénticas (estado, plantilla, mensaje y HTML).
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Fiscaliza la defensa anti-enumeración (CWE-204) a nivel de código de estado, mensaje y estructura DOM.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_envio_campos_vacios_o_incompletos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Combinaciones incompletas: ambos vacíos, solo correo, solo contraseña y solo espacios en blanco.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con cada combinación, directo al servidor.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición retorna código HTTP `200 OK` (nunca `500` ni `204`).
    - Cada petición muestra el mensaje de error genérico.
    - Ninguna petición genera cabecera `HX-Redirect` hacia el panel.
    - No se crea sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (13 -> 15) por el único Usuario.save() del caso: el envío con un correo existente y la clave vacía se registra como intento fallido. Mem. 0/2: crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login. Ejecución y tiempos de BD ya puntúan 100.
    - 2) Mejoras para desarrollo: decidir con la PO si un envío con la clave vacía debe contar como intento fallido: hoy suma 1 a intentos_fallidos, por lo que se puede bloquear una cuenta sin probar ninguna contraseña. Si no debe contar, registrar el fallo solo cuando el formulario trae ambos campos.

#### Notas:
> Verifica que la validación del servidor no dependa exclusivamente del atributo HTML `required`.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_envio_correo_formato_invalido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Correos con formato inválido: sin arroba, sin usuario, sin dominio, doble arroba y dominio con espacios.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con cada correo inválido y `password="CualquierClave123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición retorna código HTTP `200 OK` sin error de servidor.
    - Cada petición muestra el mensaje de error genérico sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: solo Mem. 0/0 bajo 100 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); Consultas DB constante en 18. Auditoría: el servidor no valida el formato del correo (el campo username de AuthenticationForm es un CharField), así que cada correo mal formado hace 3 SELECT y un hash PBKDF2 completo (unos 0,45 s; 2,26 s para 5 correos).
    - 2) Mejoras para desarrollo: opcional: validar el formato (EmailValidator) antes de autenticar, conservando el mensaje genérico. Ahorra el hash y las consultas en cada petición mal formada y reduce el costo de CPU ante abuso; la diferencia de tiempo solo revela si el formato es válido, no si la cuenta existe.

#### Notas:
> Valida el rechazo seguro en backend cuando se elude la validación `type="email"` del navegador.

### [AC4-007]
> **Firma Implementación:** `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario A con rol `Solicitante` desactivado (`inactivo@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario B activo solo con rol `Validador` (`solo.validador@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario C activo sin roles (`sin.rol@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario D activo con rol `Solicitante` (`referencia@uach.cl`, clave `"ClaveCorrecta123"`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con la clave correcta de los usuarios A, B y C.
    - Enviar `POST` con `password="ClaveIncorrecta"` para el usuario D como referencia del mensaje.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los intentos de A, B y C retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada para ninguno de los tres usuarios.
    - ===================
    - El mensaje de error es idéntico al genérico de referencia.
    - El mensaje no menciona `"desactivada"`, `"inactiva"`, `"rol"`, `"permisos"` ni `"autorizado"`.
    - ===================
    - Para los usuarios B y C, `intentos_fallidos` no se incrementa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Lectura 0 (16 -> 17 en 2aa7fc9) es una señal real: al registrar el fallo de la cuenta desactivada, Usuario.save() ejecuta impedir_quedar_sin_administrador(), que hace SELECT ... FOR UPDATE sobre todos los administradores activos (confirmado capturando las consultas). Así, un POST anónimo contra una cuenta desactivada toma un bloqueo de filas de administradores. Consultas DB 0 suma esto y los SAVEPOINT/RELEASE. Mem. 8/5: crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login.
    - 2) Mejoras para desarrollo: en _registrar_fallo usar Usuario.objects.filter(pk=...).update(...) con F('intentos_fallidos') + 1 en lugar de usuario.save(): evita el FOR UPDATE y los SAVEPOINT/RELEASE y resuelve la carrera descrita en AC5-001. Coordinar además con US-08 que Usuario.save() aplique la regla del último administrador solo cuando cambia is_active.

#### Notas:
> Evita que la puerta `/solicitante/entrar/` actúe como oráculo de estado de cuenta o pertenencia de roles.

### [AC4-008]
> **Firma Implementación:** `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Cargas maliciosas de SQL Injection y XSS.
    - Cantidad inicial de usuarios registrados en base de datos.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` con cada carga en el campo `username` y `password="ClaveCorrecta123"`.
    - Enviar `POST` con `username="solicitante@uach.cl"` y cada carga en el campo `password`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK` (nunca `500` ni `204`).
    - Ningún payload XSS aparece sin escapar en el HTML de respuesta.
    - No se autentica ninguna sesión.
    - La tabla `personas_usuario` y el usuario existente permanecen intactos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 51 (4,50-4,53 s; objetivo 4,51 con tolerancia fija de 0,01 s): es menos del 1 % sobre 10 hashes PBKDF2 y no hay cambio de lógica que lo explique. Consultas DB 0 (43 -> 53: SAVEPOINT/RELEASE de 5 fallos), T. DB total 22 (sigue a la cantidad de consultas) y Mem. 0/3 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Duplicadas 22 vienen de repetir 10 peticiones. Auditoría: el ORM parametrizado y el autoescape de plantillas resisten las cargas probadas.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Evalúa sanitización/autoescape en plantillas Django y consultas parametrizadas del ORM frente a inyecciones básicas. Cargas: `' OR '1'='1`, `solicitante@uach.cl' --`, `admin@uach.cl'; DROP TABLE personas_usuario; --`, `<script>alert('xss')</script>@uach.cl` y `"><img src=x onerror=alert(1)>`.

### [AC4-009]
> **Firma Implementación:** `test_ac4_009_reintento_exitoso_tras_intento_fallido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`
    - y registrar el estado de la sesión tras el error.
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El primer intento responde código HTTP `200 OK`
    - con el mensaje de error genérico
    - y sin crear sesión.
    - ===================
    - El segundo intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
    - y crea la sesión autenticada del usuario.
    - El contador `intentos_fallidos` vuelve a `0`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (27 -> 33: 3 Usuario.save() con SAVEPOINT/RELEASE: el fallo, el reinicio del contador y last_login) y Mem. 0/0 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); el resto en 100.
    - 2) Mejoras para desarrollo: opcional: en el ingreso exitoso tras fallos, reiniciar intentos_fallidos y bloqueado_hasta con un update() en vez de entrante.save(); hoy son dos UPDATE seguidos sobre la misma fila (reinicio y last_login), cada uno con sus SAVEPOINT/RELEASE.

#### Notas:
> Verifica recuperación inmediata del flujo de inicio de sesión tras un error aislado.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar 5 peticiones `POST` consecutivas con `password="ClaveErronea"`.
    - Registrar el estado de bloqueo del usuario tras el 5.º fallo.
    - Enviar una 6.ª petición `POST` con la contraseña correcta `"ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 5 intentos fallidos retornan código HTTP `200 OK` con el mensaje genérico.
    - Tras el 5.º fallo la cuenta queda bloqueada (`esta_bloqueado`)
    - hasta exactamente `t0 + 15 minutos`.
    - ===================
    - El 6.º intento con la contraseña correcta retorna código HTTP `200 OK` con el mensaje genérico
    - sin cabecera `HX-Redirect`
    - y sin crear sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj (`parche.stop()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoria:
    - ==============
    - Consultas DB 0 (29 -> 39: SAVEPOINT/RELEASE de 5 fallos)
    - Mem. 8/5 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login).
    - ==============
    - IMPORTANTE: En la auditoría, 8 POST fallidos simultáneos dejaron intentos_fallidos = 1 y la cuenta sin bloquear.
    - MOTIVO: Entrar() lee el usuario al inicio, calcula el hash (unos 0,45 s) y guarda contador + 1 sobre el valor leído, lo que permite fuerza bruta en paralelo sin bloqueo.
    - ==============
    - 2) Mejoras para desarrollo:
    - en _registrar_fallo incrementar en BD de forma atómica (Usuario.objects.filter(pk=...).update(intentos_fallidos=F('intentos_fallidos') + 1)) y bloquear con un update condicionado (intentos_fallidos__gte=intentos_maximos) o con select_for_update; además, volver a leer el estado de bloqueo después de calcular el hash y antes de login(), porque hoy se decide con el valor leído al inicio de la petición.

#### Notas:
> Happy Path del criterio AC5: verifica activación exacta en el 5.º fallo consecutivo.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar 4 peticiones `POST` consecutivas con `password="ClaveErronea"`.
    - Registrar el estado del usuario tras el 4.º fallo.
    - Enviar una 5.ª petición `POST` con `password="ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Tras el 4.º fallo `intentos_fallidos` es `4`
    - sin `bloqueado_hasta`
    - y la cuenta no está bloqueada.
    - ===================
    - El 5.º intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
    - y crea la sesión autenticada del usuario.
    - Tras el ingreso exitoso `intentos_fallidos` vuelve a `0`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (33 -> 45: SAVEPOINT/RELEASE de 6 Usuario.save(): 4 fallos, reinicio y last_login) y Mem. 3/1 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); Lectura y tiempos ya puntúan 100. Auditoría: 4 fallos no bloquean y el 5.º intento correcto entra.
    - 2) Mejoras para desarrollo: ninguna adicional (aplican las de AC1-004 y AC5-001).

#### Notas:
> Análisis de valor límite inferior (`intentos_maximos - 1 = 4`).

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` (nunca `204`, `302` ni `500`)
    - con el mensaje de error genérico
    - y sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - La cuenta continúa bloqueada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: solo Mem. peak y final 0. Es el mejor control del conjunto: sin Usuario.save() en el flujo, Consultas DB (6) y Ejecución (0,459-0,461 s) son constantes en los 34 commits y aun así la memoria crece un 27 % (0,312 -> 0,396 MB), con saltos en 2865189, 0036d3b, 2aa7fc9 y 72ac1e6, los mismos que en el resto de US-01. La memoria refleja el crecimiento global del proyecto, no el flujo del login.
    - 2) Mejoras para desarrollo: ninguna en US-01.

#### Notas:
> Verifica la efectividad del bloqueo independientemente de cómo se haya activado.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Bloquear la cuenta con 5 intentos fallidos en `t0`.
    - Registrar `bloqueado_hasta` e `intentos_fallidos` originales.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Avanzar el reloj simulado a `t0 + 5 minutos`.
    - Enviar 2 intentos `POST` con `password="ClaveErronea"` y 1 con `password="ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 3 intentos durante el bloqueo retornan código HTTP `200 OK` con el mensaje genérico
    - y sin crear sesión autenticada.
    - `bloqueado_hasta` no se extendió.
    - `intentos_fallidos` permanece igual al original (`0`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj (`parche.stop()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: solo Mem. 4/4 bajo 100 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Durante el bloqueo no hay Usuario.save(), por eso las consultas son constantes. Auditoría: los intentos durante el bloqueo no extienden el plazo ni cambian el contador.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Previene ataques de denegación de servicio donde un tercero extiende indefinidamente el bloqueo de una cuenta enviando fallos continuos.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Bloquear la cuenta con 5 intentos fallidos en `t0`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Avanzar el reloj simulado a `t0 + 14 minutos y 59 segundos`
    - y enviar `POST` con las credenciales correctas antes de expirar el bloqueo.
    - Registrar el estado de la sesión antes de expirar el bloqueo.
    - ===================
    - Avanzar el reloj simulado a `t0 + 15 minutos y 1 segundo`
    - y enviar `POST` con las credenciales correctas tras expirar el bloqueo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - En `t0 + 14m 59s` la petición es rechazada con código HTTP `200 OK` y el mensaje genérico
    - y sin crear sesión.
    - ===================
    - En `t0 + 15m 01s` la petición responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
    - y crea la sesión autenticada.
    - Tras el acceso, `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj (`parche.stop()`).
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (22 -> 26: SAVEPOINT/RELEASE del reinicio y de last_login) y Mem. 0/2 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); el resto en 100. Auditoría: el bloqueo vence en el plazo correcto.
    - 2) Mejoras para desarrollo: opcional, la de AC4-009.

#### Notas:
> Evalúa ambos extremos de la frontera temporal del bloqueo (`minutos_bloqueo - 1s` vs `minutos_bloqueo + 1s`).

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_reinicio_contador_tras_login_exitoso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar 3 intentos fallidos consecutivos
    - y registrar `intentos_fallidos`.
    - ===================
    - Enviar 1 intento exitoso con `"ClaveCorrecta123"`
    - registrar el estado del usuario tras el ingreso
    - y cerrar sesión con `POST /logout/`.
    - ===================
    - Enviar 4 nuevos intentos fallidos consecutivos
    - y registrar el estado del usuario tras los nuevos fallos.
    - Enviar 1 intento exitoso final con `"ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Tras los primeros 3 fallos `intentos_fallidos` es `3`.
    - Tras el primer ingreso exitoso `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
    - Tras los 4 fallos siguientes la cuenta no está bloqueada y `intentos_fallidos` es `4`.
    - ===================
    - El último ingreso responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
    - y reinicia `intentos_fallidos` a `0`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 30 (4,07 -> 4,10 s, menos del 1 % sobre 9 hashes con tolerancia fija de 0,01 s), Consultas DB 0 (66 -> 88: SAVEPOINT/RELEASE de 11 Usuario.save()), T. DB total 0 (0,019 -> 0,035 s, sigue a la cantidad de consultas) y Mem. 0/0 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Duplicadas 37 vienen de repetir 9 POST casi idénticos, no de un N+1. Auditoría: el umbral aplica solo a fallos consecutivos.
    - 2) Mejoras para desarrollo: ninguna adicional (el update atómico de AC5-001 quita los SAVEPOINT/RELEASE de los fallos).

#### Notas:
> Fiscaliza estrictamente la palabra "consecutivos" del criterio AC5.

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_aislamiento_bloqueo_por_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario A activo con rol `Solicitante` (`usuario.a@uach.cl`, clave `"ClaveA123"`).
    - Usuario B activo con rol `Solicitante` (`usuario.b@uach.cl`, clave `"ClaveB123"`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Ejecutar 5 intentos fallidos consecutivos contra `usuario.a@uach.cl`.
    - Con el mismo cliente HTTP, enviar `POST` con `username="usuario.b@uach.cl"` y `password="ClaveB123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `usuario.a@uach.cl` queda bloqueado.
    - `usuario.b@uach.cl` no presenta bloqueo
    - ni intentos fallidos.
    - ===================
    - El login de B responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
    - y crea la sesión autenticada de B.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (36 -> 48: SAVEPOINT/RELEASE de 6 Usuario.save()), T. DB total 0 (sigue a la cantidad de consultas) y Mem. 4/4 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Auditoría: bloquear una cuenta no afecta a otra.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Asegura que el bloqueo se aplique a nivel de cuenta y no por sesión o cliente compartido.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_persistencia_bloqueo_entre_sesiones`

1. **Setup (Precondiciones):**
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Dos clientes HTTP independientes (`cliente_navegador_1` y `cliente_navegador_2`) sin cookies compartidas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Desde `cliente_navegador_1`, enviar 5 peticiones `POST` fallidas consecutivas.
    - Desde `cliente_navegador_2`, enviar `POST` con la contraseña correcta `"ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La petición desde `cliente_navegador_2` es rechazada con código HTTP `200 OK` y el mensaje genérico
    - sin cabecera `HX-Redirect`.
    - `cliente_navegador_2` no obtiene sesión autenticada.
    - El bloqueo persiste en la base de datos del servidor.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies de ambos clientes HTTP.
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (28 -> 38: SAVEPOINT/RELEASE de 5 fallos) y Mem. 0/4 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); el resto en 100. Auditoría: el bloqueo vive en BD y no depende del navegador.
    - 2) Mejoras para desarrollo: ninguna propia; las evasiones reales del bloqueo son por el formato del correo y por concurrencia (AC5-009 y AC5-001).

#### Notas:
> Garantiza que borrar cookies o abrir una ventana de incógnito no permite evadir el bloqueo temporal.

### [AC5-009]
> **Firma Implementación:** `test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Cinco variantes del mismo correo con mayúsculas y espacios laterales.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar un intento fallido por cada una de las 5 variantes del correo.
    - Registrar el estado de bloqueo del usuario.
    - Enviar intentos con `password="ClaveCorrecta123"` usando `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"` y `"  solicitante@uach.cl  "`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las 5 variantes acumulan fallos sobre el mismo usuario hasta bloquear la cuenta.
    - Los intentos con contraseña correcta retornan código HTTP `200 OK` con el mensaje genérico
    - y sin crear sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Crítica
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: no figura en el informe (skip -> sin_passed -> excluido); la salud global 76 y 'Omitidos: 0' ocultan el hallazgo más grave de la historia. Ejecutado sin la marca falla, y en PostgreSQL se confirmó: entrar() busca la cuenta con email__iexact sobre el correo tal como llega, mientras AuthenticationForm (UsernameField) lo recorta y aplica NFKC. Con un espacio antes del correo, 7 fallos dejan intentos_fallidos = 0 (fuerza bruta sin límite), y con la cuenta ya bloqueada, el correo con espacios laterales o con una s de ancho completo (U+FF53) más la clave correcta entra con 204 y sesión: el bloqueo de AC5 se elude por completo.
    - 2) Mejoras para desarrollo: en entrar() normalizar el correo igual que el formulario antes de buscar la cuenta (unicodedata.normalize('NFKC', valor.strip())) y usar ese mismo valor para el conteo de fallos y para el chequeo de bloqueo.
8. **Etiquetas:**
    - sin_passed

#### Notas:
> Caso crítico de fiscalización de seguridad. Variantes: `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"`, `"Solicitante@Uach.Cl"`, `"  solicitante@uach.cl  "` y `"  SOLICITANTE@uach.cl "`. Hallazgo esperado: `entrar` busca la cuenta con `email__iexact` sobre el correo sin recortar, mientras `AuthenticationForm` sí lo recorta; con espacios laterales los fallos no se cuentan y un bloqueo vigente no se revisa.

### [AC5-010]
> **Firma Implementación:** `test_ac5_010_no_filtracion_existencia_multiples_fallos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`existente@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar 6 peticiones `POST` fallidas consecutivas para `existente@uach.cl`.
    - Enviar 6 peticiones `POST` fallidas consecutivas para `inexistente@uach.cl`
    - y normalizar las respuestas de los intentos 5 y 6 de ambos correos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - En los intentos 5 y 6 ambos correos reciben el mismo código HTTP `200`.
    - En los intentos 5 y 6 ambos correos reciben el mensaje genérico.
    - En los intentos 5 y 6 el HTML normalizado es idéntico entre ambos correos.
    - La respuesta no anuncia `"Cuenta bloqueada"` ni los intentos restantes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 38 (5,40-5,43 s, menos del 1 % sobre 12 hashes con tolerancia fija de 0,01 s), Consultas DB 0 (46 -> 56: SAVEPOINT/RELEASE de 5 fallos), T. DB total 19 (sigue a la cantidad de consultas) y Mem. 4/9 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Duplicadas 36 vienen de repetir 12 POST. Auditoría: bajo bloqueo, cuenta existente e inexistente siguen siendo indistinguibles.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Fiscaliza la coherencia entre AC4 (anti-enumeración) y AC5 (bloqueo temporal) bajo ataques de fuerza bruta repetidos.

### [AC5-011]
> **Firma Implementación:** `test_ac5_011_respeto_parametros_configurables_seguridad`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Configurar `Parametros` con `intentos_maximos=3` y `minutos_bloqueo=7`.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar 3 intentos fallidos consecutivos en `t0`
    - y registrar el estado del usuario.
    - ===================
    - Avanzar el reloj simulado a `t0 + 6 minutos` e ingresar con la contraseña correcta.
    - Avanzar el reloj simulado a `t0 + 7 minutos y 1 segundo` e ingresar con la contraseña correcta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloqueo se activa en el 3.º fallo hasta `t0 + 7 minutos`.
    - El mensaje de error refleja los parámetros vigentes (`"Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."`).
    - ===================
    - En `t0 + 6 minutos` el acceso con clave correcta es rechazado con código HTTP `200 OK` y sin sesión.
    - En `t0 + 7 minutos y 1 segundo` el acceso responde `204` con `HX-Redirect: /solicitar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj (`parche.stop()`).
    - Restaurar los parámetros por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 12 (2,26 -> 2,28 s, menos del 1 % sobre 5 hashes con tolerancia fija de 0,01 s), Consultas DB 0 (38 -> 48: SAVEPOINT/RELEASE de 5 Usuario.save()) y Mem. 4/0 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Verificación ya es 100. Auditoría: intentos_maximos y minutos_bloqueo se leen de Parametros en cada petición, sin valores fijos.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Verifica la integración entre US-01 y US-04 (`configuracion.models.Parametros`) sin valores fijos en el código.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_visibilidad_opcion_cambio_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/`
    - y parsear la estructura HTML de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un enlace con texto `"¿Olvidaste tu contraseña?"`
    - que apunta a `/clave/` (`href="/clave/"`).
    - El acceso se ofrece sin sesión autenticada previa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: sin observaciones; 100 en todas las métricas, coherente con lo auditado.
    - 2) Mejoras para desarrollo: ninguna.
8. **Etiquetas:**
    - sin_db

#### Notas:
> Happy Path de descubribilidad del flujo de recuperación desde la pantalla de inicio de sesión.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_navegacion_formulario_solicitud_clave`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Realizar una petición `GET` a `/clave/`
    - y parsear la estructura HTML de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` sin redirigir al login.
    - La página muestra el título `"Recuperar contraseña"`.
    - ===================
    - Existe un formulario con `method="post"`
    - que incluye el token CSRF (`<input name="csrfmiddlewaretoken">`).
    - ===================
    - Existe `<label for="id_email">`
    - con texto `"Correo electrónico"`
    - vinculado al `<input id="id_email" name="email">`
    - el cual posee `type="email"`.
    - ===================
    - Existe un botón de envío
    - con texto `"Enviar enlace"`.
    - ===================
    - Existe un enlace de retorno con texto `"Volver a iniciar sesión"`
    - que apunta a `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: sin observaciones relevantes; 100, con Mem. final 98. El renderizado creció unos 2 ms en la historia (12,0 -> 14,1 ms), igual que otras páginas que extienden base.html.
    - 2) Mejoras para desarrollo: ninguna.
8. **Etiquetas:**
    - sin_db

#### Notas:
> Comprueba la estructura completa y navegabilidad de `personas/clave_pedir.html`. El botón no declara `type`, así que su valor por defecto es `submit`.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_solicitud_cambio_correo_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveAntigua123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Seguir la redirección hacia la confirmación
    - y parsear su estructura HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `POST` retorna redirección `302`
    - hacia `/clave/enviada/`.
    - La confirmación responde código HTTP `200 OK`
    - con el título neutro `"Revisa tu correo"`.
    - ===================
    - Se envía exactamente 1 correo
    - dirigido a `solicitante@uach.cl`
    - cuyo cuerpo contiene un enlace con formato `/clave/<uidb64>/<token>/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: solo Mem. 39/64 bajo 100 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login). Dato útil de las métricas: este caso tarda unos 4 ms más que AC6-004 porque genera el token y envía el correo solo cuando la cuenta existe; es el canal lateral de tiempo conocido de PasswordResetView, que permitiría inferir qué correos están registrados midiendo tiempos de respuesta.
    - 2) Mejoras para desarrollo: enviar el correo de recuperación fuera de la petición (cola o tarea asíncrona) para igualar el tiempo de respuesta entre correos existentes e inexistentes.

#### Notas:
> Fiscaliza además que la plantilla de correo configurada en `src/oev/urls.py` (`personas/clave_correo.txt`) exista y se renderice correctamente sin error `TemplateDoesNotExist`.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_solicitud_cambio_correo_no_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Enviar `POST` a `/clave/` con `email="desconocido@uach.cl"`.
    - Seguir la redirección hacia la confirmación
    - y parsear su estructura HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `POST` retorna la misma redirección `302` hacia `/clave/enviada/`.
    - La confirmación responde código HTTP `200 OK` con el mismo título neutro `"Revisa tu correo"`.
    - No se envía ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: sin observaciones; 100, con Mem. final 98. Ver AC6-003 sobre la diferencia de tiempo con un correo existente.
    - 2) Mejoras para desarrollo: la de AC6-003.

#### Notas:
> Previene enumeración de usuarios a través del formulario de recuperación de contraseña.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Entradas inválidas para `email`: vacía, solo espacios, sin arroba, sin dominio y sin usuario.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Enviar `POST` a `/clave/` por cada entrada inválida.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición responde código HTTP `200 OK` permaneciendo en `/clave/` (sin redirección ni error `500`).
    - El formulario registra errores en el campo `email`.
    - No se envía ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: sin observaciones; 100 en todas las métricas (los ceros del informe anterior eran ruido de medición).
    - 2) Mejoras para desarrollo: ninguna.
8. **Etiquetas:**
    - sin_db

#### Notas:
> Verifica validación de formulario en el servidor al omitir controles HTML5 del navegador. Entradas: `""`, `"   "`, `"no-es-correo"`, `"usuario@"` y `"@uach.cl"`.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Solicitar el restablecimiento mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Extraer el enlace `/clave/<uidb64>/<token>/` del correo enviado.
    - Abrir el enlace siguiendo la redirección interna del token (`follow=True`).
    - Enviar `POST` al formulario con `new_password1` y `new_password2` iguales a `"NuevaClaveSegura456"`.
    - Seguir la redirección hacia la página final.
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Intentar iniciar sesión con la contraseña anterior `"ClaveOriginal123"`.
    - Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El enlace muestra el formulario de nueva contraseña (`validlink` verdadero)
    - con los campos `new_password1` y `new_password2`.
    - El cambio redirige (`302`) a `/clave/lista/`.
    - La página final responde código HTTP `200 OK` con el título `"Listo"`.
    - ===================
    - El ingreso con la contraseña anterior es rechazado con código HTTP `200 OK`
    - y el mensaje genérico.
    - El ingreso con la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`
    - y crea la sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 0 (37 -> 45: 4 Usuario.save() con SAVEPOINT/RELEASE: set_password, fallo con la clave anterior, reinicio y last_login); el resto en 100. Auditoría: la clave nueva reemplaza a la anterior.
    - 2) Mejoras para desarrollo: ninguna (opcional, la de AC4-009).

#### Notas:
> Prueba de extremo a extremo (E2E a nivel HTTP) del ciclo completo de recuperación y posterior autenticación.

### [AC6-007]
> **Firma Implementación:** `test_ac6_007_validacion_nueva_clave_e_integridad_enlace`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - `uidb64` válido codificado para el usuario.
    - Token válido generado con `default_token_generator`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Subcaso A: abrir el enlace válido siguiendo la redirección del token
    - enviar `POST` con contraseñas que no coinciden
    - y registrar si la contraseña original se conserva.
    - ===================
    - Subcaso B: realizar `GET` a un enlace con token manipulado
    - y a un enlace con `uidb64` y token inválidos.
    - ===================
    - Subcaso C: abrir el enlace válido con el reloj del generador de tokens adelantado más allá de `PASSWORD_RESET_TIMEOUT`.
    - ===================
    - Subcaso D: abrir nuevamente el enlace válido
    - completar el cambio con contraseñas coincidentes
    - y reutilizar el mismo enlace original.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Subcaso A: responde código HTTP `200 OK` con error de validación en `new_password2`
    - y la contraseña original se conserva.
    - ===================
    - Subcaso B: ambos enlaces inválidos responden código HTTP `200 OK` con `validlink` falso
    - con el mensaje `"El enlace ya no sirve: se usó o venció. Pide uno nuevo."`
    - con el enlace `"Pedir otro enlace"` hacia `/clave/`
    - y sin campos de contraseña.
    - ===================
    - Subcaso C: el enlace vencido responde código HTTP `200 OK` con `validlink` falso.
    - ===================
    - Subcaso D: el cambio con el enlace válido redirige (`302`) a `/clave/lista/`
    - y al reutilizar el enlace consumido responde código HTTP `200 OK` con `validlink` falso.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Consultas DB 50 (26/30/26/28 en la historia) y Mem. final 64 (crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login); el resto en 100. Auditoría: el enlace exige confirmación, se invalida al manipularlo, vence y es de un solo uso.
    - 2) Mejoras para desarrollo: ninguna.

#### Notas:
> Valida integridad criptográfica, vigencia temporal y propiedad de un solo uso (single-use) del token firmado de Django. El vencimiento se simula adelantando `PasswordResetTokenGenerator._now`, porque `PASSWORD_RESET_TIMEOUT=0` no vence un token generado en el mismo segundo.

### [AC6-008]
> **Firma Implementación:** `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
    - ===================
    - Usuario A con rol `Solicitante` y bloqueo temporal activo de 15 minutos (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`).
    - Usuario B con rol `Solicitante` y cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`).
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - ===================
    - Escenario 1: enviar `POST` a `/clave/` con `email="bloqueado@uach.cl"`
    - y registrar los correos enviados.
    - Escenario 1: abrir el enlace del correo y completar el cambio a `"NuevaClaveSegura456"`.
    - Escenario 1: durante el bloqueo, intentar ingresar con la contraseña nueva.
    - Escenario 1: simular la expiración del bloqueo adelantando el reloj 15 minutos y 1 segundo
    - e intentar ingresar con la contraseña anterior
    - y con la contraseña nueva.
    - Escenario 1: cerrar sesión del cliente HTTP.
    - ===================
    - Escenario 2: vaciar la bandeja y enviar `POST` a `/clave/` con `email="desactivado@uach.cl"`
    - e intentar ingresar con la contraseña de la cuenta desactivada.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Escenario 1: la solicitud redirige (`302`) a `/clave/enviada/`
    - y envía exactamente 1 correo.
    - Escenario 1: el cambio redirige a `/clave/lista/`
    - y actualiza la contraseña en base de datos.
    - Escenario 1: durante el bloqueo, el ingreso con la contraseña nueva es rechazado con código HTTP `200 OK`.
    - Escenario 1: tras expirar el bloqueo, la contraseña anterior es rechazada con código HTTP `200 OK`
    - y la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
    - ===================
    - Escenario 2: la solicitud redirige (`302`) a la misma confirmación neutra `/clave/enviada/`
    - sin enviar correo de recuperación.
    - Escenario 2: la cuenta sigue desactivada
    - y el ingreso es rechazado con código HTTP `200 OK` sin sesión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - 1) Salud informe vs. auditoría: Ejecución 0 (2,33 -> 2,35 s, menos del 1 % sobre 5 hashes con tolerancia fija de 0,01 s) no es una regresión. Lectura 0 (28 -> 29 en 2aa7fc9) es la misma señal real de AC4-007: el fallo de la cuenta desactivada ejecuta SELECT ... FOR UPDATE sobre los administradores; Consultas DB 0 suma además los SAVEPOINT/RELEASE. Mem. final 78: crecimiento global de memoria de US-01 (ver AC5-003), no atribuible al login.
    - 2) Mejoras para desarrollo: la corrección de _registrar_fallo de AC4-007.

#### Notas:
> Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente.
