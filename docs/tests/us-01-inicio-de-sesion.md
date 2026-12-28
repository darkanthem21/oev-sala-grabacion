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
    - Sin hallazgos en el código: el formulario cumple AC1 desde `45106e9` y sus métricas se mantienen estables. No requiere acción.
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
    - Sin hallazgos en el código: el formulario declara el contrato HTMX y el token CSRF, y el servidor rechaza con 403 los POST sin token válido. No requiere acción.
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
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `73fdaab` hasta hoy: `/login/?next=/solicitar/mis-solicitudes/` redirige a `/solicitante/entrar/` sin la query string. El formulario no recibe `next` y, tras ingresar, el usuario cae en `/solicitar/` en vez de la página que había pedido.
    - Causa: en `src/oev/urls.py` la ruta `login/` usa `RedirectView.as_view(pattern_name="login_solicitante", permanent=True)`, y `RedirectView` descarta la query string por defecto (`query_string=False`).
    - Corrección: agregar `query_string=True`, como ya hace la ruta `admin/login/` en el mismo archivo. Sin query string la redirección sigue siendo `/solicitante/entrar/`, así que el caso sin `next` no cambia.
    - Impacto: enlaces antiguos o marcadores con `/login/?next=...` pierden el destino. No abre una redirección abierta, porque `entrar` ya valida `next` con `url_has_allowed_host_and_scheme`.
8. **Etiquetas:**
    - !sin_passed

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
    - Baja
7. **Observación QA (Comentario):**
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (el contador del intento fallido): el test pasó de 8 a 10 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Sin hallazgos en el código: la contraseña se renderiza con `type="password"` y sin `value` desde `283a6c6`. No requiere acción.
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
    - Sin hallazgos en el código: el control «Ver contraseña» vive solo en Alpine (`x-data`/`x-model`, sin `name`) y nunca viaja al servidor. No requiere acción.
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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 3 guardados (un contador por intento fallido): el test pasó de 18 a 24 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Defecto real desde `283a6c6` hasta hoy: `<form id="ingreso">` en `personas/_formulario_ingreso.html` no declara `method`, y el valor por defecto de HTML es GET.
    - Si htmx no llega a ejecutarse (JS bloqueado, política CSP, error al servir el estático o un envío antes de que cargue), el navegador envía el formulario de forma nativa por GET y la contraseña queda en la URL: historial del navegador, logs de acceso de gunicorn o del proxy y cabecera `Referer`.
    - Corrección: agregar `method="post"` al `<form>`. Con htmx activo, `hx-post` sigue mandando, así que el flujo actual no cambia.
    - Opcional: para que el ingreso también funcione sin JS, que `entrar` responda `302` al destino cuando la petición no trae la cabecera `HX-Request`, en vez de `204` con `HX-Redirect`.
8. **Etiquetas:**
    - !sin_passed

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (`last_login` al ingresar): el test pasó de 32 a 34 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (`last_login` al ingresar): el test pasó de 52 a 54 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 4 guardados (`last_login` en cada uno de los 4 ingresos): el test pasó de 64 a 72 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (`last_login` al ingresar): el test pasó de 20 a 22 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 4 guardados (`last_login` en cada uno de los 4 ingresos): el test pasó de 60 a 68 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 2 guardados (`last_login` en cada `force_login`): el test pasó de 64 a 68 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 3 guardados (`last_login` en cada uno de los 3 ingresos): el test pasó de 57 a 63 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (el contador del intento fallido): el test pasó de 8 a 10 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 3 guardados (un contador por variante): el test pasó de 18 a 24 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Sin hallazgos en el código: un correo no registrado recibe el mismo mensaje genérico, no crea sesión y no toca el contador de otras cuentas. No requiere acción.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (el contador de la cuenta registrada): el test pasó de 11 a 13 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (el contador del correo registrado con contraseña vacía): el test pasó de 13 a 15 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Sano
7. **Observación QA (Comentario):**
    - Sin hallazgos en el código: los correos mal formados se rechazan con el mensaje genérico, sin error 500 y con un número de consultas estable desde `b7b9a84`. No requiere acción.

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
    - Baja
7. **Observación QA (Comentario):**
    - Un intento fallido sobre una cuenta desactivada guarda el contador con `Usuario.save()` y, como `is_active` es False, ejecuta `impedir_quedar_sin_administrador`: un `SELECT ... FOR UPDATE` que bloquea las filas de los administradores activos en cada intento, y que cualquiera sin sesión puede provocar (+1 lectura en este test). La misma corrección de `update_fields` lo evita, porque el contador no cambia `is_active`.
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 2 guardados (el contador de la cuenta desactivada y el de la cuenta de referencia): el test pasó de 21 a 26 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (un contador por cada carga enviada en la contraseña): el test pasó de 43 a 53 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 3 guardados (contador del fallo, reinicio del contador y `last_login`): el test pasó de 27 a 33 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (uno por fallo; el 5.º además fija `bloqueado_hasta`): el test pasó de 29 a 39 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.
    - Además (sin prueba que lo cubra todavía): `_registrar_fallo` lee, suma y guarda `intentos_fallidos`. Con peticiones simultáneas se pierden incrementos y se pueden probar más claves que el umbral antes del bloqueo. Usar `Usuario.objects.filter(pk=usuario.pk).update(intentos_fallidos=F("intentos_fallidos") + 1)`, decidir el bloqueo con el valor actualizado y, de paso, no pasar por `Usuario.save()`.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 6 guardados (4 contadores, reinicio del contador y `last_login`): el test pasó de 33 a 45 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Sin hallazgos en el código: con bloqueo vigente se rechaza incluso la contraseña correcta y el bloqueo no cambia. No requiere acción.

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
    - Sin hallazgos en el código: los intentos durante el bloqueo no extienden `bloqueado_hasta`, no tocan el contador y no generan escrituras. No requiere acción.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 2 guardados (reinicio del contador y `last_login`): el test pasó de 22 a 26 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 11 guardados (7 contadores, 2 reinicios y 2 `last_login`): el test pasó de 66 a 88 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 6 guardados (5 contadores de A y `last_login` de B): el test pasó de 36 a 48 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (uno por fallo): el test pasó de 28 a 38 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Defecto de seguridad real desde `283a6c6` hasta hoy: el bloqueo de AC5 se evade agregando espacios antes o después del correo.
    - Causa: `entrar` busca la cuenta con `Usuario.objects.filter(email__iexact=request.POST.get("username", ""))` usando el texto sin recortar, pero `AuthenticationForm` sí recorta (su `UsernameField` es un `CharField` con `strip=True`) y autentica `"  solicitante@uach.cl  "`. Con espacios, `usuario` queda en `None`: el fallo no se cuenta y no se revisa `esta_bloqueado`.
    - Consecuencias: (1) se pueden probar contraseñas sin límite usando el correo con espacios; (2) una cuenta bloqueada entra con la clave correcta y el correo con espacios, y ese ingreso además reinicia `intentos_fallidos` y `bloqueado_hasta`. En este test solo 3 de las 5 variantes suman fallos, por eso la cuenta nunca llega a bloquearse.
    - Corrección: buscar la cuenta con el mismo valor que usa el formulario. Llamar primero a `form.is_valid()` y usar `form.cleaned_data.get("username", "")` (ya recortado y normalizado) en el `filter(email__iexact=...)`. `cleaned_data` conserva el correo aunque la clave sea incorrecta. Así el conteo, la revisión del bloqueo y la autenticación usan siempre el mismo correo, y la clave se sigue revisando antes de responder.
    - Al corregir, el caso AC3-003 (normalización al ingresar con éxito) debe seguir pasando.
8. **Etiquetas:**
    - !sin_passed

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (los 5 primeros fallos; el 6.º ya está bloqueado y no guarda): el test pasó de 46 a 56 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (3 contadores, reinicio del contador y `last_login`): el test pasó de 38 a 48 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Sin hallazgos en el código: el enlace «¿Olvidaste tu contraseña?» lleva a `/clave/` sin sesión. No requiere acción.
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
    - Sin hallazgos en el código: `/clave/` muestra el formulario completo, con CSRF, campo de correo, botón y enlace de regreso. No requiere acción.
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
    - Sano
7. **Observación QA (Comentario):**
    - Sin hallazgos en el código: un correo registrado recibe un único enlace `/clave/<uidb64>/<token>/` y la pantalla es neutra. No requiere acción.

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
    - Sin hallazgos en el código: un correo no registrado recibe la misma confirmación neutra y no se envía nada. No requiere acción.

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
    - Sin hallazgos en el código: el servidor rechaza correos vacíos o mal formados sin enviar correo ni fallar. No requiere acción.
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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 4 guardados (nueva contraseña, contador del intento con la clave antigua, reinicio del contador y `last_login`): el test pasó de 37 a 45 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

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
    - Baja
7. **Observación QA (Comentario):**
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 1 guardado (la nueva contraseña del subcaso D): el test pasó de 26 a 28 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.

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
    - Escenario 1: dentro del plazo del bloqueo, intentar ingresar con la contraseña nueva.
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
    - Escenario 1: el cambio levanta el bloqueo, así que la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
    - Escenario 1: cumplido el plazo, la contraseña anterior es rechazada con código HTTP `200 OK`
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
    - Un intento fallido sobre una cuenta desactivada guarda el contador con `Usuario.save()` y, como `is_active` es False, ejecuta `impedir_quedar_sin_administrador`: un `SELECT ... FOR UPDATE` que bloquea las filas de los administradores activos en cada intento, y que cualquiera sin sesión puede provocar (+1 lectura en este test). La misma corrección de `update_fields` lo evita, porque el contador no cambia `is_active`.
    - Desde `2aa7fc9` (US-08), `Usuario.save()` abre siempre `transaction.atomic()` para revisar que quede un administrador activo, aunque la cuenta no se esté desactivando. Cada guardado suma 2 consultas de transacción (SAVEPOINT/RELEASE en pruebas, BEGIN/COMMIT en producción). Aquí hay 5 guardados (nueva contraseña, contador tras expirar el bloqueo, reinicio, `last_login` y contador de la cuenta desactivada): el test pasó de 50 a 61 consultas sin cambiar lecturas ni escrituras.
    - Corrección (coordinar con US-08): en `Usuario.save()`, abrir la transacción y llamar a `impedir_quedar_sin_administrador` solo si `is_active` es False y el guardado incluye ese campo (`update_fields` ausente o con `"is_active"`). Los guardados del login usan `update_fields` sin `is_active`, así que dejan de pagar ese costo.
    - Cada intento fallido con una cuenta existente lee dos veces la misma fila de `Parametros`, porque `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()`. Corrección: cargar los parámetros una vez en `entrar` y pasarlos como argumento a ambas funciones.

#### Notas:
> Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente.
