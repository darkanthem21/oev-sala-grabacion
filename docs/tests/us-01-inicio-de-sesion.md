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
- **AC1: Formulario de inicio de sesión:** La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". Los enlaces antiguos de ingreso llevan a este formulario y conservan la página que se pedía (ADR-01-03).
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
  - **[008]:** Ingreso de veinte solicitantes a la vez (garantizar que, cuando muchas personas ingresan juntas, cada una entra a su propia cuenta y llega al panel de reservas, sin errores ni esperas largas)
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
- **AC5: Bloqueo temporal de la cuenta:** El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04).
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
  - **[012]:** Intentos fallidos de ingreso en el mismo instante (impedir que quien prueba claves desde varios equipos a la vez gane intentos extra porque los fallos simultáneos no se cuentan todos)
- **AC6: Solicitud de cambio de contraseña:** Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación.
  - **[001]:** Visibilidad de la opción de cambio de contraseña (confirmar que cualquier usuario sin sesión puede encontrar fácilmente el acceso a la recuperación desde el inicio de sesión)
  - **[002]:** Navegación y estructura del formulario de solicitud (verificar que el flujo de recuperación está accesible y ofrece los controles necesarios para solicitar el restablecimiento y volver atrás)
  - **[003]:** Solicitud de cambio con un correo registrado (confirmar que una cuenta válida recibe el correo con el código de recuperación mientras la interfaz muestra una confirmación neutra)
  - **[004]:** Solicitud de cambio con un correo no registrado (prevenir la enumeración de usuarios entregando la misma confirmación neutra sin emitir correos a direcciones inexistentes)
  - **[005]:** Validación de correo vacío o con formato inválido en la recuperación (asegurar que el servidor rechaza solicitudes mal formadas sin emitir avisos ni fallar)
  - **[006]:** Flujo completo de restablecimiento e inicio de sesión (validar de extremo a extremo que el cambio de clave con el código reemplaza la contraseña anterior y habilita el acceso con la nueva)
  - **[007]:** Validación de la nueva contraseña (garantizar que el cambio con el código exige que la nueva contraseña y su confirmación coincidan, y que si no coinciden la contraseña no cambia)
  - **[008]:** Cambio de contraseña en cuentas con estado especial (asegurar un manejo coherente y seguro del flujo de recuperación para cuentas temporalmente bloqueadas y cuentas desactivadas)
- **AC7: Código de 6 dígitos de un solo uso:** El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado.
  - **[001]:** Cambio de contraseña con un código vigente (confirmar el flujo principal: al pedir el cambio llega por correo un código de 6 dígitos que, ingresado dentro de su vigencia, permite definir la nueva contraseña e ingresar con ella)
  - **[002]:** Formato del código (verificar que cada código emitido tiene exactamente 6 dígitos, sin letras ni espacios, también cuando empieza con cero)
  - **[003]:** Vencimiento a los 10 minutos (asegurar que el código sirve justo antes de cumplir 10 minutos desde su emisión y se rechaza al cumplirlos, sin cambiar la contraseña)
  - **[004]:** Código de un solo uso (impedir que un código ya usado vuelva a cambiar la contraseña)
  - **[005]:** Código nuevo anula el anterior (garantizar que al pedir un segundo código el primero deja de servir y solo el último cambia la contraseña)
  - **[006]:** Código incorrecto o mal formado (asegurar que un código erróneo, vacío, con letras o con menos o más de 6 dígitos se rechaza en el servidor sin cambiar la contraseña)
  - **[007]:** Código ligado a su cuenta (impedir que el código emitido para una cuenta sirva para cambiar la contraseña de otra)
  - **[008]:** Intentos fallidos sobre el código (prevenir que el código se adivine por fuerza bruta durante su vigencia: tras 5 códigos incorrectos seguidos queda anulado)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_visualizar_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
    - Existe un botón de envío (`type="submit"` declarado o por omisión)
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
8. **Etiquetas:**
    - sin_db
    - memoria_peak_mb:sum_90

#### Notas:
> Ajuste de salud: `memoria_peak_mb` sube +10,2 KB en `2205b5c` (#74) por el menú «Cambiar de puerta de ingreso» de la página de ingreso, que es de US-08 AC5. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_contrato_envio_y_proteccion_csrf`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP estándar (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada para inspeccionar el formulario renderizado.
    - ===================
    - Cliente HTTP con validación CSRF estricta activada (`Client(enforce_csrf_checks=True)`)
    - sin sesión autenticada.
    - que ya abrió `/solicitante/entrar/` y tiene la cookie `csrftoken`, para que el token manipulado llegue a compararse.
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
    - Existe un botón de envío (`type="submit"` declarado o por omisión) que habilita el envío con la tecla Enter
    - con texto `"Iniciar sesión"`.
    - ===================
    - El `POST` sin token CSRF es rechazado por el servidor con HTTP `403 Forbidden`.
    - El `POST` con token CSRF inválido/manipulado es rechazado por el servidor con HTTP `403 Forbidden`.
    - En ninguno de los envíos rechazados se registra un ingreso (`usuario.last_login` sigue en `None` al releer el usuario de la base de datos).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP estándar (`client.cookies.clear()`).
    - Limpiar cookies del cliente HTTP con validación CSRF estricta (`cliente_csrf.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> Eleva el contrato de envío a prueba activa de seguridad, verificando en tiempo de ejecución el rechazo por `CsrfViewMiddleware` ante tokens ausentes o manipulados.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_redireccion_login_heredado_con_next`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Ruta heredada de inicio de sesión `/login/`.
    - Ruta de destino interna de prueba `/solicitar/` resuelta dinámicamente.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/login/` sin seguir redirecciones.
    - ===================
    - Realizar una petición `GET` directa a `/solicitante/entrar/?next=/solicitar/`
    - y parsear la estructura HTML del formulario directo.
    - ===================
    - Realizar una petición `GET` a `/login/?next=/solicitar/` siguiendo redirecciones (`follow=True`)
    - y parsear la estructura HTML del formulario redirigido.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `GET /login/` retorna redirección (`301` o `302`)
    - cuya cabecera `Location` apunta a `/solicitante/entrar/`.
    - ===================
    - `GET /solicitante/entrar/?next=/solicitar/` retorna código HTTP `200 OK`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`) en la vista directa.
    - Incluye `<input name="next">` dentro del formulario directo
    - con `type="hidden"` en el formulario directo
    - y `value="/solicitar/"` en el formulario directo.
    - ===================
    - `GET /login/?next=/solicitar/` retorna código HTTP `200 OK` tras seguir redirecciones.
    - Existe una cadena de redirección desde `/login/` hacia `/solicitante/entrar/`.
    - Existe el formulario de ingreso (`<form id="ingreso"...>`) tras la redirección.
    - Incluye `<input name="next">` preservado tras la redirección
    - con `type="hidden"` en el formulario redirigido
    - y `value="/solicitar/"` en el formulario redirigido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> Fiscaliza que la redirección heredada desde `/login/` no descarte la query string `?next=` al transferir hacia `/solicitante/entrar/`.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_conservacion_correo_y_foco_tras_error`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Grupo de rol `Solicitante` disponible en base de datos.
    - Usuario registrado activo (`solicitante@uach.cl`, clave válida `"ClaveSegura123"`)
    - con rol `Solicitante` asignado.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Valida el contrato HTML que permite a HTMX reenfocar el campo de contraseña sin obligar al usuario a reescribir el correo.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_enmascaramiento_por_defecto_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
8. **Etiquetas:**
    - sin_db
    - memoria_peak_mb:sum_90

#### Notas:
> Happy Path del criterio AC2: garantiza el enmascaramiento nativo del navegador desde el renderizado inicial del servidor.
>
> Ajuste de salud: `memoria_peak_mb` sube +10,3 KB en `2205b5c` (#74) por el menú «Cambiar de puerta de ingreso» de la página de ingreso, que es de US-08 AC5. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_control_visibilidad_cliente_no_enviado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
8. **Etiquetas:**
    - sin_db
    - memoria_peak_mb:sum_90

#### Notas:
> Verifica que la opción de mostrar contraseña sea estrictamente del lado del cliente (Alpine.js) y no forme parte del payload HTTP.
>
> Ajuste de salud: `memoria_peak_mb` sube +10,1 KB en `2205b5c` (#74) por el menú «Cambiar de puerta de ingreso» de la página de ingreso, que es de US-08 AC5. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_no_exposicion_contrasena_tras_error`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Contraseñas erróneas de prueba: estándar, con acentos y símbolos, y extensa de 128 caracteres.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Previene fuga de credenciales en el DOM tras intentos fallidos, incluso con entradas con acentos, símbolos o longitudes elevadas. Son tres fallos, por debajo del umbral de bloqueo.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_proteccion_credenciales_envio_post`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
8. **Etiquetas:**
    - sin_db

#### Notas:
> Garantiza que las credenciales no puedan autenticarse ni exponerse a través de parámetros GET en la URL.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `POST` retorna código HTTP `204 No Content`
    - con cabecera `HX-Redirect: /solicitar/`.
    - Se crea la sesión autenticada del usuario (`_auth_user_id`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Happy Path del criterio AC3. El inicio de sesión exitoso en este sistema utiliza HTMX respondiendo `204` + `HX-Redirect: /solicitar/`.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
    - ===================
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - Reloj fijo en un lunes hábil a las 10:00 (`mock.patch` de `timezone.now`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.
    - Navegar con `GET` a la vista protegida `/solicitar/`.
    - ===================
    - Enviar `POST` a `/logout/`.
    - Intentar nuevamente `GET` a `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Tras el login, la vista protegida responde código HTTP `200 OK`.
    - ===================
    - `POST /logout/` retorna redirección `302`
    - hacia `/solicitante/entrar/`
    - y elimina `"_auth_user_id"` de la sesión del cliente.
    - ===================
    - Después del cierre de sesión, el acceso protegido es rechazado con redirección `302`
    - con destino a la puerta `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj (`parche.stop()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> En Django 5.2, `LogoutView` exige método `POST` para ejecutar el cierre de sesión.
>
> Ajuste de salud: El caso abre `/solicitar/` (US-02) para comprobar que la sesión persiste, así que mide también esa página. De los cambios de otras historias en esa página (`29a9106`, `d7a12ff`, `7770bef`, `5f55e1f`, `758fc2d` y `e3aaafc`, +1 consulta cada uno) vienen `consultas_db` +6 y `consultas_lectura` +6; de `7770bef`, `memoria_peak_mb` +92 KB; y de `dc057b4`, `78208b6`, `2865189`, `da01bef` y `7770bef`, `memoria_final_mb` +83 KB netos, que no son de US-01. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_normalizacion_correo_al_autenticar`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Evalúa insensibilidad a mayúsculas/minúsculas (`get_by_natural_key`) y tolerancia a espacios accidentales antes o después del correo. La sesión de cada variante se lee en Ejecución porque se cierra antes de la siguiente; suma una lectura constante por variante.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_redireccion_post_login_con_next_valido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
    - La sesión queda creada con el `pk` del usuario (`_auth_user_id`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================

#### Notas:
> Valida flujos como enlaces de correo de confirmación o acceso directo a vistas internas del solicitante.
>
> Costo explicado: `memoria_final_mb` sube +7,3 KB en `2205b5c` (#74) por el menú de puertas de la página de ingreso (US-08 AC5).

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_proteccion_contra_redireccion_abierta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Prueba de seguridad contra vulnerabilidad Open Redirect (CWE-601). Valores: `https://sitio-malicioso.example/phishing`, `http://evil.com`, `//evil.com/steal` y `javascript:alert(1)`.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_acceso_login_con_sesion_activa`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Área académica activa (`"Informática"`).
    - Usuario A activo con rol `Solicitante` y el área activa (`solicitante@uach.cl`).
    - Usuario B activo solo con rol `Validador` (`validador@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Escenario 1: autenticar al Usuario A (`client.force_login(usuario_a)`)
    - y realizar `GET` a `/solicitante/entrar/`.
    - ===================
    - Escenario 2: cerrar sesión y autenticar al Usuario B (`client.force_login(usuario_b)`)
    - y realizar `GET` a `/solicitante/entrar/` y `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Escenario 1: `GET /solicitante/entrar/` responde de forma controlada (`200` o `302`)
    - y la sesión del Usuario A permanece íntegra.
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

#### Notas:
> Considera la arquitectura de puertas separadas por rol definida en `src/oev/urls.py` y `docs/diagramas.md`. La regla de las puertas frente a los roles está escrita en US-08 AC5 (ADR-G-10): la raíz `/` y el panel de cada rol se prueban allí, y aquí solo la puerta del solicitante. La sesión del Usuario A se lee en Ejecución porque el escenario 2 la cierra; suma una lectura constante.
>
> Depende de ADR-01-05. Con la decisión tomada, el primer punto del escenario 1 exige un solo literal (`200` o `302` hacia `/solicitar/`).
>
> Costo explicado: `memoria_final_mb` sube +5,1 KB en `2205b5c` (#74, menú de puertas) y +2,8 KB en `77d71bb` (#81).

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_redireccion_coherente_multiples_roles`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Fiscaliza la separación entre destino de puerta al autenticarse y prioridad de redirección desde la raíz `/`. La regla está escrita en US-08 AC5 (ADR-G-10).

### [AC3-008]
> **Firma Implementación:** `test_ac3_008_carga_veinte_ingresos_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - Área académica activa (`"Informática"`).
    - 20 usuarios registrados activos (`solicitante01@uach.cl` a `solicitante20@uach.cl`) con rol `Solicitante` asociados al área activa, cada uno con su propia clave (`"ClaveValida01"` a `"ClaveValida20"`).
    - 20 clientes HTTP del servidor simulado, sin sesión autenticada, uno por persona.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar juntas las 20 peticiones `POST` a `/solicitante/entrar/`, cada una con el correo y la clave de su persona.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 20 ingresos retornan código HTTP `204 No Content`; ninguno falla ni responde `500`.
    - Todos llevan la cabecera `HX-Redirect: /solicitar/`.
    - Cada cliente HTTP queda con la sesión de su propia persona (`_auth_user_id`).
    - Cada ingreso termina en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los 20 clientes HTTP.
    - Eliminar los usuarios y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Es el criterio de AC3-001 con muchas personas a la vez, por ejemplo un viernes antes del corte de las 10:00. Cada persona tiene su propia clave para que un cruce entre peticiones no pase inadvertido.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real. Las contraseñas usan el cálculo rápido de las pruebas; el ingreso con el cálculo de producción está en US-09 AC1-007.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_contrasena_incorrecta_correo_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `b7b9a84` hasta hoy (`485e6c5`): cada intento fallido lee `Parametros` dos veces; un ingreso fallido con una cuenta existente hace 5 consultas, y dos son el mismo `SELECT`.
    - Causa: en `src/personas/views.py`, `_con_error` (línea 56) y `_registrar_fallo` (línea 73) llaman cada una a `Parametros.cargar()` en el mismo intento.
    - Corrección: cargar los parámetros una sola vez en `entrar` y pasárselos a las dos funciones; quedan 4 consultas por intento fallido.
    - Impacto: una consulta menos por intento fallido. No cambia el bloqueo, los mensajes ni la respuesta.

#### Notas:
> Happy Path del escenario de error de autenticación (AC4). `MENSAJE_GENERICO` es un literal del módulo de pruebas, no una constante del código bajo prueba.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_sensibilidad_mayusculas_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveMixta2026"`) con rol `Solicitante`.
    - Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"` y `"cLAVEmIXTA2026"`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Confirma que, a diferencia del correo electrónico, la contraseña es estrictamente sensible a mayúsculas y minúsculas.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Complementa la cobertura de entradas no registradas antes de la comparación de enumeración de usuarios.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_prevencion_enumeracion_usuarios`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`registrado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Fiscaliza la defensa anti-enumeración (CWE-204) a nivel de código de estado, mensaje y estructura DOM.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_envio_campos_vacios_o_incompletos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Combinaciones incompletas: ambos vacíos, solo correo, solo contraseña y solo espacios en blanco.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Verifica que la validación del servidor no dependa exclusivamente del atributo HTML `required`.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_envio_correo_formato_invalido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Correos con formato inválido: sin arroba, sin usuario, sin dominio, doble arroba y dominio con espacios.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Valida el rechazo seguro en backend cuando se elude la validación `type="email"` del navegador.

### [AC4-007]
> **Firma Implementación:** `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario A con rol `Solicitante` desactivado (`inactivo@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario B activo solo con rol `Validador` (`solo.validador@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario C activo sin roles (`sin.rol@uach.cl`, clave `"ClaveCorrecta123"`).
    - Usuario D activo con rol `Solicitante` (`referencia@uach.cl`, clave `"ClaveCorrecta123"`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Evita que la puerta `/solicitante/entrar/` actúe como oráculo de estado de cuenta o pertenencia de roles.
>
> Depende de ADR-G-17. El caso no comprueba el contador de fallos del usuario A: la cuenta inactiva suma hoy un intento con la clave correcta, y esa aserción se agrega cuando se decida.

### [AC4-008]
> **Firma Implementación:** `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Cargas maliciosas de SQL Injection y XSS.
    - Cantidad inicial de usuarios registrados en base de datos.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Evalúa sanitización/autoescape en plantillas Django y consultas parametrizadas del ORM frente a inyecciones básicas. Cargas: `' OR '1'='1`, `solicitante@uach.cl' --`, `admin@uach.cl'; DROP TABLE personas_usuario; --`, `<script>alert('xss')</script>@uach.cl` y `"><img src=x onerror=alert(1)>`. Las 5 cargas en la clave son 5 fallos seguidos sobre la cuenta existente y la dejan bloqueada; el caso no lo afirma porque el bloqueo es de AC5, y el mensaje esperado es el mismo con la cuenta bloqueada o sin bloquear. La parte de inyección SQL es un control de regresión: a través del ORM solo puede fallar si cambia el total de usuarios.

### [AC4-009]
> **Firma Implementación:** `test_ac4_009_reintento_exitoso_tras_intento_fallido`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Verifica recuperación inmediata del flujo de inicio de sesión tras un error aislado. La sesión tras el error se lee en Ejecución porque el ingreso siguiente la crea; suma una lectura constante.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Happy Path del criterio AC5: verifica activación exacta en el 5.º fallo consecutivo. El estado del usuario se lee en Ejecución, entre el 5.º fallo y el 6.º intento, para que lo afirmado sea el bloqueo y no lo que deje el intento siguiente; suma una lectura constante.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Análisis de valor límite inferior (`intentos_maximos - 1 = 4`). El estado tras el 4.º fallo se lee en Ejecución porque el ingreso siguiente reinicia el contador; suma una lectura constante.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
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

#### Notas:
> Verifica la efectividad del bloqueo independientemente de cómo se haya activado.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Previene ataques de denegación de servicio donde un tercero extiende indefinidamente el bloqueo de una cuenta enviando fallos continuos.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Evalúa ambos extremos de la frontera temporal del bloqueo (`minutos_bloqueo - 1s` vs `minutos_bloqueo + 1s`). La sesión antes del vencimiento se lee en Ejecución porque el ingreso siguiente la crea; suma una lectura constante.

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_reinicio_contador_tras_login_exitoso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Fiscaliza estrictamente la palabra "consecutivos" del criterio AC5. Los tres estados intermedios del usuario se leen en Ejecución porque cada paso siguiente los cambia; suman tres lecturas constantes.
>
> Costo explicado: `memoria_final_mb` sube +10,8 KB en `2aa7fc9` (#51, US-08), un commit ajeno a US-01. No lleva ajuste porque fuera del CSV solo se reprodujeron +4,9 KB.

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_aislamiento_bloqueo_por_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Asegura que el bloqueo se aplique a nivel de cuenta y no por sesión o cliente compartido.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_persistencia_bloqueo_entre_sesiones`

1. **Setup (Precondiciones):**
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Dos clientes HTTP independientes (`cliente_navegador_1` y `cliente_navegador_2`) con la cadena de middleware ya cargada (`cliente()`), sin cookies compartidas.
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

#### Notas:
> Garantiza que borrar cookies o abrir una ventana de incógnito no permite evadir el bloqueo temporal.

### [AC5-009]
> **Firma Implementación:** `test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
    - Cinco variantes del mismo correo con mayúsculas y espacios laterales.
    - ===================
    - Segundo usuario activo (`bloqueado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`
    - con bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).
    - Cliente HTTP nuevo (`cliente_nuevo`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Enviar un intento fallido por cada una de las 5 variantes del correo.
    - Registrar el estado de bloqueo del usuario.
    - Enviar intentos con `password="ClaveCorrecta123"` usando `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"` y `"  solicitante@uach.cl  "`.
    - ===================
    - Con un cliente HTTP nuevo, enviar `POST` con `username=" bloqueado@uach.cl"` (espacio delante) y la contraseña correcta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las 5 variantes acumulan fallos sobre el mismo usuario hasta bloquear la cuenta.
    - Los intentos con contraseña correcta retornan código HTTP `200 OK` con el mensaje genérico
    - y sin crear sesión autenticada.
    - ===================
    - El intento con espacios sobre la cuenta ya bloqueada retorna código HTTP `200 OK` con el mensaje genérico
    - sin cabecera `HX-Redirect`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Limpiar cookies del cliente HTTP nuevo.
    - Eliminar los dos usuarios de prueba creados en base de datos.
    - ===================

#### Notas:
> Caso crítico de fiscalización de seguridad. Variantes: `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"`, `"Solicitante@Uach.Cl"`, `"  solicitante@uach.cl  "` y `"  SOLICITANTE@uach.cl "`. El segundo usuario prueba el otro lado del mismo defecto: un bloqueo vigente, hecho con el correo exacto, no debe poder saltarse escribiendo el correo con un espacio. El estado del primer usuario se lee en Ejecución porque los ingresos siguientes lo cambian.

### [AC5-010]
> **Firma Implementación:** `test_ac5_010_no_filtracion_existencia_multiples_fallos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Fiscaliza la coherencia entre AC4 (anti-enumeración) y AC5 (bloqueo temporal) bajo ataques de fuerza bruta repetidos.

### [AC5-011]
> **Firma Implementación:** `test_ac5_011_respeto_parametros_configurables_seguridad`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Verifica la integración entre US-01 y US-04 (`configuracion.models.Parametros`) sin valores fijos en el código. El usuario tras el 3.º fallo y la sesión durante el bloqueo se leen en Ejecución porque el paso siguiente los cambia; suman lecturas constantes.

### [AC5-012]
> **Firma Implementación:** `test_ac5_012_concurrencia_fallos_en_el_mismo_instante`

1. **Setup (Precondiciones):**
    - ===================
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - 5 usuarios registrados activos (`cuenta1@uach.cl` a `cuenta5@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`, uno por ronda.
    - 4 clientes HTTP sin sesión, uno por cada equipo que prueba claves.
    - Otros 5 clientes HTTP sin sesión, uno por cada dueño de cuenta.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - En cada ronda, enviar en el mismo instante 4 peticiones `POST` a `/solicitante/entrar/` con `password="ClaveErronea"` para la cuenta de esa ronda.
    - Enviar después el 5.º intento con `password="ClaveErronea"`.
    - Intentar el ingreso del dueño con la contraseña correcta `"ClaveCorrecta123"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 5 intentos fallidos de cada cuenta retornan código HTTP `200 OK`; ninguno falla ni responde `500`.
    - Todos muestran el mensaje genérico.
    - Tras el 5.º fallo ninguna cuenta se abre con la contraseña correcta: la respuesta es `200 OK` sin cabecera `HX-Redirect`
    - y no se crea ninguna sesión autenticada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `b7b9a84` hasta hoy (`485e6c5`): si varios intentos fallidos llegan a la vez, se cuentan como uno. Tras 4 simultáneos y un 5.º, la cuenta no se bloquea y la contraseña correcta entra.
    - Causa: en `src/personas/views.py`, `_registrar_fallo` (líneas 68 a 78) suma 1 al valor que leyó al empezar la petición y lo guarda. Las peticiones simultáneas leen el mismo valor y cada una pisa a la anterior.
    - Corrección: en `_registrar_fallo`, sumar en la base con `Usuario.objects.filter(pk=usuario.pk).update(intentos_fallidos=F("intentos_fallidos") + 1)`, releer el campo con `refresh_from_db` y después comparar con el máximo. Probada en una copia: el contador queda en 4 y el 5.º fallo bloquea. Suma una lectura por intento fallido.
    - Impacto: quien prueba claves en paralelo gana intentos: en tandas de 4, el bloqueo llega a los 20 en vez de a los 5. El bloqueo se debilita, pero sigue llegando.

#### Notas:
> AC5-001 prueba los 5 fallos uno tras otro. Aquí los primeros 4 llegan en el mismo instante: si dos se cuentan como uno, el 5.º no bloquea la cuenta y la contraseña correcta entra. Los cinco fallos siguen siendo consecutivos, porque no hay ningún ingreso correcto entre medio.
>
> Son 5 rondas con una cuenta distinta en cada una, porque en una sola ronda los 4 fallos podrían no coincidir y el caso pasaría por azar. El choque depende del momento exacto: un resultado que cambia entre repeticiones indica el defecto, no un error de la prueba.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_visibilidad_opcion_cambio_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
8. **Etiquetas:**
    - sin_db
    - memoria_peak_mb:sum_90

#### Notas:
> Happy Path de descubribilidad del flujo de recuperación desde la pantalla de inicio de sesión.
>
> Ajuste de salud: `memoria_peak_mb` sube +10,0 KB en `2205b5c` (#74) por el menú «Cambiar de puerta de ingreso» de la página de ingreso, que es de US-08 AC5. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_navegacion_formulario_solicitud_clave`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
    - con texto no vacío (el literal lo fija quien implemente el código de AC7, ADR-G-14).
    - ===================
    - Existe un enlace de retorno con texto `"Volver a iniciar sesión"`
    - que apunta a `/solicitante/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> Comprueba la estructura completa y navegabilidad de `personas/clave_pedir.html`. El botón no declara `type`, así que su valor por defecto es `submit`. Su texto no se fija: el de hoy ("Enviar enlace") corresponde al enlace que ADR-01-01 reemplaza por el código de 6 dígitos.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_solicitud_cambio_correo_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveAntigua123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Seguir la redirección hacia la confirmación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `POST` retorna redirección `302` hacia `/clave/enviada/`.
    - La confirmación responde código HTTP `200 OK` con el título neutro `"Revisa tu correo"`.
    - ===================
    - Se envía exactamente 1 correo, dirigido a `solicitante@uach.cl`.
    - El cuerpo del correo contiene un código de 6 dígitos y ningún enlace `/clave/<uidb64>/<token>/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01).

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_solicitud_cambio_correo_no_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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

#### Notas:
> Previene enumeración de usuarios a través del formulario de recuperación de contraseña.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
8. **Etiquetas:**
    - sin_db

#### Notas:
> Verifica validación de formulario en el servidor al omitir controles HTML5 del navegador. Entradas: `""`, `"   "`, `"no-es-correo"`, `"usuario@"` y `"@uach.cl"`.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - Contraseña cambiada con ese código a `"NuevaClaveSegura456"` en el formulario de cambio con código.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - ===================
    - Intentar iniciar sesión con la contraseña anterior `"ClaveOriginal123"`.
    - Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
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
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). Cierra el ciclo de recuperación: el pedido del código y el cambio con él van en el Setup, porque los miden AC6-003 y AC7-001, y la Ejecución mide solo los dos ingresos.

### [AC6-007]
> **Firma Implementación:** `test_ac6_007_validacion_de_la_nueva_contrasena`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - ===================
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el código con `new_password1="NuevaClaveSegura456"` y `new_password2="OtraClave789"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío se rechaza con un error de validación en `new_password2`.
    - La contraseña original `"ClaveOriginal123"` se conserva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). La vigencia y el uso único que este caso probaba sobre el enlace pasaron a AC7-003 y AC7-004, y el token manipulado a AC7-006 y AC7-007.

### [AC6-008]
> **Firma Implementación:** `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - ===================
    - Usuario A con rol `Solicitante` y bloqueo temporal activo de 15 minutos (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`).
    - Usuario B con rol `Solicitante` y cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`).
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Escenario 1: pedir el código mediante `POST` a `/clave/` con `email="bloqueado@uach.cl"` y extraerlo del correo enviado.
    - Escenario 1: enviar el código con la nueva contraseña `"NuevaClaveSegura456"`.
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
    - y envía exactamente 1 correo con un código de 6 dígitos.
    - Escenario 1: el cambio con el código se acepta
    - y actualiza la contraseña en base de datos.
    - Escenario 1: durante el bloqueo, el ingreso con la contraseña nueva es rechazado con código HTTP `200 OK`.
    - Escenario 1: tras expirar el bloqueo, la contraseña anterior es rechazada con código HTTP `200 OK`
    - y la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
    - ===================
    - Escenario 2: la solicitud redirige (`302`) a la misma confirmación neutra `/clave/enviada/`
    - sin enviar correo con código.
    - Escenario 2: la cuenta sigue desactivada
    - y el ingreso es rechazado con código HTTP `200 OK` sin sesión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente. Al implementarlo, incluir la cuenta bloqueada pedida con el correo escrito con espacios laterales: es la variante que saltaba el bloqueo en el ingreso hasta `0ee34aa` (AC5-009).

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_cambio_de_contrasena_con_codigo_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el código con la nueva contraseña `"NuevaClaveSegura456"` en el formulario de cambio con código.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El cambio con el código se acepta.
    - La contraseña pasa a ser `"NuevaClaveSegura456"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El código reemplaza al enlace (ADR-01-01), así que AC6-003, AC6-006, AC6-007 y AC6-008 ya lo usan. Quien implemente el código escribe en los casos de AC7 los textos literales de aceptación y rechazo (ADR-G-14). El pedido del código y su correo los mide AC6-003, y el ingreso con la contraseña nueva, AC6-006: este caso mide solo el cambio con el código.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_formato_del_codigo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Pedir 100 códigos seguidos mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Extraer el código de cada correo enviado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se envían 100 correos, uno por pedido.
    - Cada código tiene exactamente 6 caracteres y todos son dígitos (`^\d{6}$`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Con 100 códigos es casi seguro (1 − 0,9¹⁰⁰ ≈ 99,997 %) que alguno empiece con cero, que es el caso que falla si el código se genera como número sin rellenar con ceros; con 20 quedaba sin ejercitar en el 12 % de las ejecuciones.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_vencimiento_a_los_diez_minutos`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con el reloj adelantado 10 minutos exactos desde la emisión, enviar ese código con la nueva contraseña `"NuevaClaveSegura456"`.
    - Pedir un código nuevo y extraerlo del correo.
    - Con el reloj adelantado 9 minutos y 59 segundos desde su emisión, enviar ese código con la nueva contraseña `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El código usado al cumplir 10 minutos se rechaza y la contraseña sigue siendo `"ClaveOriginal123"`.
    - El código usado antes de cumplir 10 minutos se acepta y la contraseña pasa a ser `"NuevaClaveSegura456"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El reloj se adelanta con `mock.patch` sobre `django.utils.timezone.now`, como en AC5-005. A los 10 minutos exactos el código ya no sirve (ADR-01-02). Se usan dos códigos porque cada uno sirve una sola vez (AC7-004) y pedir otro anula el anterior (AC7-005).

### [AC7-004]
> **Firma Implementación:** `test_ac7_004_codigo_de_un_solo_uso`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`, extraído del correo y usado una vez para cambiar la contraseña a `"NuevaClaveSegura456"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el mismo código otra vez con la contraseña `"OtraClave789"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío se rechaza y la contraseña sigue siendo `"NuevaClaveSegura456"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El primer uso va en el Setup: que un código vigente se acepte lo mide AC7-001.

### [AC7-005]
> **Firma Implementación:** `test_ac7_005_codigo_nuevo_anula_el_anterior`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Primer código pedido mediante `POST` a `/clave/` y extraído del correo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Pedir un segundo código de la misma forma y extraerlo del nuevo correo.
    - Enviar el primer código con la nueva contraseña `"NuevaClaveSegura456"`.
    - Enviar el segundo código con la nueva contraseña `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El primer código se rechaza sin cambiar la contraseña.
    - El segundo código se acepta y la contraseña pasa a ser `"NuevaClaveSegura456"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos.

### [AC7-006]
> **Firma Implementación:** `test_ac7_006_codigo_incorrecto_o_mal_formado`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar con la nueva contraseña `"NuevaClaveSegura456"` cada código inválido: uno de 6 dígitos distinto del recibido, `""`, `"12a456"`, `"12345"` y `"1234567"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todos los envíos se rechazan sin error interno (código HTTP distinto de `500`).
    - La contraseña sigue siendo `"ClaveOriginal123"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Las variantes se envían eludiendo los controles del navegador.

### [AC7-007]
> **Firma Implementación:** `test_ac7_007_codigo_ligado_a_su_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Segundo usuario registrado activo (`otro@uach.cl`, clave `"ClaveDeOtro123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar ese código indicando la cuenta `otro@uach.cl` con la nueva contraseña `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío se rechaza.
    - Ninguna de las dos contraseñas cambia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar los usuarios de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Si el formulario identifica la cuenta por la sesión del pedido, el caso manipula ese dato en la petición.

### [AC7-008]
> **Firma Implementación:** `test_ac7_008_intentos_fallidos_sobre_el_codigo`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
    - Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
    - Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Código pedido mediante `POST` a `/clave/` con `email="solicitante@uach.cl"` y extraído del correo enviado.
    - 5 códigos de 6 dígitos incorrectos enviados seguidos.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el código correcto con la nueva contraseña `"NuevaClaveSegura456"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El código correcto ya no se acepta: quedó anulado tras los intentos fallidos.
    - La contraseña sigue siendo `"ClaveOriginal123"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión del cliente HTTP (`client.logout()`).
    - Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
    - Eliminar el usuario de prueba creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El umbral es el de AC5 (`intentos_maximos=5`), como fija AC7 (ADR-01-02). Si el formulario del código identifica la cuenta por el correo, la implementación envía parte de los códigos incorrectos con el correo escrito con espacios laterales: el conteo de AC5 no reconocía esa variante hasta `0ee34aa` (AC5-009) y el del código no debe repetirlo. Sin límite, un código de 6 dígitos con 10 minutos de vigencia se puede adivinar probando combinaciones.
