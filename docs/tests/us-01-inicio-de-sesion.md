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
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.
7. **Ajustes de gráficos (Parámetros manuales):**
    - duracion_ejecucion: max=0.01595
    - memoria_peak_mb: max=0.1982

#### Notas:
>

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_semantica_accesibilidad_tipos_campo`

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
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.
7. **Ajustes de gráficos (Parámetros manuales):**
    - duracion_setup: obj=0.24519

#### Notas:
> Eleva el contrato de envío a prueba activa de seguridad, verificando en tiempo de ejecución el rechazo por `CsrfViewMiddleware` ante tokens ausentes o manipulados.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_contrato_estructural_envio_formulario`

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
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza que la redirección heredada desde `/login/` no descarte la query string `?next=` al transferir hacia `/solicitante/entrar/`.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_ruta_heredada_y_preservacion_next`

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
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Valida el contrato HTML que permite a HTMX reenfocar el campo de contraseña sin obligar al usuario a reescribir el correo.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_enmascaramiento_por_defecto_contrasena`

1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Realizar una petición `GET` a `/solicitante/entrar/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK`.
    - El `<input id="password" name="password">` se renderiza con `type="password"` por defecto.
    - El campo de contraseña no contiene atributo `value` precargado (o se encuentra vacío).
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Happy Path del criterio AC2: garantiza el enmascaramiento nativo del navegador desde el renderizado inicial del servidor.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_control_visibilidad_cliente_no_enviado`

1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Realizar una petición `GET` a `/solicitante/entrar/` e inspeccionar el contenedor del campo de contraseña y el control `"Ver contraseña"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK`.
    - Existe un contenedor reactivo con estado inicial oculto (`x-data="{ ver: false }"`).
    - El `<input id="password">` enlaza su visibilidad en cliente (`:type="ver ? 'text' : 'password'"`) manteniendo `type="password"` por defecto.
    - Existe un `<input type="checkbox">` asociado a la etiqueta `"Ver contraseña"`, sin atributo `checked` por defecto y sin atributo `name`, garantizando que su estado nunca se envíe al servidor.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica que la opción de mostrar contraseña sea estrictamente del lado del cliente (Alpine.js) y no forme parte del payload HTTP.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_no_exposicion_contrasena_tras_error`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`).
    - Conjunto de contraseñas erróneas de prueba: estándar (`"ClaveErronea#2026"`), con caracteres especiales y acentos (`"Ñandú$%&/()=¿?¡!@<>"`) y extensa (128 caracteres).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Por cada contraseña de prueba (usando parametrización o iteración en subpruebas con cuentas distintas o reiniciando intentos para no alterar el escenario), enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña errónea.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK` sin redirección.
    - El `<input id="password" name="password">` se renderiza con `type="password"` y sin atributo `value` con la clave enviada.
    - Ningún fragmento de la contraseña ingresada (ni cruda ni escapada en HTML) aparece en el cuerpo de la respuesta, en el mensaje de error ni en cabeceras/URL.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Previene fuga de credenciales en el DOM tras intentos fallidos, incluso con entradas con acentos, símbolos o longitudes elevadas.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_proteccion_credenciales_envio_post`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveSegura123"`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar una petición `GET` a `/solicitante/entrar/?username=solicitante@uach.cl&password=ClaveSegura123`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK` mostrando el formulario vacío (no `204` ni redirección al panel).
    - No se crea sesión autenticada (`"_auth_user_id"` no está en `client.session`).
    - La contraseña enviada por query string no se procesa ni se refleja en el HTML renderizado.
    - El formulario HTML no utiliza envío `GET` para autenticar credenciales.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Garantiza que las credenciales no puedan autenticarse ni exponerse a través de parámetros GET en la URL.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

1. **Setup (Precondiciones):**
    - Área académica activa creada (ej. `"Informática"`).
    - Usuario registrado activo (`is_active=True`) con rol `Solicitante`, asociado al área activa (`solicitante@uach.cl`, clave `"ClaveValida123"`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.
    - Realizar `GET` a la URL indicada en la cabecera de redirección (`HX-Redirect`).
3. **Verificación (Resultado Esperado / Oráculo):**
    - El `POST` retorna HTTP `204 No Content` (contrato HTMX de la vista `entrar`) con cabecera `HX-Redirect` igual a `/solicitar/` (`reverse("solicitar")`).
    - Se crea la sesión autenticada para el usuario (`int(client.session["_auth_user_id"]) == usuario.pk`).
    - El `GET` posterior a `/solicitar/` retorna HTTP `200 OK` mostrando el panel principal de reservas del solicitante.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Happy Path del criterio AC3. El inicio de sesión exitoso en este sistema utiliza HTMX respondiendo `204` + `HX-Redirect: /solicitar/`.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

1. **Setup (Precondiciones):**
    - Área académica activa y usuario activo con rol `Solicitante` asociado a dicha área (`solicitante@uach.cl`, clave `"ClaveValida123"`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.
    - Navegar con `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` y `/solicitar/mis-sanciones/`.
    - Enviar `POST` a `/logout/` (`reverse("logout")`).
    - Intentar nuevamente `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Tras el login, todas las vistas protegidas del solicitante (`/solicitar/`, `/solicitar/mis-solicitudes/`, `/solicitar/mis-sanciones/`) responden HTTP `200 OK`.
    - `POST /logout/` retorna redirección (`302`) hacia `/solicitante/entrar/` y elimina `"_auth_user_id"` de `client.session`.
    - Después del cierre de sesión, los accesos `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/` son rechazados con redirección `302` hacia `/solicitante/entrar/`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> En Django 5.2, `LogoutView` exige método `POST` para ejecutar el cierre de sesión.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_normalizacion_correo_al_autenticar`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` y correo `"docente.prueba@uach.cl"`, clave `"ClaveValida123"`.
    - Variantes de entrada del correo: mayúsculas totales (`"DOCENTE.PRUEBA@UACH.CL"`), capitalización mixta (`"Docente.Prueba@Uach.Cl"`) y con espacios laterales (`"  docente.prueba@uach.cl  "` y `"  DOCENTE.PRUEBA@UACH.CL  "`).
2. **Ejecución (Pasos a seguir):**
    - Para cada variante de correo, con cliente sin sesión previa, enviar `POST` a `/solicitante/entrar/` con `username=<variante>` y `password="ClaveValida123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En todas las variantes el servidor responde HTTP `204 No Content` con cabecera `HX-Redirect: /solicitar/`.
    - La sesión queda autenticada con el `pk` de `"docente.prueba@uach.cl"`.
    - El contador `intentos_fallidos` del usuario permanece en `0`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión entre iteraciones (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Evalúa insensibilidad a mayúsculas/minúsculas (`get_by_natural_key`) y tolerancia a espacios accidentales antes o después del correo.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_redireccion_post_login_con_next_valido`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveValida123"`).
    - Ruta protegida destino: `/solicitar/mis-solicitudes/`.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Realizar `GET` a `/solicitar/mis-solicitudes/` sin sesión activa.
    - Seguir la URL de redirección obtenida hacia `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"`, `password="ClaveValida123"` y `next="/solicitar/mis-solicitudes/"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El `GET` inicial a `/solicitar/mis-solicitudes/` responde HTTP `302` redirigiendo a `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.
    - El formulario en `/solicitante/entrar/?next=/solicitar/mis-solicitudes/` contiene `<input type="hidden" name="next" value="/solicitar/mis-solicitudes/">`.
    - El `POST` de login responde HTTP `204 No Content` con `HX-Redirect: /solicitar/mis-solicitudes/`.
    - Al acceder a la URL de `HX-Redirect` con la sesión creada, se responde HTTP `200 OK`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Valida flujos como enlaces de correo de confirmación o acceso directo a vistas internas del solicitante.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_proteccion_contra_redireccion_abierta`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveValida123"`).
    - Lista de valores maliciosos para `next`: `"https://sitio-malicioso.example/phishing"`, `"http://evil.com"`, `"//evil.com/steal"`, `"javascript:alert(1)"`.
2. **Ejecución (Pasos a seguir):**
    - Para cada valor malicioso de `next`, enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next=<valor_malicioso>`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El inicio de sesión se completa con HTTP `204 No Content`.
    - El valor malicioso de `next` es descartado por `url_has_allowed_host_and_scheme`.
    - La cabecera `HX-Redirect` apunta estrictamente al panel por defecto `/solicitar/` y nunca al dominio o esquema externo.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión entre iteraciones (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Prueba de seguridad contra vulnerabilidad Open Redirect (CWE-601).

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_acceso_login_con_sesion_activa`

1. **Setup (Precondiciones):**
    - Usuario A activo con rol `Solicitante` y un área activa (`solicitante@uach.cl`).
    - Usuario B activo únicamente con rol `Validador` (`validador@uach.cl`, sin rol `Solicitante`).
2. **Ejecución (Pasos a seguir):**
    - Escenario 1: Autenticar al Usuario A (`client.force_login(usuario_a)`), realizar `GET` a `/solicitante/entrar/` y luego `GET` a `/` y `/solicitar/`.
    - Escenario 2: Cerrar sesión, autenticar al Usuario B (`client.force_login(usuario_b)`), realizar `GET` a `/solicitante/entrar/` y luego `GET` a `/solicitar/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En Escenario 1 (rol Solicitante activo): `GET /solicitante/entrar/` responde de forma controlada sin error de servidor (HTTP `200` o `302` hacia `/solicitar/`), la sesión del Usuario A permanece íntegra, `GET /` redirige (`302`) a `/solicitar/` y `GET /solicitar/` responde HTTP `200 OK`.
    - En Escenario 2 (rol Validador activo): `GET /solicitante/entrar/` responde HTTP `200 OK` mostrando el formulario (permitiendo cambiar de cuenta) sin elevar privilegios; y `GET /solicitar/` niega el acceso al panel de solicitantes redirigiendo (`302`) a `/solicitante/entrar/`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Considera la arquitectura de puertas separadas por rol definida en `src/oev/urls.py` y `docs/diagramas.md`.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_redireccion_coherente_multiples_roles`

1. **Setup (Precondiciones):**
    - Usuario multi-rol activo (`multirol@uach.cl`, clave `"ClaveValida123"`) con los grupos `Administrador`, `Validador` y `Solicitante` (y un área activa).
    - Segundo usuario multi-rol activo (`val_sol@uach.cl`, clave `"ClaveValida123"`) con los grupos `Validador` y `Solicitante`.
    - Tercer usuario multi-rol activo (`apoyo_sol@uach.cl`, clave `"ClaveValida123"`) con los grupos `Personal de apoyo` y `Solicitante`.
2. **Ejecución (Pasos a seguir):**
    - Autenticar a `multirol@uach.cl` por la puerta `/solicitante/entrar/` mediante `POST` y luego solicitar `GET /`.
    - Repetir el flujo para `val_sol@uach.cl` y `apoyo_sol@uach.cl`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En los tres usuarios, el `POST` a `/solicitante/entrar/` responde HTTP `204` con `HX-Redirect: /solicitar/` (manda la puerta utilizada).
    - Al acceder a `GET /` ya autenticados, se respeta estrictamente la prioridad de roles de `destino_tras_login`:
    - `multirol@uach.cl` (`Administrador` + `Validador` + `Solicitante`) redirige (`302`) a `/configuracion/bloques/`.
    - `val_sol@uach.cl` (`Validador` + `Solicitante`) redirige (`302`) a `/validador/`.
    - `apoyo_sol@uach.cl` (`Personal de apoyo` + `Solicitante`) redirige (`302`) a `/apoyo/`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión entre usuarios (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza la separación entre destino de puerta al autenticarse y prioridad de redirección desde la raíz `/`.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_contrasena_incorrecta_correo_registrado`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta999"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK` (no `204` ni `302`) y no incluye cabecera `HX-Redirect`.
    - El HTML muestra el mensaje de error genérico (`"Correo o contraseña incorrectos."`) sin especificar que el fallo fue la contraseña.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - El campo `intentos_fallidos` del usuario se incrementa de `0` a `1`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Happy Path del escenario de error de autenticación (AC4).

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_sensibilidad_mayusculas_contrasena`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveMixta2026"`).
    - Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"`, `"cLAVEmIXTA2026"`.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y cada variante de contraseña.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Cada intento retorna HTTP `200 OK` sin `HX-Redirect`.
    - Se muestra el mensaje de error genérico (`"Correo o contraseña incorrectos."`).
    - No se crea sesión autenticada en ninguno de los intentos.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Confirma que, a diferencia del correo electrónico, la contraseña es estrictamente sensible a mayúsculas y minúsculas.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

1. **Setup (Precondiciones):**
    - Base de datos sin ningún usuario con correo `"inexistente@uach.cl"`.
    - Usuario registrado existente (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) para probar correo inexistente con clave válida de otro usuario y combinación de ambos incorrectos.
2. **Ejecución (Pasos a seguir):**
    - Caso A: Enviar `POST` a `/solicitante/entrar/` con `username="inexistente@uach.cl"` y `password="ClaveCorrecta123"`.
    - Caso B: Enviar `POST` a `/solicitante/entrar/` con `username="otro.inexistente@uach.cl"` y `password="CualquierClave123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En ambos casos la respuesta es HTTP `200 OK` sin cabecera `HX-Redirect`.
    - En ambos casos se muestra el mensaje genérico `"Correo o contraseña incorrectos."` sin indicar que el correo no existe.
    - No se crea sesión autenticada ni se registran errores de servidor.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Complementa la cobertura de entradas no registradas antes de la comparación de enumeración de usuarios.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_prevencion_enumeracion_usuarios`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`registrado@uach.cl`, clave `"ClaveCorrecta123"`).
    - Correo no registrado (`noexiste@uach.cl`).
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="registrado@uach.cl"` y `password="ClaveErronea"`.
    - Enviar `POST` a `/solicitante/entrar/` con `username="noexiste@uach.cl"` y `password="ClaveErronea"`.
    - Comparar ambos objetos de respuesta (normalizando únicamente el token CSRF y el valor reflejado del campo `username`).
3. **Verificación (Resultado Esperado / Oráculo):**
    - Ambas respuestas tienen exactamente el mismo código de estado HTTP (`200`).
    - Ambas respuestas utilizan la misma plantilla (`personas/_formulario_ingreso.html`) y carecen de cabecera `HX-Redirect`.
    - El texto exacto del mensaje de error (`<p class="error">...</p>`) y la estructura del HTML son idénticos entre ambos casos.
    - Ninguna respuesta contiene indicios de existencia o inexistencia de cuenta.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza la defensa anti-enumeración (CWE-204) a nivel de código de estado, mensaje y estructura DOM.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_envio_campos_vacios_o_incompletos`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Combinaciones incompletas de payload POST:
    - 1. Ambos vacíos (`username=""`, `password=""`).
    - 2. Solo correo (`username="solicitante@uach.cl"`, `password=""`).
    - 3. Solo contraseña (`username=""`, `password="ClaveCorrecta123"`).
    - 4. Solo espacios en blanco (`username="   "`, `password="   "`).
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` para cada combinación omitiendo la validación del navegador (simulando envío directo al servidor).
3. **Verificación (Resultado Esperado / Oráculo):**
    - Todas las peticiones retornan HTTP `200 OK` (nunca HTTP `500` ni `204`).
    - En todos los casos se muestra el mensaje de error genérico sin crear sesión autenticada.
    - Ninguna combinación genera redirección al panel `/solicitar/`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica que la validación del servidor no dependa exclusivamente del atributo HTML `required`.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_envio_correo_formato_invalido`

1. **Setup (Precondiciones):**
    - Lista de correos con formato inválido: `"usuario-sin-arroba"`, `"@uach.cl"`, `"usuario@"`, `"usuario@@uach.cl"`, `"usuario@dominio con espacios.cl"`.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username=<correo_invalido>` y `password="CualquierClave123"` para cada valor.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Ninguna petición produce error de servidor (`status_code != 500`); todas retornan HTTP `200 OK`.
    - Se renderiza el formulario con mensaje de error genérico y sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Valida el rechazo seguro en backend cuando se elude la validación `type="email"` del navegador.

### [AC4-007]
> **Firma Implementación:** `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

1. **Setup (Precondiciones):**
    - Usuario A con rol `Solicitante`, pero desactivado (`is_active=False`, correo `"inactivo@uach.cl"`, clave `"ClaveCorrecta123"`).
    - Usuario B activo (`is_active=True`), pero únicamente con rol `Validador` y sin rol `Solicitante` (`"solo.validador@uach.cl"`, clave `"ClaveCorrecta123"`).
    - Usuario C activo sin ningún rol asignado (`"sin.rol@uach.cl"`, clave `"ClaveCorrecta123"`).
    - Usuario D activo con rol `Solicitante` para obtener el mensaje genérico de referencia con clave errónea.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con credenciales correctas para Usuario A, Usuario B y Usuario C.
    - Enviar `POST` con clave incorrecta para Usuario D como referencia de mensaje.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Los intentos de Usuario A, Usuario B y Usuario C retornan HTTP `200 OK` sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada para ninguno de los tres usuarios.
    - El texto del error mostrado es idéntico al mensaje genérico de referencia (no menciona `"desactivada"`, `"inactiva"`, `"rol"`, `"permisos"` ni `"autorizado"`).
    - Para Usuario B y Usuario C (contraseña correcta pero sin rol de la puerta), `intentos_fallidos` no se incrementa.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Evita que la puerta `/solicitante/entrar/` actúe como oráculo de estado de cuenta o pertenencia de roles.

### [AC4-008]
> **Firma Implementación:** `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Cargas maliciosas de prueba:
    - SQL Injection: `"' OR '1'='1"`, `"solicitante@uach.cl' --"`, `"admin@uach.cl'; DROP TABLE personas_usuario; --"`.
    - XSS: `"<script>alert('xss')</script>@uach.cl"`, `"\"><img src=x onerror=alert(1)>"`.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` probando cada payload en el campo `username` y también en el campo `password`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Todas las respuestas retornan HTTP `200 OK` (nunca HTTP `500` ni `204`).
    - No se autentica ninguna sesión (`"_auth_user_id"` ausente en `client.session`).
    - Ningún payload XSS aparece sin escapar en el HTML de respuesta (no existe `<script>alert('xss')</script>` ni `<img src=x onerror=alert(1)>` sin codificación de entidades HTML).
    - La tabla `personas_usuario` y los usuarios existentes permanecen intactos en la base de datos.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Evalúa sanitización/autoescape en plantillas Django y consultas parametrizadas del ORM frente a inyecciones básicas.

### [AC4-009]
> **Firma Implementación:** `test_ac4_009_reintento_exitoso_tras_intento_fallido`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` y área activa (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`.
    - A continuación, enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El primer intento responde HTTP `200 OK` con mensaje de error genérico y sin crear sesión.
    - El segundo intento responde HTTP `204 No Content` con `HX-Redirect: /solicitar/` y crea sesión autenticada válida.
    - El contador `intentos_fallidos` del usuario en base de datos vuelve a `0`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica recuperación inmediata del flujo de inicio de sesión tras un error aislado.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

1. **Setup (Precondiciones):**
    - Parámetros del sistema cargados con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`, `intentos_fallidos=0`, `bloqueado_hasta=None`).
    - Reloj controlado o referencia temporal `t0 = timezone.now()`.
2. **Ejecución (Pasos a seguir):**
    - Enviar 5 peticiones `POST` consecutivas a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`.
    - Enviar una 6.ª petición `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Los 5 intentos fallidos retornan HTTP `200 OK` con el mensaje genérico.
    - Tras el 5.º fallo, en base de datos `usuario.bloqueado_hasta` no es `None`, `usuario.esta_bloqueado` es `True` y `bloqueado_hasta` corresponde aproximadamente a `t0 + 15 minutos`.
    - El 6.º intento (con contraseña correcta) es rechazado con HTTP `200 OK`, mensaje genérico, sin cabecera `HX-Redirect` y sin crear sesión autenticada.
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar mocks de reloj (si aplica) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Happy Path del criterio AC5: verifica activación exacta en el 5.º fallo consecutivo.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

1. **Setup (Precondiciones):**
    - Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
2. **Ejecución (Pasos a seguir):**
    - Enviar 4 peticiones `POST` consecutivas a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`.
    - Enviar una 5.ª petición `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Tras el 4.º intento fallido, `usuario.intentos_fallidos == 4`, `usuario.bloqueado_hasta is None` y `usuario.esta_bloqueado is False`.
    - El 5.º intento con contraseña correcta responde HTTP `204 No Content` con `HX-Redirect: /solicitar/` y autentica la sesión.
    - Tras el ingreso exitoso, `usuario.intentos_fallidos == 0`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Análisis de valor límite inferior (`intentos_maximos - 1 = 4`).

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con bloqueo temporal activo (`bloqueado_hasta = timezone.now() + timedelta(minutes=10)`).
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK` (nunca `204`, `302` ni `500`).
    - Se muestra el mensaje de error genérico sin cabecera `HX-Redirect`.
    - No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
    - La cuenta continúa bloqueada (`usuario.esta_bloqueado is True`).
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica la efectividad del bloqueo independientemente de cómo se haya activado.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Reloj fijado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - Bloquear la cuenta realizando 5 intentos fallidos en `t0` y registrar los valores `bloqueado_hasta_original` e `intentos_fallidos_original`.
2. **Ejecución (Pasos a seguir):**
    - Avanzar el reloj simulado a `t0 + 5 minutos` (dentro de la ventana de bloqueo).
    - Enviar 3 intentos `POST` adicionales (2 con contraseña incorrecta y 1 con contraseña correcta) a `/solicitante/entrar/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Los 3 intentos durante el bloqueo retornan HTTP `200 OK` con mensaje genérico y sin sesión.
    - Al recargar el usuario desde la base de datos, `usuario.bloqueado_hasta == bloqueado_hasta_original` (el plazo no se extendió).
    - El campo `usuario.intentos_fallidos` permanece igual a `intentos_fallidos_original` (`0`), sin acumular nuevos fallos durante el bloqueo.
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar el patch de `timezone.now` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Previene ataques de denegación de servicio donde un tercero extiende indefinidamente el bloqueo de una cuenta enviando fallos continuos.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
    - Ejecutar 5 intentos fallidos en `t0` para activar el bloqueo hasta `t0 + 15 minutos`.
2. **Ejecución (Pasos a seguir):**
    - Avanzar el reloj simulado a `t0 + 14 minutos y 59 segundos` (1 segundo antes de expirar) y enviar `POST` con credenciales correctas.
    - Avanzar el reloj simulado a `t0 + 15 minutos y 1 segundo` (bloqueo expirado) y enviar `POST` con credenciales correctas.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En `t0 + 14m 59s`: la petición es rechazada con HTTP `200 OK`, mensaje genérico y sin sesión.
    - En `t0 + 15m 01s`: la petición responde HTTP `204 No Content` con `HX-Redirect: /solicitar/` y autentica la sesión.
    - En base de datos, tras el acceso exitoso, `usuario.intentos_fallidos == 0` y `usuario.bloqueado_hasta is None`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar el patch de `timezone.now`, cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Evalúa ambos extremos de la frontera temporal del bloqueo (`minutos_bloqueo - 1s` vs `minutos_bloqueo + 1s`).

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_reinicio_contador_tras_login_exitoso`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
2. **Ejecución (Pasos a seguir):**
    - Enviar 3 intentos fallidos consecutivos a `/solicitante/entrar/`.
    - Enviar 1 intento exitoso con `"ClaveCorrecta123"` y cerrar sesión (`POST /logout/`).
    - Enviar 4 nuevos intentos fallidos consecutivos a `/solicitante/entrar/`.
    - Enviar 1 intento exitoso con `"ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Tras los primeros 3 fallos, `usuario.intentos_fallidos == 3`.
    - Tras el primer login exitoso, `usuario.intentos_fallidos == 0` y `usuario.bloqueado_hasta is None`.
    - Tras los siguientes 4 fallos (acumulando 7 fallos totales no consecutivos), la cuenta NO está bloqueada (`usuario.esta_bloqueado is False`, `usuario.intentos_fallidos == 4`).
    - El último login con clave correcta responde HTTP `204 No Content` con `HX-Redirect: /solicitar/` y reinicia `intentos_fallidos` a `0`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza estrictamente la palabra "consecutivos" del criterio AC5.

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_aislamiento_bloqueo_por_cuenta`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario A activo con rol `Solicitante` (`usuario.a@uach.cl`, clave `"ClaveA123"`).
    - Usuario B activo con rol `Solicitante` (`usuario.b@uach.cl`, clave `"ClaveB123"`).
2. **Ejecución (Pasos a seguir):**
    - Ejecutar 5 intentos fallidos consecutivos contra `usuario.a@uach.cl` en `/solicitante/entrar/`.
    - Con el mismo cliente HTTP, enviar `POST` a `/solicitante/entrar/` con `username="usuario.b@uach.cl"` y `password="ClaveB123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - `usuario.a@uach.cl` queda bloqueado (`usuario_a.esta_bloqueado is True`).
    - `usuario.b@uach.cl` no presenta bloqueo ni intentos fallidos (`usuario_b.esta_bloqueado is False`, `usuario_b.intentos_fallidos == 0`).
    - El login de `usuario.b@uach.cl` responde HTTP `204 No Content` con `HX-Redirect: /solicitar/` y crea sesión autenticada para Usuario B.
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`) y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Asegura que el bloqueo se aplique a nivel de cuenta y no por sesión o cliente compartido.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_persistencia_bloqueo_entre_sesiones`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Dos clientes HTTP independientes (`cliente_navegador_1 = Client()`, `cliente_navegador_2 = Client()`), simulando navegadores y cookies de sesión distintos.
2. **Ejecución (Pasos a seguir):**
    - Desde `cliente_navegador_1`, enviar 5 peticiones `POST` fallidas consecutivas a `/solicitante/entrar/` para `solicitante@uach.cl`.
    - Desde `cliente_navegador_2` (sin cookies ni sesión compartida con el primero), enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La petición desde `cliente_navegador_2` es rechazada con HTTP `200 OK`, mensaje de error genérico y sin cabecera `HX-Redirect`.
    - `cliente_navegador_2` no obtiene sesión autenticada (`"_auth_user_id"` ausente en `cliente_navegador_2.session`).
    - El bloqueo persiste en la base de datos del servidor (`usuario.esta_bloqueado is True`).
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Garantiza que borrar cookies o abrir una ventana de incógnito no permite evadir el bloqueo temporal.

### [AC5-009]
> **Firma Implementación:** `test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Secuencia de 5 variantes del mismo correo para intentos fallidos:
    - 1. `"solicitante@uach.cl"`
    - 2. `"SOLICITANTE@UACH.CL"`
    - 3. `"Solicitante@Uach.Cl"`
    - 4. `"  solicitante@uach.cl  "`
    - 5. `"  SOLICITANTE@uach.cl "`
2. **Ejecución (Pasos a seguir):**
    - Enviar 1 intento fallido a `/solicitante/entrar/` por cada una de las 5 variantes de correo.
    - Luego, enviar intentos con la contraseña correcta `"ClaveCorrecta123"` usando `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"` y `"  solicitante@uach.cl  "`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Cada una de las 5 variantes incrementa el contador del mismo usuario hasta activar el bloqueo en el 5.º intento (`usuario.esta_bloqueado is True`).
    - Todos los intentos posteriores con contraseña correcta (tanto en formato normalizado como con mayúsculas o espacios laterales) son rechazados con HTTP `200 OK`, mensaje genérico y sin crear sesión.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Caso crítico de fiscalización de seguridad: evalúa explícitamente si espacios laterales en `username` permiten eludir la búsqueda de usuario y evadir el conteo de fallos o el chequeo de bloqueo activo.

### [AC5-010]
> **Firma Implementación:** `test_ac5_010_no_filtracion_existencia_multiples_fallos`

1. **Setup (Precondiciones):**
    - Parámetros del sistema por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
    - Usuario registrado activo con rol `Solicitante` (`existente@uach.cl`, clave `"ClaveCorrecta123"`).
    - Correo inexistente (`inexistente@uach.cl`).
2. **Ejecución (Pasos a seguir):**
    - Enviar 6 peticiones `POST` fallidas consecutivas a `/solicitante/entrar/` para `existente@uach.cl` (llegando y superando el umbral de bloqueo) y registrar las respuestas de los intentos 5 y 6.
    - Enviar 6 peticiones `POST` fallidas consecutivas a `/solicitante/entrar/` para `inexistente@uach.cl` y registrar las respuestas de los intentos 5 y 6.
3. **Verificación (Resultado Esperado / Oráculo):**
    - En los intentos 5 y 6, las respuestas para `existente@uach.cl` e `inexistente@uach.cl` devuelven el mismo código HTTP (`200`), el mismo texto de error genérico y la misma estructura HTML (normalizando CSRF y `username`).
    - El sistema no cambia el mensaje a `"Cuenta bloqueada"` ni revela cuántos intentos restan para la cuenta existente.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza la coherencia entre AC4 (anti-enumeración) y AC5 (bloqueo temporal) bajo ataques de fuerza bruta repetidos.

### [AC5-011]
> **Firma Implementación:** `test_ac5_011_respeto_parametros_configurables_seguridad`

1. **Setup (Precondiciones):**
    - Modificar la configuración persistida en `Parametros.cargar()` a valores distintos de los por defecto: `intentos_maximos=3` y `minutos_bloqueo=7`.
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`).
    - Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
2. **Ejecución (Pasos a seguir):**
    - Enviar 3 intentos fallidos consecutivos a `/solicitante/entrar/` en `t0`.
    - Intentar ingresar con contraseña correcta en `t0 + 6 minutos` (aún bloqueado).
    - Intentar ingresar con contraseña correcta en `t0 + 7 minutos y 1 segundo` (bloqueo expirado).
3. **Verificación (Resultado Esperado / Oráculo):**
    - El bloqueo se activa exactamente en el 3.º fallo (no en el 5.º), fijando `bloqueado_hasta = t0 + 7 minutos`.
    - El mensaje de error refleja los parámetros vigentes (`"Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."`).
    - En `t0 + 6m` el acceso con clave correcta es rechazado (`HTTP 200`, sin sesión).
    - En `t0 + 7m 01s` el acceso con clave correcta es aceptado (`HTTP 204`, `HX-Redirect: /solicitar/`).
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar el patch de `timezone.now`, cerrar sesión (`client.logout()`) y reversión transaccional automática de `Parametros` y BD por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica la integración entre US-01 y US-04 (`configuracion.models.Parametros`) sin valores fijos en el código.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_visibilidad_opcion_cambio_contrasena`

1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Realizar una petición `GET` a `/solicitante/entrar/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK`.
    - El HTML contiene un enlace visible para solicitar el cambio de contraseña con texto `"¿Olvidaste tu contraseña?"` y atributo `href="/clave/"` (`reverse("password_reset")`).
    - El acceso a esta opción no exige sesión autenticada previa.
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Happy Path de descubribilidad del flujo de recuperación desde la pantalla de inicio de sesión.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_navegacion_formulario_solicitud_clave`

1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Realizar `GET` a `/clave/` (`reverse("password_reset")`).
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna HTTP `200 OK` sin redirigir al login.
    - La página muestra el título `"Recuperar contraseña"` y un `<form method="post">` con token CSRF.
    - Existe la etiqueta `"Correo electrónico"` asociada al campo de correo (`id="id_email"`, `name="email"`, `type="email"`).
    - Existe un botón de envío con texto `"Enviar enlace"`.
    - Existe un enlace de retorno al inicio de sesión (`href="/solicitante/entrar/"`, texto `"Volver a iniciar sesión"`).
4. **Teardown (Postcondiciones/Limpieza):**
    - Reversión transaccional automática de la base de datos por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Comprueba la estructura completa y navegabilidad de `personas/clave_pedir.html`.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_solicitud_cambio_correo_registrado`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave `"ClaveAntigua123"`).
    - Bandeja de salida de correos de prueba (`django.core.mail.outbox`) vacía.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Seguir la redirección hacia `/clave/enviada/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El `POST` retorna redirección HTTP `302` hacia `/clave/enviada/` (`reverse("password_reset_done")`).
    - La vista de destino responde HTTP `200 OK` con confirmación neutra (`"Revisa tu correo"` / `"Si ese correo tiene una cuenta, le llegó un enlace..."`).
    - Se registra exactamente 1 correo en `mail.outbox` dirigido a `["solicitante@uach.cl"]`.
    - El cuerpo del correo contiene un enlace de restablecimiento válido con formato `/clave/<uidb64>/<token>/`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Limpieza de `mail.outbox` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza además que la plantilla de correo configurada en `src/oev/urls.py` (`personas/clave_correo.txt`) exista y se renderice correctamente sin error `TemplateDoesNotExist`.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_solicitud_cambio_correo_no_registrado`

1. **Setup (Precondiciones):**
    - Base de datos sin ninguna cuenta asociada a `"desconocido@uach.cl"`.
    - Bandeja `mail.outbox` vacía.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/clave/` con `email="desconocido@uach.cl"`.
    - Seguir la redirección hacia `/clave/enviada/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El `POST` retorna exactamente la misma redirección HTTP `302` hacia `/clave/enviada/` que un correo registrado.
    - La página `/clave/enviada/` retorna HTTP `200 OK` con el mismo texto neutro, sin revelar que el correo no existe.
    - `len(mail.outbox) == 0` (no se envía ningún correo).
4. **Teardown (Postcondiciones/Limpieza):**
    - Limpieza de `mail.outbox` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Previene enumeración de usuarios a través del formulario de recuperación de contraseña.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

1. **Setup (Precondiciones):**
    - Entradas inválidas para el campo `email`: `""`, `"   "`, `"no-es-correo"`, `"usuario@"`, `"@uach.cl"`.
    - Bandeja `mail.outbox` vacía.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Enviar `POST` a `/clave/` para cada entrada inválida.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Cada petición responde HTTP `200 OK` permaneciendo en el formulario `/clave/` (sin redirigir a `/clave/enviada/` y sin error HTTP `500`).
    - El formulario en el contexto (`response.context["form"]`) registra errores en el campo `email`.
    - `len(mail.outbox) == 0` (no se emite ningún correo).
4. **Teardown (Postcondiciones/Limpieza):**
    - Limpieza de `mail.outbox` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Verifica validación de formulario en el servidor al omitir controles HTML5 del navegador.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` y área activa (`solicitante@uach.cl`, clave inicial `"ClaveOriginal123"`).
    - Bandeja `mail.outbox` vacía.
    - Cliente HTTP (`client`) sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Solicitar restablecimiento mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
    - Extraer el enlace `/clave/<uidb64>/<token>/` del correo generado en `mail.outbox`.
    - Realizar `GET` al enlace extraído siguiendo la redirección interna de token (`follow=True`) para cargar el formulario de nueva contraseña.
    - Enviar `POST` a la URL del formulario de confirmación con `new_password1="NuevaClaveSegura456"` y `new_password2="NuevaClaveSegura456"`.
    - Intentar iniciar sesión en `/solicitante/entrar/` con la contraseña anterior `"ClaveOriginal123"`.
    - Iniciar sesión en `/solicitante/entrar/` con la contraseña nueva `"NuevaClaveSegura456"`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - El `GET` al enlace de restablecimiento muestra el formulario de nueva contraseña (`validlink` verdadero, campos `new_password1` y `new_password2`).
    - El `POST` de cambio de contraseña redirige (`302`) a `/clave/lista/` (`reverse("password_reset_complete")`), que responde HTTP `200 OK` mostrando `"Listo"` y el enlace para iniciar sesión.
    - El intento de login con `"ClaveOriginal123"` es rechazado (`HTTP 200`, mensaje genérico, sin sesión).
    - El intento de login con `"NuevaClaveSegura456"` es exitoso (`HTTP 204`, `HX-Redirect: /solicitar/`, sesión autenticada creada).
4. **Teardown (Postcondiciones/Limpieza):**
    - Cerrar sesión (`client.logout()`), limpiar `mail.outbox` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Prueba de extremo a extremo (E2E a nivel HTTP) del ciclo completo de recuperación y posterior autenticación.

### [AC6-007]
> **Firma Implementación:** `test_ac6_007_validacion_nueva_clave_e_integridad_enlace`

1. **Setup (Precondiciones):**
    - Usuario registrado activo con rol `Solicitante` (`solicitante@uach.cl`, clave inicial `"ClaveOriginal123"`).
    - `uidb64` válido codificado para el usuario y generación de tokens de prueba (`default_token_generator`).
2. **Ejecución (Pasos a seguir):**
    - Subcaso A (contraseñas no coincidentes): Abrir enlace válido y enviar `POST` con `new_password1="NuevaClaveSegura456"` y `new_password2="OtraClaveDistinta789"`.
    - Subcaso B (enlace inválido / manipulado): Realizar `GET` a `/clave/<uidb64>/token-invalido-manipulado/` y a `/clave/uid-invalido/token-invalido/`.
    - Subcaso C (enlace expirado): Generar un token válido y simular avance del tiempo superior a `settings.PASSWORD_RESET_TIMEOUT` (o `override_settings(PASSWORD_RESET_TIMEOUT=0)`), realizando `GET` al enlace.
    - Subcaso D (reutilización de enlace): Completar un cambio de contraseña con un enlace válido y luego volver a realizar `GET` al mismo enlace original.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Subcaso A: Responde HTTP `200 OK` mostrando error de validación en el formulario; la contraseña en BD sigue siendo `"ClaveOriginal123"`.
    - Subcaso B: Responde HTTP `200 OK` con `validlink` falso, mensaje `"El enlace ya no sirve: se usó o venció. Pide uno nuevo."` y enlace `"Pedir otro enlace"`, sin mostrar los campos de contraseña.
    - Subcaso C: Responde HTTP `200 OK` con `validlink` falso y mensaje de enlace inválido/vencido; no permite cambiar la contraseña.
    - Subcaso D: Al reutilizar el enlace ya consumido, responde HTTP `200 OK` con `validlink` falso y mensaje de enlace ya usado/vencido.
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar overrides de settings o mocks de reloj y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Valida integridad criptográfica, vigencia temporal y propiedad de un solo uso (single-use) del token firmado de Django.

### [AC6-008]
> **Firma Implementación:** `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

1. **Setup (Precondiciones):**
    - Usuario A activo con rol `Solicitante` y bloqueo temporal activo (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`, `bloqueado_hasta = timezone.now() + timedelta(minutes=15)`).
    - Usuario B con rol `Solicitante` pero cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`, `is_active=False`).
    - Bandeja `mail.outbox` vacía.
2. **Ejecución (Pasos a seguir):**
    - Escenario 1 (cuenta bloqueada temporalmente): Enviar `POST` a `/clave/` con `email="bloqueado@uach.cl"`; extraer el enlace del correo enviado y completar el cambio a `"NuevaClaveSegura456"`; intentar ingresar con `"ClaveAntigua123"` y con `"NuevaClaveSegura456"` (tanto durante la vigencia del bloqueo como tras su expiración).
    - Escenario 2 (cuenta desactivada): Limpiar `mail.outbox`, enviar `POST` a `/clave/` con `email="desactivado@uach.cl"` y seguir redirección a `/clave/enviada/`.
3. **Verificación (Resultado Esperado / Oráculo):**
    - Escenario 1 (bloqueada temporalmente):
    - `POST /clave/` redirige (`302`) a `/clave/enviada/` y envía exactamente 1 correo con enlace válido.
    - El restablecimiento se completa sin error de servidor redirigiendo a `/clave/lista/` y actualiza la contraseña en BD (`usuario_a.check_password("NuevaClaveSegura456") is True`).
    - La contraseña anterior (`"ClaveAntigua123"`) queda invalidada y, una vez expirado el bloqueo temporal (o según política de desbloqueo), el inicio de sesión con `"NuevaClaveSegura456"` responde HTTP `204` con `HX-Redirect: /solicitar/`.
    - Escenario 2 (desactivada):
    - `POST /clave/` redirige (`302`) a la misma confirmación neutra `/clave/enviada/` (sin filtrar estado de la cuenta).
    - `len(mail.outbox) == 0` (no se envía correo de recuperación a cuentas desactivadas).
    - La cuenta continúa con `is_active=False` y sin posibilidad de iniciar sesión.
4. **Teardown (Postcondiciones/Limpieza):**
    - Restaurar mocks de reloj (si aplica), cerrar sesión (`client.logout()`), limpiar `mail.outbox` y reversión transaccional automática por `pytest-django`.
5. **Métricas (No aplicables):**
    - Ninguna.
6. **Diagnóstico (Detalle por métrica):**
    - Ninguna.

#### Notas:
> Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente.
