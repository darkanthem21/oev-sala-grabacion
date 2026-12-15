# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-01: Inicio de sesión |
| Último commit | 50acfac |
| Criterios de aceptación | 6 |
| Fecha del último commit | 2026-12-14 22:10:32 |
| Tests incluidos | 40 |
| Commits analizados | 55 |
| Referencia de puntuación | Mediana |
| Informe generado | 14-12-2026, 10:48:04 p. m. |

## Historia de usuario

**US-01: Inicio de sesión**

> **Como:** usuario solicitante registrado,
>
> **Quiero:** iniciar sesión en la plataforma usando mi correo electrónico y contraseña,
>
> **Para:** acceder de forma segura a mi cuenta y gestionar mis reservas y solicitudes.

## Criterios de aceptación

| Criterio | Nombre | Descripción | Casos de prueba |
| --- | --- | --- | --- |
| AC1 | Formulario de inicio de sesión | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". | [001] Visualización, semántica y accesibilidad del formulario (garantizar que la pantalla inicial presenta todos los elementos exigidos por el criterio, correctamente etiquetados y accesibles desde el primer ingreso)<br>[002] Contrato de envío del formulario y protección CSRF activa (asegurar que el formulario puede enviarse de forma estándar y mediante teclado, y que el servidor rechaza envíos falsificados sin protección anti-CSRF)<br>[003] Acceso desde ruta heredada y preservación de destino (garantizar compatibilidad con enlaces antiguos de ingreso sin perder la página a la que el usuario intentaba acceder)<br>[004] Comportamiento visual del formulario tras un error (verificar que tras un fallo el formulario facilita la corrección inmediata sin obligar a reingresar el correo) |
| AC2 | Ocultamiento de la contraseña | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). | [001] Enmascaramiento por defecto del campo de contraseña (garantizar que la contraseña permanezca oculta desde la carga inicial para protegerla ante observación directa)<br>[002] Control opcional de visibilidad en cliente (asegurar que la opción de mostrar la contraseña inicie desactivada y opere solo localmente sin exponerse en la comunicación con el servidor)<br>[003] No exposición de la contraseña tras un intento fallido (prevenir fugas de credenciales en pantalla o en la respuesta tras un error, incluso ante claves complejas o extensas)<br>[004] Protección de credenciales en tránsito mediante envío POST (impedir que la contraseña pueda autenticarse o quedar expuesta en la dirección URL y en historiales de navegación) |
| AC3 | Inicio de sesión exitoso | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. | [001] Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (confirmar el flujo principal donde un solicitante válido accede directamente a su espacio de reservas)<br>[002] Creación, persistencia y cierre efectivo de la sesión (garantizar que la autenticación se mantiene en las vistas protegidas y se revoca por completo al cerrar sesión)<br>[003] Normalización del correo electrónico al autenticarse (asegurar que diferencias de mayúsculas o espacios accidentales en el correo no impidan el acceso legítimo)<br>[004] Redirección post-login al destino original solicitado (comprobar que un usuario interceptado en una vista privada regresa automáticamente al recurso que intentaba abrir tras autenticarse)<br>[005] Protección contra redirección abierta (evitar que el parámetro de retorno pueda explotarse para desviar a usuarios autenticados hacia sitios externos maliciosos)<br>[006] Acceso a la puerta de inicio de sesión con una sesión ya activa (verificar un comportamiento seguro y sin elevación de privilegios cuando ya existe una sesión abierta del mismo rol o de otro)<br>[007] Redirección coherente para usuarios con múltiples roles (asegurar que el panel de destino respeta la puerta de entrada utilizada y la jerarquía de roles al entrar por la raíz) |
| AC4 | Mensaje de error genérico | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. | [001] Contraseña incorrecta con correo registrado (confirmar que ante una clave errónea se rechaza el acceso y se informa el fallo sin revelar cuál campo fue incorrecto)<br>[002] Sensibilidad a mayúsculas y minúsculas en la contraseña (garantizar que la validación de la clave distingue exactamente la capitalización sin filtrar pistas en el error)<br>[003] Correo no registrado y combinación de credenciales incorrectas (verificar que el sistema rechaza cuentas inexistentes con el mismo aviso genérico que ante una clave errónea)<br>[004] Prevención de enumeración de usuarios (asegurar que las respuestas entre cuentas existentes e inexistentes sean indistinguibles para impedir descubrir correos registrados)<br>[005] Envío del formulario con campos vacíos o incompletos (garantizar que la validación en servidor rechaza entradas incompletas de forma segura si se eluden los controles del navegador)<br>[006] Envío con correo electrónico de formato inválido (asegurar que correos mal formados son rechazados de manera controlada en servidor sin provocar fallos internos)<br>[007] Cuenta desactivada o sin rol Solicitante con credenciales correctas (impedir que la pantalla de ingreso revele si una cuenta está inactiva o qué roles posee)<br>[008] Robustez ante entradas maliciosas o caracteres especiales (proteger la autenticación y la vista frente a intentos básicos de inyección de código o consultas)<br>[009] Reintento exitoso tras un intento fallido (verificar que un error aislado no deja la cuenta ni el formulario en un estado inconsistente que impida el acceso posterior) |
| AC5 | Bloqueo temporal de la cuenta | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. | [001] Bloqueo temporal tras 5 intentos fallidos consecutivos (confirmar el flujo principal de seguridad que activa la restricción al alcanzar el umbral de fallos seguidos)<br>[002] Valor límite inferior de intentos antes del bloqueo (verificar la frontera exacta asegurando que cuatro fallos seguidos aún permiten acceder al quinto intento válido)<br>[003] Rechazo de credenciales correctas durante la vigencia del bloqueo (garantizar que el bloqueo impide efectivamente el ingreso mientras esté activo, incluso con la clave correcta)<br>[004] Inmutabilidad del plazo ante intentos adicionales durante el bloqueo (prevenir ataques de denegación de servicio que busquen extender indefinidamente la sanción con nuevos fallos)<br>[005] Expiración del bloqueo temporal y rehabilitación del acceso (validar la frontera temporal asegurando que el acceso sigue restringido antes del vencimiento y se restablece al cumplirse)<br>[006] Reinicio del contador de intentos fallidos tras un ingreso exitoso (confirmar que el umbral aplica estrictamente a fallos consecutivos y no a errores acumulados en el tiempo)<br>[007] Aislamiento del bloqueo por cuenta (asegurar que bloquear a un usuario no interfiere con el acceso legítimo de otras cuentas)<br>[008] Persistencia del bloqueo en servidor entre sesiones distintas (garantizar que la restricción no puede evadirse borrando cookies o cambiando de navegador)<br>[009] Prevención de evasión del bloqueo mediante variaciones del correo (evitar que diferencias de mayúsculas o espacios permitan eludir el conteo de fallos o el bloqueo vigente)<br>[010] No filtración de existencia de cuentas ante múltiples intentos fallidos (mantener la protección contra enumeración incluso bajo intentos repetidos que superan el umbral de bloqueo)<br>[011] Respeto a parámetros configurables de seguridad (comprobar que la política de bloqueo responde dinámicamente a las reglas configuradas por administración y no a valores fijos) |
| AC6 | Solicitud de cambio de contraseña | Se ofrece la posibilidad de solicitar un cambio de contraseña. | [001] Visibilidad de la opción de cambio de contraseña (confirmar que cualquier usuario sin sesión puede encontrar fácilmente el acceso a la recuperación desde el inicio de sesión)<br>[002] Navegación y estructura del formulario de solicitud (verificar que el flujo de recuperación está accesible y ofrece los controles necesarios para solicitar el restablecimiento y volver atrás)<br>[003] Solicitud de cambio con un correo registrado (confirmar que una cuenta válida recibe el correo de recuperación mientras la interfaz muestra una confirmación neutra)<br>[004] Solicitud de cambio con un correo no registrado (prevenir la enumeración de usuarios entregando la misma confirmación neutra sin emitir correos a direcciones inexistentes)<br>[005] Validación de correo vacío o con formato inválido en la recuperación (asegurar que el servidor rechaza solicitudes mal formadas sin emitir avisos ni fallar)<br>[006] Flujo completo de restablecimiento e inicio de sesión (validar de extremo a extremo que el cambio de clave reemplaza la contraseña anterior y habilita el acceso con la nueva)<br>[007] Validación de nueva contraseña e integridad del enlace de recuperación (garantizar que el restablecimiento exige confirmación válida y que el enlace es seguro, temporal y de un solo uso)<br>[008] Cambio de contraseña en cuentas con estado especial (asegurar un manejo coherente y seguro del flujo de recuperación para cuentas temporalmente bloqueadas y cuentas desactivadas) |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 85/100 |
| Omitidos | 0 |
| Sin ejecuciones | 0 |

### Mapa de calor

| Test | Salud | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ac1_001_visualizar_formulario | 100 | 100 | 100 | — | — | — | — | — | — | — | 100 | 100 |
| ac1_002_contrato_envio_y_proteccion_csrf | 100 | 100 | 100 | — | — | — | — | — | — | — | 100 | 100 |
| ac1_004_conservacion_correo_y_foco_tras_error | 95 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 1 | 73 | 73 |
| ac2_001_enmascaramiento_por_defecto_contrasena | 100 | 100 | 100 | — | — | — | — | — | — | — | 99 | 100 |
| ac2_002_control_visibilidad_cliente_no_enviado | 100 | 100 | 100 | — | — | — | — | — | — | — | 100 | 100 |
| ac2_003_no_exposicion_contrasena_tras_error | 84 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 9 | 68 | 68 |
| ac3_001_inicio_sesion_exitoso_redireccion_panel | 57 | 6 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 3 | 35 | 25 |
| ac3_002_persistencia_sesion_y_cierre_efectivo | 78 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 14 | 88 | 91 |
| ac3_003_normalizacion_correo_al_autenticar | 85 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 7 | 74 | 78 |
| ac3_004_redireccion_post_login_con_next_valido | 89 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 3 | 96 | 92 |
| ac3_005_proteccion_contra_redireccion_abierta | 86 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 12 | 77 | 78 |
| ac3_006_acceso_login_con_sesion_activa | 58 | 16 | 100 | 0 | 14 | 100 | 100 | 100 | 100 | 4 | 26 | 27 |
| ac3_007_redireccion_coherente_multiples_roles | 85 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 3 | 77 | 77 |
| ac4_001_contrasena_incorrecta_correo_registrado | 85 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 1 | 76 | 76 |
| ac4_002_sensibilidad_mayusculas_contrasena | 84 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 9 | 69 | 68 |
| ac4_003_correo_no_registrado_y_ambos_incorrectos | 94 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 1 | 72 | 72 |
| ac4_004_prevencion_enumeracion_usuarios | 85 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 2 | 76 | 71 |
| ac4_005_envio_campos_vacios_o_incompletos | 85 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 5 | 71 | 74 |
| ac4_006_envio_correo_formato_invalido | 80 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 4 | 0 | 0 |
| ac4_007_cuenta_desactivada_o_sin_rol_solicitante | 73 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 5 | 65 | 63 |
| ac4_008_robustez_entradas_maliciosas_sqli_xss | 81 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 22 | 56 | 53 |
| ac4_009_reintento_exitoso_tras_intento_fallido | 84 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 3 | 71 | 73 |
| ac5_001_bloqueo_temporal_tras_cinco_fallos | 70 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 20 | 0 | 0 |
| ac5_002_cuatro_fallos_no_bloquean_cuenta | 70 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 15 | 2 | 2 |
| ac5_003_rechazo_credenciales_correctas_durante_bloqueo | 95 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 0 | 77 | 77 |
| ac5_004_intentos_durante_bloqueo_no_extienden_plazo | 83 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 6 | 0 | 25 |
| ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso | 88 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 2 | 80 | 100 |
| ac5_006_reinicio_contador_tras_login_exitoso | 70 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 37 | 0 | 0 |
| ac5_007_aislamiento_bloqueo_por_cuenta | 71 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 17 | 4 | 4 |
| ac5_008_persistencia_bloqueo_entre_sesiones | 70 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 20 | 2 | 2 |
| ac5_010_no_filtracion_existencia_multiples_fallos | 71 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 36 | 4 | 4 |
| ac5_011_respeto_parametros_configurables_seguridad | 71 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 14 | 9 | 3 |
| ac6_001_visibilidad_opcion_cambio_contrasena | 100 | 100 | 100 | — | — | — | — | — | — | — | 100 | 100 |
| ac6_002_navegacion_formulario_solicitud_clave | 100 | 100 | 100 | — | — | — | — | — | — | — | 100 | 100 |
| ac6_003_solicitud_cambio_correo_registrado | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 0 | 100 | 99 |
| ac6_004_solicitud_cambio_correo_no_registrado | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 0 | 100 | 100 |
| ac6_005_validacion_correo_vacio_o_invalido_recuperacion | 99 | 100 | 100 | — | — | — | — | — | — | — | 99 | 98 |
| ac6_006_flujo_completo_restablecimiento_e_ingreso | 90 | 100 | 100 | 0 | 100 | 100 | 100 | 100 | 100 | 5 | 100 | 100 |
| ac6_007_validacion_nueva_clave_e_integridad_enlace | 95 | 100 | 100 | 50 | 100 | 100 | 100 | 100 | 100 | 9 | 100 | 100 |
| ac6_008_cambio_contrasena_cuentas_estado_especial | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 11 | 100 | 100 |

### Top 10 métricas más débiles

| Test | Métrica | Último | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- |
| test_ac2_003_no_exposicion_contrasena_tras_error | Consultas DB | 24 | 18 | Mediana | 24 | 0 |
| test_ac3_001_inicio_sesion_exitoso_redireccion_panel | Consultas DB | 35 | 27 | Mín. especial | 35 | 0 |
| test_ac3_001_inicio_sesion_exitoso_redireccion_panel | Lectura | 20 | 14 | Mín. especial | 20 | 0 |
| test_ac3_002_persistencia_sesion_y_cierre_efectivo | Consultas DB | 55 | 54 | Mediana | 55 | 0 |
| test_ac3_002_persistencia_sesion_y_cierre_efectivo | Lectura | 39 | 38 | Mediana | 39 | 0 |
| test_ac3_003_normalizacion_correo_al_autenticar | Consultas DB | 72 | 64 | Mediana | 72 | 0 |
| test_ac3_004_redireccion_post_login_con_next_valido | Consultas DB | 22 | 20 | Mediana | 22 | 0 |
| test_ac3_005_proteccion_contra_redireccion_abierta | Consultas DB | 68 | 60 | Mediana | 68 | 0 |
| test_ac3_006_acceso_login_con_sesion_activa | Consultas DB | 69 | 59 | Mín. especial | 69 | 0 |
| test_ac3_007_redireccion_coherente_multiples_roles | Consultas DB | 63 | 57 | Mediana | 63 | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac5_006_reinicio_contador_tras_login_exitoso | 37 | 0 | 37 |
| 2 | test_ac5_010_no_filtracion_existencia_multiples_fallos | 36 | 0 | 36 |
| 3 | test_ac4_008_robustez_entradas_maliciosas_sqli_xss | 22 | 0 | 22 |
| 4 | test_ac5_001_bloqueo_temporal_tras_cinco_fallos | 20 | 0 | 20 |
| 5 | test_ac5_008_persistencia_bloqueo_entre_sesiones | 20 | 0 | 20 |
| 6 | test_ac5_007_aislamiento_bloqueo_por_cuenta | 17 | 0 | 17 |
| 7 | test_ac5_002_cuatro_fallos_no_bloquean_cuenta | 15 | 0 | 15 |
| 8 | test_ac3_002_persistencia_sesion_y_cierre_efectivo | 14 | 0 | 14 |
| 9 | test_ac5_011_respeto_parametros_configurables_seguridad | 14 | 0 | 14 |
| 10 | test_ac3_005_proteccion_contra_redireccion_abierta | 12 | 0 | 12 |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 40 |
| `53e9928` | 2026-09-08 | 40 |
| `f357707` | 2026-09-08 | 40 |
| `02652a7` | 2026-09-08 | 40 |
| `52134d7` | 2026-09-08 | 40 |
| `236d796` | 2026-09-08 | 40 |
| `812240f` | 2026-09-22 | 40 |
| `ee7f036` | 2026-09-22 | 40 |
| `47e7649` | 2026-09-22 | 40 |
| `435667d` | 2026-12-14 | 40 |
| `ca284f5` | 2026-12-14 | 40 |
| `7bb0010` | 2026-12-14 | 40 |
| `945a7bd` | 2026-12-14 | 40 |
| `283a6c6` | 2026-12-14 | 40 |
| `56b1819` | 2026-12-14 | 40 |
| `aacc396` | 2026-12-14 | 40 |
| `f6ba198` | 2026-12-14 | 40 |
| `c439918` | 2026-12-14 | 40 |
| `fb76168` | 2026-12-14 | 40 |
| `dc057b4` | 2026-12-14 | 40 |
| `23d383d` | 2026-12-14 | 40 |
| `b7b9a84` | 2026-12-14 | 40 |
| `78208b6` | 2026-12-14 | 40 |
| `124ae67` | 2026-12-14 | 40 |
| `73fdaab` | 2026-12-14 | 40 |
| `4ce86c7` | 2026-12-14 | 40 |
| `c199a04` | 2026-12-14 | 40 |
| `9e699cd` | 2026-12-14 | 40 |
| `09db5d1` | 2026-12-14 | 40 |
| `528b490` | 2026-12-14 | 40 |
| `45106e9` | 2026-12-14 | 40 |
| `27d62e3` | 2026-12-14 | 40 |
| `f8fdf0a` | 2026-12-14 | 40 |
| `5f0ab22` | 2026-12-14 | 40 |
| `5980ffd` | 2026-12-14 | 40 |
| `94b675a` | 2026-12-14 | 40 |
| `2865189` | 2026-12-14 | 40 |
| `0036d3b` | 2026-12-14 | 40 |
| `8d11c4c` | 2026-12-14 | 40 |
| `da01bef` | 2026-12-14 | 40 |
| `29a9106` | 2026-12-14 | 40 |
| `48375c8` | 2026-12-14 | 40 |
| `b906a21` | 2026-12-14 | 40 |
| `b706282` | 2026-12-14 | 40 |
| `e61af05` | 2026-12-14 | 40 |
| `2aa7fc9` | 2026-12-14 | 40 |
| `be6edc7` | 2026-12-14 | 40 |
| `561bba1` | 2026-12-14 | 40 |
| `d7a12ff` | 2026-12-14 | 40 |
| `72ac1e6` | 2026-12-14 | 40 |
| `0190b2b` | 2026-12-14 | 40 |
| `725d165` | 2026-12-14 | 40 |
| `9d2b77c` | 2026-12-14 | 40 |
| `fe9d8f1` | 2026-12-14 | 40 |
| `50acfac` | 2026-12-14 | 40 |

### Metodología

#### 1. Datos y alcance

- Entrada: CSV de ejecución y .md de la Historia de Usuario (pares x-us-yy), cuya portada y documentación de cada test se anexan al informe.
- Los commits conservan el orden cronológico registrado en el CSV (orden de la rama git). Cada test se analiza por separado: no se promedian métricas entre tests.
- Valor de una métrica en un commit = mínimo de las repeticiones PASSED para métricas de tiempo (filtrando picos externos del sistema) y mediana para métricas de conteo y memoria. Un commit sin ninguna repetición PASSED no aporta a los puntos de referencia de la salud.
- Métricas no aplicables: se definen con las etiquetas del sistema escritas en la sección "8. Etiquetas" de cada caso del .md: con la etiqueta sin_db se marcan como no aplicables las métricas de BD. Al cargar o generar un .csv, la herramienta verifica solo las etiquetas que no están escritas (ni afirmadas ni negadas con "!") y añade sin_db si consultas_db y tiempo_db_total_s valen 0 en todas las repeticiones PASSED. La aplicación solo lee la etiqueta, y escribir "!sin_db" evita tanto la verificación como la aplicación. Las métricas no aplicables se muestran en gris como "—", no generan gráfico y no entran en ningún cálculo de salud, duplicadas ni ranking.
- Tests sin ninguna ejecución exitosa: la etiqueta sin_passed se añade cuando el test no tiene ninguna repetición PASSED en todo su historial, y lo excluye de la salud global, los rankings y el informe. Escribir "!sin_passed" evita tanto la verificación como la aplicación.
- Todas las métricas numéricas del CSV se analizan; menor valor se asume como mejor (tiempos, consultas, memoria).

#### 2. Salud de las métricas evaluadas por evolución (0-100)

- Los puntos de referencia se calculan únicamente sobre las repeticiones PASSED de cada commit; un commit sin ninguna repetición PASSED no aporta a esos puntos.
- Tres puntos determinan la puntuación: el mínimo histórico exitoso, el máximo histórico exitoso y la referencia seleccionada por el usuario (mediana por defecto, o promedio).
- Objetivo de 100 puntos: por defecto es la referencia (mediana o promedio). Sin embargo, si en algún momento posterior a haber alcanzado o superado esa referencia la métrica logró disminuir por debajo de ella sin fallar (superando el piso de ruido), ese mínimo especial pasa a ser el objetivo de 100 puntos.
- La puntuación se calcula de forma lineal entre el objetivo (100 puntos) y el máximo histórico exitoso (0 puntos): cuanto más cerca del objetivo, más cerca de 100; cuanto más cerca del máximo, más cerca de 0.
- Tolerancia de ruido: se estima por métrica desde su propio historial (2σ, con σ obtenida de la mediana de los saltos entre commits exitosos consecutivos), de modo que las subidas escalonadas y sostenidas sí penalizan. Las variaciones menores a la tolerancia no penalizan respecto al objetivo ni activan un mínimo especial. La constante PISO es solo el tope máximo de esa tolerancia (con menos de 3 commits exitosos se usa el PISO). Las métricas de tiempo, más volátiles, no usan esta estimación: conservan el PISO fijo como tolerancia y su objetivo de 100 puntos es siempre la referencia (mediana o promedio), sin mínimo especial. Las métricas de conteo no tienen tolerancia.

#### 3. Consultas duplicadas: métrica absoluta

- No se compara contra su evolución, no entra en la salud del test ni en el puntaje global, y se evalúa igual aunque el test esté omitido.
- Puntuación sobre el último commit: 100 puntos con DUP_OK (2) o menos, 0 puntos con DUP_RISK (10) o más y lineal entre ambos límites.
- En el informe se muestra un top 10 con las mayores cantidades.

#### 4. Salud del test, global y colores

- Salud del test = promedio de la salud de sus métricas evaluadas por evolución, sin contar las marcadas como no aplicables.
- Salud global = promedio de la salud de todos los tests, excluyendo los tests etiquetados como Omitido por el QA.
- Colores: 100 se marca con un verde especial y 0 con un rojo especial para identificarlos de inmediato; de 99 a 1 la salud se pinta con un degradado continuo de verde a rojo pasando por amarillo en 50, sin etiquetas por intervalos; tests omitidos, sin ejecuciones y métricas no aplicables en gris. La única etiqueta de riesgo es la que el QA asigna a cada test (Crítica, Alta, Media, Baja, Sano u Omitido) en el campo Etiqueta QA del .md, junto con su Observación QA; Sano indica que el test está bien y no requiere acción por ahora (no altera su salud), y Omitido además añade @pytest.mark.skip al código del test.

#### 5. Contenido del informe y gráficos

- El informe tiene tres tipos de hoja: (1) hoja introductoria con el título, los datos del informe y la Historia de Usuario; (2) hoja general con salud global, top 10 métricas débiles, duplicadas, evolución por commit, observaciones QA, mapa de calor y esta metodología; (3) una hoja por cada test con métricas, documentación, histórico de métricas por commit y gráficos.
- En PDF, la altura de cada hoja se ajusta al alto de su contenido para evitar cortes de texto en saltos de página.
- Las opciones de contenido del último informe descargado se recuerdan en config.json (REPORT_PREFS) y se aplican en la siguiente descarga.
- Ajustes de gráficos (parámetros manuales): si el usuario modifica por teclado el objetivo, máximo, mínimo o los umbrales de una métrica, los cambios se guardan individualmente por test en la sección "5. Ajustes de gráficos (Parámetros manuales)" del .md junto con su motivo opcional. Al restablecer los valores por defecto, la entrada y la sección se eliminan automáticamente del .md.

#### 6. Limitaciones

- Pesos, tolerancias y umbrales son heurísticos y ajustables desde config.json.
- La salud mide comportamiento frente a la propia evolución del test, no frente a un estándar externo (salvo métricas absolutas).
- Tests con solo commits omitidos tienen métricas en 0 que no deben interpretarse como óptimas.

---

## Detalle por test

### `test_ac1_001_visualizar_formulario`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 45106e9 (2026-12-14 21:29:58) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Visualización, semántica y accesibilidad del formulario (garantizar que la pantalla inicial presenta todos los elementos exigidos por el criterio, correctamente etiquetados y accesibles desde el primer ingreso) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0111 | 0.011 | 0.0111 | 0.0113 | 0.0111 | Mediana | 0.0118 | 100 |
| Verificación | 0 | 0 | 0 | 2.4e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.28 | 0.28 | 0.308 | 0.309 | 0.28 | Mín. especial | 0.324 | 100 |
| Mem. final | 0.261 | 0.261 | 0.291 | 0.292 | 0.261 | Mín. especial | 0.308 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/solicitante/entrar/`<br>✓ y parsear la estructura HTML del formulario.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`<br>✓ No muestra ningún mensaje de error de autenticación al cargar la vista por primera vez.<br>===================<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`)<br>===================<br>✓ Existe un botón de envío `type="submit"`<br>✓ con texto `"Iniciar sesión"`.<br>===================<br>✓ Existe `<label for="username">`<br>✓ con texto `"Correo electrónico"`<br>✓ vinculado al `<input id="username" name="username">`<br>✓ el cual posee `type="email"`<br>✓ atributo `required` y `autocomplete="username"`.<br>===================<br>✓ Existe `<label for="password">`<br>✓ con texto `"Contraseña"`<br>✓ vinculado al `<input id="password" name="password">`<br>✓ el cual posee `type="password"`<br>✓ atributo `required` y `autocomplete="current-password"`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 123–191)_

```python
def test_ac1_001_visualizar_formulario(fases):
    """[AC1-001] Visualización, semántica y accesibilidad del formulario (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # No muestra ningún mensaje de error de autenticación al cargar la vista por primera vez.
            assert not any(
                "error" in p["attrs"].get("class", "").split()
                for p in estructura["parrafos"]
            ), "No debe mostrarse ningún mensaje de error en la carga inicial."

            # Existe el formulario de ingreso (`<form id="ingreso"...>`)
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None

            # Existe un botón de envío `type="submit"`
            botones_submit = [b for b in form["botones"] if b["attrs"].get("type") == "submit"]
            assert len(botones_submit) == 1
            # con texto `"Iniciar sesión"`.
            assert botones_submit[0]["texto"] == "Iniciar sesión"

            # Existe `<label for="username">`
            label_user = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "username"), None)
            assert label_user is not None
            # con texto `"Correo electrónico"`
            assert label_user["texto"] == "Correo electrónico"
            # vinculado al `<input id="username" name="username">`
            input_user = next((inp for inp in form["inputs"] if inp.get("id") == label_user["attrs"]["for"]), None)
            assert input_user is not None
            assert input_user.get("name") == "username"
            # el cual posee `type="email"`
            assert input_user.get("type") == "email"
            # atributo `required` y `autocomplete="username"`.
            assert "required" in input_user
            assert input_user.get("autocomplete") == "username"

            # Existe `<label for="password">`
            label_pass = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "password"), None)
            assert label_pass is not None
            # con texto `"Contraseña"`
            assert label_pass["texto"] == "Contraseña"
            # vinculado al `<input id="password" name="password">`
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == label_pass["attrs"]["for"]), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # el cual posee `type="password"`
            assert input_pass.get("type") == "password"
            # atributo `required` y `autocomplete="current-password"`.
            assert "required" in input_pass
            assert input_pass.get("autocomplete") == "current-password"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0104 | 0.0004 | 0.289 | 0.27 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0104 | 0.0003 | 0.289 | 0.27 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0105 | 0.0004 | 0.289 | 0.27 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0104 | 0.0004 | 0.295 | 0.276 |
| `c439918` | 2026-12-14 | 0/2 | 0.0112 | 0.0003 | 0.295 | 0.277 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0109 | 0.0004 | 0.295 | 0.277 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0103 | 0.0003 | 0.293 | 0.275 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0106 | 0.0003 | 0.293 | 0.275 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0106 | 0.0003 | 0.293 | 0.275 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0104 | 0.0003 | 0.289 | 0.27 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0102 | 0.0003 | 0.289 | 0.27 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0105 | 0.0004 | 0.292 | 0.274 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0104 | 0.0004 | 0.291 | 0.273 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0105 | 0.0004 | 0.291 | 0.273 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0104 | 0.0004 | 0.292 | 0.273 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0109 | 0.0004 | 0.307 | 0.29 |
| `528b490` | 2026-12-14 | 0/2 | 0.0117 | 0.0003 | 0.308 | 0.29 |
| `45106e9` | 2026-12-14 | 5/5 | 0.011 | 0.0001 | 0.308 | 0.29 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.011 | 0.0001 | 0.308 | 0.29 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.011 | 0.0001 | 0.308 | 0.29 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.011 | 0 | 0.308 | 0.29 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.011 | 0 | 0.307 | 0.29 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.307 | 0.29 |
| `2865189` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.308 | 0.291 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.308 | 0.29 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.308 | 0.291 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0112 | 0 | 0.308 | 0.29 |
| `29a9106` | 2026-12-14 | 5/5 | 0.011 | 0.0001 | 0.308 | 0.291 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.313 | 0.296 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0111 | 0 | 0.313 | 0.296 |
| `b706282` | 2026-12-14 | 5/5 | 0.0112 | 0 | 0.312 | 0.295 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0116 | 0 | 0.321 | 0.304 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0115 | 0 | 0.32 | 0.303 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0115 | 0 | 0.32 | 0.303 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0116 | 0.0001 | 0.32 | 0.303 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0117 | 0 | 0.32 | 0.303 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0118 | 0 | 0.319 | 0.302 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0118 | 0 | 0.324 | 0.308 |
| `725d165` | 2026-12-14 | 3/3 | 0.0118 | 0 | 0.324 | 0.307 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.281 | 0.262 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0111 | 0.0001 | 0.28 | 0.261 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0111 | 0 | 0.28 | 0.261 |

### `test_ac1_002_contrato_envio_y_proteccion_csrf`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 45106e9 (2026-12-14 21:29:58) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Contrato de envío del formulario y protección CSRF activa (asegurar que el formulario puede enviarse de forma estándar y mediante teclado, y que el servidor rechaza envíos falsificados sin protección anti-CSRF) |
| Nota | Eleva el contrato de envío a prueba activa de seguridad, verificando en tiempo de ejecución el rechazo por `CsrfViewMiddleware` ante tokens ausentes o manipulados. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0155 | 0.0149 | 0.0152 | 0.0154 | 0.0152 | Mediana | 0.0161 | 100 |
| Verificación | 0.0023 | 0.0022 | 0.0023 | 0.00234 | 0.0023 | Mediana | 0.0025 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.428 | 0.428 | 0.451 | 0.453 | 0.428 | Mín. especial | 0.468 | 100 |
| Mem. final | 0.386 | 0.386 | 0.411 | 0.413 | 0.386 | Mín. especial | 0.428 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP estándar (`client`)<br>✓ sin sesión autenticada para inspeccionar el formulario renderizado.<br>===================<br>✓ Cliente HTTP con validación CSRF estricta activada (`Client(enforce_csrf_checks=True)`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Grupo de rol `Solicitante` disponible en base de datos.<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`)<br>✓ con rol `Solicitante` asignado.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP estándar (`client.cookies.clear()`).<br>✓ Limpiar cookies del cliente HTTP con validación CSRF estricta (`cliente_csrf.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/solicitante/entrar/` con `client`<br>✓ y parsear la estructura HTML del formulario.<br>===================<br>✓ Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"` omitiendo el token CSRF.<br>===================<br>✓ Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con las mismas credenciales y un `csrfmiddlewaretoken` inválido/manipulado.<br>=================== | ===================<br>✓ La respuesta `GET` retorna código HTTP `200 OK`.<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`).<br>✓ El formulario envía por POST/HTMX hacia `/solicitante/entrar/` (`hx-post="/solicitante/entrar/"`).<br>✓ El objetivo HTMX apunta al propio formulario (`hx-target="#ingreso"`).<br>✓ El modo de intercambio HTMX reemplaza el formulario completo (`hx-swap="outerHTML"`).<br>===================<br>✓ Incluye `<input name="csrfmiddlewaretoken">` dentro del formulario<br>✓ con `type="hidden"`<br>✓ y atributo `value` no vacío.<br>===================<br>✓ Existe un botón de envío `type="submit"` que habilita el envío con la tecla Enter<br>✓ con texto `"Iniciar sesión"`.<br>===================<br>✓ El `POST` sin token CSRF es rechazado por el servidor con HTTP `403 Forbidden`.<br>✓ El `POST` con token CSRF inválido/manipulado es rechazado por el servidor con HTTP `403 Forbidden`.<br>✓ En ninguno de los envíos rechazados se crea sesión autenticada (`"_auth_user_id"` ausente en la sesión del cliente).<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 194–282)_

```python
def test_ac1_002_contrato_envio_y_proteccion_csrf(fases):
    """[AC1-002] Contrato de envío POST/HTMX y rechazo HTTP 403 por protección CSRF activa."""
    with fases.setup():
        # Cliente HTTP estándar (`client`)
        client = Client()
        # sin sesión autenticada para inspeccionar el formulario renderizado.
        client.cookies.clear()

        # Cliente HTTP con validación CSRF estricta activada (`Client(enforce_csrf_checks=True)`)
        cliente_csrf = Client(enforce_csrf_checks=True)
        # sin sesión autenticada.
        cliente_csrf.cookies.clear()

        # Grupo de rol `Solicitante` disponible en base de datos.
        grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`)
        usuario = Usuario.objects.create_user(
            email="solicitante@uach.cl",
            password="ClaveValida123",
        )
        # con rol `Solicitante` asignado.
        usuario.groups.add(grupo)

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/` con `client`
            resp_get = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(resp_get.content.decode("utf-8"))

            # Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"` omitiendo el token CSRF.
            resp_sin_token = cliente_csrf.post(
                url,
                {"username": "solicitante@uach.cl", "password": "ClaveValida123"},
            )

            # Con el cliente CSRF estricto enviar `POST` a `/solicitante/entrar/` con las mismas credenciales y un `csrfmiddlewaretoken` inválido/manipulado.
            resp_token_invalido = cliente_csrf.post(
                url,
                {
                    "username": "solicitante@uach.cl",
                    "password": "ClaveValida123",
                    "csrfmiddlewaretoken": "token-invalido-manipulado",
                },
            )

        with fases.verificacion():
            # La respuesta `GET` retorna código HTTP `200 OK`.
            assert resp_get.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None
            # El formulario envía por POST/HTMX hacia `/solicitante/entrar/` (`hx-post="/solicitante/entrar/"`).
            assert form["attrs"].get("hx-post") == "/solicitante/entrar/"
            # El objetivo HTMX apunta al propio formulario (`hx-target="#ingreso"`).
            assert form["attrs"].get("hx-target") == "#ingreso"
            # El modo de intercambio HTMX reemplaza el formulario completo (`hx-swap="outerHTML"`).
            assert form["attrs"].get("hx-swap") == "outerHTML"

            # Incluye `<input name="csrfmiddlewaretoken">` dentro del formulario
            input_csrf = next((inp for inp in form["inputs"] if inp.get("name") == "csrfmiddlewaretoken"), None)
            assert input_csrf is not None
            # con `type="hidden"`
            assert input_csrf.get("type") == "hidden"
            # y atributo `value` no vacío.
            assert bool(input_csrf.get("value"))

            # Existe un botón de envío `type="submit"` que habilita el envío con la tecla Enter
            botones_submit = [b for b in form["botones"] if b["attrs"].get("type") == "submit"]
            assert len(botones_submit) == 1
            # con texto `"Iniciar sesión"`.
            assert botones_submit[0]["texto"] == "Iniciar sesión"

            # El `POST` sin token CSRF es rechazado por el servidor con HTTP `403 Forbidden`.
            assert resp_sin_token.status_code == 403
            # El `POST` con token CSRF inválido/manipulado es rechazado por el servidor con HTTP `403 Forbidden`.
            assert resp_token_invalido.status_code == 403
            # En ninguno de los envíos rechazados se crea sesión autenticada (`"_auth_user_id"` ausente en la sesión del cliente).
            assert "_auth_user_id" not in cliente_csrf.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP estándar (`client.cookies.clear()`).
            client.cookies.clear()
            # Limpiar cookies del cliente HTTP con validación CSRF estricta (`cliente_csrf.cookies.clear()`).
            cliente_csrf.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0142 | 0.0003 | 0.432 | 0.391 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0151 | 0.0004 | 0.431 | 0.391 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0143 | 0.0004 | 0.431 | 0.391 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0147 | 0.0003 | 0.437 | 0.397 |
| `c439918` | 2026-12-14 | 0/2 | 0.0152 | 0.0003 | 0.437 | 0.397 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0153 | 0.0003 | 0.438 | 0.397 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0144 | 0.0004 | 0.436 | 0.396 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0146 | 0.0004 | 0.436 | 0.396 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0147 | 0.0003 | 0.436 | 0.396 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0144 | 0.0003 | 0.431 | 0.391 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0144 | 0.0003 | 0.432 | 0.392 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0146 | 0.0003 | 0.435 | 0.394 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0145 | 0.0003 | 0.435 | 0.394 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0144 | 0.0004 | 0.434 | 0.394 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0146 | 0.0004 | 0.434 | 0.393 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0151 | 0.0003 | 0.45 | 0.41 |
| `528b490` | 2026-12-14 | 0/2 | 0.0162 | 0.0003 | 0.45 | 0.41 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0152 | 0.0024 | 0.45 | 0.41 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0152 | 0.0024 | 0.45 | 0.41 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.015 | 0.0023 | 0.45 | 0.41 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.015 | 0.0023 | 0.45 | 0.41 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0149 | 0.0023 | 0.45 | 0.41 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0151 | 0.0023 | 0.45 | 0.41 |
| `2865189` | 2026-12-14 | 5/5 | 0.0151 | 0.0023 | 0.451 | 0.41 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0152 | 0.0024 | 0.451 | 0.411 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0151 | 0.0023 | 0.451 | 0.41 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0149 | 0.0024 | 0.451 | 0.411 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0151 | 0.0023 | 0.452 | 0.411 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0152 | 0.0023 | 0.456 | 0.416 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0152 | 0.0023 | 0.456 | 0.416 |
| `b706282` | 2026-12-14 | 5/5 | 0.0152 | 0.0022 | 0.455 | 0.415 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0157 | 0.0023 | 0.463 | 0.424 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0161 | 0.0024 | 0.464 | 0.424 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0161 | 0.0024 | 0.465 | 0.424 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0155 | 0.0023 | 0.464 | 0.424 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.016 | 0.0023 | 0.464 | 0.424 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0158 | 0.0025 | 0.464 | 0.424 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0159 | 0.0025 | 0.468 | 0.428 |
| `725d165` | 2026-12-14 | 3/3 | 0.0159 | 0.0025 | 0.468 | 0.428 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0154 | 0.0022 | 0.429 | 0.387 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0155 | 0.0024 | 0.428 | 0.386 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0155 | 0.0023 | 0.428 | 0.386 |

### `test_ac1_004_conservacion_correo_y_foco_tras_error`

| Campo | Valor |
| --- | --- |
| Salud | 95/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 48375c8 (2026-12-14 21:52:38) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Comportamiento visual del formulario tras un error (verificar que tras un fallo el formulario facilita la corrección inmediata sin obligar a reingresar el correo) |
| Nota | Valida el contrato HTML que permite a HTMX reenfocar el campo de contraseña sin obligar al usuario a reescribir el correo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0154 | 0.015 | 0.0152 | 0.0153 | 0.0152 | Mediana | 0.0159 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 10 | 8 | 10 | 9.43 | 10 | Mediana | 10 | 100 |
| Lectura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.001 | 0.001 | 0.003 | 0.00293 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0003 | 0.000321 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.283 | 0.277 | 0.281 | 0.285 | 0.277 | Mín. especial | 0.299 | 73 |
| Mem. final | 0.255 | 0.249 | 0.253 | 0.257 | 0.249 | Mín. especial | 0.271 | 73 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Grupo de rol `Solicitante` disponible en base de datos.<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave válida `"ClaveSegura123"`)<br>✓ con rol `Solicitante` asignado.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta"`<br>✓ y parsear la estructura HTML del formulario re-renderizado.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`<br>✓ y muestra un bloque de error (`<p class="error">`) con texto no vacío.<br>===================<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`).<br>===================<br>✓ Existe el campo `<input id="username" name="username">` en el formulario<br>✓ conserva el valor ingresado (`value="solicitante@uach.cl"`)<br>✓ y ya no posee el atributo `autofocus`.<br>===================<br>✓ Existe el campo `<input id="password" name="password">` en el formulario<br>✓ y posee el atributo `autofocus` para trasladar el foco automáticamente tras el error.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 367–430)_

```python
def test_ac1_004_conservacion_correo_y_foco_tras_error(fases):
    """[AC1-004] Conservación del correo y traslado del foco a la contraseña tras error."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

        # Grupo de rol `Solicitante` disponible en base de datos.
        grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
        # Usuario registrado activo (`solicitante@uach.cl`, clave válida `"ClaveSegura123"`)
        usuario = Usuario.objects.create_user(
            email="solicitante@uach.cl",
            password="ClaveSegura123",
        )
        # con rol `Solicitante` asignado.
        usuario.groups.add(grupo)

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta"`
            response = client.post(
                url,
                {"username": "solicitante@uach.cl", "password": "ClaveIncorrecta"},
            )
            # y parsear la estructura HTML del formulario re-renderizado.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # y muestra un bloque de error (`<p class="error">`) con texto no vacío.
            assert any(
                "error" in p["attrs"].get("class", "").split() and p["texto"]
                for p in estructura["parrafos"]
            ), "Se esperaba un mensaje de error al re-renderizar tras fallo."

            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None

            # Existe el campo `<input id="username" name="username">` en el formulario
            input_user = next((inp for inp in form["inputs"] if inp.get("id") == "username"), None)
            assert input_user is not None
            assert input_user.get("name") == "username"
            # conserva el valor ingresado (`value="solicitante@uach.cl"`)
            assert input_user.get("value") == "solicitante@uach.cl"
            # y ya no posee el atributo `autofocus`.
            assert "autofocus" not in input_user

            # Existe el campo `<input id="password" name="password">` en el formulario
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # y posee el atributo `autofocus` para trasladar el foco automáticamente tras el error.
            assert "autofocus" in input_pass
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0139 | 0.0002 | 7 | 3 | 2 | 0.002 | 0.0003 | 0.001 | 0 | 0.28 | 0.252 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0143 | 0.0003 | 7 | 3 | 2 | 0.005 | 0.0007 | 0.001 | 0 | 0.28 | 0.253 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0145 | 0.0002 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.279 | 0.252 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0142 | 0.0002 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.282 | 0.255 |
| `c439918` | 2026-12-14 | 0/2 | 0.015 | 0.0002 | 7 | 3 | 2 | 0.003 | 0.0004 | 0.001 | 0 | 0.282 | 0.255 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0149 | 0.0002 | 7 | 3 | 2 | 0.005 | 0.0007 | 0.001 | 0 | 0.282 | 0.255 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.014 | 0.0002 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.281 | 0.254 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0141 | 0.0002 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.281 | 0.253 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0144 | 0.0002 | 8 | 4 | 2 | 0.001 | 0.0001 | 0.001 | 1 | 0.284 | 0.256 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0149 | 0.0003 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.284 | 0.256 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0146 | 0.0002 | 8 | 4 | 2 | 0.002 | 0.0003 | 0.001 | 1 | 0.284 | 0.256 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0153 | 0.0002 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.26 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0149 | 0.0003 | 8 | 4 | 2 | 0.002 | 0.0003 | 0.001 | 1 | 0.288 | 0.26 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0153 | 0.0003 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.26 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0159 | 0.0003 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.289 | 0.26 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0152 | 0.0003 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.288 | 0.26 |
| `528b490` | 2026-12-14 | 0/2 | 0.016 | 0.0003 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.26 |
| `45106e9` | 2026-12-14 | 0/5 | 0.0147 | 0.0003 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.289 | 0.26 |
| `27d62e3` | 2026-12-14 | 0/2 | 0.015 | 0.0003 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.261 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0.015 | 0.0003 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.288 | 0.26 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0.0156 | 0.0002 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.288 | 0.26 |
| `5980ffd` | 2026-12-14 | 0/2 | 0.0154 | 0.0003 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.26 |
| `94b675a` | 2026-12-14 | 0/5 | 0.015 | 0.0003 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.289 | 0.26 |
| `2865189` | 2026-12-14 | 0/5 | 0.015 | 0.0003 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.288 | 0.26 |
| `0036d3b` | 2026-12-14 | 0/5 | 0.0149 | 0.0002 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.292 | 0.263 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0151 | 0.0002 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.291 | 0.263 |
| `da01bef` | 2026-12-14 | 0/5 | 0.0152 | 0.0002 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.292 | 0.264 |
| `29a9106` | 2026-12-14 | 0/5 | 0.0151 | 0.0002 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.293 | 0.265 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0151 | 0 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.299 | 0.271 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0151 | 0 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.299 | 0.271 |
| `b706282` | 2026-12-14 | 5/5 | 0.0151 | 0 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.298 | 0.27 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0151 | 0 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.297 | 0.27 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.015 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.277 | 0.249 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.015 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.278 | 0.249 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0153 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.278 | 0.25 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0156 | 0 | 10 | 4 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.279 | 0.251 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0155 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.278 | 0.25 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0155 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.278 | 0.25 |
| `725d165` | 2026-12-14 | 3/3 | 0.0155 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.278 | 0.25 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0152 | 0 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.283 | 0.255 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0159 | 0 | 10 | 4 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.283 | 0.255 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0154 | 0 | 10 | 4 | 2 | 0.001 | 0.0001 | 0.001 | 1 | 0.283 | 0.255 |

### `test_ac2_001_enmascaramiento_por_defecto_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | Enmascaramiento por defecto del campo de contraseña (garantizar que la contraseña permanezca oculta desde la carga inicial para protegerla ante observación directa) |
| Nota | Happy Path del criterio AC2: garantiza el enmascaramiento nativo del navegador desde el renderizado inicial del servidor. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0111 | 0.0101 | 0.0109 | 0.0109 | 0.0109 | Mediana | 0.0119 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.281 | 0.28 | 0.308 | 0.303 | 0.28 | Mín. especial | 0.324 | 99 |
| Mem. final | 0.262 | 0.261 | 0.29 | 0.285 | 0.261 | Mín. especial | 0.307 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/solicitante/entrar/`<br>✓ y parsear la estructura HTML del formulario.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`.<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`).<br>===================<br>✓ Existe `<label for="password">`<br>✓ vinculado al `<input id="password" name="password">`<br>✓ el cual se renderiza con `type="password"` por defecto<br>✓ y sin atributo `value` precargado.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 433–470)_

```python
def test_ac2_001_enmascaramiento_por_defecto_contrasena(fases):
    """[AC2-001] Enmascaramiento por defecto del campo de contraseña (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = _formulario(estructura)
            assert form is not None
            # Existe `<label for="password">`
            label_pass = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "password"), None)
            assert label_pass is not None
            # vinculado al `<input id="password" name="password">`
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == label_pass["attrs"]["for"]), None)
            assert input_pass is not None
            assert input_pass.get("name") == "password"
            # el cual se renderiza con `type="password"` por defecto
            assert input_pass.get("type") == "password"
            # y sin atributo `value` precargado.
            assert input_pass.get("value", "") == ""
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0103 | 0 | 0.289 | 0.271 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.289 | 0.271 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.289 | 0.27 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0104 | 0 | 0.295 | 0.276 |
| `c439918` | 2026-12-14 | 3/3 | 0.0104 | 0 | 0.295 | 0.277 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0104 | 0 | 0.294 | 0.276 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0105 | 0 | 0.293 | 0.275 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0106 | 0 | 0.293 | 0.275 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0106 | 0 | 0.293 | 0.274 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0102 | 0 | 0.289 | 0.27 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0101 | 0 | 0.289 | 0.27 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0103 | 0 | 0.293 | 0.274 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0103 | 0 | 0.291 | 0.273 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.291 | 0.273 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.291 | 0.273 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.307 | 0.29 |
| `528b490` | 2026-12-14 | 3/3 | 0.011 | 0 | 0.307 | 0.29 |
| `45106e9` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.308 | 0.29 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.308 | 0.29 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.308 | 0.29 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.308 | 0.29 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.308 | 0.29 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0108 | 0 | 0.308 | 0.29 |
| `2865189` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.308 | 0.29 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0109 | 0 | 0.308 | 0.29 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.308 | 0.29 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0109 | 0 | 0.308 | 0.29 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0109 | 0 | 0.308 | 0.291 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0113 | 0 | 0.313 | 0.296 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0112 | 0 | 0.313 | 0.296 |
| `b706282` | 2026-12-14 | 5/5 | 0.0113 | 0 | 0.312 | 0.295 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0116 | 0 | 0.321 | 0.304 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0117 | 0 | 0.32 | 0.303 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0117 | 0 | 0.32 | 0.303 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0116 | 0 | 0.32 | 0.303 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0115 | 0 | 0.32 | 0.303 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0115 | 0 | 0.32 | 0.303 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0119 | 0 | 0.324 | 0.307 |
| `725d165` | 2026-12-14 | 3/3 | 0.0118 | 0 | 0.324 | 0.307 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.28 | 0.261 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.281 | 0.262 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0111 | 0 | 0.281 | 0.262 |

### `test_ac2_002_control_visibilidad_cliente_no_enviado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | Control opcional de visibilidad en cliente (asegurar que la opción de mostrar la contraseña inicie desactivada y opere solo localmente sin exponerse en la comunicación con el servidor) |
| Nota | Verifica que la opción de mostrar contraseña sea estrictamente del lado del cliente (Alpine.js) y no forme parte del payload HTTP. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0111 | 0.0102 | 0.0109 | 0.0109 | 0.0109 | Mediana | 0.0119 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.281 | 0.281 | 0.308 | 0.303 | 0.281 | Mín. especial | 0.324 | 100 |
| Mem. final | 0.262 | 0.261 | 0.29 | 0.285 | 0.261 | Mín. especial | 0.306 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/solicitante/entrar/`<br>✓ y parsear la estructura HTML del formulario.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`.<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`).<br>✓ Existe un contenedor reactivo con estado inicial oculto (`x-data="{ ver: false }"`).<br>===================<br>✓ El `<input id="password">` enlaza su tipo al estado del cliente (`:type="ver ? 'text' : 'password'"`)<br>✓ manteniendo `type="password"` por defecto.<br>===================<br>✓ Existe una etiqueta con texto `"Ver contraseña"`<br>✓ que contiene un `<input type="checkbox">`<br>✓ enlazado al estado del cliente (`x-model="ver"`)<br>✓ sin atributo `checked` por defecto<br>✓ y sin atributo `name`, por lo que su estado nunca se envía al servidor.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 473–519)_

```python
def test_ac2_002_control_visibilidad_cliente_no_enviado(fases):
    """[AC2-002] Control opcional de visibilidad gestionado solo en el cliente y nunca enviado al servidor."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe el formulario de ingreso (`<form id="ingreso"...>`).
            form = _formulario(estructura)
            assert form is not None
            # Existe un contenedor reactivo con estado inicial oculto (`x-data="{ ver: false }"`).
            assert any(div.get("x-data") == "{ ver: false }" for div in form["divs"])
            # El `<input id="password">` enlaza su tipo al estado del cliente (`:type="ver ? 'text' : 'password'"`)
            input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
            assert input_pass is not None
            assert input_pass.get(":type") == "ver ? 'text' : 'password'"
            # manteniendo `type="password"` por defecto.
            assert input_pass.get("type") == "password"
            # Existe una etiqueta con texto `"Ver contraseña"`
            label_ver = next((lb for lb in form["labels"] if lb["texto"] == "Ver contraseña"), None)
            assert label_ver is not None
            # que contiene un `<input type="checkbox">`
            casilla = next((inp for inp in label_ver["inputs"] if inp.get("type") == "checkbox"), None)
            assert casilla is not None
            # enlazado al estado del cliente (`x-model="ver"`)
            assert casilla.get("x-model") == "ver"
            # sin atributo `checked` por defecto
            assert "checked" not in casilla
            # y sin atributo `name`, por lo que su estado nunca se envía al servidor.
            assert "name" not in casilla
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0104 | 0 | 0.289 | 0.27 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.289 | 0.27 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.289 | 0.27 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0105 | 0 | 0.295 | 0.276 |
| `c439918` | 2026-12-14 | 3/3 | 0.0105 | 0 | 0.295 | 0.277 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0105 | 0 | 0.295 | 0.276 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0107 | 0 | 0.293 | 0.275 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0104 | 0 | 0.293 | 0.274 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0106 | 0 | 0.293 | 0.274 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0104 | 0 | 0.289 | 0.27 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0102 | 0 | 0.289 | 0.27 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0104 | 0 | 0.292 | 0.274 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0103 | 0 | 0.291 | 0.273 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.291 | 0.273 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0103 | 0 | 0.291 | 0.273 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.308 | 0.29 |
| `528b490` | 2026-12-14 | 3/3 | 0.011 | 0 | 0.308 | 0.29 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0109 | 0 | 0.308 | 0.291 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0109 | 0 | 0.308 | 0.29 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0109 | 0 | 0.308 | 0.29 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.308 | 0.29 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0108 | 0 | 0.307 | 0.29 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0108 | 0 | 0.308 | 0.29 |
| `2865189` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.308 | 0.29 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0108 | 0 | 0.308 | 0.29 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.308 | 0.291 |
| `da01bef` | 2026-12-14 | 5/5 | 0.011 | 0 | 0.308 | 0.29 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0108 | 0 | 0.308 | 0.291 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0112 | 0 | 0.313 | 0.296 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0112 | 0 | 0.313 | 0.296 |
| `b706282` | 2026-12-14 | 5/5 | 0.0112 | 0 | 0.312 | 0.295 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0117 | 0 | 0.321 | 0.304 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0116 | 0 | 0.32 | 0.303 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0116 | 0 | 0.32 | 0.303 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0117 | 0 | 0.32 | 0.303 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0115 | 0 | 0.32 | 0.303 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0114 | 0 | 0.32 | 0.303 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0119 | 0 | 0.323 | 0.306 |
| `725d165` | 2026-12-14 | 3/3 | 0.0118 | 0 | 0.324 | 0.306 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.281 | 0.261 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0111 | 0 | 0.281 | 0.261 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0111 | 0 | 0.281 | 0.262 |

### `test_ac2_003_no_exposicion_contrasena_tras_error`

| Campo | Valor |
| --- | --- |
| Salud | 84/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | No exposición de la contraseña tras un intento fallido (prevenir fugas de credenciales en pantalla o en la respuesta tras un error, incluso ante claves complejas o extensas) |
| Nota | Previene fuga de credenciales en el DOM tras intentos fallidos, incluso con entradas con acentos, símbolos o longitudes elevadas. Son tres fallos, por debajo del umbral de bloqueo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0264 | 0.0223 | 0.0248 | 0.0246 | 0.0248 | Mediana | 0.0274 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.000124 | 0.0001 | Mediana | 0.0002 | 100 |
| Consultas DB | 24 | 15 | 18 | 18.9 | 18 | Mediana | 24 | 0 |
| Lectura | 12 | 9 | 12 | 11.4 | 12 | Mediana | 12 | 100 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.003 | 0.003 | 0.004 | 0.00398 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000224 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 6 | 9 | 8.43 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 0.38 | 0.37 | 0.382 | 0.38 | 0.374 | Mín. especial | 0.393 | 68 |
| Mem. final | 0.353 | 0.343 | 0.354 | 0.353 | 0.347 | Mín. especial | 0.366 | 68 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Contraseñas erróneas de prueba: estándar, con acentos y símbolos, y extensa de 128 caracteres.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Por cada contraseña de prueba, enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y esa contraseña<br>✓ y parsear la estructura HTML del formulario re-renderizado.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`<br>✓ sin cabecera `HX-Redirect`.<br>===================<br>✓ El `<input id="password" name="password">` se renderiza con `type="password"`<br>✓ y sin atributo `value` con la clave enviada.<br>===================<br>✓ La contraseña no aparece en el cuerpo de la respuesta, ni cruda ni escapada en HTML.<br>✓ La contraseña no aparece en las cabeceras de la respuesta.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 522–567)_

```python
def test_ac2_003_no_exposicion_contrasena_tras_error(fases):
    """[AC2-003] No exposición de la contraseña tras un intento fallido, incluso con acentos, símbolos o longitud extensa."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Contraseñas erróneas de prueba: estándar, con acentos y símbolos, y extensa de 128 caracteres.
        claves = ["ClaveErronea#2026", "Ñandú$%&/()=¿?¡!@<>", ("ClaveExtensa#2026" * 8)[:128]]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Por cada contraseña de prueba, enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y esa contraseña
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": clave}) for clave in claves]
            # y parsear la estructura HTML del formulario re-renderizado.
            formularios = [_formulario(_extraer_estructura(r.content.decode("utf-8"))) for r in respuestas]

        with fases.verificacion():
            for clave, response, form in zip(claves, respuestas, formularios):
                contenido = response.content.decode("utf-8")
                # La respuesta retorna código HTTP `200 OK`
                assert response.status_code == 200, clave
                # sin cabecera `HX-Redirect`.
                assert not response.has_header("HX-Redirect"), clave
                # El `<input id="password" name="password">` se renderiza con `type="password"`
                input_pass = next((inp for inp in form["inputs"] if inp.get("id") == "password"), None)
                assert input_pass is not None
                assert input_pass.get("name") == "password"
                assert input_pass.get("type") == "password"
                # y sin atributo `value` con la clave enviada.
                assert input_pass.get("value", "") == ""
                # La contraseña no aparece en el cuerpo de la respuesta, ni cruda ni escapada en HTML.
                assert clave not in contenido
                assert escape(clave) not in contenido
                # La contraseña no aparece en las cabeceras de la respuesta.
                assert clave not in str(dict(response.headers))
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0227 | 0.0001 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.37 | 0.343 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0223 | 0.0001 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.37 | 0.343 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0223 | 0.0001 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.37 | 0.344 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0228 | 0.0001 | 15 | 9 | 4 | 0.005 | 0.0003 | 0.001 | 6 | 0.373 | 0.346 |
| `c439918` | 2026-12-14 | 3/3 | 0.0228 | 0.0001 | 15 | 9 | 4 | 0.005 | 0.0003 | 0.001 | 6 | 0.373 | 0.346 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0228 | 0.0001 | 15 | 9 | 4 | 0.005 | 0.0003 | 0.001 | 6 | 0.373 | 0.346 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0228 | 0.0001 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.373 | 0.345 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0228 | 0.0001 | 15 | 9 | 4 | 0.005 | 0.0003 | 0.001 | 6 | 0.372 | 0.345 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.024 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.378 | 0.35 |
| `78208b6` | 2026-12-14 | 5/5 | 0.025 | 0.0001 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.378 | 0.35 |
| `124ae67` | 2026-12-14 | 5/5 | 0.024 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.377 | 0.349 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0244 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.382 | 0.354 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0244 | 0.0002 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.383 | 0.356 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0244 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.383 | 0.355 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0244 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.384 | 0.356 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0253 | 0.0002 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.382 | 0.355 |
| `528b490` | 2026-12-14 | 3/3 | 0.0253 | 0.0002 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.383 | 0.355 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.383 | 0.355 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.383 | 0.355 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.383 | 0.356 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.383 | 0.355 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.382 | 0.355 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0249 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.383 | 0.355 |
| `2865189` | 2026-12-14 | 5/5 | 0.0247 | 0.0001 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.382 | 0.355 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0248 | 0.0001 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.387 | 0.359 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0245 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.386 | 0.359 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0249 | 0.0001 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.385 | 0.358 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0251 | 0.0002 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.389 | 0.361 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0251 | 0.0002 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.393 | 0.366 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0251 | 0.0002 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.393 | 0.365 |
| `b706282` | 2026-12-14 | 5/5 | 0.0248 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.392 | 0.365 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0248 | 0.0001 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.393 | 0.365 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0253 | 0.0002 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.374 | 0.347 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0253 | 0.0002 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.374 | 0.347 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0256 | 0.0002 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.375 | 0.348 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0261 | 0.0001 | 24 | 12 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.374 | 0.347 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0257 | 0.0001 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.374 | 0.347 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0257 | 0.0001 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.374 | 0.347 |
| `725d165` | 2026-12-14 | 3/3 | 0.0257 | 0.0001 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.374 | 0.347 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0274 | 0.0002 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.381 | 0.354 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0264 | 0.0001 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.38 | 0.353 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0264 | 0.0001 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.38 | 0.353 |

### `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

| Campo | Valor |
| --- | --- |
| Salud | 57/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (confirmar el flujo principal donde un solicitante válido accede directamente a su espacio de reservas) |
| Nota | Happy Path del criterio AC3. El inicio de sesión exitoso en este sistema utiliza HTMX respondiendo `204` + `HX-Redirect: /solicitar/`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0575 | 0.0387 | 0.0458 | 0.0478 | 0.0458 | Mediana | 0.0582 | 6 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.00116 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 35 | 22 | 29 | 29.5 | 27 | Mín. especial | 35 | 0 |
| Lectura | 20 | 10 | 16 | 16.1 | 14 | Mín. especial | 20 | 0 |
| Escritura | 5 | 4 | 5 | 4.93 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.011 | 0.004 | 0.009 | 0.00924 | 0.009 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0003 | 0.0001 | 0.0003 | 0.000305 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 1 | 3 | 2.45 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 1.06 | 0.746 | 0.981 | 0.998 | 0.981 | Mediana | 1.11 | 35 |
| Mem. final | 0.748 | 0.617 | 0.691 | 0.703 | 0.617 | Mín. especial | 0.793 | 25 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Área académica activa (`"Informática"`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.<br>✓ Realizar `GET` a la URL indicada en la cabecera `HX-Redirect`.<br>=================== | ===================<br>✓ El `POST` retorna código HTTP `204 No Content`<br>✓ con cabecera `HX-Redirect: /solicitar/`.<br>✓ Se crea la sesión autenticada del usuario (`_auth_user_id`).<br>✓ El `GET` posterior a `/solicitar/` retorna código HTTP `200 OK`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 612–650)_

```python
def test_ac3_001_inicio_sesion_exitoso_redireccion_panel(fases):
    """[AC3-001] Inicio de sesión exitoso y redirección al panel principal de reservas (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveValida123"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveValida123"})
            # Realizar `GET` a la URL indicada en la cabecera `HX-Redirect`.
            response_panel = client.get(response.get("HX-Redirect", url))

        with fases.verificacion():
            # El `POST` retorna código HTTP `204 No Content`
            assert response.status_code == 204
            # con cabecera `HX-Redirect: /solicitar/`.
            assert response.get("HX-Redirect") == "/solicitar/"
            # Se crea la sesión autenticada del usuario (`_auth_user_id`).
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # El `GET` posterior a `/solicitar/` retorna código HTTP `200 OK`.
            assert response_panel.status_code == 200
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            usuario.delete()
            area.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.046 | 0.0011 | 22 | 10 | 4 | 0.004 | 0.0002 | 0.001 | 1 | 0.748 | 0.692 |
| `56b1819` | 2026-12-14 | 3/3 | 0.046 | 0.0011 | 22 | 10 | 4 | 0.004 | 0.0002 | 0.001 | 1 | 0.746 | 0.69 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0456 | 0.0011 | 22 | 10 | 4 | 0.004 | 0.0002 | 0.001 | 1 | 0.748 | 0.692 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0387 | 0.0011 | 27 | 14 | 5 | 0.004 | 0.0001 | 0.001 | 2 | 0.932 | 0.618 |
| `c439918` | 2026-12-14 | 3/3 | 0.0387 | 0.0011 | 27 | 14 | 5 | 0.004 | 0.0001 | 0.001 | 2 | 0.931 | 0.617 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0387 | 0.0011 | 27 | 14 | 5 | 0.004 | 0.0001 | 0.001 | 2 | 0.932 | 0.618 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0421 | 0.0012 | 30 | 17 | 5 | 0.008 | 0.0003 | 0.001 | 3 | 0.962 | 0.647 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0429 | 0.0012 | 30 | 17 | 5 | 0.007 | 0.0002 | 0.001 | 3 | 0.963 | 0.647 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0429 | 0.0012 | 30 | 17 | 5 | 0.008 | 0.0003 | 0.001 | 3 | 0.963 | 0.648 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0422 | 0.0011 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.96 | 0.647 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0423 | 0.0011 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.958 | 0.645 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0431 | 0.0012 | 27 | 14 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.966 | 0.652 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0425 | 0.0012 | 27 | 14 | 5 | 0.01 | 0.0004 | 0.001 | 2 | 0.967 | 0.653 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0425 | 0.0011 | 27 | 14 | 5 | 0.01 | 0.0004 | 0.001 | 2 | 0.967 | 0.653 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0425 | 0.0011 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.964 | 0.651 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.981 | 0.668 |
| `528b490` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.98 | 0.667 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.981 | 0.668 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.981 | 0.668 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.98 | 0.668 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.98 | 0.668 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0429 | 0.0012 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.98 | 0.667 |
| `94b675a` | 2026-12-14 | 5/5 | 0.043 | 0.0012 | 27 | 14 | 5 | 0.008 | 0.0003 | 0.001 | 2 | 0.98 | 0.667 |
| `2865189` | 2026-12-14 | 5/5 | 0.0474 | 0.0011 | 29 | 16 | 5 | 0.01 | 0.0003 | 0.001 | 3 | 1.01 | 0.702 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0477 | 0.0012 | 29 | 16 | 5 | 0.011 | 0.0004 | 0.001 | 3 | 1.01 | 0.7 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0483 | 0.0012 | 30 | 17 | 5 | 0.009 | 0.0003 | 0.001 | 3 | 1.02 | 0.705 |
| `da01bef` | 2026-12-14 | 5/5 | 0.052 | 0.0011 | 31 | 18 | 5 | 0.011 | 0.0004 | 0.001 | 3 | 1.06 | 0.75 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0531 | 0.0011 | 32 | 19 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 1.07 | 0.757 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0531 | 0.0011 | 32 | 19 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 1.07 | 0.756 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0531 | 0.0011 | 32 | 19 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 1.07 | 0.757 |
| `b706282` | 2026-12-14 | 5/5 | 0.0532 | 0.0011 | 32 | 19 | 5 | 0.01 | 0.0003 | 0.001 | 3 | 1.07 | 0.756 |
| `e61af05` | 2026-12-14 | 5/5 | 0.054 | 0.0012 | 32 | 19 | 5 | 0.012 | 0.0004 | 0.001 | 3 | 1.09 | 0.781 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0548 | 0.0011 | 34 | 19 | 5 | 0.012 | 0.0004 | 0.001 | 3 | 1.09 | 0.778 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0546 | 0.0012 | 34 | 19 | 5 | 0.011 | 0.0003 | 0.001 | 3 | 1.1 | 0.782 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0544 | 0.0012 | 34 | 19 | 5 | 0.014 | 0.0004 | 0.001 | 3 | 1.1 | 0.788 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0565 | 0.0012 | 35 | 20 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 1.1 | 0.791 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0571 | 0.0012 | 35 | 20 | 5 | 0.014 | 0.0004 | 0.001 | 3 | 1.1 | 0.792 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0563 | 0.0013 | 35 | 20 | 5 | 0.01 | 0.0003 | 0.001 | 3 | 1.11 | 0.793 |
| `725d165` | 2026-12-14 | 3/3 | 0.0563 | 0.0012 | 35 | 20 | 5 | 0.01 | 0.0003 | 0.001 | 3 | 1.1 | 0.791 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.058 | 0.0011 | 35 | 20 | 5 | 0.012 | 0.0003 | 0.001 | 3 | 1.06 | 0.741 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0582 | 0.0012 | 35 | 20 | 5 | 0.011 | 0.0003 | 0.001 | 3 | 1.06 | 0.748 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0575 | 0.0012 | 35 | 20 | 5 | 0.011 | 0.0003 | 0.001 | 3 | 1.06 | 0.748 |

### `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

| Campo | Valor |
| --- | --- |
| Salud | 78/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 2865189 (2026-12-14 21:40:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Creación, persistencia y cierre efectivo de la sesión (garantizar que la autenticación se mantiene en las vistas protegidas y se revoca por completo al cerrar sesión) |
| Nota | En Django 5.2, `LogoutView` exige método `POST` para ejecutar el cierre de sesión. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0919 | 0.0732 | 0.0867 | 0.0854 | 0.0867 | Mediana | 0.0922 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 55 | 46 | 54 | 52.5 | 54 | Mediana | 55 | 0 |
| Lectura | 39 | 32 | 38 | 37.4 | 38 | Mediana | 39 | 0 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.017 | 0.009 | 0.017 | 0.0163 | 0.017 | Mediana | 0.021 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0003 | 0.0003 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 14 | 11 | 14 | 13.5 | ≤2 | Absoluta | 14 | 0 |
| Mem. peak | 1.08 | 1.02 | 1.08 | 1.09 | 1.08 | Mín. especial | 1.13 | 88 |
| Mem. final | 1.03 | 0.966 | 1.03 | 1.04 | 1.03 | Mín. especial | 1.08 | 91 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Área académica activa (`"Informática"`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.<br>✓ Navegar con `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` y `/solicitar/mis-sanciones/`.<br>===================<br>✓ Enviar `POST` a `/logout/`.<br>✓ Intentar nuevamente `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/`.<br>=================== | ===================<br>✓ Tras el login, las tres vistas protegidas del solicitante responden código HTTP `200 OK`.<br>===================<br>✓ `POST /logout/` retorna redirección `302`<br>✓ hacia `/solicitante/entrar/`<br>✓ y elimina `"_auth_user_id"` de la sesión del cliente.<br>===================<br>✓ Después del cierre de sesión, los accesos protegidos son rechazados con redirección `302`<br>✓ con destino a la puerta `/solicitante/entrar/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 653–697)_

```python
def test_ac3_002_persistencia_sesion_y_cierre_efectivo(fases):
    """[AC3-002] Persistencia de la sesión en vistas protegidas y cierre de sesión efectivo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante` asociado al área activa.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Autenticar mediante `POST` a `/solicitante/entrar/` con credenciales válidas.
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveValida123"})
            # Navegar con `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` y `/solicitar/mis-sanciones/`.
            protegidas = [client.get(ruta) for ruta in ("/solicitar/", "/solicitar/mis-solicitudes/", "/solicitar/mis-sanciones/")]
            # Enviar `POST` a `/logout/`.
            response_logout = client.post("/logout/")
            # Intentar nuevamente `GET` a `/solicitar/` y `/solicitar/mis-solicitudes/`.
            tras_logout = [client.get(ruta) for ruta in ("/solicitar/", "/solicitar/mis-solicitudes/")]

        with fases.verificacion():
            # Tras el login, las tres vistas protegidas del solicitante responden código HTTP `200 OK`.
            assert [r.status_code for r in protegidas] == [200, 200, 200]
            # `POST /logout/` retorna redirección `302`
            assert response_logout.status_code == 302
            # hacia `/solicitante/entrar/`
            assert response_logout["Location"] == "/solicitante/entrar/"
            # y elimina `"_auth_user_id"` de la sesión del cliente.
            assert "_auth_user_id" not in client.session
            # Después del cierre de sesión, los accesos protegidos son rechazados con redirección `302`
            assert [r.status_code for r in tras_logout] == [302, 302]
            # con destino a la puerta `/solicitante/entrar/`.
            assert all(r["Location"].startswith("/solicitante/entrar/") for r in tras_logout)
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            usuario.delete()
            area.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0543 | 0.0003 | 26 | 13 | 5 | 0.009 | 0.0003 | 0.001 | 2 | 0.854 | 0.782 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0541 | 0.0003 | 26 | 13 | 5 | 0.007 | 0.0003 | 0.001 | 2 | 0.853 | 0.781 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0554 | 0.0003 | 26 | 13 | 5 | 0.011 | 0.0004 | 0.001 | 2 | 0.856 | 0.784 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0447 | 0.0003 | 31 | 17 | 6 | 0.005 | 0.0002 | 0.001 | 3 | 0.932 | 0.71 |
| `c439918` | 2026-12-14 | 0/2 | 0.0486 | 0.0003 | 31 | 17 | 6 | 0.012 | 0.0004 | 0.001 | 3 | 0.932 | 0.709 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0489 | 0.0003 | 31 | 17 | 6 | 0.01 | 0.0003 | 0.001 | 3 | 0.932 | 0.71 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0501 | 0.0003 | 34 | 20 | 6 | 0.008 | 0.0002 | 0.001 | 4 | 0.962 | 0.738 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0495 | 0.0003 | 34 | 20 | 6 | 0.005 | 0.0001 | 0.001 | 4 | 0.963 | 0.738 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0503 | 0.0003 | 34 | 20 | 6 | 0.01 | 0.0003 | 0.001 | 4 | 0.963 | 0.739 |
| `78208b6` | 2026-12-14 | 0/5 | 0.061 | 0.0003 | 38 | 24 | 6 | 0.009 | 0.0002 | 0.001 | 7 | 0.96 | 0.888 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0611 | 0.0003 | 38 | 24 | 6 | 0.008 | 0.0002 | 0.001 | 7 | 0.957 | 0.891 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0607 | 0.0003 | 37 | 23 | 6 | 0.013 | 0.0004 | 0.001 | 6 | 0.965 | 0.896 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0605 | 0.0003 | 37 | 23 | 6 | 0.01 | 0.0003 | 0.001 | 6 | 0.964 | 0.895 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0627 | 0.0003 | 37 | 23 | 6 | 0.01 | 0.0003 | 0.001 | 6 | 0.965 | 0.896 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0608 | 0.0003 | 37 | 23 | 6 | 0.011 | 0.0003 | 0.001 | 6 | 0.961 | 0.892 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0609 | 0.0003 | 37 | 23 | 6 | 0.009 | 0.0002 | 0.001 | 6 | 0.981 | 0.911 |
| `528b490` | 2026-12-14 | 0/2 | 0.0624 | 0.0003 | 37 | 23 | 6 | 0.011 | 0.0003 | 0.001 | 6 | 0.98 | 0.909 |
| `45106e9` | 2026-12-14 | 0/5 | 0.0606 | 0.0003 | 37 | 23 | 6 | 0.009 | 0.0002 | 0.001 | 6 | 0.98 | 0.91 |
| `27d62e3` | 2026-12-14 | 0/2 | 0.0619 | 0.0003 | 37 | 23 | 6 | 0.013 | 0.0004 | 0.001 | 6 | 0.981 | 0.911 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0.0626 | 0.0003 | 37 | 23 | 6 | 0.014 | 0.0004 | 0.001 | 6 | 0.979 | 0.911 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0.0609 | 0.0003 | 37 | 23 | 6 | 0.009 | 0.0002 | 0.001 | 6 | 0.981 | 0.911 |
| `5980ffd` | 2026-12-14 | 0/2 | 0.0615 | 0.0003 | 37 | 23 | 6 | 0.011 | 0.0003 | 0.001 | 6 | 0.98 | 0.911 |
| `94b675a` | 2026-12-14 | 0/5 | 0.0608 | 0.0003 | 37 | 23 | 6 | 0.009 | 0.0002 | 0.001 | 6 | 0.981 | 0.91 |
| `2865189` | 2026-12-14 | 5/5 | 0.0733 | 0.0001 | 46 | 32 | 6 | 0.011 | 0.0002 | 0.001 | 11 | 1.02 | 0.966 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0732 | 0.0001 | 46 | 32 | 6 | 0.009 | 0.0002 | 0.001 | 11 | 1.02 | 0.967 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0756 | 0.0001 | 47 | 33 | 6 | 0.014 | 0.0003 | 0.001 | 11 | 1.02 | 0.969 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0833 | 0.0001 | 51 | 37 | 6 | 0.019 | 0.0004 | 0.001 | 14 | 1.07 | 1.02 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0849 | 0.0001 | 52 | 38 | 6 | 0.014 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0849 | 0.0001 | 52 | 38 | 6 | 0.014 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0849 | 0.0001 | 52 | 38 | 6 | 0.014 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `b706282` | 2026-12-14 | 5/5 | 0.0842 | 0.0001 | 52 | 38 | 6 | 0.017 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0859 | 0.0001 | 52 | 38 | 6 | 0.017 | 0.0003 | 0.001 | 14 | 1.11 | 1.06 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0867 | 0.0001 | 54 | 38 | 6 | 0.021 | 0.0004 | 0.001 | 14 | 1.11 | 1.06 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0867 | 0.0001 | 54 | 38 | 6 | 0.018 | 0.0003 | 0.001 | 14 | 1.12 | 1.07 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0868 | 0.0001 | 54 | 38 | 6 | 0.018 | 0.0003 | 0.001 | 14 | 1.12 | 1.07 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0883 | 0.0001 | 55 | 39 | 6 | 0.017 | 0.0003 | 0.001 | 14 | 1.13 | 1.07 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.088 | 0.0001 | 55 | 39 | 6 | 0.018 | 0.0003 | 0.001 | 14 | 1.12 | 1.07 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0899 | 0.0001 | 55 | 39 | 6 | 0.018 | 0.0003 | 0.001 | 14 | 1.13 | 1.08 |
| `725d165` | 2026-12-14 | 3/3 | 0.0899 | 0.0001 | 55 | 39 | 6 | 0.018 | 0.0003 | 0.001 | 14 | 1.13 | 1.08 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0919 | 0.0001 | 55 | 39 | 6 | 0.019 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0922 | 0.0001 | 55 | 39 | 6 | 0.017 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0919 | 0.0001 | 55 | 39 | 6 | 0.017 | 0.0003 | 0.001 | 14 | 1.08 | 1.03 |

### `test_ac3_003_normalizacion_correo_al_autenticar`

| Campo | Valor |
| --- | --- |
| Salud | 85/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Normalización del correo electrónico al autenticarse (asegurar que diferencias de mayúsculas o espacios accidentales en el correo no impidan el acceso legítimo) |
| Nota | Evalúa insensibilidad a mayúsculas/minúsculas (`get_by_natural_key`) y tolerancia a espacios accidentales antes o después del correo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0463 | 0.0431 | 0.0454 | 0.0452 | 0.0454 | Mediana | 0.0476 | 100 |
| Verificación | 0.0011 | 0.001 | 0.001 | 0.00103 | 0.001 | Mediana | 0.0011 | 100 |
| Consultas DB | 72 | 64 | 64 | 66.4 | 64 | Mediana | 72 | 0 |
| Lectura | 32 | 32 | 32 | 32 | 32 | Mediana | 32 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.006 | 0.002 | 0.004 | 0.00509 | 0.004 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 6.8e-5 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 7 | 7 | 7 | 7 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 0.54 | 0.535 | 0.551 | 0.548 | 0.535 | Mín. especial | 0.556 | 74 |
| Mem. final | 0.213 | 0.209 | 0.224 | 0.221 | 0.209 | Mín. especial | 0.229 | 78 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`docente.prueba@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.<br>✓ Variantes del correo: mayúsculas totales, capitalización mixta y espacios laterales.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Por cada variante, enviar `POST` a `/solicitante/entrar/` con `password="ClaveValida123"`<br>✓ registrar el usuario autenticado en la sesión<br>✓ y cerrar sesión antes de la siguiente variante.<br>=================== | ===================<br>✓ Cada variante responde código HTTP `204 No Content`<br>✓ con cabecera `HX-Redirect: /solicitar/`<br>✓ y una sesión autenticada con el `pk` de `docente.prueba@uach.cl`.<br>===================<br>✓ El contador `intentos_fallidos` del usuario permanece en `0`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 700–746)_

```python
def test_ac3_003_normalizacion_correo_al_autenticar(fases):
    """[AC3-003] Normalización del correo al autenticarse (mayúsculas y espacios laterales)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`docente.prueba@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = _crear_usuario("docente.prueba@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE])
        # Variantes del correo: mayúsculas totales, capitalización mixta y espacios laterales.
        variantes = [
            "DOCENTE.PRUEBA@UACH.CL",
            "Docente.Prueba@Uach.Cl",
            "  docente.prueba@uach.cl  ",
            "  DOCENTE.PRUEBA@UACH.CL  ",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for variante in variantes:
                # Por cada variante, enviar `POST` a `/solicitante/entrar/` con `password="ClaveValida123"`
                response = client.post(url, {"username": variante, "password": "ClaveValida123"})
                # registrar el usuario autenticado en la sesión
                resultados.append((variante, response, client.session.get("_auth_user_id")))
                # y cerrar sesión antes de la siguiente variante.
                client.logout()

        with fases.verificacion():
            for variante, response, sesion in resultados:
                # Cada variante responde código HTTP `204 No Content`
                assert response.status_code == 204, variante
                # con cabecera `HX-Redirect: /solicitar/`
                assert response.get("HX-Redirect") == "/solicitar/", variante
                # y una sesión autenticada con el `pk` de `docente.prueba@uach.cl`.
                assert sesion == str(usuario.pk), variante
            # El contador `intentos_fallidos` del usuario permanece en `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0428 | 0.0003 | 51 | 25 | 14 | 0.006 | 0.0001 | 0.001 | 2 | 0.694 | 0.376 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0445 | 0.0004 | 51 | 25 | 14 | 0.01 | 0.0002 | 0.001 | 2 | 0.694 | 0.375 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0438 | 0.0003 | 51 | 25 | 14 | 0.009 | 0.0002 | 0.001 | 2 | 0.694 | 0.375 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0427 | 0.0003 | 51 | 25 | 14 | 0.005 | 0.0001 | 0.001 | 2 | 0.698 | 0.379 |
| `c439918` | 2026-12-14 | 0/2 | 0.0456 | 0.0004 | 51 | 25 | 14 | 0.008 | 0.0002 | 0.001 | 2 | 0.697 | 0.378 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0444 | 0.0004 | 51 | 25 | 14 | 0.002 | 0 | 0.001 | 2 | 0.697 | 0.379 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0421 | 0.0004 | 51 | 25 | 14 | 0.005 | 0.0001 | 0.001 | 2 | 0.698 | 0.379 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0431 | 0.0003 | 51 | 25 | 14 | 0.009 | 0.0002 | 0.001 | 2 | 0.697 | 0.378 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0431 | 0.0011 | 64 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.549 | 0.223 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0453 | 0.001 | 64 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.549 | 0.222 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0451 | 0.0011 | 64 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.549 | 0.221 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0455 | 0.0011 | 64 | 32 | 16 | 0.005 | 0.0001 | 0.001 | 7 | 0.551 | 0.223 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0459 | 0.0011 | 64 | 32 | 16 | 0.002 | 0 | 0.001 | 7 | 0.552 | 0.226 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0459 | 0.0011 | 64 | 32 | 16 | 0.002 | 0 | 0.001 | 7 | 0.552 | 0.226 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0459 | 0.0011 | 64 | 32 | 16 | 0.002 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `528b490` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.552 | 0.225 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0431 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.551 | 0.224 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0453 | 0.0011 | 64 | 32 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.552 | 0.225 |
| `2865189` | 2026-12-14 | 5/5 | 0.0453 | 0.001 | 64 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.55 | 0.223 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0465 | 0.001 | 64 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.554 | 0.227 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0464 | 0.001 | 64 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.554 | 0.227 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0459 | 0.0011 | 64 | 32 | 16 | 0.008 | 0.0001 | 0.001 | 7 | 0.554 | 0.227 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0433 | 0.001 | 64 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.556 | 0.229 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0433 | 0.001 | 64 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.556 | 0.229 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0433 | 0.001 | 64 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.556 | 0.229 |
| `b706282` | 2026-12-14 | 5/5 | 0.0459 | 0.001 | 64 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 7 | 0.556 | 0.229 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0459 | 0.001 | 64 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 7 | 0.556 | 0.229 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0476 | 0.001 | 72 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.535 | 0.209 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0476 | 0.001 | 72 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.536 | 0.209 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0468 | 0.001 | 72 | 32 | 16 | 0.01 | 0.0001 | 0.001 | 7 | 0.536 | 0.209 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0441 | 0.001 | 72 | 32 | 16 | 0.003 | 0 | 0.001 | 7 | 0.536 | 0.209 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0475 | 0.001 | 72 | 32 | 16 | 0.009 | 0.0001 | 0.001 | 7 | 0.537 | 0.21 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0475 | 0.001 | 72 | 32 | 16 | 0.008 | 0.0001 | 0.001 | 7 | 0.537 | 0.21 |
| `725d165` | 2026-12-14 | 3/3 | 0.0475 | 0.001 | 72 | 32 | 16 | 0.008 | 0.0001 | 0.001 | 7 | 0.537 | 0.21 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0453 | 0.0011 | 72 | 32 | 16 | 0.004 | 0.0001 | 0.001 | 7 | 0.541 | 0.214 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0463 | 0.0011 | 72 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.54 | 0.213 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0463 | 0.0011 | 72 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 7 | 0.54 | 0.213 |

### `test_ac3_004_redireccion_post_login_con_next_valido`

| Campo | Valor |
| --- | --- |
| Salud | 89/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 73fdaab (2026-12-14 21:26:29) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Redirección post-login al destino original solicitado (comprobar que un usuario interceptado en una vista privada regresa automáticamente al recurso que intentaba abrir tras autenticarse) |
| Nota | Valida flujos como enlaces de correo de confirmación o acceso directo a vistas internas del solicitante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0485 | 0.0378 | 0.0479 | 0.0444 | 0.0479 | Mediana | 0.0506 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.0012 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 22 | 17 | 20 | 19.3 | 20 | Mediana | 22 | 0 |
| Lectura | 13 | 10 | 13 | 11.6 | 13 | Mediana | 13 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.005 | 0.002 | 0.005 | 0.004 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000206 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 2 | 3 | 2.52 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.808 | 0.732 | 0.806 | 0.796 | 0.806 | Mediana | 0.87 | 96 |
| Mem. final | 0.688 | 0.614 | 0.683 | 0.676 | 0.683 | Mediana | 0.742 | 92 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/mis-solicitudes/` sin sesión activa.<br>✓ Seguir la URL de redirección hacia la puerta de ingreso<br>✓ y parsear la estructura HTML del formulario.<br>===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next="/solicitar/mis-solicitudes/"`.<br>✓ Acceder con `GET` a la URL de la cabecera `HX-Redirect`.<br>=================== | ===================<br>✓ El `GET` inicial retorna redirección `302`<br>✓ hacia `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.<br>===================<br>✓ Existe el formulario de ingreso (`<form id="ingreso"...>`)<br>✓ con `<input type="hidden" name="next" value="/solicitar/mis-solicitudes/">`.<br>===================<br>✓ El `POST` de login responde código HTTP `204 No Content`<br>✓ con cabecera `HX-Redirect: /solicitar/mis-solicitudes/`.<br>✓ El destino responde código HTTP `200 OK` con la sesión creada.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 749–805)_

```python
def test_ac3_004_redireccion_post_login_con_next_valido(fases):
    """[AC3-004] Redirección post-login al destino original mediante `next` válido."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` sin sesión activa.
            response_protegida = client.get("/solicitar/mis-solicitudes/")
            # Seguir la URL de redirección hacia la puerta de ingreso
            response_puerta = client.get(response_protegida.get("Location", "/solicitante/entrar/"))
            # y parsear la estructura HTML del formulario.
            estructura = _extraer_estructura(response_puerta.content.decode("utf-8"))
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next="/solicitar/mis-solicitudes/"`.
            response_login = client.post(url, {
                "username": "solicitante@uach.cl",
                "password": "ClaveValida123",
                "next": "/solicitar/mis-solicitudes/",
            })
            # Acceder con `GET` a la URL de la cabecera `HX-Redirect`.
            response_destino = client.get(response_login.get("HX-Redirect", url))

        with fases.verificacion():
            # El `GET` inicial retorna redirección `302`
            assert response_protegida.status_code == 302
            # hacia `/solicitante/entrar/?next=/solicitar/mis-solicitudes/`.
            assert response_protegida["Location"] == "/solicitante/entrar/?next=/solicitar/mis-solicitudes/"
            # Existe el formulario de ingreso (`<form id="ingreso"...>`)
            form = _formulario(estructura)
            assert form is not None
            # con `<input type="hidden" name="next" value="/solicitar/mis-solicitudes/">`.
            input_next = next((inp for inp in form["inputs"] if inp.get("name") == "next"), None)
            assert input_next is not None
            assert input_next.get("type") == "hidden"
            assert input_next.get("value") == "/solicitar/mis-solicitudes/"
            # El `POST` de login responde código HTTP `204 No Content`
            assert response_login.status_code == 204
            # con cabecera `HX-Redirect: /solicitar/mis-solicitudes/`.
            assert response_login.get("HX-Redirect") == "/solicitar/mis-solicitudes/"
            # El destino responde código HTTP `200 OK` con la sesión creada.
            assert response_destino.status_code == 200
            assert client.session.get("_auth_user_id") == str(usuario.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0064 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.205 | 0.174 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0064 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.206 | 0.174 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0066 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.207 | 0.175 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0065 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.207 | 0.175 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0268 | 0.0003 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.707 | 0.434 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0265 | 0.0003 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.707 | 0.434 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0262 | 0.0004 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.707 | 0.435 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0267 | 0.0003 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.716 | 0.45 |
| `c439918` | 2026-12-14 | 0/2 | 0.0282 | 0.0004 | 15 | 8 | 3 | 0.004 | 0.0003 | 0.001 | 1 | 0.716 | 0.451 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0283 | 0.0004 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.716 | 0.451 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0272 | 0.0003 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.715 | 0.449 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0269 | 0.0004 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.716 | 0.45 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0274 | 0.0004 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.716 | 0.449 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0266 | 0.0002 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.66 | 0.426 |
| `124ae67` | 2026-12-14 | 0/5 | 0.027 | 0.0002 | 15 | 8 | 3 | 0.002 | 0.0001 | 0.001 | 1 | 0.66 | 0.426 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0382 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.733 | 0.615 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0378 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.732 | 0.614 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0378 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.732 | 0.615 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0378 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.732 | 0.614 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0394 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.743 | 0.627 |
| `528b490` | 2026-12-14 | 3/3 | 0.0394 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.743 | 0.627 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0405 | 0.0012 | 17 | 10 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.743 | 0.628 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0399 | 0.0012 | 17 | 10 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.743 | 0.629 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0399 | 0.0012 | 17 | 10 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.743 | 0.628 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0399 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.742 | 0.627 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0398 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.743 | 0.628 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0387 | 0.0012 | 17 | 10 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.743 | 0.628 |
| `2865189` | 2026-12-14 | 5/5 | 0.0418 | 0.0012 | 18 | 11 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.777 | 0.66 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.042 | 0.0012 | 18 | 11 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.782 | 0.665 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0413 | 0.0012 | 18 | 11 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.783 | 0.666 |
| `da01bef` | 2026-12-14 | 5/5 | 0.048 | 0.0012 | 20 | 13 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.84 | 0.713 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0481 | 0.0012 | 20 | 13 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.838 | 0.711 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0483 | 0.0012 | 20 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.844 | 0.717 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0483 | 0.0012 | 20 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.844 | 0.717 |
| `b706282` | 2026-12-14 | 5/5 | 0.0479 | 0.0012 | 20 | 13 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.845 | 0.718 |
| `e61af05` | 2026-12-14 | 5/5 | 0.049 | 0.0012 | 20 | 13 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.87 | 0.742 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0496 | 0.0011 | 22 | 13 | 3 | 0.005 | 0.0002 | 0.001 | 3 | 0.848 | 0.721 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0494 | 0.0012 | 22 | 13 | 3 | 0.005 | 0.0002 | 0.001 | 3 | 0.852 | 0.724 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0493 | 0.0012 | 22 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.852 | 0.731 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0506 | 0.0012 | 22 | 13 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.852 | 0.73 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0496 | 0.0011 | 22 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.851 | 0.731 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0496 | 0.0013 | 22 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.856 | 0.735 |
| `725d165` | 2026-12-14 | 3/3 | 0.0496 | 0.0012 | 22 | 13 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.855 | 0.732 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0483 | 0.0012 | 22 | 13 | 3 | 0.005 | 0.0002 | 0.001 | 3 | 0.81 | 0.683 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0487 | 0.0012 | 22 | 13 | 3 | 0.005 | 0.0002 | 0.001 | 3 | 0.806 | 0.686 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0485 | 0.0012 | 22 | 13 | 3 | 0.005 | 0.0002 | 0.001 | 3 | 0.808 | 0.688 |

### `test_ac3_005_proteccion_contra_redireccion_abierta`

| Campo | Valor |
| --- | --- |
| Salud | 86/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Protección contra redirección abierta (evitar que el parámetro de retorno pueda explotarse para desviar a usuarios autenticados hacia sitios externos maliciosos) |
| Nota | Prueba de seguridad contra vulnerabilidad Open Redirect (CWE-601). Valores: `https://sitio-malicioso.example/phishing`, `http://evil.com`, `//evil.com/steal` y `javascript:alert(1)`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0429 | 0.0414 | 0.0431 | 0.0431 | 0.0431 | Mediana | 0.0443 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 68 | 60 | 60 | 61.9 | 60 | Mediana | 68 | 0 |
| Lectura | 28 | 28 | 28 | 28 | 28 | Mediana | 28 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.005 | 0.002 | 0.0065 | 0.00619 | 0.0065 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 9.5e-5 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 12 | 12 | 12 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 0.542 | 0.537 | 0.55 | 0.548 | 0.537 | Mín. especial | 0.557 | 77 |
| Mem. final | 0.213 | 0.209 | 0.222 | 0.22 | 0.209 | Mín. especial | 0.229 | 78 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.<br>✓ Valores maliciosos para `next`: URL externa https, URL externa http, URL relativa al protocolo y esquema `javascript:`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Por cada valor malicioso, enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next=<valor_malicioso>`<br>✓ y cerrar sesión antes del siguiente valor.<br>=================== | ===================<br>✓ El inicio de sesión se completa con código HTTP `204 No Content`<br>✓ y la cabecera `HX-Redirect` apunta al panel por defecto `/solicitar/`, descartando el destino externo.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 808–849)_

```python
def test_ac3_005_proteccion_contra_redireccion_abierta(fases):
    """[AC3-005] Protección contra redirección abierta (CWE-601)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveValida123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE])
        # Valores maliciosos para `next`: URL externa https, URL externa http, URL relativa al protocolo y esquema `javascript:`.
        valores_maliciosos = [
            "https://sitio-malicioso.example/phishing",
            "http://evil.com",
            "//evil.com/steal",
            "javascript:alert(1)",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for valor in valores_maliciosos:
                # Por cada valor malicioso, enviar `POST` a `/solicitante/entrar/` con credenciales válidas y `next=<valor_malicioso>`
                resultados.append((valor, client.post(url, {
                    "username": "solicitante@uach.cl", "password": "ClaveValida123", "next": valor,
                })))
                # y cerrar sesión antes del siguiente valor.
                client.logout()

        with fases.verificacion():
            for valor, response in resultados:
                # El inicio de sesión se completa con código HTTP `204 No Content`
                assert response.status_code == 204, valor
                # y la cabecera `HX-Redirect` apunta al panel por defecto `/solicitar/`, descartando el destino externo.
                assert response.get("HX-Redirect") == "/solicitar/", valor
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0426 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.546 | 0.218 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0426 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.546 | 0.218 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0426 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.546 | 0.218 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0414 | 0 | 60 | 28 | 16 | 0.004 | 0.0001 | 0.001 | 12 | 0.549 | 0.221 |
| `c439918` | 2026-12-14 | 3/3 | 0.0414 | 0 | 60 | 28 | 16 | 0.004 | 0.0001 | 0.001 | 12 | 0.549 | 0.221 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0414 | 0 | 60 | 28 | 16 | 0.004 | 0.0001 | 0.001 | 12 | 0.548 | 0.221 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0432 | 0 | 60 | 28 | 16 | 0.004 | 0.0001 | 0.001 | 12 | 0.547 | 0.22 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0438 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.547 | 0.219 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0429 | 0 | 60 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.548 | 0.22 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0425 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.547 | 0.219 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0422 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.547 | 0.219 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0432 | 0 | 60 | 28 | 16 | 0.002 | 0 | 0.001 | 12 | 0.55 | 0.222 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.043 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.551 | 0.223 |
| `c199a04` | 2026-12-14 | 3/3 | 0.043 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.551 | 0.223 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.043 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.552 | 0.223 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0432 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.551 | 0.223 |
| `528b490` | 2026-12-14 | 3/3 | 0.0432 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.552 | 0.224 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0432 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.552 | 0.224 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0432 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.552 | 0.225 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.043 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.552 | 0.224 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.043 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.551 | 0.224 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.043 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.551 | 0.223 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0436 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.552 | 0.224 |
| `2865189` | 2026-12-14 | 5/5 | 0.0426 | 0 | 60 | 28 | 16 | 0.008 | 0.0001 | 0.001 | 12 | 0.55 | 0.222 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0416 | 0 | 60 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.555 | 0.227 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0443 | 0 | 60 | 28 | 16 | 0.011 | 0.0002 | 0.001 | 12 | 0.555 | 0.227 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0439 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.555 | 0.227 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0432 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.557 | 0.229 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0432 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.556 | 0.229 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0432 | 0 | 60 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.556 | 0.228 |
| `b706282` | 2026-12-14 | 5/5 | 0.0422 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.554 | 0.226 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0422 | 0 | 60 | 28 | 16 | 0.006 | 0.0001 | 0.001 | 12 | 0.555 | 0.227 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0442 | 0 | 68 | 28 | 16 | 0.003 | 0 | 0.001 | 12 | 0.537 | 0.209 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0442 | 0 | 68 | 28 | 16 | 0.003 | 0 | 0.001 | 12 | 0.537 | 0.209 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0441 | 0 | 68 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.537 | 0.209 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0439 | 0 | 68 | 28 | 16 | 0.004 | 0.0001 | 0.001 | 12 | 0.538 | 0.21 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0441 | 0 | 68 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.537 | 0.21 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0441 | 0 | 68 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.538 | 0.21 |
| `725d165` | 2026-12-14 | 3/3 | 0.0441 | 0 | 68 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.537 | 0.209 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.043 | 0 | 68 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.542 | 0.215 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0442 | 0 | 68 | 28 | 16 | 0.007 | 0.0001 | 0.001 | 12 | 0.541 | 0.213 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0429 | 0 | 68 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 12 | 0.542 | 0.213 |

### `test_ac3_006_acceso_login_con_sesion_activa`

| Campo | Valor |
| --- | --- |
| Salud | 58/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Acceso a la puerta de inicio de sesión con una sesión ya activa (verificar un comportamiento seguro y sin elevación de privilegios cuando ya existe una sesión abierta del mismo rol o de otro) |
| Nota | Considera la arquitectura de puertas separadas por rol definida en `src/oev/urls.py` y `docs/diagramas.md`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.078 | 0.0618 | 0.0678 | 0.0693 | 0.0678 | Mediana | 0.0799 | 16 |
| Verificación | 0 | 0 | 0 | 2.4e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 69 | 54 | 63 | 62.6 | 59 | Mín. especial | 69 | 0 |
| Lectura | 36 | 26 | 34 | 32.7 | 30 | Mín. especial | 37 | 14 |
| Escritura | 13 | 12 | 13 | 12.9 | 13 | Mediana | 13 | 100 |
| T. DB total | 0.013 | 0.009 | 0.013 | 0.0125 | 0.013 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000202 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 2 | 4 | 3.74 | ≤2 | Absoluta | 6 | 75 |
| Mem. peak | 1.13 | 0.996 | 1.06 | 1.08 | 0.996 | Mín. especial | 1.18 | 26 |
| Mem. final | 0.861 | 0.737 | 0.793 | 0.812 | 0.737 | Mín. especial | 0.907 | 27 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Área académica activa (`"Informática"`).<br>✓ Usuario A activo con rol `Solicitante` y el área activa (`solicitante@uach.cl`).<br>✓ Usuario B activo solo con rol `Validador` (`validador@uach.cl`).<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Escenario 1: autenticar al Usuario A (`client.force_login(usuario_a)`)<br>✓ y realizar `GET` a `/solicitante/entrar/`, `/` y `/solicitar/`.<br>===================<br>✓ Escenario 2: cerrar sesión y autenticar al Usuario B (`client.force_login(usuario_b)`)<br>✓ y realizar `GET` a `/solicitante/entrar/` y `/solicitar/`.<br>=================== | ===================<br>✓ Escenario 1: `GET /solicitante/entrar/` responde de forma controlada (`200` o `302`)<br>✓ y la sesión del Usuario A permanece íntegra.<br>✓ Escenario 1: `GET /` redirige (`302`) a `/solicitar/`.<br>✓ Escenario 1: `GET /solicitar/` responde código HTTP `200 OK`.<br>===================<br>✓ Escenario 2: `GET /solicitante/entrar/` responde código HTTP `200 OK` mostrando el formulario de ingreso.<br>✓ Escenario 2: `GET /solicitar/` niega el acceso redirigiendo (`302`) a `/solicitante/entrar/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 852–910)_

```python
def test_ac3_006_acceso_login_con_sesion_activa(fases):
    """[AC3-006] Acceso a la puerta de ingreso con una sesión ya activa, del mismo rol y de otro."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Área académica activa (`"Informática"`).
        area = Area.objects.create(nombre="Informática", activa=True)
        # Usuario A activo con rol `Solicitante` y el área activa (`solicitante@uach.cl`).
        usuario_a = _crear_usuario("solicitante@uach.cl", "ClaveValida123", roles=[Rol.SOLICITANTE], areas=[area])
        # Usuario B activo solo con rol `Validador` (`validador@uach.cl`).
        usuario_b = _crear_usuario("validador@uach.cl", "ClaveValida123", roles=[Rol.VALIDADOR])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Escenario 1: autenticar al Usuario A (`client.force_login(usuario_a)`)
            client.force_login(usuario_a)
            # y realizar `GET` a `/solicitante/entrar/`, `/` y `/solicitar/`.
            puerta_a = client.get(url)
            sesion_a = client.session.get("_auth_user_id")
            raiz_a = client.get("/")
            panel_a = client.get("/solicitar/")
            # Escenario 2: cerrar sesión y autenticar al Usuario B (`client.force_login(usuario_b)`)
            client.logout()
            client.force_login(usuario_b)
            # y realizar `GET` a `/solicitante/entrar/` y `/solicitar/`.
            puerta_b = client.get(url)
            estructura_b = _extraer_estructura(puerta_b.content.decode("utf-8"))
            panel_b = client.get("/solicitar/")

        with fases.verificacion():
            # Escenario 1: `GET /solicitante/entrar/` responde de forma controlada (`200` o `302`)
            assert puerta_a.status_code in (200, 302)
            # y la sesión del Usuario A permanece íntegra.
            assert sesion_a == str(usuario_a.pk)
            # Escenario 1: `GET /` redirige (`302`) a `/solicitar/`.
            assert raiz_a.status_code == 302
            assert raiz_a["Location"] == "/solicitar/"
            # Escenario 1: `GET /solicitar/` responde código HTTP `200 OK`.
            assert panel_a.status_code == 200
            # Escenario 2: `GET /solicitante/entrar/` responde código HTTP `200 OK` mostrando el formulario de ingreso.
            assert puerta_b.status_code == 200
            assert _formulario(estructura_b) is not None
            # Escenario 2: `GET /solicitar/` niega el acceso redirigiendo (`302`) a `/solicitante/entrar/`.
            assert panel_b.status_code == 302
            assert panel_b["Location"].startswith("/solicitante/entrar/")
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios y el área de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()
            area.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0679 | 0 | 54 | 26 | 12 | 0.012 | 0.0002 | 0.001 | 2 | 1.06 | 0.793 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0679 | 0 | 54 | 26 | 12 | 0.012 | 0.0002 | 0.001 | 2 | 1.06 | 0.794 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0678 | 0 | 54 | 26 | 12 | 0.012 | 0.0002 | 0.001 | 2 | 1.06 | 0.793 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0645 | 0 | 63 | 34 | 13 | 0.011 | 0.0002 | 0.001 | 5 | 0.998 | 0.739 |
| `c439918` | 2026-12-14 | 3/3 | 0.0645 | 0 | 63 | 34 | 13 | 0.011 | 0.0002 | 0.001 | 5 | 0.997 | 0.738 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0645 | 0 | 63 | 34 | 13 | 0.011 | 0.0002 | 0.001 | 5 | 0.996 | 0.737 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0676 | 0 | 66 | 37 | 13 | 0.016 | 0.0002 | 0.001 | 6 | 1.03 | 0.764 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0669 | 0 | 66 | 37 | 13 | 0.012 | 0.0002 | 0.001 | 6 | 1.02 | 0.764 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0682 | 0 | 66 | 37 | 13 | 0.012 | 0.0002 | 0.001 | 6 | 1.03 | 0.765 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0618 | 0 | 59 | 30 | 13 | 0.009 | 0.0002 | 0.001 | 3 | 1.02 | 0.747 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0626 | 0 | 59 | 30 | 13 | 0.013 | 0.0002 | 0.001 | 3 | 1.02 | 0.747 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0626 | 0 | 59 | 30 | 13 | 0.014 | 0.0002 | 0.001 | 3 | 1.03 | 0.757 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0624 | 0 | 59 | 30 | 13 | 0.011 | 0.0002 | 0.001 | 3 | 1.02 | 0.755 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0624 | 0 | 59 | 30 | 13 | 0.011 | 0.0002 | 0.001 | 3 | 1.02 | 0.755 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0624 | 0 | 59 | 30 | 13 | 0.011 | 0.0002 | 0.001 | 3 | 1.02 | 0.754 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0646 | 0 | 59 | 30 | 13 | 0.013 | 0.0002 | 0.001 | 3 | 1.04 | 0.774 |
| `528b490` | 2026-12-14 | 3/3 | 0.0644 | 0 | 59 | 30 | 13 | 0.011 | 0.0002 | 0.001 | 3 | 1.04 | 0.774 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0649 | 0 | 59 | 30 | 13 | 0.013 | 0.0002 | 0.001 | 3 | 1.04 | 0.774 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0634 | 0 | 59 | 30 | 13 | 0.009 | 0.0002 | 0.001 | 3 | 1.04 | 0.774 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0634 | 0 | 59 | 30 | 13 | 0.009 | 0.0002 | 0.001 | 3 | 1.04 | 0.775 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0634 | 0 | 59 | 30 | 13 | 0.009 | 0.0002 | 0.001 | 3 | 1.04 | 0.775 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0634 | 0 | 59 | 30 | 13 | 0.009 | 0.0002 | 0.001 | 3 | 1.04 | 0.775 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0641 | 0 | 59 | 30 | 13 | 0.012 | 0.0002 | 0.001 | 3 | 1.04 | 0.774 |
| `2865189` | 2026-12-14 | 5/5 | 0.0674 | 0 | 61 | 32 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.08 | 0.807 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0677 | 0 | 61 | 32 | 13 | 0.015 | 0.0002 | 0.001 | 4 | 1.08 | 0.808 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0693 | 0 | 62 | 33 | 13 | 0.014 | 0.0002 | 0.001 | 4 | 1.08 | 0.811 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0714 | 0 | 63 | 34 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.13 | 0.855 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0738 | 0 | 64 | 35 | 13 | 0.014 | 0.0002 | 0.001 | 4 | 1.13 | 0.863 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0752 | 0 | 64 | 35 | 13 | 0.014 | 0.0002 | 0.001 | 4 | 1.14 | 0.866 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0752 | 0 | 64 | 35 | 13 | 0.014 | 0.0002 | 0.001 | 4 | 1.14 | 0.866 |
| `b706282` | 2026-12-14 | 5/5 | 0.0736 | 0 | 64 | 35 | 13 | 0.014 | 0.0002 | 0.001 | 4 | 1.14 | 0.867 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0757 | 0 | 64 | 35 | 13 | 0.016 | 0.0003 | 0.001 | 4 | 1.16 | 0.89 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0757 | 0 | 68 | 35 | 13 | 0.01 | 0.0001 | 0.001 | 4 | 1.16 | 0.888 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0767 | 0 | 68 | 35 | 13 | 0.017 | 0.0003 | 0.001 | 4 | 1.16 | 0.892 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0746 | 0 | 68 | 35 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.17 | 0.9 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0768 | 0 | 69 | 36 | 13 | 0.012 | 0.0002 | 0.001 | 4 | 1.17 | 0.904 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0788 | 0 | 69 | 36 | 13 | 0.016 | 0.0002 | 0.001 | 4 | 1.17 | 0.904 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0784 | 0 | 69 | 36 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.18 | 0.907 |
| `725d165` | 2026-12-14 | 3/3 | 0.0784 | 0 | 69 | 36 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.17 | 0.904 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0796 | 0.0001 | 69 | 36 | 13 | 0.015 | 0.0002 | 0.001 | 4 | 1.12 | 0.855 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0799 | 0 | 69 | 36 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.13 | 0.861 |
| `50acfac` | 2026-12-14 | 3/3 | 0.078 | 0 | 69 | 36 | 13 | 0.013 | 0.0002 | 0.001 | 4 | 1.13 | 0.861 |

### `test_ac3_007_redireccion_coherente_multiples_roles`

| Campo | Valor |
| --- | --- |
| Salud | 85/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Redirección coherente para usuarios con múltiples roles (asegurar que el panel de destino respeta la puerta de entrada utilizada y la jerarquía de roles al entrar por la raíz) |
| Nota | Fiscaliza la separación entre destino de puerta al autenticarse y prioridad de redirección desde la raíz `/`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0446 | 0.044 | 0.0456 | 0.0454 | 0.0456 | Mediana | 0.047 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 63 | 57 | 57 | 58.4 | 57 | Mediana | 63 | 0 |
| Lectura | 33 | 33 | 33 | 33 | 33 | Mediana | 33 | 100 |
| Escritura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| T. DB total | 0.005 | 0.002 | 0.008 | 0.00869 | 0.008 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 0.000145 | 0.0001 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.538 | 0.533 | 0.548 | 0.545 | 0.533 | Mín. especial | 0.553 | 77 |
| Mem. final | 0.228 | 0.223 | 0.237 | 0.235 | 0.223 | Mín. especial | 0.243 | 77 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario multi-rol activo (`multirol@uach.cl`, clave `"ClaveValida123"`) con roles `Administrador`, `Validador` y `Solicitante`.<br>✓ Usuario multi-rol activo (`val_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Validador` y `Solicitante`.<br>✓ Usuario multi-rol activo (`apoyo_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Personal de apoyo` y `Solicitante`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar los usuarios de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Autenticar a cada usuario por `/solicitante/entrar/` mediante `POST`<br>✓ solicitar `GET /` con la sesión creada<br>✓ y cerrar sesión antes del siguiente usuario.<br>=================== | ===================<br>✓ Los tres ingresos por `/solicitante/entrar/` responden `204` con `HX-Redirect: /solicitar/`.<br>===================<br>✓ `multirol@uach.cl` es redirigido (`302`) desde `/` a `/configuracion/bloques/`.<br>✓ `val_sol@uach.cl` es redirigido (`302`) desde `/` a `/validador/`.<br>✓ `apoyo_sol@uach.cl` es redirigido (`302`) desde `/` a `/apoyo/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 913–962)_

```python
def test_ac3_007_redireccion_coherente_multiples_roles(fases):
    """[AC3-007] Redirección coherente para usuarios con múltiples roles."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario multi-rol activo (`multirol@uach.cl`, clave `"ClaveValida123"`) con roles `Administrador`, `Validador` y `Solicitante`.
        multirol = _crear_usuario(
            "multirol@uach.cl", "ClaveValida123", roles=[Rol.ADMINISTRADOR, Rol.VALIDADOR, Rol.SOLICITANTE],
        )
        # Usuario multi-rol activo (`val_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Validador` y `Solicitante`.
        val_sol = _crear_usuario("val_sol@uach.cl", "ClaveValida123", roles=[Rol.VALIDADOR, Rol.SOLICITANTE])
        # Usuario multi-rol activo (`apoyo_sol@uach.cl`, clave `"ClaveValida123"`) con roles `Personal de apoyo` y `Solicitante`.
        apoyo_sol = _crear_usuario("apoyo_sol@uach.cl", "ClaveValida123", roles=[Rol.APOYO, Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            resultados = []
            for usuario in (multirol, val_sol, apoyo_sol):
                # Autenticar a cada usuario por `/solicitante/entrar/` mediante `POST`
                login = client.post(url, {"username": usuario.email, "password": "ClaveValida123"})
                # solicitar `GET /` con la sesión creada
                resultados.append((login, client.get("/")))
                # y cerrar sesión antes del siguiente usuario.
                client.logout()

        with fases.verificacion():
            # Los tres ingresos por `/solicitante/entrar/` responden `204` con `HX-Redirect: /solicitar/`.
            assert [login.status_code for login, _ in resultados] == [204, 204, 204]
            assert [login.get("HX-Redirect") for login, _ in resultados] == ["/solicitar/"] * 3
            # `multirol@uach.cl` es redirigido (`302`) desde `/` a `/configuracion/bloques/`.
            assert resultados[0][1].status_code == 302
            assert resultados[0][1]["Location"] == "/configuracion/bloques/"
            # `val_sol@uach.cl` es redirigido (`302`) desde `/` a `/validador/`.
            assert resultados[1][1].status_code == 302
            assert resultados[1][1]["Location"] == "/validador/"
            # `apoyo_sol@uach.cl` es redirigido (`302`) desde `/` a `/apoyo/`.
            assert resultados[2][1].status_code == 302
            assert resultados[2][1]["Location"] == "/apoyo/"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            multirol.delete()
            val_sol.delete()
            apoyo_sol.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0456 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.544 | 0.234 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0444 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.544 | 0.234 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0444 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.544 | 0.234 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0459 | 0 | 57 | 33 | 12 | 0.012 | 0.0002 | 0.001 | 3 | 0.547 | 0.237 |
| `c439918` | 2026-12-14 | 3/3 | 0.0459 | 0 | 57 | 33 | 12 | 0.012 | 0.0002 | 0.001 | 3 | 0.548 | 0.237 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0459 | 0 | 57 | 33 | 12 | 0.012 | 0.0002 | 0.001 | 3 | 0.548 | 0.237 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0444 | 0 | 57 | 33 | 12 | 0.005 | 0.0001 | 0.001 | 3 | 0.546 | 0.237 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0456 | 0 | 57 | 33 | 12 | 0.011 | 0.0002 | 0.001 | 3 | 0.545 | 0.235 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.045 | 0 | 57 | 33 | 12 | 0.007 | 0.0001 | 0.001 | 3 | 0.547 | 0.237 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0456 | 0 | 57 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.546 | 0.236 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0447 | 0 | 57 | 33 | 12 | 0.007 | 0.0001 | 0.001 | 3 | 0.547 | 0.237 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0455 | 0 | 57 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.548 | 0.237 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0445 | 0 | 57 | 33 | 12 | 0.004 | 0.0001 | 0.001 | 3 | 0.548 | 0.238 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0445 | 0 | 57 | 33 | 12 | 0.004 | 0.0001 | 0.001 | 3 | 0.548 | 0.237 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0445 | 0 | 57 | 33 | 12 | 0.004 | 0.0001 | 0.001 | 3 | 0.548 | 0.238 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0456 | 0 | 57 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 3 | 0.548 | 0.237 |
| `528b490` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 3 | 0.548 | 0.237 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 3 | 0.548 | 0.238 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 3 | 0.549 | 0.239 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 3 | 0.548 | 0.238 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.014 | 0.0002 | 0.001 | 3 | 0.548 | 0.238 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.014 | 0.0002 | 0.001 | 3 | 0.548 | 0.238 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0455 | 0 | 57 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.548 | 0.237 |
| `2865189` | 2026-12-14 | 5/5 | 0.0466 | 0 | 57 | 33 | 12 | 0.007 | 0.0001 | 0.001 | 3 | 0.547 | 0.236 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.045 | 0 | 57 | 33 | 12 | 0.004 | 0.0001 | 0.001 | 3 | 0.551 | 0.241 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.044 | 0 | 57 | 33 | 12 | 0.002 | 0 | 0.001 | 3 | 0.551 | 0.24 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0455 | 0 | 57 | 33 | 12 | 0.012 | 0.0002 | 0.001 | 3 | 0.552 | 0.242 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0456 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.553 | 0.243 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.553 | 0.243 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0456 | 0 | 57 | 33 | 12 | 0.006 | 0.0001 | 0.001 | 3 | 0.553 | 0.243 |
| `b706282` | 2026-12-14 | 5/5 | 0.046 | 0 | 57 | 33 | 12 | 0.011 | 0.0002 | 0.001 | 3 | 0.552 | 0.241 |
| `e61af05` | 2026-12-14 | 3/3 | 0.046 | 0 | 57 | 33 | 12 | 0.011 | 0.0002 | 0.001 | 3 | 0.553 | 0.242 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0457 | 0 | 63 | 33 | 12 | 0.009 | 0.0001 | 0.001 | 3 | 0.534 | 0.223 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0457 | 0 | 63 | 33 | 12 | 0.009 | 0.0001 | 0.001 | 3 | 0.534 | 0.224 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0468 | 0 | 63 | 33 | 12 | 0.01 | 0.0002 | 0.001 | 3 | 0.535 | 0.225 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.047 | 0 | 63 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.534 | 0.224 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0458 | 0 | 63 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.533 | 0.223 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0458 | 0 | 63 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.533 | 0.223 |
| `725d165` | 2026-12-14 | 3/3 | 0.0448 | 0 | 63 | 33 | 12 | 0.008 | 0.0001 | 0.001 | 3 | 0.534 | 0.223 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0457 | 0 | 63 | 33 | 12 | 0.007 | 0.0001 | 0.001 | 3 | 0.537 | 0.227 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0446 | 0 | 63 | 33 | 12 | 0.005 | 0.0001 | 0.001 | 3 | 0.537 | 0.228 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0446 | 0 | 63 | 33 | 12 | 0.005 | 0.0001 | 0.001 | 3 | 0.538 | 0.228 |

### `test_ac4_001_contrasena_incorrecta_correo_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 85/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Contraseña incorrecta con correo registrado (confirmar que ante una clave errónea se rechaza el acceso y se informa el fallo sin revelar cuál campo fue incorrecto) |
| Nota | Happy Path del escenario de error de autenticación (AC4). `MENSAJE_GENERICO` es un literal del módulo de pruebas, no una constante del código bajo prueba. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0144 | 0.0144 | 0.0152 | 0.0152 | 0.0152 | Mediana | 0.0156 | 100 |
| Verificación | 0.0034 | 0.0032 | 0.0034 | 0.00339 | 0.0034 | Mediana | 0.0036 | 100 |
| Consultas DB | 10 | 8 | 8 | 8.59 | 8 | Mediana | 10 | 0 |
| Lectura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.002 | 0.002 | 0.003 | 0.00324 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0002 | 0.0002 | 0.0004 | 0.000394 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.274 | 0.269 | 0.279 | 0.278 | 0.269 | Mín. especial | 0.29 | 76 |
| Mem. final | 0.246 | 0.241 | 0.251 | 0.25 | 0.241 | Mín. especial | 0.262 | 76 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta999"`.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`<br>✓ sin cabecera `HX-Redirect`.<br>✓ Muestra en `<p class="error">` el texto `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."` (`MENSAJE_GENERICO`).<br>===================<br>✓ No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).<br>✓ El campo `intentos_fallidos` del usuario se incrementa de `0` a `1`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 965–999)_

```python
def test_ac4_001_contrasena_incorrecta_correo_registrado(fases):
    """[AC4-001] Contraseña incorrecta con correo registrado (Happy Path del error)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveIncorrecta999"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveIncorrecta999"})

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert response.status_code == 200
            # sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # Muestra en `<p class="error">` el texto `"Correo o contraseña incorrectos. Tras 5 intentos seguidos la cuenta se bloquea 15 minutos."` (`MENSAJE_GENERICO`).
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
            # El campo `intentos_fallidos` del usuario se incrementa de `0` a `1`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 1
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0144 | 0.0006 | 7 | 3 | 2 | 0.003 | 0.0004 | 0.001 | 0 | 0.271 | 0.244 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0148 | 0.0006 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.271 | 0.244 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0146 | 0.0007 | 7 | 3 | 2 | 0.003 | 0.0004 | 0.001 | 0 | 0.271 | 0.243 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0143 | 0.0006 | 7 | 3 | 2 | 0.003 | 0.0004 | 0.001 | 0 | 0.273 | 0.246 |
| `c439918` | 2026-12-14 | 0/2 | 0.015 | 0.0007 | 7 | 3 | 2 | 0.004 | 0.0006 | 0.001 | 0 | 0.273 | 0.246 |
| `fb76168` | 2026-12-14 | 0/2 | 0.015 | 0.0007 | 7 | 3 | 2 | 0.005 | 0.0007 | 0.001 | 0 | 0.273 | 0.246 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0144 | 0.0006 | 7 | 3 | 2 | 0.002 | 0.0003 | 0.001 | 0 | 0.273 | 0.245 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0144 | 0.0006 | 7 | 3 | 2 | 0.002 | 0.0003 | 0.001 | 0 | 0.272 | 0.245 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0153 | 0.0032 | 8 | 4 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.275 | 0.247 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0153 | 0.0032 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.275 | 0.246 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0154 | 0.0034 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.276 | 0.247 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0152 | 0.0035 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.28 | 0.251 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0152 | 0.0034 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0152 | 0.0034 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0152 | 0.0034 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.015 | 0.0032 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.25 |
| `528b490` | 2026-12-14 | 3/3 | 0.015 | 0.0032 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.28 | 0.251 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0156 | 0.0035 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0151 | 0.0035 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0151 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0151 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0151 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.279 | 0.251 |
| `94b675a` | 2026-12-14 | 5/5 | 0.015 | 0.0032 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.28 | 0.251 |
| `2865189` | 2026-12-14 | 5/5 | 0.0151 | 0.0036 | 8 | 4 | 2 | 0.002 | 0.0003 | 0.001 | 1 | 0.28 | 0.251 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0153 | 0.0035 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.283 | 0.254 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.015 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.283 | 0.254 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0151 | 0.0035 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.283 | 0.254 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0153 | 0.0034 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.285 | 0.256 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0154 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.29 | 0.262 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0152 | 0.0033 | 8 | 4 | 2 | 0.003 | 0.0004 | 0.001 | 1 | 0.29 | 0.262 |
| `b706282` | 2026-12-14 | 5/5 | 0.0154 | 0.0035 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.289 | 0.26 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0154 | 0.0035 | 8 | 4 | 2 | 0.004 | 0.0005 | 0.001 | 1 | 0.289 | 0.26 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0154 | 0.0035 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.269 | 0.241 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0154 | 0.0035 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.27 | 0.241 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0155 | 0.0034 | 10 | 4 | 2 | 0.004 | 0.0004 | 0.001 | 1 | 0.269 | 0.241 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.015 | 0.0035 | 10 | 4 | 2 | 0.003 | 0.0003 | 0.001 | 1 | 0.269 | 0.241 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0155 | 0.0035 | 10 | 4 | 2 | 0.004 | 0.0004 | 0.001 | 1 | 0.27 | 0.242 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0155 | 0.0035 | 10 | 4 | 2 | 0.004 | 0.0004 | 0.001 | 1 | 0.27 | 0.241 |
| `725d165` | 2026-12-14 | 3/3 | 0.0155 | 0.0035 | 10 | 4 | 2 | 0.004 | 0.0004 | 0.001 | 1 | 0.27 | 0.241 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0152 | 0.0033 | 10 | 4 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.274 | 0.246 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0144 | 0.0034 | 10 | 4 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.274 | 0.246 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0144 | 0.0034 | 10 | 4 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.274 | 0.246 |

### `test_ac4_002_sensibilidad_mayusculas_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 84/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Sensibilidad a mayúsculas y minúsculas en la contraseña (garantizar que la validación de la clave distingue exactamente la capitalización sin filtrar pistas en el error) |
| Nota | Confirma que, a diferencia del correo electrónico, la contraseña es estrictamente sensible a mayúsculas y minúsculas. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0254 | 0.0237 | 0.0241 | 0.0244 | 0.0241 | Mediana | 0.0259 | 100 |
| Verificación | 0.0026 | 0.0025 | 0.0027 | 0.00265 | 0.0027 | Mediana | 0.0028 | 100 |
| Consultas DB | 24 | 18 | 18 | 19.8 | 18 | Mediana | 24 | 0 |
| Lectura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.002 | 0.002 | 0.0035 | 0.00321 | 0.0035 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000168 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 9 | 9 | 9 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 0.363 | 0.357 | 0.366 | 0.365 | 0.357 | Mín. especial | 0.377 | 69 |
| Mem. final | 0.331 | 0.325 | 0.334 | 0.333 | 0.325 | Mín. especial | 0.344 | 68 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveMixta2026"`) con rol `Solicitante`.<br>✓ Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"` y `"cLAVEmIXTA2026"`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y cada variante de contraseña.<br>=================== | ===================<br>✓ Cada intento retorna código HTTP `200 OK` sin cabecera `HX-Redirect`.<br>✓ Cada intento muestra el mensaje de error genérico.<br>✓ No se crea sesión autenticada en ninguno de los intentos.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1002–1035)_

```python
def test_ac4_002_sensibilidad_mayusculas_contrasena(fases):
    """[AC4-002] La contraseña distingue mayúsculas y minúsculas."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveMixta2026"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveMixta2026", roles=[Rol.SOLICITANTE])
        # Variantes de capitalización errónea: `"clavemixta2026"`, `"CLAVEMIXTA2026"` y `"cLAVEmIXTA2026"`.
        variantes = ["clavemixta2026", "CLAVEMIXTA2026", "cLAVEmIXTA2026"]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y cada variante de contraseña.
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": v}) for v in variantes]

        with fases.verificacion():
            for variante, response in zip(variantes, respuestas):
                # Cada intento retorna código HTTP `200 OK` sin cabecera `HX-Redirect`.
                assert response.status_code == 200, variante
                assert not response.has_header("HX-Redirect"), variante
                # Cada intento muestra el mensaje de error genérico.
                assert _mensaje_error(response) == MENSAJE_GENERICO, variante
            # No se crea sesión autenticada en ninguno de los intentos.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0224 | 0.0006 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.354 | 0.322 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0232 | 0.0006 | 15 | 9 | 4 | 0.006 | 0.0004 | 0.001 | 6 | 0.354 | 0.323 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0233 | 0.0006 | 15 | 9 | 4 | 0.006 | 0.0004 | 0.001 | 6 | 0.354 | 0.322 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0228 | 0.0006 | 15 | 9 | 4 | 0.005 | 0.0003 | 0.001 | 6 | 0.356 | 0.325 |
| `c439918` | 2026-12-14 | 0/2 | 0.0246 | 0.0006 | 15 | 9 | 4 | 0.006 | 0.0004 | 0.001 | 6 | 0.356 | 0.325 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0243 | 0.0006 | 15 | 9 | 4 | 0.006 | 0.0004 | 0.001 | 6 | 0.356 | 0.325 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0227 | 0.0005 | 15 | 9 | 4 | 0.004 | 0.0003 | 0.001 | 6 | 0.356 | 0.324 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0229 | 0.0006 | 15 | 9 | 4 | 0.003 | 0.0002 | 0.001 | 6 | 0.355 | 0.324 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.024 | 0.0025 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.362 | 0.329 |
| `78208b6` | 2026-12-14 | 5/5 | 0.025 | 0.0026 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.362 | 0.329 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0245 | 0.0026 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.362 | 0.329 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0241 | 0.0025 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.366 | 0.334 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0241 | 0.0025 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.367 | 0.334 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0241 | 0.0025 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.367 | 0.334 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0241 | 0.0025 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.367 | 0.334 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0239 | 0.0028 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.366 | 0.334 |
| `528b490` | 2026-12-14 | 3/3 | 0.0239 | 0.0028 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.366 | 0.334 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0237 | 0.0028 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.366 | 0.334 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0237 | 0.0028 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.366 | 0.334 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0237 | 0.0028 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.367 | 0.334 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0237 | 0.0028 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.366 | 0.334 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0237 | 0.0028 | 18 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.366 | 0.334 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0239 | 0.0027 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.367 | 0.334 |
| `2865189` | 2026-12-14 | 5/5 | 0.0242 | 0.0028 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.367 | 0.334 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0239 | 0.0026 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.37 | 0.337 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0238 | 0.0025 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.369 | 0.337 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0242 | 0.0026 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.37 | 0.337 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0242 | 0.0027 | 18 | 12 | 4 | 0.003 | 0.0002 | 0.001 | 9 | 0.372 | 0.339 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0246 | 0.0025 | 18 | 12 | 4 | 0.005 | 0.0003 | 0.001 | 9 | 0.376 | 0.344 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0244 | 0.0025 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.376 | 0.344 |
| `b706282` | 2026-12-14 | 5/5 | 0.0237 | 0.0027 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.376 | 0.343 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0237 | 0.0027 | 18 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.377 | 0.344 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0247 | 0.0027 | 24 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.357 | 0.325 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0247 | 0.0027 | 24 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.357 | 0.325 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0257 | 0.0027 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.358 | 0.326 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0248 | 0.0025 | 24 | 12 | 4 | 0.003 | 0.0001 | 0.001 | 9 | 0.357 | 0.325 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0259 | 0.0027 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.357 | 0.325 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0259 | 0.0027 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.357 | 0.326 |
| `725d165` | 2026-12-14 | 3/3 | 0.0249 | 0.0027 | 24 | 12 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.357 | 0.325 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0249 | 0.0027 | 24 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.363 | 0.332 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0254 | 0.0026 | 24 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.363 | 0.331 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0254 | 0.0026 | 24 | 12 | 4 | 0.002 | 0.0001 | 0.001 | 9 | 0.363 | 0.331 |

### `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

| Campo | Valor |
| --- | --- |
| Salud | 94/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Correo no registrado y combinación de credenciales incorrectas (verificar que el sistema rechaza cuentas inexistentes con el mismo aviso genérico que ante una clave errónea) |
| Nota | Complementa la cobertura de entradas no registradas antes de la comparación de enumeración de usuarios. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0179 | 0.017 | 0.0175 | 0.0175 | 0.0175 | Mediana | 0.018 | 100 |
| Verificación | 0.0033 | 0.0031 | 0.0034 | 0.00343 | 0.0034 | Mediana | 0.0037 | 100 |
| Consultas DB | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.001 | 0.001 | 0.003 | 0.00279 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0003 | 0.000279 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.31 | 0.304 | 0.314 | 0.313 | 0.304 | Mín. especial | 0.326 | 72 |
| Mem. final | 0.281 | 0.275 | 0.286 | 0.285 | 0.275 | Mín. especial | 0.296 | 72 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Caso A: enviar `POST` a `/solicitante/entrar/` con `username="inexistente@uach.cl"` y `password="ClaveCorrecta123"`.<br>✓ Caso B: enviar `POST` a `/solicitante/entrar/` con `username="otro.inexistente@uach.cl"` y `password="CualquierClave123"`.<br>=================== | ===================<br>✓ Ambos casos retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.<br>✓ Ambos casos muestran el mensaje de error genérico, sin indicar que el correo no existe.<br>✓ No se crea sesión autenticada.<br>✓ El contador `intentos_fallidos` del usuario existente permanece en `0`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1038–1074)_

```python
def test_ac4_003_correo_no_registrado_y_ambos_incorrectos(fases):
    """[AC4-003] Correo no registrado y combinación de credenciales incorrectas."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Caso A: enviar `POST` a `/solicitante/entrar/` con `username="inexistente@uach.cl"` y `password="ClaveCorrecta123"`.
            caso_a = client.post(url, {"username": "inexistente@uach.cl", "password": "ClaveCorrecta123"})
            # Caso B: enviar `POST` a `/solicitante/entrar/` con `username="otro.inexistente@uach.cl"` y `password="CualquierClave123"`.
            caso_b = client.post(url, {"username": "otro.inexistente@uach.cl", "password": "CualquierClave123"})

        with fases.verificacion():
            for response in (caso_a, caso_b):
                # Ambos casos retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
                assert response.status_code == 200
                assert not response.has_header("HX-Redirect")
                # Ambos casos muestran el mensaje de error genérico, sin indicar que el correo no existe.
                assert _mensaje_error(response) == MENSAJE_GENERICO
            # No se crea sesión autenticada.
            assert "_auth_user_id" not in client.session
            # El contador `intentos_fallidos` del usuario existente permanece en `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0146 | 0.0006 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.274 | 0.248 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0148 | 0.0006 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.274 | 0.248 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0153 | 0.0006 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.274 | 0.248 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0145 | 0.0006 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.273 | 0.248 |
| `c439918` | 2026-12-14 | 0/2 | 0.0157 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.273 | 0.248 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0159 | 0.0006 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.273 | 0.248 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0147 | 0.0006 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.271 | 0.246 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0148 | 0.0006 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.271 | 0.246 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0176 | 0.0031 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.31 | 0.281 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0176 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.31 | 0.281 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0177 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.31 | 0.281 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.017 | 0.0034 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.314 | 0.285 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0178 | 0.0037 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.285 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0175 | 0.0037 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.285 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0175 | 0.0036 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.285 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0174 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.286 |
| `528b490` | 2026-12-14 | 3/3 | 0.0174 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.286 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0175 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.315 | 0.286 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0173 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.315 | 0.286 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0173 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.315 | 0.286 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0173 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.315 | 0.286 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0173 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.314 | 0.286 |
| `94b675a` | 2026-12-14 | 5/5 | 0.017 | 0.0035 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.315 | 0.287 |
| `2865189` | 2026-12-14 | 5/5 | 0.0175 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.315 | 0.287 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0174 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.318 | 0.289 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0175 | 0.0033 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.318 | 0.289 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0174 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.318 | 0.289 |
| `29a9106` | 2026-12-14 | 5/5 | 0.018 | 0.0035 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.32 | 0.291 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0178 | 0.0035 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.325 | 0.296 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0178 | 0.0035 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.326 | 0.296 |
| `b706282` | 2026-12-14 | 5/5 | 0.0176 | 0.0035 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.324 | 0.296 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0176 | 0.0035 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.324 | 0.295 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0173 | 0.0035 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.304 | 0.276 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0173 | 0.0035 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.304 | 0.276 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0172 | 0.0034 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.305 | 0.276 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0177 | 0.0036 | 9 | 6 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.304 | 0.275 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0174 | 0.0035 | 9 | 6 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.304 | 0.276 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0174 | 0.0035 | 9 | 6 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.304 | 0.276 |
| `725d165` | 2026-12-14 | 3/3 | 0.0174 | 0.0035 | 9 | 6 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.304 | 0.276 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0175 | 0.0034 | 9 | 6 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.31 | 0.281 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0179 | 0.0033 | 9 | 6 | 1 | 0.001 | 0.0001 | 0.001 | 1 | 0.31 | 0.281 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0179 | 0.0033 | 9 | 6 | 1 | 0.001 | 0.0001 | 0.001 | 1 | 0.31 | 0.281 |

### `test_ac4_004_prevencion_enumeracion_usuarios`

| Campo | Valor |
| --- | --- |
| Salud | 85/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Prevención de enumeración de usuarios (asegurar que las respuestas entre cuentas existentes e inexistentes sean indistinguibles para impedir descubrir correos registrados) |
| Nota | Fiscaliza la defensa anti-enumeración (CWE-204) a nivel de código de estado, mensaje y estructura DOM. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0189 | 0.0183 | 0.0188 | 0.0189 | 0.0188 | Mediana | 0.0192 | 100 |
| Verificación | 0.0004 | 0.0003 | 0.0003 | 0.000321 | 0.0003 | Mediana | 0.0004 | 100 |
| Consultas DB | 13 | 11 | 11 | 11.6 | 11 | Mediana | 13 | 0 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.002 | 0.002 | 0.003 | 0.00321 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0002 | 0.0002 | 0.0003 | 0.000306 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.32 | 0.315 | 0.325 | 0.324 | 0.315 | Mín. especial | 0.336 | 76 |
| Mem. final | 0.288 | 0.282 | 0.292 | 0.291 | 0.282 | Mín. especial | 0.303 | 71 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`registrado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="registrado@uach.cl"` y `password="ClaveErronea"`.<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="noexiste@uach.cl"` y `password="ClaveErronea"`.<br>✓ Normalizar ambas respuestas reemplazando el token CSRF y el valor reflejado del campo `username`.<br>=================== | ===================<br>✓ Ambas respuestas tienen el mismo código HTTP `200`.<br>✓ Ambas respuestas usan la plantilla `personas/_formulario_ingreso.html`<br>✓ y carecen de cabecera `HX-Redirect`.<br>===================<br>✓ El mensaje de error es idéntico en ambas y corresponde al texto genérico.<br>✓ El HTML normalizado de ambas respuestas es idéntico.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1077–1116)_

```python
def test_ac4_004_prevencion_enumeracion_usuarios(fases):
    """[AC4-004] Respuestas indistinguibles entre cuenta existente y cuenta inexistente (CWE-204)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`registrado@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("registrado@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="registrado@uach.cl"` y `password="ClaveErronea"`.
            registrado = client.post(url, {"username": "registrado@uach.cl", "password": "ClaveErronea"})
            # Enviar `POST` a `/solicitante/entrar/` con `username="noexiste@uach.cl"` y `password="ClaveErronea"`.
            inexistente = client.post(url, {"username": "noexiste@uach.cl", "password": "ClaveErronea"})
            # Normalizar ambas respuestas reemplazando el token CSRF y el valor reflejado del campo `username`.
            html_registrado = _normalizar(registrado.content.decode("utf-8"))
            html_inexistente = _normalizar(inexistente.content.decode("utf-8"))

        with fases.verificacion():
            # Ambas respuestas tienen el mismo código HTTP `200`.
            assert registrado.status_code == inexistente.status_code == 200
            # Ambas respuestas usan la plantilla `personas/_formulario_ingreso.html`
            for response in (registrado, inexistente):
                assert "personas/_formulario_ingreso.html" in [t.name for t in response.templates]
                # y carecen de cabecera `HX-Redirect`.
                assert not response.has_header("HX-Redirect")
            # El mensaje de error es idéntico en ambas y corresponde al texto genérico.
            assert _mensaje_error(registrado) == _mensaje_error(inexistente) == MENSAJE_GENERICO
            # El HTML normalizado de ambas respuestas es idéntico.
            assert html_registrado == html_inexistente
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0169 | 0.0007 | 9 | 5 | 2 | 0.003 | 0.0003 | 0.001 | 0 | 0.313 | 0.283 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0177 | 0.0007 | 9 | 5 | 2 | 0.004 | 0.0004 | 0.001 | 0 | 0.313 | 0.282 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0177 | 0.0008 | 9 | 5 | 2 | 0.004 | 0.0004 | 0.001 | 0 | 0.313 | 0.283 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0172 | 0.0007 | 9 | 5 | 2 | 0.005 | 0.0006 | 0.001 | 0 | 0.316 | 0.285 |
| `c439918` | 2026-12-14 | 0/2 | 0.0187 | 0.0008 | 9 | 5 | 2 | 0.005 | 0.0006 | 0.001 | 0 | 0.316 | 0.285 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0189 | 0.0008 | 9 | 5 | 2 | 0.004 | 0.0004 | 0.001 | 0 | 0.315 | 0.285 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0174 | 0.0007 | 9 | 5 | 2 | 0.004 | 0.0004 | 0.001 | 0 | 0.314 | 0.284 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0169 | 0.0007 | 9 | 5 | 2 | 0.003 | 0.0003 | 0.001 | 0 | 0.314 | 0.283 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.321 | 0.288 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0186 | 0.0004 | 11 | 7 | 2 | 0.005 | 0.0005 | 0.001 | 2 | 0.32 | 0.287 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0187 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.321 | 0.288 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0186 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.326 | 0.293 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0187 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.324 | 0.292 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0187 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.325 | 0.292 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0187 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.325 | 0.292 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.019 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.324 | 0.292 |
| `528b490` | 2026-12-14 | 3/3 | 0.019 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.325 | 0.292 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0191 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.325 | 0.293 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0191 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.325 | 0.292 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.325 | 0.292 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.325 | 0.292 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.325 | 0.292 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0187 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.325 | 0.293 |
| `2865189` | 2026-12-14 | 5/5 | 0.0189 | 0.0003 | 11 | 7 | 2 | 0.004 | 0.0004 | 0.001 | 2 | 0.325 | 0.292 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0192 | 0.0003 | 11 | 7 | 2 | 0.005 | 0.0005 | 0.001 | 2 | 0.329 | 0.296 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0183 | 0.0003 | 11 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.329 | 0.296 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0186 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.328 | 0.295 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.331 | 0.298 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0191 | 0.0004 | 11 | 7 | 2 | 0.005 | 0.0005 | 0.001 | 2 | 0.336 | 0.303 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0191 | 0.0003 | 11 | 7 | 2 | 0.005 | 0.0005 | 0.001 | 2 | 0.336 | 0.302 |
| `b706282` | 2026-12-14 | 5/5 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.335 | 0.302 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0188 | 0.0003 | 11 | 7 | 2 | 0.003 | 0.0003 | 0.001 | 2 | 0.335 | 0.302 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0192 | 0.0004 | 13 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.315 | 0.282 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0192 | 0.0004 | 13 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.315 | 0.282 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0191 | 0.0004 | 13 | 7 | 2 | 0.003 | 0.0002 | 0.001 | 2 | 0.315 | 0.283 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0188 | 0.0003 | 13 | 7 | 2 | 0.003 | 0.0002 | 0.001 | 2 | 0.315 | 0.282 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0189 | 0.0003 | 13 | 7 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.315 | 0.283 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0189 | 0.0003 | 13 | 7 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.316 | 0.283 |
| `725d165` | 2026-12-14 | 3/3 | 0.0189 | 0.0003 | 13 | 7 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.316 | 0.283 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0188 | 0.0003 | 13 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.321 | 0.288 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0189 | 0.0004 | 13 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.32 | 0.288 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0189 | 0.0004 | 13 | 7 | 2 | 0.002 | 0.0002 | 0.001 | 2 | 0.32 | 0.288 |

### `test_ac4_005_envio_campos_vacios_o_incompletos`

| Campo | Valor |
| --- | --- |
| Salud | 85/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Envío del formulario con campos vacíos o incompletos (garantizar que la validación en servidor rechaza entradas incompletas de forma segura si se eluden los controles del navegador) |
| Nota | Verifica que la validación del servidor no dependa exclusivamente del atributo HTML `required`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.023 | 0.0218 | 0.0222 | 0.0223 | 0.0222 | Mediana | 0.0231 | 100 |
| Verificación | 0.0028 | 0.0025 | 0.0028 | 0.00274 | 0.0028 | Mediana | 0.0029 | 100 |
| Consultas DB | 15 | 13 | 13 | 13.6 | 13 | Mediana | 15 | 0 |
| Lectura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00321 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0002 | 0.0002 | 0.0002 | 0.000238 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.385 | 0.379 | 0.389 | 0.388 | 0.379 | Mín. especial | 0.4 | 71 |
| Mem. final | 0.356 | 0.351 | 0.36 | 0.359 | 0.351 | Mín. especial | 0.372 | 74 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Combinaciones incompletas: ambos vacíos, solo correo, solo contraseña y solo espacios en blanco.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con cada combinación, directo al servidor.<br>=================== | ===================<br>✓ Cada petición retorna código HTTP `200 OK` (nunca `500` ni `204`).<br>✓ Cada petición muestra el mensaje de error genérico.<br>✓ Ninguna petición genera cabecera `HX-Redirect` hacia el panel.<br>✓ No se crea sesión autenticada.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1119–1158)_

```python
def test_ac4_005_envio_campos_vacios_o_incompletos(fases):
    """[AC4-005] Envío con campos vacíos o incompletos eludiendo la validación del navegador."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Combinaciones incompletas: ambos vacíos, solo correo, solo contraseña y solo espacios en blanco.
        combinaciones = [
            {"username": "", "password": ""},
            {"username": "solicitante@uach.cl", "password": ""},
            {"username": "", "password": "ClaveCorrecta123"},
            {"username": "   ", "password": "   "},
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con cada combinación, directo al servidor.
            respuestas = [client.post(url, datos) for datos in combinaciones]

        with fases.verificacion():
            for datos, response in zip(combinaciones, respuestas):
                # Cada petición retorna código HTTP `200 OK` (nunca `500` ni `204`).
                assert response.status_code == 200, datos
                # Cada petición muestra el mensaje de error genérico.
                assert _mensaje_error(response) == MENSAJE_GENERICO, datos
                # Ninguna petición genera cabecera `HX-Redirect` hacia el panel.
                assert not response.has_header("HX-Redirect"), datos
            # No se crea sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0196 | 0.0006 | 9 | 5 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.369 | 0.347 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0202 | 0.0006 | 9 | 5 | 2 | 0.004 | 0.0004 | 0.001 | 1 | 0.369 | 0.346 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0199 | 0.0006 | 9 | 5 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.369 | 0.346 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0192 | 0.0006 | 9 | 5 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.371 | 0.349 |
| `c439918` | 2026-12-14 | 0/2 | 0.0211 | 0.0006 | 9 | 5 | 2 | 0.007 | 0.0008 | 0.001 | 1 | 0.371 | 0.349 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0213 | 0.0007 | 9 | 5 | 2 | 0.006 | 0.0007 | 0.001 | 1 | 0.371 | 0.349 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0192 | 0.0006 | 9 | 5 | 2 | 0.002 | 0.0002 | 0.001 | 1 | 0.37 | 0.347 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0196 | 0.0006 | 9 | 5 | 2 | 0.005 | 0.0006 | 0.001 | 1 | 0.37 | 0.348 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0225 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.383 | 0.354 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0222 | 0.0028 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.382 | 0.354 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0226 | 0.0026 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.383 | 0.354 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0221 | 0.0028 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.389 | 0.36 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0218 | 0.0029 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.388 | 0.36 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0218 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.389 | 0.36 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0218 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.388 | 0.359 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0221 | 0.0029 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.389 | 0.36 |
| `528b490` | 2026-12-14 | 3/3 | 0.0221 | 0.0029 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.389 | 0.36 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0218 | 0.0025 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.389 | 0.361 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0218 | 0.0025 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.389 | 0.361 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0218 | 0.0025 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.389 | 0.361 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0218 | 0.0025 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.389 | 0.36 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0218 | 0.0025 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.389 | 0.36 |
| `94b675a` | 2026-12-14 | 5/5 | 0.022 | 0.0028 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.389 | 0.361 |
| `2865189` | 2026-12-14 | 5/5 | 0.0219 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.388 | 0.36 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0223 | 0.0027 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.392 | 0.363 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0218 | 0.0028 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.392 | 0.364 |
| `da01bef` | 2026-12-14 | 5/5 | 0.022 | 0.0028 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.393 | 0.364 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0227 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.394 | 0.366 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0227 | 0.0027 | 13 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.4 | 0.372 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0227 | 0.0027 | 13 | 9 | 2 | 0.002 | 0.0002 | 0.001 | 5 | 0.4 | 0.372 |
| `b706282` | 2026-12-14 | 5/5 | 0.0224 | 0.0028 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.399 | 0.37 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0224 | 0.0028 | 13 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.399 | 0.37 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0221 | 0.0029 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.379 | 0.351 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0221 | 0.0029 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.379 | 0.351 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0227 | 0.0029 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.38 | 0.352 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0227 | 0.0028 | 15 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.38 | 0.352 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0228 | 0.0028 | 15 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.38 | 0.351 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0228 | 0.0028 | 15 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.38 | 0.351 |
| `725d165` | 2026-12-14 | 3/3 | 0.0222 | 0.0028 | 15 | 9 | 2 | 0.004 | 0.0003 | 0.001 | 5 | 0.38 | 0.351 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0228 | 0.0028 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.385 | 0.357 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0231 | 0.0028 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.385 | 0.357 |
| `50acfac` | 2026-12-14 | 3/3 | 0.023 | 0.0028 | 15 | 9 | 2 | 0.003 | 0.0002 | 0.001 | 5 | 0.385 | 0.356 |

### `test_ac4_006_envio_correo_formato_invalido`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Envío con correo electrónico de formato inválido (asegurar que correos mal formados son rechazados de manera controlada en servidor sin provocar fallos internos) |
| Nota | Valida el rechazo seguro en backend cuando se elude la validación `type="email"` del navegador. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0289 | 0.0272 | 0.0282 | 0.0282 | 0.0282 | Mediana | 0.0295 | 100 |
| Verificación | 0.0029 | 0.0026 | 0.0029 | 0.00285 | 0.0029 | Mediana | 0.003 | 100 |
| Consultas DB | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Lectura | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00315 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000191 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.457 | 0.434 | 0.444 | 0.445 | 0.444 | Mediana | 0.457 | 0 |
| Mem. final | 0.427 | 0.404 | 0.413 | 0.415 | 0.413 | Mediana | 0.427 | 0 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Correos con formato inválido: sin arroba, sin usuario, sin dominio, doble arroba y dominio con espacios.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con cada correo inválido y `password="CualquierClave123"`.<br>=================== | ===================<br>✓ Cada petición retorna código HTTP `200 OK` sin error de servidor.<br>✓ Cada petición muestra el mensaje de error genérico sin cabecera `HX-Redirect`.<br>✓ No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1161–1196)_

```python
def test_ac4_006_envio_correo_formato_invalido(fases):
    """[AC4-006] Correos con formato inválido rechazados en servidor sin error interno."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Correos con formato inválido: sin arroba, sin usuario, sin dominio, doble arroba y dominio con espacios.
        correos_invalidos = [
            "usuario-sin-arroba",
            "@uach.cl",
            "usuario@",
            "usuario@@uach.cl",
            "usuario@dominio con espacios.cl",
        ]

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con cada correo inválido y `password="CualquierClave123"`.
            respuestas = [client.post(url, {"username": c, "password": "CualquierClave123"}) for c in correos_invalidos]

        with fases.verificacion():
            for correo, response in zip(correos_invalidos, respuestas):
                # Cada petición retorna código HTTP `200 OK` sin error de servidor.
                assert response.status_code == 200, correo
                # Cada petición muestra el mensaje de error genérico sin cabecera `HX-Redirect`.
                assert _mensaje_error(response) == MENSAJE_GENERICO, correo
                assert not response.has_header("HX-Redirect"), correo
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0241 | 0.0006 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.392 | 0.365 |
| `56b1819` | 2026-12-14 | 0/2 | 0.024 | 0.0006 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.393 | 0.366 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0242 | 0.0006 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.392 | 0.365 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0239 | 0.0006 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.393 | 0.366 |
| `c439918` | 2026-12-14 | 0/2 | 0.025 | 0.0007 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.394 | 0.367 |
| `fb76168` | 2026-12-14 | 0/2 | 0.025 | 0.0006 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.394 | 0.366 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0228 | 0.0006 | 10 | 10 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.391 | 0.364 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0235 | 0.0006 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.391 | 0.364 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0279 | 0.0028 | 18 | 15 | 1 | 0.004 | 0.0002 | 0.001 | 4 | 0.435 | 0.405 |
| `78208b6` | 2026-12-14 | 5/5 | 0.028 | 0.0027 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.434 | 0.404 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0284 | 0.0029 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.435 | 0.405 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.028 | 0.0028 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.44 | 0.41 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0286 | 0.003 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0282 | 0.003 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0282 | 0.003 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0283 | 0.0028 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.439 | 0.409 |
| `528b490` | 2026-12-14 | 3/3 | 0.0283 | 0.0028 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.44 | 0.41 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0282 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.442 | 0.412 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0278 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0278 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0273 | 0.0027 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.441 | 0.412 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0273 | 0.0027 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.44 | 0.411 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0275 | 0.0027 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `2865189` | 2026-12-14 | 5/5 | 0.0272 | 0.0027 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.441 | 0.411 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0276 | 0.0028 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.443 | 0.413 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0283 | 0.0028 | 18 | 15 | 1 | 0.004 | 0.0002 | 0.001 | 4 | 0.444 | 0.414 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0276 | 0.0026 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.444 | 0.414 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0282 | 0.0028 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.445 | 0.415 |
| `48375c8` | 2026-12-14 | 5/5 | 0.028 | 0.003 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.451 | 0.421 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0279 | 0.003 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.451 | 0.42 |
| `b706282` | 2026-12-14 | 5/5 | 0.0279 | 0.0029 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.45 | 0.42 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0279 | 0.0029 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.45 | 0.419 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0295 | 0.003 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.449 | 0.419 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0295 | 0.003 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.449 | 0.418 |
| `561bba1` | 2026-12-14 | 5/5 | 0.029 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.449 | 0.419 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0278 | 0.0027 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.45 | 0.42 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0286 | 0.0029 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.451 | 0.421 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0286 | 0.0029 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.451 | 0.421 |
| `725d165` | 2026-12-14 | 3/3 | 0.0286 | 0.0029 | 18 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 4 | 0.452 | 0.421 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0294 | 0.0028 | 18 | 15 | 1 | 0.002 | 0.0001 | 0.001 | 4 | 0.456 | 0.427 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0289 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.457 | 0.427 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0289 | 0.0029 | 18 | 15 | 1 | 0.003 | 0.0002 | 0.001 | 4 | 0.457 | 0.427 |

### `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

| Campo | Valor |
| --- | --- |
| Salud | 73/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Cuenta desactivada o sin rol Solicitante con credenciales correctas (impedir que la pantalla de ingreso revele si una cuenta está inactiva o qué roles posee) |
| Nota | Evita que la puerta `/solicitante/entrar/` actúe como oráculo de estado de cuenta o pertenencia de roles. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0297 | 0.0279 | 0.0291 | 0.0293 | 0.0291 | Mediana | 0.031 | 100 |
| Verificación | 0.0044 | 0.0041 | 0.0044 | 0.00437 | 0.0044 | Mediana | 0.0046 | 100 |
| Consultas DB | 26 | 21 | 21 | 22.5 | 21 | Mediana | 26 | 0 |
| Lectura | 17 | 16 | 16 | 16.3 | 16 | Mediana | 17 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.004 | 0.002 | 0.005 | 0.00526 | 0.005 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000229 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.385 | 0.378 | 0.385 | 0.385 | 0.379 | Mín. especial | 0.396 | 65 |
| Mem. final | 0.353 | 0.345 | 0.352 | 0.352 | 0.347 | Mín. especial | 0.363 | 63 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario A con rol `Solicitante` desactivado (`inactivo@uach.cl`, clave `"ClaveCorrecta123"`).<br>✓ Usuario B activo solo con rol `Validador` (`solo.validador@uach.cl`, clave `"ClaveCorrecta123"`).<br>✓ Usuario C activo sin roles (`sin.rol@uach.cl`, clave `"ClaveCorrecta123"`).<br>✓ Usuario D activo con rol `Solicitante` (`referencia@uach.cl`, clave `"ClaveCorrecta123"`).<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar los usuarios de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con la clave correcta de los usuarios A, B y C.<br>✓ Enviar `POST` con `password="ClaveIncorrecta"` para el usuario D como referencia del mensaje.<br>=================== | ===================<br>✓ Los intentos de A, B y C retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.<br>✓ No se crea sesión autenticada para ninguno de los tres usuarios.<br>===================<br>✓ El mensaje de error es idéntico al genérico de referencia.<br>✓ El mensaje no menciona `"desactivada"`, `"inactiva"`, `"rol"`, `"permisos"` ni `"autorizado"`.<br>===================<br>✓ Para los usuarios B y C, `intentos_fallidos` no se incrementa.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1199–1251)_

```python
def test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante(fases):
    """[AC4-007] Cuenta desactivada o sin rol Solicitante no se distingue de una clave errónea."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario A con rol `Solicitante` desactivado (`inactivo@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_a = _crear_usuario("inactivo@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE], is_active=False)
        # Usuario B activo solo con rol `Validador` (`solo.validador@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_b = _crear_usuario("solo.validador@uach.cl", "ClaveCorrecta123", roles=[Rol.VALIDADOR])
        # Usuario C activo sin roles (`sin.rol@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_c = _crear_usuario("sin.rol@uach.cl", "ClaveCorrecta123")
        # Usuario D activo con rol `Solicitante` (`referencia@uach.cl`, clave `"ClaveCorrecta123"`).
        usuario_d = _crear_usuario("referencia@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con la clave correcta de los usuarios A, B y C.
            respuestas = [
                client.post(url, {"username": u.email, "password": "ClaveCorrecta123"})
                for u in (usuario_a, usuario_b, usuario_c)
            ]
            # Enviar `POST` con `password="ClaveIncorrecta"` para el usuario D como referencia del mensaje.
            referencia = client.post(url, {"username": "referencia@uach.cl", "password": "ClaveIncorrecta"})

        with fases.verificacion():
            # Los intentos de A, B y C retornan código HTTP `200 OK` sin cabecera `HX-Redirect`.
            assert [r.status_code for r in respuestas] == [200, 200, 200]
            assert not any(r.has_header("HX-Redirect") for r in respuestas)
            # No se crea sesión autenticada para ninguno de los tres usuarios.
            assert "_auth_user_id" not in client.session
            # El mensaje de error es idéntico al genérico de referencia.
            assert _mensaje_error(referencia) == MENSAJE_GENERICO
            mensajes = [_mensaje_error(r) for r in respuestas]
            assert mensajes == [MENSAJE_GENERICO] * 3
            # El mensaje no menciona `"desactivada"`, `"inactiva"`, `"rol"`, `"permisos"` ni `"autorizado"`.
            for palabra in ("desactivada", "inactiva", "rol", "permisos", "autorizado"):
                assert all(palabra not in m.lower() for m in mensajes), palabra
            # Para los usuarios B y C, `intentos_fallidos` no se incrementa.
            usuario_b.refresh_from_db()
            usuario_c.refresh_from_db()
            assert usuario_b.intentos_fallidos == 0
            assert usuario_c.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            for usuario in (usuario_a, usuario_b, usuario_c, usuario_d):
                usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0267 | 0.0027 | 17 | 12 | 3 | 0.004 | 0.0002 | 0.001 | 1 | 0.369 | 0.338 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0271 | 0.0026 | 17 | 12 | 3 | 0.01 | 0.0006 | 0.001 | 1 | 0.37 | 0.339 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0258 | 0.003 | 17 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 1 | 0.37 | 0.339 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0263 | 0.0028 | 17 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 1 | 0.373 | 0.341 |
| `c439918` | 2026-12-14 | 0/2 | 0.0271 | 0.0028 | 17 | 12 | 3 | 0.004 | 0.0002 | 0.001 | 1 | 0.373 | 0.341 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0277 | 0.0029 | 17 | 12 | 3 | 0.009 | 0.0005 | 0.001 | 1 | 0.374 | 0.342 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.026 | 0.0028 | 17 | 12 | 3 | 0.004 | 0.0002 | 0.001 | 1 | 0.371 | 0.34 |
| `23d383d` | 2026-12-14 | 0/5 | 0.026 | 0.0029 | 17 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 1 | 0.372 | 0.34 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0279 | 0.0043 | 21 | 16 | 3 | 0.004 | 0.0002 | 0.001 | 5 | 0.379 | 0.346 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0293 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.379 | 0.346 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0289 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.378 | 0.345 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0289 | 0.0046 | 21 | 16 | 3 | 0.006 | 0.0003 | 0.001 | 5 | 0.385 | 0.352 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0291 | 0.0044 | 21 | 16 | 3 | 0.002 | 0.0001 | 0.001 | 5 | 0.385 | 0.352 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0291 | 0.0044 | 21 | 16 | 3 | 0.002 | 0.0001 | 0.001 | 5 | 0.386 | 0.352 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0291 | 0.0044 | 21 | 16 | 3 | 0.002 | 0.0001 | 0.001 | 5 | 0.386 | 0.353 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0286 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.386 | 0.353 |
| `528b490` | 2026-12-14 | 3/3 | 0.0286 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.386 | 0.352 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0287 | 0.0045 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.351 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0287 | 0.0044 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.386 | 0.352 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0287 | 0.0044 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.351 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0287 | 0.0044 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.352 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0287 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.352 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0282 | 0.0043 | 21 | 16 | 3 | 0.006 | 0.0003 | 0.001 | 5 | 0.385 | 0.352 |
| `2865189` | 2026-12-14 | 5/5 | 0.0292 | 0.0042 | 21 | 16 | 3 | 0.009 | 0.0004 | 0.001 | 5 | 0.386 | 0.353 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0293 | 0.0046 | 21 | 16 | 3 | 0.006 | 0.0003 | 0.001 | 5 | 0.389 | 0.356 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0284 | 0.0042 | 21 | 16 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.389 | 0.356 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0289 | 0.0044 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.389 | 0.356 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0291 | 0.0043 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.391 | 0.357 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0287 | 0.0042 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.396 | 0.362 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0287 | 0.0042 | 21 | 16 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.396 | 0.362 |
| `b706282` | 2026-12-14 | 5/5 | 0.0292 | 0.0044 | 21 | 16 | 3 | 0.008 | 0.0004 | 0.001 | 5 | 0.396 | 0.363 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0292 | 0.0044 | 21 | 16 | 3 | 0.008 | 0.0004 | 0.001 | 5 | 0.396 | 0.363 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.031 | 0.0046 | 26 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 5 | 0.379 | 0.347 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.031 | 0.0046 | 26 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 5 | 0.38 | 0.347 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0293 | 0.0043 | 26 | 17 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.38 | 0.347 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0307 | 0.0043 | 26 | 17 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.38 | 0.348 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0309 | 0.0044 | 26 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.38 | 0.348 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0309 | 0.0044 | 26 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.38 | 0.348 |
| `725d165` | 2026-12-14 | 3/3 | 0.0309 | 0.0044 | 26 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.38 | 0.348 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0309 | 0.0041 | 26 | 17 | 3 | 0.006 | 0.0002 | 0.001 | 5 | 0.385 | 0.353 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.03 | 0.0046 | 26 | 17 | 3 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.353 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0297 | 0.0044 | 26 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 5 | 0.385 | 0.353 |

### `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

| Campo | Valor |
| --- | --- |
| Salud | 81/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Robustez ante entradas maliciosas o caracteres especiales (proteger la autenticación y la vista frente a intentos básicos de inyección de código o consultas) |
| Nota | Evalúa sanitización/autoescape en plantillas Django y consultas parametrizadas del ORM frente a inyecciones básicas. Cargas: `' OR '1'='1`, `solicitante@uach.cl' --`, `admin@uach.cl'; DROP TABLE personas_usuario; --`, `<script>alert('xss')</script>@uach.cl` y `"><img src=x onerror=alert(1)>`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0533 | 0.0443 | 0.0503 | 0.0499 | 0.0503 | Mediana | 0.0544 | 100 |
| Verificación | 0.0033 | 0.0031 | 0.0034 | 0.0034 | 0.0034 | Mediana | 0.0037 | 100 |
| Consultas DB | 53 | 33 | 43 | 43.5 | 43 | Mediana | 53 | 0 |
| Lectura | 35 | 25 | 35 | 33.1 | 35 | Mediana | 35 | 100 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.006 | 0.001 | 0.006 | 0.00574 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 0.000133 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 22 | 12 | 22 | 20.1 | ≤2 | Absoluta | 22 | 0 |
| Mem. peak | 0.635 | 0.605 | 0.633 | 0.628 | 0.627 | Mín. especial | 0.645 | 56 |
| Mem. final | 0.607 | 0.579 | 0.604 | 0.6 | 0.598 | Mín. especial | 0.616 | 53 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Cargas maliciosas de SQL Injection y XSS.<br>✓ Cantidad inicial de usuarios registrados en base de datos.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` con cada carga en el campo `username` y `password="ClaveCorrecta123"`.<br>✓ Enviar `POST` con `username="solicitante@uach.cl"` y cada carga en el campo `password`.<br>=================== | ===================<br>✓ Todas las respuestas retornan código HTTP `200 OK` (nunca `500` ni `204`).<br>✓ Ningún payload XSS aparece sin escapar en el HTML de respuesta.<br>✓ No se autentica ninguna sesión.<br>✓ La tabla `personas_usuario` y el usuario existente permanecen intactos.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1254–1301)_

```python
def test_ac4_008_robustez_entradas_maliciosas_sqli_xss(fases):
    """[AC4-008] Robustez ante intentos básicos de inyección SQL y XSS."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Cargas maliciosas de SQL Injection y XSS.
        cargas = [
            "' OR '1'='1",
            "solicitante@uach.cl' --",
            "admin@uach.cl'; DROP TABLE personas_usuario; --",
            "<script>alert('xss')</script>@uach.cl",
            "\"><img src=x onerror=alert(1)>",
        ]
        # Cantidad inicial de usuarios registrados en base de datos.
        total_usuarios = Usuario.objects.count()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` con cada carga en el campo `username` y `password="ClaveCorrecta123"`.
            respuestas = [client.post(url, {"username": carga, "password": "ClaveCorrecta123"}) for carga in cargas]
            # Enviar `POST` con `username="solicitante@uach.cl"` y cada carga en el campo `password`.
            respuestas += [client.post(url, {"username": "solicitante@uach.cl", "password": carga}) for carga in cargas]

        with fases.verificacion():
            for response in respuestas:
                contenido = response.content.decode("utf-8")
                # Todas las respuestas retornan código HTTP `200 OK` (nunca `500` ni `204`).
                assert response.status_code == 200
                # Ningún payload XSS aparece sin escapar en el HTML de respuesta.
                assert "<script>alert('xss')</script>" not in contenido
                assert "<img src=x onerror=alert(1)>" not in contenido
            # No se autentica ninguna sesión.
            assert "_auth_user_id" not in client.session
            # La tabla `personas_usuario` y el usuario existente permanecen intactos.
            assert Usuario.objects.count() == total_usuarios
            assert Usuario.objects.filter(email="solicitante@uach.cl").exists()
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0448 | 0.0034 | 33 | 25 | 6 | 0.008 | 0.0002 | 0.001 | 12 | 0.605 | 0.579 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0443 | 0.0034 | 33 | 25 | 6 | 0.008 | 0.0002 | 0.001 | 12 | 0.605 | 0.579 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0443 | 0.0032 | 33 | 25 | 6 | 0.006 | 0.0002 | 0.001 | 12 | 0.605 | 0.579 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0455 | 0.0034 | 33 | 25 | 6 | 0.006 | 0.0002 | 0.001 | 12 | 0.607 | 0.581 |
| `c439918` | 2026-12-14 | 3/3 | 0.0455 | 0.0034 | 33 | 25 | 6 | 0.006 | 0.0002 | 0.001 | 12 | 0.608 | 0.582 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0455 | 0.0034 | 33 | 25 | 6 | 0.003 | 0.0001 | 0.001 | 12 | 0.608 | 0.582 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.045 | 0.0033 | 33 | 25 | 6 | 0.007 | 0.0002 | 0.001 | 12 | 0.608 | 0.582 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0449 | 0.0035 | 33 | 25 | 6 | 0.001 | 0 | 0.001 | 12 | 0.607 | 0.581 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0485 | 0.0034 | 43 | 35 | 6 | 0.003 | 0.0001 | 0.001 | 22 | 0.624 | 0.594 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0488 | 0.0032 | 43 | 35 | 6 | 0.001 | 0 | 0.001 | 22 | 0.624 | 0.595 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0497 | 0.0034 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.623 | 0.593 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0508 | 0.0036 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.632 | 0.602 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0514 | 0.0035 | 43 | 35 | 6 | 0.009 | 0.0002 | 0.001 | 22 | 0.634 | 0.605 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0506 | 0.0035 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.634 | 0.605 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0495 | 0.0035 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.635 | 0.605 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0504 | 0.0034 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.633 | 0.604 |
| `528b490` | 2026-12-14 | 3/3 | 0.0504 | 0.0034 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.633 | 0.604 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0502 | 0.0032 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.635 | 0.606 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0502 | 0.0032 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.635 | 0.605 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0502 | 0.0032 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.634 | 0.604 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0499 | 0.0032 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.633 | 0.604 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0499 | 0.0032 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.633 | 0.604 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0503 | 0.0035 | 43 | 35 | 6 | 0.005 | 0.0001 | 0.001 | 22 | 0.636 | 0.607 |
| `2865189` | 2026-12-14 | 5/5 | 0.0503 | 0.0032 | 43 | 35 | 6 | 0.008 | 0.0002 | 0.001 | 22 | 0.633 | 0.603 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0504 | 0.0033 | 43 | 35 | 6 | 0.008 | 0.0002 | 0.001 | 22 | 0.636 | 0.607 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0501 | 0.0034 | 43 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.636 | 0.606 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0501 | 0.0031 | 43 | 35 | 6 | 0.007 | 0.0002 | 0.001 | 22 | 0.637 | 0.608 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0504 | 0.0034 | 43 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.639 | 0.609 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0512 | 0.0036 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.642 | 0.613 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0508 | 0.0036 | 43 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.643 | 0.614 |
| `b706282` | 2026-12-14 | 5/5 | 0.051 | 0.0033 | 43 | 35 | 6 | 0.008 | 0.0002 | 0.001 | 22 | 0.645 | 0.616 |
| `e61af05` | 2026-12-14 | 3/3 | 0.051 | 0.0033 | 43 | 35 | 6 | 0.008 | 0.0002 | 0.001 | 22 | 0.645 | 0.616 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0506 | 0.0037 | 53 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.629 | 0.6 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0506 | 0.0037 | 53 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.629 | 0.599 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0543 | 0.0036 | 53 | 35 | 6 | 0.004 | 0.0001 | 0.001 | 22 | 0.627 | 0.598 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.052 | 0.0036 | 53 | 35 | 6 | 0.008 | 0.0002 | 0.001 | 22 | 0.627 | 0.599 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0539 | 0.0036 | 53 | 35 | 6 | 0.009 | 0.0002 | 0.001 | 22 | 0.629 | 0.601 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0539 | 0.0036 | 53 | 35 | 6 | 0.009 | 0.0002 | 0.001 | 22 | 0.629 | 0.601 |
| `725d165` | 2026-12-14 | 3/3 | 0.0539 | 0.0035 | 53 | 35 | 6 | 0.009 | 0.0002 | 0.001 | 22 | 0.629 | 0.6 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0544 | 0.0034 | 53 | 35 | 6 | 0.007 | 0.0001 | 0.001 | 22 | 0.636 | 0.608 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.054 | 0.0033 | 53 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.635 | 0.606 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0533 | 0.0033 | 53 | 35 | 6 | 0.006 | 0.0001 | 0.001 | 22 | 0.635 | 0.607 |

### `test_ac4_009_reintento_exitoso_tras_intento_fallido`

| Campo | Valor |
| --- | --- |
| Salud | 84/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-009] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Reintento exitoso tras un intento fallido (verificar que un error aislado no deja la cuenta ni el formulario en un estado inconsistente que impida el acceso posterior) |
| Nota | Verifica recuperación inmediata del flujo de inicio de sesión tras un error aislado. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0268 | 0.0256 | 0.0266 | 0.0265 | 0.0266 | Mediana | 0.028 | 100 |
| Verificación | 0.0021 | 0.0021 | 0.0022 | 0.00222 | 0.0022 | Mediana | 0.0023 | 100 |
| Consultas DB | 33 | 27 | 27 | 28.8 | 27 | Mediana | 33 | 0 |
| Lectura | 11 | 11 | 11 | 11 | 11 | Mediana | 11 | 100 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.003 | 0.002 | 0.004 | 0.004 | 0.004 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0001 | 0.000138 | 0.0001 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.616 | 0.61 | 0.62 | 0.619 | 0.61 | Mín. especial | 0.631 | 71 |
| Mem. final | 0.292 | 0.287 | 0.296 | 0.296 | 0.287 | Mín. especial | 0.307 | 73 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`<br>✓ y registrar el estado de la sesión tras el error.<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.<br>=================== | ===================<br>✓ El primer intento responde código HTTP `200 OK`<br>✓ con el mensaje de error genérico<br>✓ y sin crear sesión.<br>===================<br>✓ El segundo intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`<br>✓ y crea la sesión autenticada del usuario.<br>✓ El contador `intentos_fallidos` vuelve a `0`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1304–1347)_

```python
def test_ac4_009_reintento_exitoso_tras_intento_fallido(fases):
    """[AC4-009] Un error aislado no impide autenticar en el siguiente intento."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveErronea"`
            fallido = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar el estado de la sesión tras el error.
            sesion_tras_error = client.session.get("_auth_user_id")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y `password="ClaveCorrecta123"`.
            exitoso = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # El primer intento responde código HTTP `200 OK`
            assert fallido.status_code == 200
            # con el mensaje de error genérico
            assert _mensaje_error(fallido) == MENSAJE_GENERICO
            # y sin crear sesión.
            assert sesion_tras_error is None
            # El segundo intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert exitoso.status_code == 204
            assert exitoso.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada del usuario.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # El contador `intentos_fallidos` vuelve a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0255 | 0.0006 | 26 | 10 | 8 | 0.004 | 0.0002 | 0.001 | 2 | 0.612 | 0.288 |
| `56b1819` | 2026-12-14 | 0/2 | 0.026 | 0.0006 | 26 | 10 | 8 | 0.006 | 0.0002 | 0.001 | 2 | 0.613 | 0.289 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0267 | 0.0006 | 26 | 10 | 8 | 0.006 | 0.0002 | 0.001 | 2 | 0.613 | 0.289 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0251 | 0.0006 | 26 | 10 | 8 | 0.004 | 0.0002 | 0.001 | 2 | 0.616 | 0.291 |
| `c439918` | 2026-12-14 | 0/2 | 0.0262 | 0.0006 | 26 | 10 | 8 | 0.007 | 0.0003 | 0.001 | 2 | 0.616 | 0.292 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0273 | 0.0007 | 26 | 10 | 8 | 0.008 | 0.0003 | 0.001 | 2 | 0.615 | 0.291 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0249 | 0.0006 | 26 | 10 | 8 | 0.006 | 0.0002 | 0.001 | 2 | 0.615 | 0.29 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0255 | 0.0005 | 26 | 10 | 8 | 0.004 | 0.0002 | 0.001 | 2 | 0.614 | 0.29 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0263 | 0.0022 | 27 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0259 | 0.0021 | 27 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0258 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0257 | 0.0023 | 27 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.62 | 0.296 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0278 | 0.0023 | 27 | 11 | 8 | 0.007 | 0.0003 | 0.001 | 3 | 0.621 | 0.297 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0265 | 0.0023 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.621 | 0.296 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0265 | 0.0022 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.621 | 0.297 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0274 | 0.0023 | 27 | 11 | 8 | 0.006 | 0.0002 | 0.001 | 3 | 0.62 | 0.296 |
| `528b490` | 2026-12-14 | 3/3 | 0.0274 | 0.0023 | 27 | 11 | 8 | 0.006 | 0.0002 | 0.001 | 3 | 0.62 | 0.296 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.621 | 0.297 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.621 | 0.296 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.62 | 0.296 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.62 | 0.296 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.62 | 0.296 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0256 | 0.0022 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.621 | 0.297 |
| `2865189` | 2026-12-14 | 5/5 | 0.0261 | 0.0021 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.62 | 0.296 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0262 | 0.0022 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.624 | 0.3 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0265 | 0.0023 | 27 | 11 | 8 | 0.002 | 0.0001 | 0.001 | 3 | 0.624 | 0.3 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0265 | 0.0022 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.624 | 0.3 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0266 | 0.0022 | 27 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.626 | 0.302 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0266 | 0.0022 | 27 | 11 | 8 | 0.002 | 0.0001 | 0.001 | 3 | 0.631 | 0.307 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0266 | 0.0022 | 27 | 11 | 8 | 0.002 | 0.0001 | 0.001 | 3 | 0.631 | 0.307 |
| `b706282` | 2026-12-14 | 5/5 | 0.0266 | 0.0022 | 27 | 11 | 8 | 0.006 | 0.0002 | 0.001 | 3 | 0.63 | 0.306 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0266 | 0.0022 | 27 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.63 | 0.306 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0271 | 0.0023 | 33 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0271 | 0.0023 | 33 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `561bba1` | 2026-12-14 | 5/5 | 0.027 | 0.0023 | 33 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0273 | 0.0022 | 33 | 11 | 8 | 0.005 | 0.0002 | 0.001 | 3 | 0.61 | 0.287 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.027 | 0.0023 | 33 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.027 | 0.0023 | 33 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `725d165` | 2026-12-14 | 3/3 | 0.027 | 0.0021 | 33 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.611 | 0.288 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.028 | 0.0023 | 33 | 11 | 8 | 0.004 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0268 | 0.0022 | 33 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0268 | 0.0021 | 33 | 11 | 8 | 0.003 | 0.0001 | 0.001 | 3 | 0.616 | 0.292 |

### `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Bloqueo temporal tras 5 intentos fallidos consecutivos (confirmar el flujo principal de seguridad que activa la restricción al alcanzar el umbral de fallos seguidos) |
| Nota | Happy Path del criterio AC5: verifica activación exacta en el 5.º fallo consecutivo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0386 | 0.035 | 0.0367 | 0.037 | 0.0367 | Mediana | 0.0403 | 100 |
| Verificación | 0.0029 | 0.0028 | 0.0029 | 0.00295 | 0.0029 | Mediana | 0.0032 | 100 |
| Consultas DB | 39 | 29 | 29 | 31.9 | 29 | Mediana | 39 | 0 |
| Lectura | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.002 | 0.001 | 0.004 | 0.00415 | 0.004 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 0.000138 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 20 | 20 | 20 | 20 | ≤2 | Absoluta | 20 | 0 |
| Mem. peak | 0.484 | 0.453 | 0.466 | 0.468 | 0.466 | Mediana | 0.484 | 0 |
| Mem. final | 0.444 | 0.412 | 0.424 | 0.428 | 0.424 | Mediana | 0.444 | 0 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.<br>=================== | ===================<br>✓ Restaurar el reloj (`parche.stop()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar 5 peticiones `POST` consecutivas con `password="ClaveErronea"`.<br>✓ Registrar el estado de bloqueo del usuario tras el 5.º fallo.<br>✓ Enviar una 6.ª petición `POST` con la contraseña correcta `"ClaveCorrecta123"`.<br>=================== | ===================<br>✓ Los 5 intentos fallidos retornan código HTTP `200 OK` con el mensaje genérico.<br>✓ Tras el 5.º fallo la cuenta queda bloqueada (`esta_bloqueado`)<br>✓ hasta exactamente `t0 + 15 minutos`.<br>===================<br>✓ El 6.º intento con la contraseña correcta retorna código HTTP `200 OK` con el mensaje genérico<br>✓ sin cabecera `HX-Redirect`<br>✓ y sin crear sesión autenticada.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1350–1399)_

```python
def test_ac5_001_bloqueo_temporal_tras_cinco_fallos(fases):
    """[AC5-001] Bloqueo temporal al 5.º fallo consecutivo (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        parche.start()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 5 peticiones `POST` consecutivas con `password="ClaveErronea"`.
            fallidos = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(5)]
            # Registrar el estado de bloqueo del usuario tras el 5.º fallo.
            usuario.refresh_from_db()
            # Enviar una 6.ª petición `POST` con la contraseña correcta `"ClaveCorrecta123"`.
            sexto = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Los 5 intentos fallidos retornan código HTTP `200 OK` con el mensaje genérico.
            assert [r.status_code for r in fallidos] == [200] * 5
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in fallidos)
            # Tras el 5.º fallo la cuenta queda bloqueada (`esta_bloqueado`)
            assert usuario.esta_bloqueado
            # hasta exactamente `t0 + 15 minutos`.
            assert usuario.bloqueado_hasta == t0 + timedelta(minutes=15)
            # El 6.º intento con la contraseña correcta retorna código HTTP `200 OK` con el mensaje genérico
            assert sexto.status_code == 200
            assert _mensaje_error(sexto) == MENSAJE_GENERICO
            # sin cabecera `HX-Redirect`
            assert not sexto.has_header("HX-Redirect")
            # y sin crear sesión autenticada.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0327 | 0.0003 | 22 | 17 | 5 | 0.006 | 0.0003 | 0.001 | 13 | 0.443 | 0.404 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0317 | 0.0003 | 22 | 17 | 5 | 0.006 | 0.0003 | 0.001 | 13 | 0.442 | 0.403 |
| `aacc396` | 2026-12-14 | 0/2 | 0.032 | 0.0004 | 22 | 17 | 5 | 0.003 | 0.0001 | 0.001 | 13 | 0.443 | 0.404 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0315 | 0.0003 | 22 | 17 | 5 | 0.004 | 0.0002 | 0.001 | 13 | 0.442 | 0.403 |
| `c439918` | 2026-12-14 | 0/2 | 0.0328 | 0.0004 | 22 | 17 | 5 | 0.007 | 0.0003 | 0.001 | 13 | 0.443 | 0.404 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0334 | 0.0004 | 22 | 17 | 5 | 0.008 | 0.0004 | 0.001 | 13 | 0.443 | 0.404 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0325 | 0.0003 | 22 | 17 | 5 | 0.006 | 0.0003 | 0.001 | 13 | 0.441 | 0.403 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0315 | 0.0003 | 22 | 17 | 5 | 0.003 | 0.0001 | 0.001 | 13 | 0.442 | 0.403 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0363 | 0.0029 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.453 | 0.412 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0363 | 0.0032 | 29 | 24 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.454 | 0.414 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0364 | 0.003 | 29 | 24 | 5 | 0.001 | 0 | 0.001 | 20 | 0.454 | 0.414 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.035 | 0.0031 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.461 | 0.421 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0373 | 0.0028 | 29 | 24 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.462 | 0.422 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0369 | 0.0028 | 29 | 24 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.463 | 0.422 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0368 | 0.0028 | 29 | 24 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.463 | 0.422 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0356 | 0.0028 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.463 | 0.422 |
| `528b490` | 2026-12-14 | 3/3 | 0.0356 | 0.0028 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.463 | 0.421 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0377 | 0.0031 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.462 | 0.421 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0363 | 0.0031 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.462 | 0.421 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0354 | 0.0029 | 29 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.463 | 0.421 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0354 | 0.0029 | 29 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.462 | 0.422 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0354 | 0.0029 | 29 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.463 | 0.422 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0374 | 0.003 | 29 | 24 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.463 | 0.422 |
| `2865189` | 2026-12-14 | 5/5 | 0.0363 | 0.0029 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.463 | 0.422 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0358 | 0.0029 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.466 | 0.425 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0363 | 0.003 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.466 | 0.424 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0357 | 0.0031 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.465 | 0.424 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0366 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.468 | 0.428 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0361 | 0.0029 | 29 | 24 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.473 | 0.432 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0361 | 0.0029 | 29 | 24 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.473 | 0.432 |
| `b706282` | 2026-12-14 | 5/5 | 0.0373 | 0.0029 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.471 | 0.43 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0373 | 0.0029 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.472 | 0.432 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0403 | 0.003 | 39 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.476 | 0.436 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0403 | 0.003 | 39 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.476 | 0.436 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0392 | 0.0031 | 39 | 24 | 5 | 0.005 | 0.0001 | 0.001 | 20 | 0.477 | 0.436 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0391 | 0.0029 | 39 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.477 | 0.437 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.038 | 0.0031 | 39 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.479 | 0.439 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.038 | 0.0029 | 39 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.479 | 0.439 |
| `725d165` | 2026-12-14 | 3/3 | 0.038 | 0.0029 | 39 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.478 | 0.439 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0382 | 0.0029 | 39 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.484 | 0.444 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0386 | 0.0029 | 39 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.484 | 0.444 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0386 | 0.0029 | 39 | 24 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.484 | 0.444 |

### `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Valor límite inferior de intentos antes del bloqueo (verificar la frontera exacta asegurando que cuatro fallos seguidos aún permiten acceder al quinto intento válido) |
| Nota | Análisis de valor límite inferior (`intentos_maximos - 1 = 4`). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0396 | 0.0333 | 0.0362 | 0.0364 | 0.0362 | Mediana | 0.0399 | 100 |
| Verificación | 0.0021 | 0.0019 | 0.0021 | 0.00205 | 0.0021 | Mediana | 0.0022 | 100 |
| Consultas DB | 45 | 29 | 33 | 35.1 | 33 | Mediana | 45 | 0 |
| Lectura | 21 | 17 | 21 | 20.2 | 21 | Mediana | 21 | 100 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.004 | 0.002 | 0.005 | 0.00571 | 0.005 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000186 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 15 | 11 | 15 | 14.2 | ≤2 | Absoluta | 15 | 0 |
| Mem. peak | 0.728 | 0.693 | 0.707 | 0.709 | 0.706 | Mín. especial | 0.729 | 2 |
| Mem. final | 0.266 | 0.236 | 0.245 | 0.248 | 0.245 | Mediana | 0.266 | 2 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar 4 peticiones `POST` consecutivas con `password="ClaveErronea"`.<br>✓ Registrar el estado del usuario tras el 4.º fallo.<br>✓ Enviar una 5.ª petición `POST` con `password="ClaveCorrecta123"`.<br>=================== | ===================<br>✓ Tras el 4.º fallo `intentos_fallidos` es `4`<br>✓ sin `bloqueado_hasta`<br>✓ y la cuenta no está bloqueada.<br>===================<br>✓ El 5.º intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`<br>✓ y crea la sesión autenticada del usuario.<br>✓ Tras el ingreso exitoso `intentos_fallidos` vuelve a `0`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1402–1451)_

```python
def test_ac5_002_cuatro_fallos_no_bloquean_cuenta(fases):
    """[AC5-002] Valor límite inferior: 4 fallos consecutivos no bloquean la cuenta."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 4 peticiones `POST` consecutivas con `password="ClaveErronea"`.
            for _ in range(4):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # Registrar el estado del usuario tras el 4.º fallo.
            usuario.refresh_from_db()
            intentos_tras_fallos = usuario.intentos_fallidos
            bloqueo_tras_fallos = usuario.bloqueado_hasta
            bloqueado_tras_fallos = usuario.esta_bloqueado
            # Enviar una 5.ª petición `POST` con `password="ClaveCorrecta123"`.
            quinto = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Tras el 4.º fallo `intentos_fallidos` es `4`
            assert intentos_tras_fallos == 4
            # sin `bloqueado_hasta`
            assert bloqueo_tras_fallos is None
            # y la cuenta no está bloqueada.
            assert not bloqueado_tras_fallos
            # El 5.º intento responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert quinto.status_code == 204
            assert quinto.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada del usuario.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # Tras el ingreso exitoso `intentos_fallidos` vuelve a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0341 | 0.002 | 29 | 17 | 8 | 0.007 | 0.0002 | 0.001 | 11 | 0.694 | 0.237 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0341 | 0.002 | 29 | 17 | 8 | 0.007 | 0.0002 | 0.001 | 11 | 0.693 | 0.236 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0333 | 0.002 | 29 | 17 | 8 | 0.003 | 0.0001 | 0.001 | 11 | 0.693 | 0.236 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0333 | 0.0021 | 29 | 17 | 8 | 0.005 | 0.0002 | 0.001 | 11 | 0.694 | 0.237 |
| `c439918` | 2026-12-14 | 3/3 | 0.0333 | 0.0021 | 29 | 17 | 8 | 0.005 | 0.0002 | 0.001 | 11 | 0.694 | 0.237 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0333 | 0.0021 | 29 | 17 | 8 | 0.005 | 0.0002 | 0.001 | 11 | 0.695 | 0.238 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0338 | 0.0021 | 29 | 17 | 8 | 0.009 | 0.0003 | 0.001 | 11 | 0.695 | 0.237 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0336 | 0.002 | 29 | 17 | 8 | 0.007 | 0.0002 | 0.001 | 11 | 0.694 | 0.236 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0359 | 0.0022 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.699 | 0.241 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0355 | 0.002 | 33 | 21 | 8 | 0.004 | 0.0001 | 0.001 | 15 | 0.7 | 0.241 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0358 | 0.0022 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.701 | 0.242 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0371 | 0.0021 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.705 | 0.244 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0354 | 0.0021 | 33 | 21 | 8 | 0.003 | 0.0001 | 0.001 | 15 | 0.708 | 0.246 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0354 | 0.0021 | 33 | 21 | 8 | 0.003 | 0.0001 | 0.001 | 15 | 0.707 | 0.245 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0354 | 0.0019 | 33 | 21 | 8 | 0.003 | 0.0001 | 0.001 | 15 | 0.707 | 0.245 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0367 | 0.0021 | 33 | 21 | 8 | 0.009 | 0.0003 | 0.001 | 15 | 0.706 | 0.245 |
| `528b490` | 2026-12-14 | 3/3 | 0.0367 | 0.0021 | 33 | 21 | 8 | 0.009 | 0.0003 | 0.001 | 15 | 0.706 | 0.245 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0362 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.706 | 0.244 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0362 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.706 | 0.244 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0362 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.706 | 0.243 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0362 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.706 | 0.244 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0361 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.706 | 0.244 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0362 | 0.0019 | 33 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 15 | 0.706 | 0.245 |
| `2865189` | 2026-12-14 | 5/5 | 0.0363 | 0.002 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.707 | 0.245 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.035 | 0.002 | 33 | 21 | 8 | 0.002 | 0.0001 | 0.001 | 15 | 0.71 | 0.248 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0374 | 0.0022 | 33 | 21 | 8 | 0.008 | 0.0002 | 0.001 | 15 | 0.71 | 0.248 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0368 | 0.002 | 33 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.711 | 0.249 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0368 | 0.0019 | 33 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.711 | 0.25 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0356 | 0.0021 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.716 | 0.255 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0356 | 0.0021 | 33 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 15 | 0.716 | 0.256 |
| `b706282` | 2026-12-14 | 5/5 | 0.0373 | 0.0021 | 33 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 15 | 0.716 | 0.254 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0373 | 0.0021 | 33 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 15 | 0.716 | 0.255 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0391 | 0.0021 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.721 | 0.259 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0391 | 0.0021 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.721 | 0.259 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0387 | 0.002 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.721 | 0.259 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0378 | 0.0021 | 45 | 21 | 8 | 0.005 | 0.0001 | 0.001 | 15 | 0.722 | 0.26 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0399 | 0.0021 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.723 | 0.262 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0399 | 0.002 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.723 | 0.262 |
| `725d165` | 2026-12-14 | 3/3 | 0.0385 | 0.002 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.724 | 0.262 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0399 | 0.0021 | 45 | 21 | 8 | 0.006 | 0.0001 | 0.001 | 15 | 0.728 | 0.265 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0398 | 0.0021 | 45 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 15 | 0.729 | 0.266 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0396 | 0.0021 | 45 | 21 | 8 | 0.004 | 0.0001 | 0.001 | 15 | 0.728 | 0.266 |

### `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

| Campo | Valor |
| --- | --- |
| Salud | 95/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Rechazo de credenciales correctas durante la vigencia del bloqueo (garantizar que el bloqueo impide efectivamente el ingreso mientras esté activo, incluso con la clave correcta) |
| Nota | Verifica la efectividad del bloqueo independientemente de cómo se haya activado. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0139 | 0.0131 | 0.0134 | 0.0134 | 0.0134 | Mediana | 0.0141 | 100 |
| Verificación | 0.0035 | 0.003 | 0.0034 | 0.00341 | 0.0034 | Mediana | 0.0037 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.002 | 0.001 | 0.002 | 0.00218 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0003 | 0.000344 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.26 | 0.255 | 0.266 | 0.265 | 0.255 | Mín. especial | 0.277 | 77 |
| Mem. final | 0.227 | 0.222 | 0.232 | 0.231 | 0.222 | Mín. especial | 0.243 | 77 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK` (nunca `204`, `302` ni `500`)<br>✓ con el mensaje de error genérico<br>✓ y sin cabecera `HX-Redirect`.<br>✓ No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).<br>✓ La cuenta continúa bloqueada.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1454–1490)_

```python
def test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo(fases):
    """[AC5-003] Con bloqueo vigente se rechaza incluso la contraseña correcta."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Bloqueo temporal activo durante los próximos 10 minutos (`bloqueado_hasta`).
        Usuario.objects.filter(pk=usuario.pk).update(bloqueado_hasta=timezone.now() + timedelta(minutes=10))

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar `POST` a `/solicitante/entrar/` con `username="solicitante@uach.cl"` y la contraseña correcta `"ClaveCorrecta123"`.
            response = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` (nunca `204`, `302` ni `500`)
            assert response.status_code == 200
            # con el mensaje de error genérico
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # y sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # No se crea sesión autenticada (`"_auth_user_id"` ausente en `client.session`).
            assert "_auth_user_id" not in client.session
            # La cuenta continúa bloqueada.
            usuario.refresh_from_db()
            assert usuario.esta_bloqueado
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0104 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.221 | 0.192 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0106 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.222 | 0.192 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0106 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.221 | 0.191 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0106 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.221 | 0.192 |
| `c439918` | 2026-12-14 | 0/2 | 0.0108 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.221 | 0.191 |
| `fb76168` | 2026-12-14 | 0/2 | 0.011 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.221 | 0.191 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0104 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.22 | 0.19 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0103 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.219 | 0.19 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0134 | 0.0033 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.262 | 0.228 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0136 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.262 | 0.229 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0139 | 0.0033 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.262 | 0.229 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0137 | 0.0033 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0133 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0133 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0133 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.233 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0133 | 0.003 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.266 | 0.233 |
| `528b490` | 2026-12-14 | 3/3 | 0.0133 | 0.003 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.233 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.232 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.265 | 0.232 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.233 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0132 | 0.0033 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.266 | 0.233 |
| `2865189` | 2026-12-14 | 5/5 | 0.0135 | 0.0034 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.267 | 0.233 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0134 | 0.0032 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.269 | 0.236 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0134 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.269 | 0.236 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0132 | 0.0031 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.27 | 0.236 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0133 | 0.0034 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.271 | 0.238 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0134 | 0.0036 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.276 | 0.243 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0131 | 0.0036 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.277 | 0.243 |
| `b706282` | 2026-12-14 | 5/5 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.275 | 0.242 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0135 | 0.0035 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.275 | 0.242 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0131 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.255 | 0.222 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0131 | 0.0034 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.255 | 0.222 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0133 | 0.0032 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.256 | 0.223 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0131 | 0.0034 | 6 | 3 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.255 | 0.223 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0133 | 0.0037 | 6 | 3 | 1 | 0.001 | 0.0002 | 0.001 | 0 | 0.256 | 0.223 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0133 | 0.0037 | 6 | 3 | 1 | 0.001 | 0.0002 | 0.001 | 0 | 0.256 | 0.223 |
| `725d165` | 2026-12-14 | 3/3 | 0.0132 | 0.0035 | 6 | 3 | 1 | 0.001 | 0.0002 | 0.001 | 0 | 0.256 | 0.223 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0138 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.26 | 0.227 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0141 | 0.0036 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.26 | 0.227 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0139 | 0.0035 | 6 | 3 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.26 | 0.227 |

### `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

| Campo | Valor |
| --- | --- |
| Salud | 83/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Inmutabilidad del plazo ante intentos adicionales durante el bloqueo (prevenir ataques de denegación de servicio que busquen extender indefinidamente la sanción con nuevos fallos) |
| Nota | Previene ataques de denegación de servicio donde un tercero extiende indefinidamente el bloqueo de una cuenta enviando fallos continuos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0115 | 0.0108 | 0.0114 | 0.0113 | 0.0114 | Mediana | 0.0119 | 100 |
| Verificación | 0.0036 | 0.0032 | 0.00345 | 0.00344 | 0.00345 | Mediana | 0.0037 | 100 |
| Consultas DB | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Lectura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.002 | 0.001 | 0.002 | 0.00215 | 0.002 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000215 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.14 | 0.137 | 0.139 | 0.139 | 0.138 | Mín. especial | 0.14 | 0 |
| Mem. final | 0.11 | 0.107 | 0.109 | 0.109 | 0.108 | Mín. especial | 0.11 | 25 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.<br>===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Bloquear la cuenta con 5 intentos fallidos en `t0`.<br>✓ Registrar `bloqueado_hasta` e `intentos_fallidos` originales.<br>=================== | ===================<br>✓ Restaurar el reloj (`parche.stop()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Avanzar el reloj simulado a `t0 + 5 minutos`.<br>✓ Enviar 2 intentos `POST` con `password="ClaveErronea"` y 1 con `password="ClaveCorrecta123"`.<br>=================== | ===================<br>✓ Los 3 intentos durante el bloqueo retornan código HTTP `200 OK` con el mensaje genérico<br>✓ y sin crear sesión autenticada.<br>✓ `bloqueado_hasta` no se extendió.<br>✓ `intentos_fallidos` permanece igual al original (`0`).<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1493–1544)_

```python
def test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo(fases):
    """[AC5-004] Los intentos durante el bloqueo no extienden el plazo ni alteran el contador."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()
        # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
        url = reverse("login_solicitante")
        # Bloquear la cuenta con 5 intentos fallidos en `t0`.
        for _ in range(5):
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
        # Registrar `bloqueado_hasta` e `intentos_fallidos` originales.
        usuario.refresh_from_db()
        bloqueado_hasta_original = usuario.bloqueado_hasta
        intentos_fallidos_original = usuario.intentos_fallidos

    try:
        with fases.ejecucion():
            # Avanzar el reloj simulado a `t0 + 5 minutos`.
            reloj.return_value = t0 + timedelta(minutes=5)
            # Enviar 2 intentos `POST` con `password="ClaveErronea"` y 1 con `password="ClaveCorrecta123"`.
            respuestas = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(2)]
            respuestas.append(client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"}))

        with fases.verificacion():
            # Los 3 intentos durante el bloqueo retornan código HTTP `200 OK` con el mensaje genérico
            assert [r.status_code for r in respuestas] == [200, 200, 200]
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in respuestas)
            # y sin crear sesión autenticada.
            assert "_auth_user_id" not in client.session
            # `bloqueado_hasta` no se extendió.
            usuario.refresh_from_db()
            assert usuario.bloqueado_hasta == bloqueado_hasta_original
            # `intentos_fallidos` permanece igual al original (`0`).
            assert usuario.intentos_fallidos == intentos_fallidos_original == 0
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0066 | 0.0003 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 2 | 0.099 | 0.073 |
| `56b1819` | 2026-12-14 | 0/2 | 0.007 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 2 | 0.099 | 0.073 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0071 | 0.0003 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 2 | 0.099 | 0.073 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0069 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 2 | 0.099 | 0.073 |
| `c439918` | 2026-12-14 | 0/2 | 0.0073 | 0.0004 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 2 | 0.099 | 0.073 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0069 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 2 | 0.099 | 0.073 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0066 | 0.0003 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 2 | 0.099 | 0.073 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0066 | 0.0004 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 2 | 0.099 | 0.073 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0111 | 0.0034 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.138 | 0.108 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0108 | 0.0033 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.138 | 0.108 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0111 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.137 | 0.107 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0113 | 0.0032 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.139 | 0.109 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0114 | 0.0032 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.11 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0114 | 0.0032 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.11 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0114 | 0.0032 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.139 | 0.109 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.011 | 0.0033 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.139 | 0.109 |
| `528b490` | 2026-12-14 | 3/3 | 0.011 | 0.0033 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.14 | 0.109 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.109 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.109 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.11 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.11 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0112 | 0.0036 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.139 | 0.109 |
| `2865189` | 2026-12-14 | 5/5 | 0.0113 | 0.0034 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.139 | 0.109 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0114 | 0.0034 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 6 | 0.139 | 0.109 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0112 | 0.0035 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.139 | 0.109 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0113 | 0.0034 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0114 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.138 | 0.108 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0111 | 0.0035 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.139 | 0.109 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0111 | 0.0034 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.139 | 0.109 |
| `b706282` | 2026-12-14 | 5/5 | 0.0114 | 0.0037 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.109 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0114 | 0.0034 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.11 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0112 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0112 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0114 | 0.0034 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0113 | 0.0037 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 6 | 0.139 | 0.109 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0119 | 0.0034 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.11 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0116 | 0.0034 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 6 | 0.14 | 0.11 |
| `725d165` | 2026-12-14 | 3/3 | 0.0113 | 0.0034 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.139 | 0.109 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0115 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.11 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0117 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.11 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0115 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 6 | 0.14 | 0.11 |

### `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

| Campo | Valor |
| --- | --- |
| Salud | 88/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Expiración del bloqueo temporal y rehabilitación del acceso (validar la frontera temporal asegurando que el acceso sigue restringido antes del vencimiento y se restablece al cumplirse) |
| Nota | Evalúa ambos extremos de la frontera temporal del bloqueo (`minutos_bloqueo - 1s` vs `minutos_bloqueo + 1s`). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0153 | 0.0147 | 0.0159 | 0.0158 | 0.0159 | Mediana | 0.0169 | 100 |
| Verificación | 0.0022 | 0.0021 | 0.0022 | 0.00221 | 0.0022 | Mediana | 0.0024 | 100 |
| Consultas DB | 26 | 22 | 22 | 23.2 | 22 | Mediana | 26 | 0 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.003 | 0.001 | 0.002 | 0.00229 | 0.002 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 8.8e-5 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.394 | 0.394 | 0.395 | 0.395 | 0.394 | Mín. especial | 0.396 | 80 |
| Mem. final | 0.081 | 0.081 | 0.082 | 0.0817 | 0.081 | Mín. especial | 0.083 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.<br>===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Bloquear la cuenta con 5 intentos fallidos en `t0`.<br>=================== | ===================<br>✓ Restaurar el reloj (`parche.stop()`).<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Avanzar el reloj simulado a `t0 + 14 minutos y 59 segundos`<br>✓ y enviar `POST` con las credenciales correctas antes de expirar el bloqueo.<br>✓ Registrar el estado de la sesión antes de expirar el bloqueo.<br>===================<br>✓ Avanzar el reloj simulado a `t0 + 15 minutos y 1 segundo`<br>✓ y enviar `POST` con las credenciales correctas tras expirar el bloqueo.<br>=================== | ===================<br>✓ En `t0 + 14m 59s` la petición es rechazada con código HTTP `200 OK` y el mensaje genérico<br>✓ y sin crear sesión.<br>===================<br>✓ En `t0 + 15m 01s` la petición responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`<br>✓ y crea la sesión autenticada.<br>✓ Tras el acceso, `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1547–1605)_

```python
def test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso(fases):
    """[AC5-005] Frontera temporal del bloqueo: rechazo 1 segundo antes y acceso 1 segundo después."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()
        # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
        url = reverse("login_solicitante")
        # Bloquear la cuenta con 5 intentos fallidos en `t0`.
        for _ in range(5):
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})

    try:
        with fases.ejecucion():
            # Avanzar el reloj simulado a `t0 + 14 minutos y 59 segundos`
            reloj.return_value = t0 + timedelta(minutes=14, seconds=59)
            # y enviar `POST` con las credenciales correctas antes de expirar el bloqueo.
            antes = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            # Registrar el estado de la sesión antes de expirar el bloqueo.
            sesion_antes = client.session.get("_auth_user_id")
            # Avanzar el reloj simulado a `t0 + 15 minutos y 1 segundo`
            reloj.return_value = t0 + timedelta(minutes=15, seconds=1)
            # y enviar `POST` con las credenciales correctas tras expirar el bloqueo.
            despues = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # En `t0 + 14m 59s` la petición es rechazada con código HTTP `200 OK` y el mensaje genérico
            assert antes.status_code == 200
            assert _mensaje_error(antes) == MENSAJE_GENERICO
            # y sin crear sesión.
            assert sesion_antes is None
            # En `t0 + 15m 01s` la petición responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert despues.status_code == 204
            assert despues.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
            # Tras el acceso, `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
            assert usuario.bloqueado_hasta is None
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0143 | 0.0006 | 20 | 8 | 6 | 0.002 | 0.0001 | 0.001 | 1 | 0.391 | 0.078 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0152 | 0.0006 | 20 | 8 | 6 | 0.004 | 0.0002 | 0.001 | 1 | 0.391 | 0.077 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0147 | 0.0006 | 20 | 8 | 6 | 0.004 | 0.0002 | 0.001 | 1 | 0.39 | 0.077 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0143 | 0.0006 | 20 | 8 | 6 | 0.002 | 0.0001 | 0.001 | 1 | 0.391 | 0.078 |
| `c439918` | 2026-12-14 | 0/2 | 0.0159 | 0.0006 | 20 | 8 | 6 | 0.004 | 0.0002 | 0.001 | 1 | 0.391 | 0.078 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0152 | 0.0007 | 20 | 8 | 6 | 0.004 | 0.0002 | 0.001 | 1 | 0.39 | 0.077 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0143 | 0.0006 | 20 | 8 | 6 | 0.002 | 0.0001 | 0.001 | 1 | 0.39 | 0.077 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0142 | 0.0006 | 20 | 8 | 6 | 0.003 | 0.0002 | 0.001 | 1 | 0.391 | 0.078 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0151 | 0.0022 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `78208b6` | 2026-12-14 | 5/5 | 0.016 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0161 | 0.0023 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0162 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0161 | 0.0023 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0161 | 0.0023 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.396 | 0.0825 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0161 | 0.0021 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.395 | 0.0823 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `528b490` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.396 | 0.083 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.396 | 0.0825 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.395 | 0.0823 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.395 | 0.0821 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.395 | 0.0821 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0156 | 0.0021 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.083 |
| `2865189` | 2026-12-14 | 5/5 | 0.0158 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0164 | 0.0022 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0153 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0163 | 0.0022 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.395 | 0.082 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0158 | 0.0024 | 22 | 10 | 6 | 0.001 | 0 | 0.001 | 2 | 0.395 | 0.082 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0147 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0147 | 0.0022 | 22 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.395 | 0.0815 |
| `b706282` | 2026-12-14 | 5/5 | 0.0162 | 0.0022 | 22 | 10 | 6 | 0.004 | 0.0002 | 0.001 | 2 | 0.395 | 0.082 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0162 | 0.0022 | 22 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.396 | 0.0825 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0169 | 0.0022 | 26 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0169 | 0.0022 | 26 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0169 | 0.0022 | 26 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0166 | 0.0022 | 26 | 10 | 6 | 0.004 | 0.0002 | 0.001 | 2 | 0.394 | 0.081 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0159 | 0.0022 | 26 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0159 | 0.0022 | 26 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `725d165` | 2026-12-14 | 3/3 | 0.0159 | 0.0022 | 26 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.016 | 0.0023 | 26 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0153 | 0.0022 | 26 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0153 | 0.0022 | 26 | 10 | 6 | 0.003 | 0.0001 | 0.001 | 2 | 0.394 | 0.081 |

### `test_ac5_006_reinicio_contador_tras_login_exitoso`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Reinicio del contador de intentos fallidos tras un ingreso exitoso (confirmar que el umbral aplica estrictamente a fallos consecutivos y no a errores acumulados en el tiempo) |
| Nota | Fiscaliza estrictamente la palabra "consecutivos" del criterio AC5. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0661 | 0.0573 | 0.0624 | 0.0625 | 0.0624 | Mediana | 0.0679 | 100 |
| Verificación | 0.001 | 0.0009 | 0.001 | 0.00102 | 0.001 | Mediana | 0.0011 | 100 |
| Consultas DB | 88 | 59 | 66 | 69.9 | 66 | Mediana | 88 | 0 |
| Lectura | 42 | 35 | 42 | 40.7 | 42 | Mediana | 42 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.006 | 0.002 | 0.008 | 0.00721 | 0.008 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 0.000114 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 37 | 30 | 37 | 35.7 | ≤2 | Absoluta | 37 | 0 |
| Mem. peak | 0.903 | 0.858 | 0.878 | 0.879 | 0.876 | Mín. especial | 0.903 | 0 |
| Mem. final | 0.303 | 0.267 | 0.281 | 0.283 | 0.281 | Mediana | 0.303 | 0 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar 3 intentos fallidos consecutivos<br>✓ y registrar `intentos_fallidos`.<br>===================<br>✓ Enviar 1 intento exitoso con `"ClaveCorrecta123"`<br>✓ registrar el estado del usuario tras el ingreso<br>✓ y cerrar sesión con `POST /logout/`.<br>===================<br>✓ Enviar 4 nuevos intentos fallidos consecutivos<br>✓ y registrar el estado del usuario tras los nuevos fallos.<br>✓ Enviar 1 intento exitoso final con `"ClaveCorrecta123"`.<br>=================== | ===================<br>✓ Tras los primeros 3 fallos `intentos_fallidos` es `3`.<br>✓ Tras el primer ingreso exitoso `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.<br>✓ Tras los 4 fallos siguientes la cuenta no está bloqueada y `intentos_fallidos` es `4`.<br>===================<br>✓ El último ingreso responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`<br>✓ y reinicia `intentos_fallidos` a `0`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1608–1670)_

```python
def test_ac5_006_reinicio_contador_tras_login_exitoso(fases):
    """[AC5-006] El umbral aplica a fallos consecutivos: un ingreso exitoso reinicia el contador."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 3 intentos fallidos consecutivos
            for _ in range(3):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar `intentos_fallidos`.
            usuario.refresh_from_db()
            intentos_iniciales = usuario.intentos_fallidos
            # Enviar 1 intento exitoso con `"ClaveCorrecta123"`
            client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            # registrar el estado del usuario tras el ingreso
            usuario.refresh_from_db()
            intentos_tras_exito = usuario.intentos_fallidos
            bloqueo_tras_exito = usuario.bloqueado_hasta
            # y cerrar sesión con `POST /logout/`.
            client.post("/logout/")
            # Enviar 4 nuevos intentos fallidos consecutivos
            for _ in range(4):
                client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # y registrar el estado del usuario tras los nuevos fallos.
            usuario.refresh_from_db()
            intentos_finales = usuario.intentos_fallidos
            bloqueado_final = usuario.esta_bloqueado
            # Enviar 1 intento exitoso final con `"ClaveCorrecta123"`.
            final = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # Tras los primeros 3 fallos `intentos_fallidos` es `3`.
            assert intentos_iniciales == 3
            # Tras el primer ingreso exitoso `intentos_fallidos` es `0` y `bloqueado_hasta` es `None`.
            assert intentos_tras_exito == 0
            assert bloqueo_tras_exito is None
            # Tras los 4 fallos siguientes la cuenta no está bloqueada y `intentos_fallidos` es `4`.
            assert not bloqueado_final
            assert intentos_finales == 4
            # El último ingreso responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert final.status_code == 204
            assert final.get("HX-Redirect") == "/solicitar/"
            # y reinicia `intentos_fallidos` a `0`.
            usuario.refresh_from_db()
            assert usuario.intentos_fallidos == 0
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0579 | 0.001 | 59 | 35 | 16 | 0.004 | 0.0001 | 0.001 | 30 | 0.858 | 0.267 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0579 | 0.001 | 59 | 35 | 16 | 0.004 | 0.0001 | 0.001 | 30 | 0.858 | 0.267 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0579 | 0.001 | 59 | 35 | 16 | 0.004 | 0.0001 | 0.001 | 30 | 0.859 | 0.268 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0573 | 0.0009 | 59 | 35 | 16 | 0.006 | 0.0001 | 0.001 | 30 | 0.858 | 0.268 |
| `c439918` | 2026-12-14 | 3/3 | 0.0573 | 0.0009 | 59 | 35 | 16 | 0.006 | 0.0001 | 0.001 | 30 | 0.859 | 0.269 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0573 | 0.0009 | 59 | 35 | 16 | 0.006 | 0.0001 | 0.001 | 30 | 0.859 | 0.269 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0584 | 0.001 | 59 | 35 | 16 | 0.006 | 0.0001 | 0.001 | 30 | 0.859 | 0.269 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0585 | 0.0011 | 59 | 35 | 16 | 0.009 | 0.0002 | 0.001 | 30 | 0.859 | 0.268 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0609 | 0.001 | 66 | 42 | 16 | 0.003 | 0 | 0.001 | 37 | 0.868 | 0.276 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0623 | 0.001 | 66 | 42 | 16 | 0.006 | 0.0001 | 0.001 | 37 | 0.868 | 0.276 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0611 | 0.0011 | 66 | 42 | 16 | 0.009 | 0.0001 | 0.001 | 37 | 0.867 | 0.275 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0639 | 0.0011 | 66 | 42 | 16 | 0.007 | 0.0001 | 0.001 | 37 | 0.876 | 0.281 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0638 | 0.0011 | 66 | 42 | 16 | 0.009 | 0.0001 | 0.001 | 37 | 0.878 | 0.28 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0638 | 0.0011 | 66 | 42 | 16 | 0.009 | 0.0001 | 0.001 | 37 | 0.877 | 0.279 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0614 | 0.0011 | 66 | 42 | 16 | 0.006 | 0.0001 | 0.001 | 37 | 0.877 | 0.279 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0625 | 0.0011 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.877 | 0.28 |
| `528b490` | 2026-12-14 | 3/3 | 0.0625 | 0.0011 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.877 | 0.28 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0618 | 0.001 | 66 | 42 | 16 | 0.004 | 0.0001 | 0.001 | 37 | 0.878 | 0.281 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0618 | 0.001 | 66 | 42 | 16 | 0.004 | 0.0001 | 0.001 | 37 | 0.878 | 0.281 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0618 | 0.001 | 66 | 42 | 16 | 0.004 | 0.0001 | 0.001 | 37 | 0.878 | 0.281 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0618 | 0.001 | 66 | 42 | 16 | 0.004 | 0.0001 | 0.001 | 37 | 0.878 | 0.281 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0618 | 0.001 | 66 | 42 | 16 | 0.004 | 0.0001 | 0.001 | 37 | 0.878 | 0.28 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0628 | 0.0011 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.88 | 0.282 |
| `2865189` | 2026-12-14 | 5/5 | 0.0624 | 0.001 | 66 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.876 | 0.279 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0635 | 0.001 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.881 | 0.283 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0614 | 0.001 | 66 | 42 | 16 | 0.002 | 0 | 0.001 | 37 | 0.881 | 0.283 |
| `da01bef` | 2026-12-14 | 5/5 | 0.062 | 0.001 | 66 | 42 | 16 | 0.011 | 0.0002 | 0.001 | 37 | 0.881 | 0.283 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0639 | 0.001 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.883 | 0.286 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0613 | 0.0011 | 66 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.887 | 0.289 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0613 | 0.0011 | 66 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.887 | 0.289 |
| `b706282` | 2026-12-14 | 5/5 | 0.0636 | 0.001 | 66 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 37 | 0.887 | 0.289 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0636 | 0.001 | 66 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.887 | 0.289 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0668 | 0.001 | 88 | 42 | 16 | 0.012 | 0.0001 | 0.001 | 37 | 0.894 | 0.296 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0668 | 0.001 | 88 | 42 | 16 | 0.009 | 0.0001 | 0.001 | 37 | 0.894 | 0.296 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0669 | 0.001 | 88 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.895 | 0.298 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0662 | 0.0009 | 88 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.895 | 0.297 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0672 | 0.001 | 88 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.896 | 0.299 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0672 | 0.001 | 88 | 42 | 16 | 0.008 | 0.0001 | 0.001 | 37 | 0.896 | 0.299 |
| `725d165` | 2026-12-14 | 3/3 | 0.0659 | 0.001 | 88 | 42 | 16 | 0.006 | 0.0001 | 0.001 | 37 | 0.896 | 0.299 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0679 | 0.001 | 88 | 42 | 16 | 0.013 | 0.0001 | 0.001 | 37 | 0.903 | 0.302 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0661 | 0.001 | 88 | 42 | 16 | 0.006 | 0.0001 | 0.001 | 37 | 0.903 | 0.303 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0661 | 0.001 | 88 | 42 | 16 | 0.006 | 0.0001 | 0.001 | 37 | 0.903 | 0.303 |

### `test_ac5_007_aislamiento_bloqueo_por_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 71/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Aislamiento del bloqueo por cuenta (asegurar que bloquear a un usuario no interfiere con el acceso legítimo de otras cuentas) |
| Nota | Asegura que el bloqueo se aplique a nivel de cuenta y no por sesión o cliente compartido. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.042 | 0.0355 | 0.0397 | 0.0395 | 0.0397 | Mediana | 0.0423 | 100 |
| Verificación | 0.0028 | 0.0026 | 0.0028 | 0.0028 | 0.0028 | Mediana | 0.0029 | 100 |
| Consultas DB | 48 | 31 | 36 | 37.9 | 36 | Mediana | 48 | 0 |
| Lectura | 24 | 19 | 24 | 23 | 24 | Mediana | 24 | 100 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.004 | 0.002 | 0.006 | 0.00567 | 0.006 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000162 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 12 | 17 | 16 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.752 | 0.723 | 0.739 | 0.738 | 0.739 | Mediana | 0.752 | 4 |
| Mem. final | 0.256 | 0.234 | 0.243 | 0.244 | 0.243 | Mediana | 0.256 | 4 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario A activo con rol `Solicitante` (`usuario.a@uach.cl`, clave `"ClaveA123"`).<br>✓ Usuario B activo con rol `Solicitante` (`usuario.b@uach.cl`, clave `"ClaveB123"`).<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar los usuarios de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Ejecutar 5 intentos fallidos consecutivos contra `usuario.a@uach.cl`.<br>✓ Con el mismo cliente HTTP, enviar `POST` con `username="usuario.b@uach.cl"` y `password="ClaveB123"`.<br>=================== | ===================<br>✓ `usuario.a@uach.cl` queda bloqueado.<br>✓ `usuario.b@uach.cl` no presenta bloqueo<br>✓ ni intentos fallidos.<br>===================<br>✓ El login de B responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`<br>✓ y crea la sesión autenticada de B.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1673–1719)_

```python
def test_ac5_007_aislamiento_bloqueo_por_cuenta(fases):
    """[AC5-007] Bloquear una cuenta no afecta a otras, ni siquiera desde el mismo cliente."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario A activo con rol `Solicitante` (`usuario.a@uach.cl`, clave `"ClaveA123"`).
        usuario_a = _crear_usuario("usuario.a@uach.cl", "ClaveA123", roles=[Rol.SOLICITANTE])
        # Usuario B activo con rol `Solicitante` (`usuario.b@uach.cl`, clave `"ClaveB123"`).
        usuario_b = _crear_usuario("usuario.b@uach.cl", "ClaveB123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Ejecutar 5 intentos fallidos consecutivos contra `usuario.a@uach.cl`.
            for _ in range(5):
                client.post(url, {"username": "usuario.a@uach.cl", "password": "ClaveErronea"})
            # Con el mismo cliente HTTP, enviar `POST` con `username="usuario.b@uach.cl"` y `password="ClaveB123"`.
            login_b = client.post(url, {"username": "usuario.b@uach.cl", "password": "ClaveB123"})

        with fases.verificacion():
            # `usuario.a@uach.cl` queda bloqueado.
            usuario_a.refresh_from_db()
            assert usuario_a.esta_bloqueado
            # `usuario.b@uach.cl` no presenta bloqueo
            usuario_b.refresh_from_db()
            assert not usuario_b.esta_bloqueado
            # ni intentos fallidos.
            assert usuario_b.intentos_fallidos == 0
            # El login de B responde código HTTP `204 No Content` con `HX-Redirect: /solicitar/`
            assert login_b.status_code == 204
            assert login_b.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada de B.
            assert client.session.get("_auth_user_id") == str(usuario_b.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0372 | 0.0028 | 31 | 19 | 8 | 0.008 | 0.0003 | 0.001 | 12 | 0.725 | 0.236 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0372 | 0.0028 | 31 | 19 | 8 | 0.008 | 0.0003 | 0.001 | 12 | 0.724 | 0.236 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0372 | 0.0026 | 31 | 19 | 8 | 0.008 | 0.0003 | 0.001 | 12 | 0.724 | 0.236 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0368 | 0.0028 | 31 | 19 | 8 | 0.007 | 0.0002 | 0.001 | 12 | 0.725 | 0.236 |
| `c439918` | 2026-12-14 | 3/3 | 0.0368 | 0.0028 | 31 | 19 | 8 | 0.007 | 0.0002 | 0.001 | 12 | 0.725 | 0.236 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0368 | 0.0028 | 31 | 19 | 8 | 0.004 | 0.0001 | 0.001 | 12 | 0.726 | 0.236 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0366 | 0.0028 | 31 | 19 | 8 | 0.006 | 0.0002 | 0.001 | 12 | 0.724 | 0.235 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0355 | 0.0028 | 31 | 19 | 8 | 0.002 | 0.0001 | 0.001 | 12 | 0.723 | 0.234 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0389 | 0.0028 | 36 | 24 | 8 | 0.002 | 0.0001 | 0.001 | 17 | 0.732 | 0.24 |
| `78208b6` | 2026-12-14 | 5/5 | 0.038 | 0.0028 | 36 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 17 | 0.731 | 0.24 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0401 | 0.0029 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.733 | 0.241 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0398 | 0.0028 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.737 | 0.243 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0401 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.243 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0401 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.243 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0401 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.244 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0398 | 0.0028 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.738 | 0.243 |
| `528b490` | 2026-12-14 | 3/3 | 0.0398 | 0.0028 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.738 | 0.242 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0394 | 0.0028 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.244 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0394 | 0.0028 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.244 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0394 | 0.0028 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.738 | 0.243 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0394 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.739 | 0.244 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0394 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.738 | 0.243 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0402 | 0.0028 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.739 | 0.243 |
| `2865189` | 2026-12-14 | 5/5 | 0.0392 | 0.0027 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.738 | 0.242 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.04 | 0.0028 | 36 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.738 | 0.243 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0404 | 0.0029 | 36 | 24 | 8 | 0.003 | 0.0001 | 0.001 | 17 | 0.737 | 0.242 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0398 | 0.0029 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.739 | 0.243 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0391 | 0.0027 | 36 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 17 | 0.74 | 0.245 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0395 | 0.0028 | 36 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.743 | 0.248 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0395 | 0.0028 | 36 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.744 | 0.248 |
| `b706282` | 2026-12-14 | 5/5 | 0.0391 | 0.0029 | 36 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 17 | 0.742 | 0.247 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0391 | 0.0029 | 36 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 17 | 0.743 | 0.248 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0406 | 0.0029 | 48 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.746 | 0.252 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0406 | 0.0029 | 48 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.746 | 0.251 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0409 | 0.0028 | 48 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 17 | 0.745 | 0.25 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0402 | 0.0028 | 48 | 24 | 8 | 0.003 | 0.0001 | 0.001 | 17 | 0.744 | 0.25 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0423 | 0.0028 | 48 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.745 | 0.251 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0423 | 0.0028 | 48 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.746 | 0.252 |
| `725d165` | 2026-12-14 | 3/3 | 0.0423 | 0.0028 | 48 | 24 | 8 | 0.005 | 0.0001 | 0.001 | 17 | 0.746 | 0.252 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.042 | 0.0028 | 48 | 24 | 8 | 0.007 | 0.0001 | 0.001 | 17 | 0.752 | 0.255 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.042 | 0.0028 | 48 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 17 | 0.752 | 0.256 |
| `50acfac` | 2026-12-14 | 3/3 | 0.042 | 0.0028 | 48 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 17 | 0.752 | 0.256 |

### `test_ac5_008_persistencia_bloqueo_entre_sesiones`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Persistencia del bloqueo en servidor entre sesiones distintas (garantizar que la restricción no puede evadirse borrando cookies o cambiando de navegador) |
| Nota | Garantiza que borrar cookies o abrir una ventana de incógnito no permite evadir el bloqueo temporal. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0387 | 0.0347 | 0.036 | 0.0364 | 0.036 | Mediana | 0.0393 | 100 |
| Verificación | 0.0034 | 0.0031 | 0.0033 | 0.00329 | 0.0033 | Mediana | 0.0036 | 100 |
| Consultas DB | 38 | 28 | 28 | 30.9 | 28 | Mediana | 38 | 0 |
| Lectura | 23 | 23 | 23 | 23 | 23 | Mediana | 23 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.002 | 0.002 | 0.004 | 0.00415 | 0.004 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0001 | 0.000135 | 0.0001 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 20 | 20 | 20 | 20 | ≤2 | Absoluta | 20 | 0 |
| Mem. peak | 0.478 | 0.449 | 0.46 | 0.462 | 0.458 | Mín. especial | 0.479 | 2 |
| Mem. final | 0.262 | 0.238 | 0.244 | 0.247 | 0.242 | Mín. especial | 0.262 | 2 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Dos clientes HTTP independientes (`cliente_navegador_1` y `cliente_navegador_2`) sin cookies compartidas.<br>=================== | ===================<br>✓ Limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Desde `cliente_navegador_1`, enviar 5 peticiones `POST` fallidas consecutivas.<br>✓ Desde `cliente_navegador_2`, enviar `POST` con la contraseña correcta `"ClaveCorrecta123"`.<br>=================== | ===================<br>✓ La petición desde `cliente_navegador_2` es rechazada con código HTTP `200 OK` y el mensaje genérico<br>✓ sin cabecera `HX-Redirect`.<br>✓ `cliente_navegador_2` no obtiene sesión autenticada.<br>✓ El bloqueo persiste en la base de datos del servidor.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1722–1760)_

```python
def test_ac5_008_persistencia_bloqueo_entre_sesiones(fases):
    """[AC5-008] El bloqueo vive en el servidor y no se evade cambiando de navegador."""
    with fases.setup():
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Dos clientes HTTP independientes (`cliente_navegador_1` y `cliente_navegador_2`) sin cookies compartidas.
        cliente_navegador_1 = Client()
        cliente_navegador_2 = Client()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Desde `cliente_navegador_1`, enviar 5 peticiones `POST` fallidas consecutivas.
            for _ in range(5):
                cliente_navegador_1.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"})
            # Desde `cliente_navegador_2`, enviar `POST` con la contraseña correcta `"ClaveCorrecta123"`.
            response = cliente_navegador_2.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # La petición desde `cliente_navegador_2` es rechazada con código HTTP `200 OK` y el mensaje genérico
            assert response.status_code == 200
            assert _mensaje_error(response) == MENSAJE_GENERICO
            # sin cabecera `HX-Redirect`.
            assert not response.has_header("HX-Redirect")
            # `cliente_navegador_2` no obtiene sesión autenticada.
            assert "_auth_user_id" not in cliente_navegador_2.session
            # El bloqueo persiste en la base de datos del servidor.
            usuario.refresh_from_db()
            assert usuario.esta_bloqueado
    finally:
        with fases.teardown():
            # Limpiar cookies de ambos clientes HTTP.
            cliente_navegador_1.cookies.clear()
            cliente_navegador_2.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.032 | 0.0006 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 13 | 0.442 | 0.231 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0319 | 0.0006 | 21 | 16 | 5 | 0.003 | 0.0001 | 0.001 | 13 | 0.441 | 0.23 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0317 | 0.0006 | 21 | 16 | 5 | 0.006 | 0.0003 | 0.001 | 13 | 0.442 | 0.232 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0318 | 0.0005 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 13 | 0.441 | 0.231 |
| `c439918` | 2026-12-14 | 0/2 | 0.0335 | 0.0006 | 21 | 16 | 5 | 0.01 | 0.0005 | 0.001 | 13 | 0.442 | 0.231 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0328 | 0.0006 | 21 | 16 | 5 | 0.01 | 0.0005 | 0.001 | 13 | 0.442 | 0.231 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0313 | 0.0006 | 21 | 16 | 5 | 0.003 | 0.0001 | 0.001 | 13 | 0.439 | 0.229 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0313 | 0.0006 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 13 | 0.439 | 0.229 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0362 | 0.0032 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 20 | 0.449 | 0.238 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0362 | 0.0033 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.452 | 0.24 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0352 | 0.0032 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.452 | 0.24 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0356 | 0.0031 | 28 | 23 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.457 | 0.243 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0354 | 0.0033 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.46 | 0.244 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0354 | 0.0033 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.46 | 0.243 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0354 | 0.0031 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.459 | 0.244 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0359 | 0.0033 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.46 | 0.244 |
| `528b490` | 2026-12-14 | 3/3 | 0.0359 | 0.0033 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.459 | 0.243 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0355 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.46 | 0.244 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0355 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.459 | 0.243 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0355 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.458 | 0.242 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0355 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.458 | 0.243 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0355 | 0.0032 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.458 | 0.242 |
| `94b675a` | 2026-12-14 | 5/5 | 0.035 | 0.0032 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.46 | 0.244 |
| `2865189` | 2026-12-14 | 5/5 | 0.0351 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.458 | 0.242 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0355 | 0.0033 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.458 | 0.243 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0361 | 0.0033 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.458 | 0.242 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0357 | 0.0033 | 28 | 23 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.459 | 0.243 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0347 | 0.0034 | 28 | 23 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.459 | 0.244 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0364 | 0.0031 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.464 | 0.249 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0364 | 0.0031 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 20 | 0.465 | 0.249 |
| `b706282` | 2026-12-14 | 5/5 | 0.0361 | 0.0033 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 20 | 0.463 | 0.247 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0361 | 0.0033 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 20 | 0.464 | 0.248 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0377 | 0.0031 | 38 | 23 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.468 | 0.253 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0377 | 0.0031 | 38 | 23 | 5 | 0.007 | 0.0002 | 0.001 | 20 | 0.467 | 0.252 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0393 | 0.0033 | 38 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.467 | 0.252 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0374 | 0.0031 | 38 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 20 | 0.467 | 0.252 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0373 | 0.0035 | 38 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.467 | 0.253 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0373 | 0.0034 | 38 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.467 | 0.253 |
| `725d165` | 2026-12-14 | 3/3 | 0.0373 | 0.0032 | 38 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 20 | 0.468 | 0.253 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0391 | 0.0036 | 38 | 23 | 5 | 0.005 | 0.0001 | 0.001 | 20 | 0.478 | 0.262 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0387 | 0.0034 | 38 | 23 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.479 | 0.262 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0387 | 0.0034 | 38 | 23 | 5 | 0.002 | 0.0001 | 0.001 | 20 | 0.478 | 0.262 |

### `test_ac5_010_no_filtracion_existencia_multiples_fallos`

| Campo | Valor |
| --- | --- |
| Salud | 71/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-010] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | No filtración de existencia de cuentas ante múltiples intentos fallidos (mantener la protección contra enumeración incluso bajo intentos repetidos que superan el umbral de bloqueo) |
| Nota | Fiscaliza la coherencia entre AC4 (anti-enumeración) y AC5 (bloqueo temporal) bajo ataques de fuerza bruta repetidos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0584 | 0.055 | 0.0561 | 0.0568 | 0.0561 | Mediana | 0.0603 | 100 |
| Verificación | 0.0006 | 0.0005 | 0.0006 | 0.000579 | 0.0006 | Mediana | 0.0006 | 100 |
| Consultas DB | 56 | 46 | 46 | 48.9 | 46 | Mediana | 56 | 0 |
| Lectura | 41 | 41 | 41 | 41 | 41 | Mediana | 41 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.004 | 0.001 | 0.0055 | 0.00547 | 0.0055 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0001 | 0.000106 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 36 | 36 | 36 | 36 | ≤2 | Absoluta | 36 | 0 |
| Mem. peak | 0.702 | 0.668 | 0.683 | 0.685 | 0.679 | Mín. especial | 0.703 | 4 |
| Mem. final | 0.674 | 0.641 | 0.655 | 0.658 | 0.651 | Mín. especial | 0.675 | 4 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Usuario registrado activo (`existente@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar 6 peticiones `POST` fallidas consecutivas para `existente@uach.cl`.<br>✓ Enviar 6 peticiones `POST` fallidas consecutivas para `inexistente@uach.cl`<br>✓ y normalizar las respuestas de los intentos 5 y 6 de ambos correos.<br>=================== | ===================<br>✓ En los intentos 5 y 6 ambos correos reciben el mismo código HTTP `200`.<br>✓ En los intentos 5 y 6 ambos correos reciben el mensaje genérico.<br>✓ En los intentos 5 y 6 el HTML normalizado es idéntico entre ambos correos.<br>✓ La respuesta no anuncia `"Cuenta bloqueada"` ni los intentos restantes.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1817–1857)_

```python
def test_ac5_010_no_filtracion_existencia_multiples_fallos(fases):
    """[AC5-010] Superado el umbral, cuenta existente e inexistente siguen siendo indistinguibles."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
        Parametros.cargar()
        # Usuario registrado activo (`existente@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("existente@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 6 peticiones `POST` fallidas consecutivas para `existente@uach.cl`.
            existentes = [client.post(url, {"username": "existente@uach.cl", "password": "ClaveErronea"}) for _ in range(6)]
            # Enviar 6 peticiones `POST` fallidas consecutivas para `inexistente@uach.cl`
            inexistentes = [client.post(url, {"username": "inexistente@uach.cl", "password": "ClaveErronea"}) for _ in range(6)]
            # y normalizar las respuestas de los intentos 5 y 6 de ambos correos.
            html_existente = [_normalizar(r.content.decode("utf-8")) for r in existentes[4:]]
            html_inexistente = [_normalizar(r.content.decode("utf-8")) for r in inexistentes[4:]]

        with fases.verificacion():
            # En los intentos 5 y 6 ambos correos reciben el mismo código HTTP `200`.
            assert [r.status_code for r in existentes[4:]] == [r.status_code for r in inexistentes[4:]] == [200, 200]
            # En los intentos 5 y 6 ambos correos reciben el mensaje genérico.
            assert all(_mensaje_error(r) == MENSAJE_GENERICO for r in existentes[4:] + inexistentes[4:])
            # En los intentos 5 y 6 el HTML normalizado es idéntico entre ambos correos.
            assert html_existente == html_inexistente
            # La respuesta no anuncia `"Cuenta bloqueada"` ni los intentos restantes.
            for contenido in html_existente:
                assert "cuenta bloqueada" not in contenido.lower()
                assert "restante" not in contenido.lower()
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0487 | 0.0003 | 33 | 28 | 5 | 0.007 | 0.0002 | 0.001 | 23 | 0.639 | 0.612 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0485 | 0.0003 | 33 | 28 | 5 | 0.01 | 0.0003 | 0.001 | 23 | 0.639 | 0.612 |
| `aacc396` | 2026-12-14 | 0/2 | 0.05 | 0.0003 | 33 | 28 | 5 | 0.009 | 0.0003 | 0.001 | 23 | 0.639 | 0.612 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0471 | 0.0003 | 33 | 28 | 5 | 0.006 | 0.0002 | 0.001 | 23 | 0.64 | 0.613 |
| `c439918` | 2026-12-14 | 0/2 | 0.0519 | 0.0004 | 33 | 28 | 5 | 0.017 | 0.0005 | 0.001 | 23 | 0.641 | 0.614 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0515 | 0.0003 | 33 | 28 | 5 | 0.015 | 0.0005 | 0.001 | 23 | 0.64 | 0.613 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0474 | 0.0003 | 33 | 28 | 5 | 0.006 | 0.0002 | 0.001 | 23 | 0.64 | 0.613 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0471 | 0.0003 | 33 | 28 | 5 | 0.004 | 0.0001 | 0.001 | 23 | 0.64 | 0.614 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0557 | 0.0006 | 46 | 41 | 5 | 0.002 | 0 | 0.001 | 36 | 0.668 | 0.641 |
| `78208b6` | 2026-12-14 | 5/5 | 0.055 | 0.0005 | 46 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 36 | 0.67 | 0.642 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0561 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 36 | 0.672 | 0.644 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0551 | 0.0006 | 46 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 36 | 0.679 | 0.651 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.056 | 0.0006 | 46 | 41 | 5 | 0.001 | 0 | 0.001 | 36 | 0.684 | 0.656 |
| `c199a04` | 2026-12-14 | 3/3 | 0.056 | 0.0005 | 46 | 41 | 5 | 0.001 | 0 | 0.001 | 36 | 0.682 | 0.654 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.056 | 0.0005 | 46 | 41 | 5 | 0.001 | 0 | 0.001 | 36 | 0.682 | 0.654 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.681 | 0.653 |
| `528b490` | 2026-12-14 | 3/3 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.681 | 0.653 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0568 | 0.0006 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.682 | 0.654 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0551 | 0.0006 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.682 | 0.654 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0551 | 0.0005 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.681 | 0.653 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0551 | 0.0005 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.68 | 0.653 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0551 | 0.0005 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.679 | 0.651 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0561 | 0.0005 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.683 | 0.655 |
| `2865189` | 2026-12-14 | 5/5 | 0.0555 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 36 | 0.679 | 0.652 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0559 | 0.0006 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.683 | 0.655 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0552 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.68 | 0.652 |
| `da01bef` | 2026-12-14 | 5/5 | 0.055 | 0.0006 | 46 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 36 | 0.682 | 0.654 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0551 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.683 | 0.655 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0572 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.689 | 0.661 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0572 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.689 | 0.661 |
| `b706282` | 2026-12-14 | 5/5 | 0.0565 | 0.0006 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.687 | 0.66 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0565 | 0.0006 | 46 | 41 | 5 | 0.005 | 0.0001 | 0.001 | 36 | 0.688 | 0.661 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0591 | 0.0006 | 56 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.693 | 0.666 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0591 | 0.0006 | 56 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.693 | 0.665 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0602 | 0.0006 | 56 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 36 | 0.693 | 0.665 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0579 | 0.0006 | 56 | 41 | 5 | 0.007 | 0.0001 | 0.001 | 36 | 0.69 | 0.663 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0603 | 0.0006 | 56 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 36 | 0.693 | 0.666 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0596 | 0.0006 | 56 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 36 | 0.694 | 0.667 |
| `725d165` | 2026-12-14 | 3/3 | 0.0596 | 0.0006 | 56 | 41 | 5 | 0.009 | 0.0002 | 0.001 | 36 | 0.693 | 0.666 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0578 | 0.0006 | 56 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 36 | 0.702 | 0.674 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0584 | 0.0006 | 56 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 36 | 0.703 | 0.675 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0584 | 0.0006 | 56 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 36 | 0.702 | 0.674 |

### `test_ac5_011_respeto_parametros_configurables_seguridad`

| Campo | Valor |
| --- | --- |
| Salud | 71/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-011] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta después de 5 intentos fallidos consecutivos por motivos de seguridad. |
| Descripción del caso de prueba | Respeto a parámetros configurables de seguridad (comprobar que la política de bloqueo responde dinámicamente a las reglas configuradas por administración y no a valores fijos) |
| Nota | Verifica la integración entre US-01 y US-04 (`configuracion.models.Parametros`) sin valores fijos en el código. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0413 | 0.0381 | 0.0395 | 0.04 | 0.0395 | Mediana | 0.0424 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.000203 | 0.0002 | Mediana | 0.0003 | 100 |
| Consultas DB | 48 | 38 | 38 | 40.9 | 38 | Mediana | 48 | 0 |
| Lectura | 23 | 23 | 23 | 23 | 23 | Mediana | 23 | 100 |
| Escritura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| T. DB total | 0.005 | 0.005 | 0.006 | 0.00609 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0001 | 0.000141 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 14 | 14 | 14 | 14 | ≤2 | Absoluta | 14 | 0 |
| Mem. peak | 0.73 | 0.704 | 0.714 | 0.716 | 0.714 | Mediana | 0.731 | 9 |
| Mem. final | 0.409 | 0.384 | 0.393 | 0.396 | 0.393 | Mediana | 0.41 | 3 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Configurar `Parametros` con `intentos_maximos=3` y `minutos_bloqueo=7`.<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.<br>✓ Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.<br>=================== | ===================<br>✓ Restaurar el reloj (`parche.stop()`).<br>✓ Restaurar los parámetros por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Enviar 3 intentos fallidos consecutivos en `t0`<br>✓ y registrar el estado del usuario.<br>===================<br>✓ Avanzar el reloj simulado a `t0 + 6 minutos` e ingresar con la contraseña correcta.<br>✓ Avanzar el reloj simulado a `t0 + 7 minutos y 1 segundo` e ingresar con la contraseña correcta.<br>=================== | ===================<br>✓ El bloqueo se activa en el 3.º fallo hasta `t0 + 7 minutos`.<br>✓ El mensaje de error refleja los parámetros vigentes (`"Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."`).<br>===================<br>✓ En `t0 + 6 minutos` el acceso con clave correcta es rechazado con código HTTP `200 OK` y sin sesión.<br>✓ En `t0 + 7 minutos y 1 segundo` el acceso responde `204` con `HX-Redirect: /solicitar/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1860–1919)_

```python
def test_ac5_011_respeto_parametros_configurables_seguridad(fases):
    """[AC5-011] El bloqueo aplica los valores vigentes de `intentos_maximos` y `minutos_bloqueo`."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Configurar `Parametros` con `intentos_maximos=3` y `minutos_bloqueo=7`.
        parametros = Parametros.cargar()
        parametros.intentos_maximos = 3
        parametros.minutos_bloqueo = 7
        parametros.save()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveCorrecta123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveCorrecta123", roles=[Rol.SOLICITANTE])
        # Reloj controlado en `t0` mediante `mock.patch("django.utils.timezone.now")`.
        t0 = timezone.now()
        parche = mock.patch("django.utils.timezone.now", return_value=t0)
        reloj = parche.start()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Enviar 3 intentos fallidos consecutivos en `t0`
            fallidos = [client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveErronea"}) for _ in range(3)]
            # y registrar el estado del usuario.
            usuario.refresh_from_db()
            # Avanzar el reloj simulado a `t0 + 6 minutos` e ingresar con la contraseña correcta.
            reloj.return_value = t0 + timedelta(minutes=6)
            bloqueado = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})
            sesion_bloqueado = client.session.get("_auth_user_id")
            # Avanzar el reloj simulado a `t0 + 7 minutos y 1 segundo` e ingresar con la contraseña correcta.
            reloj.return_value = t0 + timedelta(minutes=7, seconds=1)
            expirado = client.post(url, {"username": "solicitante@uach.cl", "password": "ClaveCorrecta123"})

        with fases.verificacion():
            # El bloqueo se activa en el 3.º fallo hasta `t0 + 7 minutos`.
            assert usuario.bloqueado_hasta == t0 + timedelta(minutes=7)
            # El mensaje de error refleja los parámetros vigentes (`"Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."`).
            assert _mensaje_error(fallidos[-1]) == "Correo o contraseña incorrectos. Tras 3 intentos seguidos la cuenta se bloquea 7 minutos."
            # En `t0 + 6 minutos` el acceso con clave correcta es rechazado con código HTTP `200 OK` y sin sesión.
            assert bloqueado.status_code == 200
            assert sesion_bloqueado is None
            # En `t0 + 7 minutos y 1 segundo` el acceso responde `204` con `HX-Redirect: /solicitar/`.
            assert expirado.status_code == 204
            assert expirado.get("HX-Redirect") == "/solicitar/"
    finally:
        with fases.teardown():
            # Restaurar el reloj (`parche.stop()`).
            parche.stop()
            # Restaurar los parámetros por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`).
            parametros.intentos_maximos = 5
            parametros.minutos_bloqueo = 15
            parametros.save()
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0356 | 0.0006 | 33 | 18 | 9 | 0.004 | 0.0001 | 0.001 | 9 | 0.696 | 0.376 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0358 | 0.0006 | 33 | 18 | 9 | 0.008 | 0.0002 | 0.001 | 9 | 0.697 | 0.376 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0354 | 0.0005 | 33 | 18 | 9 | 0.008 | 0.0002 | 0.001 | 9 | 0.696 | 0.375 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0359 | 0.0006 | 33 | 18 | 9 | 0.006 | 0.0002 | 0.001 | 9 | 0.697 | 0.377 |
| `c439918` | 2026-12-14 | 0/2 | 0.0386 | 0.0006 | 33 | 18 | 9 | 0.009 | 0.0003 | 0.001 | 9 | 0.696 | 0.376 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0383 | 0.0007 | 33 | 18 | 9 | 0.008 | 0.0002 | 0.001 | 9 | 0.698 | 0.377 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0356 | 0.0005 | 33 | 18 | 9 | 0.007 | 0.0002 | 0.001 | 9 | 0.698 | 0.377 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0361 | 0.0006 | 33 | 18 | 9 | 0.006 | 0.0002 | 0.001 | 9 | 0.697 | 0.377 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0389 | 0.0002 | 38 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 14 | 0.704 | 0.384 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0381 | 0.0002 | 38 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 14 | 0.705 | 0.385 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0392 | 0.0002 | 38 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 14 | 0.705 | 0.385 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0399 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.71 | 0.39 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0384 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.712 | 0.391 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0384 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.712 | 0.391 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0384 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.711 | 0.391 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0394 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.709 | 0.389 |
| `528b490` | 2026-12-14 | 3/3 | 0.0394 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.709 | 0.389 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0402 | 0.0002 | 38 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 14 | 0.709 | 0.389 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0388 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.71 | 0.39 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0388 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.71 | 0.39 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0388 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.709 | 0.389 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0388 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.71 | 0.39 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0391 | 0.0002 | 38 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 14 | 0.711 | 0.391 |
| `2865189` | 2026-12-14 | 5/5 | 0.0388 | 0.0002 | 38 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 14 | 0.71 | 0.39 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0397 | 0.0002 | 38 | 23 | 9 | 0.008 | 0.0002 | 0.001 | 14 | 0.714 | 0.393 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0394 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.714 | 0.393 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0402 | 0.0002 | 38 | 23 | 9 | 0.009 | 0.0002 | 0.001 | 14 | 0.713 | 0.393 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0387 | 0.0003 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.715 | 0.395 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0407 | 0.0002 | 38 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 14 | 0.721 | 0.4 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0393 | 0.0002 | 38 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.721 | 0.401 |
| `b706282` | 2026-12-14 | 5/5 | 0.0396 | 0.0002 | 38 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 14 | 0.721 | 0.401 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0396 | 0.0002 | 38 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 14 | 0.722 | 0.402 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.042 | 0.0002 | 48 | 23 | 9 | 0.008 | 0.0002 | 0.001 | 14 | 0.724 | 0.403 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.042 | 0.0002 | 48 | 23 | 9 | 0.008 | 0.0002 | 0.001 | 14 | 0.724 | 0.403 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0419 | 0.0002 | 48 | 23 | 9 | 0.007 | 0.0001 | 0.001 | 14 | 0.725 | 0.405 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0417 | 0.0002 | 48 | 23 | 9 | 0.008 | 0.0002 | 0.001 | 14 | 0.724 | 0.404 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0419 | 0.0002 | 48 | 23 | 9 | 0.007 | 0.0001 | 0.001 | 14 | 0.726 | 0.406 |
| `0190b2b` | 2026-12-14 | 3/3 | 0.0419 | 0.0002 | 48 | 23 | 9 | 0.007 | 0.0001 | 0.001 | 14 | 0.726 | 0.406 |
| `725d165` | 2026-12-14 | 3/3 | 0.0419 | 0.0002 | 48 | 23 | 9 | 0.007 | 0.0001 | 0.001 | 14 | 0.726 | 0.406 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0424 | 0.0002 | 48 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.731 | 0.41 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0413 | 0.0002 | 48 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.729 | 0.409 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0413 | 0.0002 | 48 | 23 | 9 | 0.005 | 0.0001 | 0.001 | 14 | 0.73 | 0.409 |

### `test_ac6_001_visibilidad_opcion_cambio_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Visibilidad de la opción de cambio de contraseña (confirmar que cualquier usuario sin sesión puede encontrar fácilmente el acceso a la recuperación desde el inicio de sesión) |
| Nota | Happy Path de descubribilidad del flujo de recuperación desde la pantalla de inicio de sesión. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.011 | 0.0102 | 0.0111 | 0.0112 | 0.0111 | Mediana | 0.0119 | 100 |
| Verificación | 0.0027 | 0.0024 | 0.0026 | 0.00258 | 0.0026 | Mediana | 0.0027 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.281 | 0.281 | 0.308 | 0.303 | 0.281 | Mín. especial | 0.324 | 100 |
| Mem. final | 0.262 | 0.261 | 0.29 | 0.285 | 0.261 | Mín. especial | 0.306 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/solicitante/entrar/`<br>✓ y parsear la estructura HTML de la página.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`.<br>✓ Existe un enlace con texto `"¿Olvidaste tu contraseña?"`<br>✓ que apunta a `/clave/` (`href="/clave/"`).<br>✓ El acceso se ofrece sin sesión autenticada previa.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1922–1952)_

```python
def test_ac6_001_visibilidad_opcion_cambio_contrasena(fases):
    """[AC6-001] La opción de cambio de contraseña es visible sin sesión (Happy Path)."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url = reverse("login_solicitante")
            # Realizar una petición `GET` a `/solicitante/entrar/`
            response = client.get(url)
            # y parsear la estructura HTML de la página.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe un enlace con texto `"¿Olvidaste tu contraseña?"`
            enlace = next((e for e in estructura["enlaces"] if e["texto"] == "¿Olvidaste tu contraseña?"), None)
            assert enlace is not None
            # que apunta a `/clave/` (`href="/clave/"`).
            assert enlace["attrs"].get("href") == "/clave/"
            # El acceso se ofrece sin sesión autenticada previa.
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0001 | 0 | 0.004 | 0.002 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0113 | 0.0026 | 0.289 | 0.27 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0113 | 0.0025 | 0.289 | 0.27 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0113 | 0.0025 | 0.289 | 0.27 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0114 | 0.0025 | 0.295 | 0.276 |
| `c439918` | 2026-12-14 | 3/3 | 0.0114 | 0.0025 | 0.295 | 0.277 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0114 | 0.0025 | 0.295 | 0.276 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0114 | 0.0027 | 0.293 | 0.275 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0116 | 0.0025 | 0.293 | 0.274 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0114 | 0.0027 | 0.293 | 0.274 |
| `78208b6` | 2026-12-14 | 5/5 | 0.011 | 0.0026 | 0.289 | 0.27 |
| `124ae67` | 2026-12-14 | 5/5 | 0.011 | 0.0025 | 0.289 | 0.27 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0114 | 0.0027 | 0.292 | 0.274 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0104 | 0.0027 | 0.291 | 0.273 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0104 | 0.0027 | 0.291 | 0.273 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0102 | 0.0027 | 0.291 | 0.273 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0111 | 0.0026 | 0.308 | 0.29 |
| `528b490` | 2026-12-14 | 3/3 | 0.0111 | 0.0026 | 0.308 | 0.29 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0111 | 0.0025 | 0.308 | 0.291 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.011 | 0.0025 | 0.308 | 0.29 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0108 | 0.0025 | 0.308 | 0.29 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0108 | 0.0025 | 0.308 | 0.29 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0108 | 0.0025 | 0.307 | 0.29 |
| `94b675a` | 2026-12-14 | 5/5 | 0.011 | 0.0024 | 0.308 | 0.29 |
| `2865189` | 2026-12-14 | 5/5 | 0.0108 | 0.0024 | 0.308 | 0.29 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0109 | 0.0025 | 0.308 | 0.29 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.011 | 0.0026 | 0.308 | 0.291 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0108 | 0.0024 | 0.308 | 0.29 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0109 | 0.0027 | 0.308 | 0.291 |
| `48375c8` | 2026-12-14 | 5/5 | 0.011 | 0.0027 | 0.313 | 0.296 |
| `b906a21` | 2026-12-14 | 3/3 | 0.011 | 0.0025 | 0.313 | 0.296 |
| `b706282` | 2026-12-14 | 5/5 | 0.011 | 0.0024 | 0.312 | 0.295 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0117 | 0.0026 | 0.321 | 0.304 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0116 | 0.0027 | 0.32 | 0.303 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0116 | 0.0026 | 0.32 | 0.303 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0115 | 0.0026 | 0.32 | 0.303 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0115 | 0.0027 | 0.32 | 0.303 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0117 | 0.0026 | 0.32 | 0.303 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0119 | 0.0026 | 0.323 | 0.306 |
| `725d165` | 2026-12-14 | 3/3 | 0.0119 | 0.0026 | 0.324 | 0.306 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0112 | 0.0026 | 0.281 | 0.261 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0111 | 0.0027 | 0.281 | 0.261 |
| `50acfac` | 2026-12-14 | 3/3 | 0.011 | 0.0027 | 0.281 | 0.262 |

### `test_ac6_002_navegacion_formulario_solicitud_clave`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 283a6c6 (2026-12-14 21:03:35) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Navegación y estructura del formulario de solicitud (verificar que el flujo de recuperación está accesible y ofrece los controles necesarios para solicitar el restablecimiento y volver atrás) |
| Nota | Comprueba la estructura completa y navegabilidad de `personas/clave_pedir.html`. El botón no declara `type`, así que su valor por defecto es `submit`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.013 | 0.0129 | 0.0136 | 0.0135 | 0.0136 | Mediana | 0.0141 | 100 |
| Verificación | 0 | 0 | 0 | 2.4e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.281 | 0.281 | 0.314 | 0.308 | 0.281 | Mín. especial | 0.324 | 100 |
| Mem. final | 0.261 | 0.261 | 0.296 | 0.29 | 0.261 | Mín. especial | 0.307 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Realizar una petición `GET` a `/clave/`<br>✓ y parsear la estructura HTML de la página.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK` sin redirigir al login.<br>✓ La página muestra el título `"Recuperar contraseña"`.<br>===================<br>✓ Existe un formulario con `method="post"`<br>✓ que incluye el token CSRF (`<input name="csrfmiddlewaretoken">`).<br>===================<br>✓ Existe `<label for="id_email">`<br>✓ con texto `"Correo electrónico"`<br>✓ vinculado al `<input id="id_email" name="email">`<br>✓ el cual posee `type="email"`.<br>===================<br>✓ Existe un botón de envío<br>✓ con texto `"Enviar enlace"`.<br>===================<br>✓ Existe un enlace de retorno con texto `"Volver a iniciar sesión"`<br>✓ que apunta a `/solicitante/entrar/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 1955–2006)_

```python
def test_ac6_002_navegacion_formulario_solicitud_clave(fases):
    """[AC6-002] Estructura y navegación del formulario de solicitud de cambio de contraseña."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Realizar una petición `GET` a `/clave/`
            response = client.get(url)
            # y parsear la estructura HTML de la página.
            estructura = _extraer_estructura(response.content.decode("utf-8"))

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK` sin redirigir al login.
            assert response.status_code == 200
            # La página muestra el título `"Recuperar contraseña"`.
            assert any(t["texto"] == "Recuperar contraseña" for t in estructura["titulos"])
            # Existe un formulario con `method="post"`
            form = next((f for f in estructura["formularios"] if f["attrs"].get("method") == "post"), None)
            assert form is not None
            # que incluye el token CSRF (`<input name="csrfmiddlewaretoken">`).
            assert any(inp.get("name") == "csrfmiddlewaretoken" for inp in form["inputs"])
            # Existe `<label for="id_email">`
            label_email = next((lb for lb in form["labels"] if lb["attrs"].get("for") == "id_email"), None)
            assert label_email is not None
            # con texto `"Correo electrónico"`
            assert label_email["texto"] == "Correo electrónico"
            # vinculado al `<input id="id_email" name="email">`
            input_email = next((inp for inp in form["inputs"] if inp.get("id") == label_email["attrs"]["for"]), None)
            assert input_email is not None
            assert input_email.get("name") == "email"
            # el cual posee `type="email"`.
            assert input_email.get("type") == "email"
            # Existe un botón de envío
            boton = next((b for b in form["botones"] if b["attrs"].get("type", "submit") == "submit"), None)
            assert boton is not None
            # con texto `"Enviar enlace"`.
            assert boton["texto"] == "Enviar enlace"
            # Existe un enlace de retorno con texto `"Volver a iniciar sesión"`
            volver = next((e for e in estructura["enlaces"] if e["texto"] == "Volver a iniciar sesión"), None)
            assert volver is not None
            # que apunta a `/solicitante/entrar/`.
            assert volver["attrs"].get("href") == "/solicitante/entrar/"
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.013 | 0.0003 | 0.297 | 0.278 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.013 | 0.0004 | 0.297 | 0.278 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0129 | 0.0004 | 0.298 | 0.279 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0131 | 0.0004 | 0.298 | 0.279 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0132 | 0 | 0.298 | 0.279 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0131 | 0 | 0.298 | 0.279 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0131 | 0 | 0.298 | 0.279 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0133 | 0 | 0.304 | 0.286 |
| `c439918` | 2026-12-14 | 3/3 | 0.0133 | 0 | 0.304 | 0.286 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0133 | 0 | 0.304 | 0.286 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0134 | 0 | 0.302 | 0.284 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0134 | 0 | 0.302 | 0.283 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0133 | 0 | 0.302 | 0.284 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0132 | 0 | 0.298 | 0.279 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0129 | 0 | 0.298 | 0.279 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0132 | 0 | 0.298 | 0.279 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0129 | 0 | 0.298 | 0.279 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0129 | 0 | 0.298 | 0.279 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0129 | 0 | 0.298 | 0.279 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0141 | 0 | 0.314 | 0.296 |
| `528b490` | 2026-12-14 | 3/3 | 0.0141 | 0 | 0.314 | 0.296 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0141 | 0 | 0.314 | 0.296 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.014 | 0 | 0.314 | 0.296 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.014 | 0 | 0.314 | 0.296 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0139 | 0 | 0.313 | 0.295 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0139 | 0 | 0.314 | 0.296 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0138 | 0 | 0.314 | 0.296 |
| `2865189` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.314 | 0.296 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.314 | 0.296 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.314 | 0.296 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.314 | 0.296 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0135 | 0 | 0.315 | 0.297 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0135 | 0 | 0.315 | 0.297 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0135 | 0 | 0.315 | 0.297 |
| `b706282` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.314 | 0.296 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0139 | 0 | 0.319 | 0.301 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0139 | 0 | 0.321 | 0.302 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0139 | 0 | 0.321 | 0.302 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0137 | 0 | 0.321 | 0.302 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.014 | 0 | 0.32 | 0.302 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0139 | 0.0001 | 0.321 | 0.302 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0141 | 0 | 0.324 | 0.307 |
| `725d165` | 2026-12-14 | 3/3 | 0.014 | 0 | 0.324 | 0.306 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0132 | 0 | 0.281 | 0.261 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0131 | 0 | 0.281 | 0.261 |
| `50acfac` | 2026-12-14 | 3/3 | 0.013 | 0 | 0.281 | 0.261 |

### `test_ac6_003_solicitud_cambio_correo_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 435667d (2026-12-14 21:01:45) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Solicitud de cambio con un correo registrado (confirmar que una cuenta válida recibe el correo de recuperación mientras la interfaz muestra una confirmación neutra) |
| Nota | Fiscaliza además que la plantilla de correo configurada en `src/oev/urls.py` (`personas/clave_correo.txt`) exista y se renderice correctamente sin error `TemplateDoesNotExist`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0574 | 0.0564 | 0.0573 | 0.0574 | 0.0573 | Mediana | 0.0584 | 100 |
| Verificación | 0 | 0 | 0 | 2.2e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Lectura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| T. DB prom. | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.44 | 0.439 | 0.448 | 0.446 | 0.44 | Mín. especial | 0.459 | 100 |
| Mem. final | 0.39 | 0.389 | 0.425 | 0.418 | 0.389 | Mín. especial | 0.436 | 99 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveAntigua123"`) con rol `Solicitante`.<br>✓ Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).<br>=================== | ===================<br>✓ Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.<br>✓ Seguir la redirección hacia la confirmación<br>✓ y parsear su estructura HTML.<br>=================== | ===================<br>✓ El `POST` retorna redirección `302`<br>✓ hacia `/clave/enviada/`.<br>✓ La confirmación responde código HTTP `200 OK`<br>✓ con el título neutro `"Revisa tu correo"`.<br>===================<br>✓ Se envía exactamente 1 correo<br>✓ dirigido a `solicitante@uach.cl`<br>✓ cuyo cuerpo contiene un enlace con formato `/clave/<uidb64>/<token>/`.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2009–2054)_

```python
def test_ac6_003_solicitud_cambio_correo_registrado(fases):
    """[AC6-003] Un correo registrado recibe el enlace y la interfaz muestra una confirmación neutra."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveAntigua123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveAntigua123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` con `email="solicitante@uach.cl"`.
            response = client.post(url, {"email": "solicitante@uach.cl"})
            # Seguir la redirección hacia la confirmación
            confirmacion = client.get(response.get("Location", url))
            # y parsear su estructura HTML.
            estructura = _extraer_estructura(confirmacion.content.decode("utf-8"))

        with fases.verificacion():
            # El `POST` retorna redirección `302`
            assert response.status_code == 302
            # hacia `/clave/enviada/`.
            assert response["Location"] == "/clave/enviada/"
            # La confirmación responde código HTTP `200 OK`
            assert confirmacion.status_code == 200
            # con el título neutro `"Revisa tu correo"`.
            assert any(t["texto"] == "Revisa tu correo" for t in estructura["titulos"])
            # Se envía exactamente 1 correo
            assert len(mail.outbox) == 1
            # dirigido a `solicitante@uach.cl`
            assert mail.outbox[0].to == ["solicitante@uach.cl"]
            # cuyo cuerpo contiene un enlace con formato `/clave/<uidb64>/<token>/`.
            assert RE_ENLACE_CLAVE.search(mail.outbox[0].body) is not None
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 5/5 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.439 | 0.406 |
| `ca284f5` | 2026-12-14 | 5/5 | 0.0574 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.407 |
| `7bb0010` | 2026-12-14 | 5/5 | 0.0564 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `945a7bd` | 2026-12-14 | 5/5 | 0.0574 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.446 | 0.414 |
| `c439918` | 2026-12-14 | 3/3 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.446 | 0.413 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0571 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.445 | 0.413 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0568 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.444 | 0.412 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0573 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.444 | 0.412 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.057 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.444 | 0.412 |
| `78208b6` | 2026-12-14 | 5/5 | 0.057 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.407 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0574 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0569 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0569 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.408 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0569 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.407 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `528b490` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0572 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0575 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `2865189` | 2026-12-14 | 5/5 | 0.0577 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0576 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0577 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `da01bef` | 2026-12-14 | 5/5 | 0.058 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0579 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.449 | 0.426 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0579 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.449 | 0.426 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0579 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.449 | 0.426 |
| `b706282` | 2026-12-14 | 5/5 | 0.0575 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.448 | 0.425 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0577 | 0.0001 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0581 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0581 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0579 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0583 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0576 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.455 | 0.432 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0584 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.458 | 0.436 |
| `725d165` | 2026-12-14 | 3/3 | 0.0583 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.459 | 0.436 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.058 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.39 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0574 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.389 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0574 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.44 | 0.39 |

### `test_ac6_004_solicitud_cambio_correo_no_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 435667d (2026-12-14 21:01:45) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Solicitud de cambio con un correo no registrado (prevenir la enumeración de usuarios entregando la misma confirmación neutra sin emitir correos a direcciones inexistentes) |
| Nota | Previene enumeración de usuarios a través del formulario de recuperación de contraseña. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0532 | 0.0524 | 0.0534 | 0.0534 | 0.0534 | Mediana | 0.0545 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Lectura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| T. DB prom. | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.279 | 0.279 | 0.314 | 0.31 | 0.279 | Mín. especial | 0.322 | 100 |
| Mem. final | 0.25 | 0.25 | 0.287 | 0.279 | 0.25 | Mín. especial | 0.296 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).<br>=================== | ===================<br>✓ Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Enviar `POST` a `/clave/` con `email="desconocido@uach.cl"`.<br>✓ Seguir la redirección hacia la confirmación<br>✓ y parsear su estructura HTML.<br>=================== | ===================<br>✓ El `POST` retorna la misma redirección `302` hacia `/clave/enviada/`.<br>✓ La confirmación responde código HTTP `200 OK` con el mismo título neutro `"Revisa tu correo"`.<br>✓ No se envía ningún correo.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2057–2092)_

```python
def test_ac6_004_solicitud_cambio_correo_no_registrado(fases):
    """[AC6-004] Un correo no registrado recibe la misma confirmación neutra y ningún correo."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` con `email="desconocido@uach.cl"`.
            response = client.post(url, {"email": "desconocido@uach.cl"})
            # Seguir la redirección hacia la confirmación
            confirmacion = client.get(response.get("Location", url))
            # y parsear su estructura HTML.
            estructura = _extraer_estructura(confirmacion.content.decode("utf-8"))

        with fases.verificacion():
            # El `POST` retorna la misma redirección `302` hacia `/clave/enviada/`.
            assert response.status_code == 302
            assert response["Location"] == "/clave/enviada/"
            # La confirmación responde código HTTP `200 OK` con el mismo título neutro `"Revisa tu correo"`.
            assert confirmacion.status_code == 200
            assert any(t["texto"] == "Revisa tu correo" for t in estructura["titulos"])
            # No se envía ningún correo.
            assert len(mail.outbox) == 0
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 5/5 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.305 | 0.268 |
| `ca284f5` | 2026-12-14 | 5/5 | 0.0533 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.268 |
| `7bb0010` | 2026-12-14 | 5/5 | 0.053 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.269 |
| `945a7bd` | 2026-12-14 | 5/5 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.269 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0535 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.269 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0535 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.269 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0535 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.306 | 0.269 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0526 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.312 | 0.276 |
| `c439918` | 2026-12-14 | 3/3 | 0.0526 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.312 | 0.276 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0526 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.313 | 0.276 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0533 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.311 | 0.275 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.31 | 0.274 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0529 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.311 | 0.274 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0524 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.27 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0534 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.271 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0529 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.27 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.27 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.27 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.307 | 0.27 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `528b490` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.287 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0531 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `2865189` | 2026-12-14 | 5/5 | 0.0532 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.287 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0536 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.287 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0533 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.288 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0536 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0536 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0536 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.315 | 0.288 |
| `b706282` | 2026-12-14 | 5/5 | 0.0534 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.314 | 0.287 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0538 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.321 | 0.294 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.054 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.319 | 0.292 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.054 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.319 | 0.292 |
| `561bba1` | 2026-12-14 | 5/5 | 0.054 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.319 | 0.292 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0534 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.318 | 0.291 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.054 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.319 | 0.292 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0545 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.322 | 0.296 |
| `725d165` | 2026-12-14 | 3/3 | 0.0542 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.322 | 0.296 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0534 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.279 | 0.25 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0535 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.279 | 0.25 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0532 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.279 | 0.25 |

### `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 435667d (2026-12-14 21:01:45) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Validación de correo vacío o con formato inválido en la recuperación (asegurar que el servidor rechaza solicitudes mal formadas sin emitir avisos ni fallar) |
| Nota | Verifica validación de formulario en el servidor al omitir controles HTML5 del navegador. Entradas: `""`, `"   "`, `"no-es-correo"`, `"usuario@"` y `"@uach.cl"`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0634 | 0.0631 | 0.0637 | 0.064 | 0.0637 | Mediana | 0.0662 | 100 |
| Verificación | 0.0001 | 0 | 0.0001 | 7.2e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.575 | 0.574 | 0.606 | 0.597 | 0.574 | Mín. especial | 0.618 | 99 |
| Mem. final | 0.468 | 0.467 | 0.499 | 0.489 | 0.467 | Mín. especial | 0.512 | 98 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Entradas inválidas para `email`: vacía, solo espacios, sin arroba, sin dominio y sin usuario.<br>✓ Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).<br>=================== | ===================<br>✓ Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Enviar `POST` a `/clave/` por cada entrada inválida.<br>=================== | ===================<br>✓ Cada petición responde código HTTP `200 OK` permaneciendo en `/clave/` (sin redirección ni error `500`).<br>✓ El formulario registra errores en el campo `email`.<br>✓ No se envía ningún correo.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2095–2127)_

```python
def test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion(fases):
    """[AC6-005] El servidor rechaza correos vacíos o mal formados en la recuperación."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Entradas inválidas para `email`: vacía, solo espacios, sin arroba, sin dominio y sin usuario.
        entradas = ["", "   ", "no-es-correo", "usuario@", "@uach.cl"]
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url = reverse("password_reset")
            # Enviar `POST` a `/clave/` por cada entrada inválida.
            respuestas = [client.post(url, {"email": entrada}) for entrada in entradas]

        with fases.verificacion():
            for entrada, response in zip(entradas, respuestas):
                # Cada petición responde código HTTP `200 OK` permaneciendo en `/clave/` (sin redirección ni error `500`).
                assert response.status_code == 200, entrada
                # El formulario registra errores en el campo `email`.
                assert "email" in response.context["form"].errors, entrada
            # No se envía ningún correo.
            assert len(mail.outbox) == 0
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 5/5 | 0.0632 | 0.0001 | 0.583 | 0.472 |
| `ca284f5` | 2026-12-14 | 5/5 | 0.0632 | 0.0001 | 0.583 | 0.472 |
| `7bb0010` | 2026-12-14 | 5/5 | 0.064 | 0.0001 | 0.584 | 0.473 |
| `945a7bd` | 2026-12-14 | 5/5 | 0.0631 | 0.0001 | 0.584 | 0.473 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.064 | 0.0001 | 0.584 | 0.473 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0634 | 0.0001 | 0.584 | 0.473 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0634 | 0.0001 | 0.585 | 0.474 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0632 | 0.0001 | 0.591 | 0.482 |
| `c439918` | 2026-12-14 | 3/3 | 0.0632 | 0.0001 | 0.591 | 0.482 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0632 | 0.0001 | 0.591 | 0.482 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0633 | 0.0001 | 0.59 | 0.48 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0639 | 0.0001 | 0.59 | 0.48 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.064 | 0.0001 | 0.59 | 0.48 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0632 | 0 | 0.585 | 0.474 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0635 | 0.0001 | 0.584 | 0.474 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0641 | 0 | 0.585 | 0.475 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0636 | 0.0001 | 0.585 | 0.475 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0636 | 0.0001 | 0.585 | 0.474 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0636 | 0.0001 | 0.585 | 0.474 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0637 | 0 | 0.606 | 0.499 |
| `528b490` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.499 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.5 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.5 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.5 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.5 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0637 | 0 | 0.606 | 0.5 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0644 | 0.0001 | 0.606 | 0.5 |
| `2865189` | 2026-12-14 | 5/5 | 0.0637 | 0.0001 | 0.606 | 0.5 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.064 | 0.0001 | 0.606 | 0.5 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0641 | 0.0001 | 0.606 | 0.499 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0642 | 0.0001 | 0.606 | 0.5 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0648 | 0.0001 | 0.607 | 0.5 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0648 | 0.0001 | 0.607 | 0.5 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0639 | 0.0001 | 0.607 | 0.501 |
| `b706282` | 2026-12-14 | 5/5 | 0.0644 | 0.0001 | 0.607 | 0.501 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0649 | 0 | 0.613 | 0.507 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0649 | 0 | 0.613 | 0.507 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0649 | 0 | 0.613 | 0.507 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0655 | 0.0001 | 0.613 | 0.507 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0645 | 0.0001 | 0.613 | 0.507 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0662 | 0.0001 | 0.613 | 0.507 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0656 | 0.0001 | 0.618 | 0.512 |
| `725d165` | 2026-12-14 | 3/3 | 0.0656 | 0.0001 | 0.618 | 0.512 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.0639 | 0 | 0.574 | 0.467 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0636 | 0.0001 | 0.574 | 0.468 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0634 | 0.0001 | 0.575 | 0.468 |

### `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Flujo completo de restablecimiento e inicio de sesión (validar de extremo a extremo que el cambio de clave reemplaza la contraseña anterior y habilita el acceso con la nueva) |
| Nota | Prueba de extremo a extremo (E2E a nivel HTTP) del ciclo completo de recuperación y posterior autenticación. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0915 | 0.088 | 0.0902 | 0.0905 | 0.0902 | Mediana | 0.0926 | 100 |
| Verificación | 0.0015 | 0.0013 | 0.0014 | 0.00138 | 0.0014 | Mediana | 0.0015 | 100 |
| Consultas DB | 45 | 37 | 37 | 39.4 | 37 | Mediana | 45 | 0 |
| Lectura | 17 | 17 | 17 | 17 | 17 | Mediana | 18 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.006 | 0.003 | 0.006 | 0.00582 | 0.006 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000162 | 0.0002 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.974 | 0.974 | 1.02 | 1.01 | 0.974 | Mín. especial | 1.03 | 100 |
| Mem. final | 0.621 | 0.62 | 0.665 | 0.659 | 0.62 | Mín. especial | 0.68 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.<br>✓ Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).<br>=================== | ===================<br>✓ Cerrar sesión del cliente HTTP (`client.logout()`).<br>✓ Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Solicitar el restablecimiento mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.<br>✓ Extraer el enlace `/clave/<uidb64>/<token>/` del correo enviado.<br>✓ Abrir el enlace siguiendo la redirección interna del token (`follow=True`).<br>✓ Enviar `POST` al formulario con `new_password1` y `new_password2` iguales a `"NuevaClaveSegura456"`.<br>✓ Seguir la redirección hacia la página final.<br>===================<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>✓ Intentar iniciar sesión con la contraseña anterior `"ClaveOriginal123"`.<br>✓ Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.<br>=================== | ===================<br>✓ El enlace muestra el formulario de nueva contraseña (`validlink` verdadero)<br>✓ con los campos `new_password1` y `new_password2`.<br>✓ El cambio redirige (`302`) a `/clave/lista/`.<br>✓ La página final responde código HTTP `200 OK` con el título `"Listo"`.<br>===================<br>✓ El ingreso con la contraseña anterior es rechazado con código HTTP `200 OK`<br>✓ y el mensaje genérico.<br>✓ El ingreso con la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`<br>✓ y crea la sesión autenticada.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2130–2194)_

```python
def test_ac6_006_flujo_completo_restablecimiento_e_ingreso(fases):
    """[AC6-006] Flujo completo de restablecimiento e ingreso con la nueva contraseña."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url_clave = reverse("password_reset")
            # Solicitar el restablecimiento mediante `POST` a `/clave/` con `email="solicitante@uach.cl"`.
            client.post(url_clave, {"email": "solicitante@uach.cl"})
            # Extraer el enlace `/clave/<uidb64>/<token>/` del correo enviado.
            enlace = RE_ENLACE_CLAVE.search(mail.outbox[0].body).group(0)
            # Abrir el enlace siguiendo la redirección interna del token (`follow=True`).
            formulario_clave = client.get(enlace, follow=True)
            # Enviar `POST` al formulario con `new_password1` y `new_password2` iguales a `"NuevaClaveSegura456"`.
            cambio = client.post(formulario_clave.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # Seguir la redirección hacia la página final.
            lista = client.get(cambio.get("Location", url_clave))
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url_login = reverse("login_solicitante")
            # Intentar iniciar sesión con la contraseña anterior `"ClaveOriginal123"`.
            login_anterior = client.post(url_login, {"username": "solicitante@uach.cl", "password": "ClaveOriginal123"})
            # Iniciar sesión con la contraseña nueva `"NuevaClaveSegura456"`.
            login_nuevo = client.post(url_login, {"username": "solicitante@uach.cl", "password": "NuevaClaveSegura456"})

        with fases.verificacion():
            # El enlace muestra el formulario de nueva contraseña (`validlink` verdadero)
            assert formulario_clave.context["validlink"] is True
            # con los campos `new_password1` y `new_password2`.
            assert {"new_password1", "new_password2"} <= set(formulario_clave.context["form"].fields)
            # El cambio redirige (`302`) a `/clave/lista/`.
            assert cambio.status_code == 302
            assert cambio["Location"] == "/clave/lista/"
            # La página final responde código HTTP `200 OK` con el título `"Listo"`.
            assert lista.status_code == 200
            assert any(t["texto"] == "Listo" for t in _extraer_estructura(lista.content.decode("utf-8"))["titulos"])
            # El ingreso con la contraseña anterior es rechazado con código HTTP `200 OK`
            assert login_anterior.status_code == 200
            # y el mensaje genérico.
            assert _mensaje_error(login_anterior) == MENSAJE_GENERICO
            # El ingreso con la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`
            assert login_nuevo.status_code == 204
            assert login_nuevo.get("HX-Redirect") == "/solicitar/"
            # y crea la sesión autenticada.
            assert client.session.get("_auth_user_id") == str(usuario.pk)
    finally:
        with fases.teardown():
            # Cerrar sesión del cliente HTTP (`client.logout()`).
            client.logout()
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0731 | 0 | 14 | 7 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.834 | 0.517 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0735 | 0 | 14 | 7 | 3 | 0.002 | 0.0001 | 0.001 | 2 | 0.834 | 0.517 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0739 | 0 | 14 | 7 | 3 | 0.003 | 0.0002 | 0.001 | 2 | 0.835 | 0.517 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.075 | 0 | 14 | 7 | 3 | 0.004 | 0.0003 | 0.001 | 2 | 0.835 | 0.518 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0883 | 0.0007 | 36 | 16 | 10 | 0.005 | 0.0001 | 0.001 | 4 | 0.991 | 0.638 |
| `56b1819` | 2026-12-14 | 0/2 | 0.0899 | 0.0007 | 36 | 16 | 10 | 0.007 | 0.0002 | 0.001 | 4 | 0.992 | 0.639 |
| `aacc396` | 2026-12-14 | 0/2 | 0.0891 | 0.0006 | 36 | 16 | 10 | 0.007 | 0.0002 | 0.001 | 4 | 0.992 | 0.638 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0892 | 0.0006 | 37 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 4 | 1 | 0.649 |
| `c439918` | 2026-12-14 | 0/2 | 0.0908 | 0.0007 | 37 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 4 | 1 | 0.648 |
| `fb76168` | 2026-12-14 | 0/2 | 0.0927 | 0.0007 | 37 | 17 | 10 | 0.008 | 0.0002 | 0.001 | 4 | 1 | 0.648 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0892 | 0.0006 | 37 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 4 | 1 | 0.647 |
| `23d383d` | 2026-12-14 | 0/5 | 0.089 | 0.0006 | 37 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 4 | 1 | 0.647 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0898 | 0.0013 | 38 | 18 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1 | 0.648 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0884 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 0.996 | 0.642 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0896 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 0.996 | 0.643 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.088 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1 | 0.647 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.09 | 0.0015 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1 | 0.647 |
| `c199a04` | 2026-12-14 | 3/3 | 0.09 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1 | 0.647 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.09 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1 | 0.647 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0899 | 0.0014 | 37 | 17 | 10 | 0.004 | 0.0001 | 0.001 | 5 | 1.02 | 0.665 |
| `528b490` | 2026-12-14 | 3/3 | 0.0899 | 0.0014 | 37 | 17 | 10 | 0.004 | 0.0001 | 0.001 | 5 | 1.02 | 0.665 |
| `45106e9` | 2026-12-14 | 5/5 | 0.0908 | 0.0013 | 37 | 17 | 10 | 0.008 | 0.0002 | 0.001 | 5 | 1.02 | 0.666 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0908 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.666 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0898 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.665 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0898 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.666 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0898 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.665 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0904 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.666 |
| `2865189` | 2026-12-14 | 5/5 | 0.0902 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.665 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0909 | 0.0014 | 37 | 17 | 10 | 0.008 | 0.0002 | 0.001 | 5 | 1.02 | 0.668 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0898 | 0.0014 | 37 | 17 | 10 | 0.003 | 0.0001 | 0.001 | 5 | 1.02 | 0.669 |
| `da01bef` | 2026-12-14 | 5/5 | 0.091 | 0.0014 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.668 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0901 | 0.0013 | 37 | 17 | 10 | 0.006 | 0.0002 | 0.001 | 5 | 1.02 | 0.671 |
| `48375c8` | 2026-12-14 | 5/5 | 0.0898 | 0.0014 | 37 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 5 | 1.03 | 0.675 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0898 | 0.0014 | 37 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 5 | 1.03 | 0.675 |
| `b706282` | 2026-12-14 | 5/5 | 0.0911 | 0.0014 | 37 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 5 | 1.03 | 0.674 |
| `e61af05` | 2026-12-14 | 5/5 | 0.091 | 0.0014 | 37 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 5 | 1.03 | 0.68 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0909 | 0.0014 | 45 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 5 | 1.02 | 0.664 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0909 | 0.0014 | 45 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 5 | 1.02 | 0.663 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0916 | 0.0013 | 45 | 17 | 10 | 0.005 | 0.0001 | 0.001 | 5 | 1.02 | 0.663 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.0914 | 0.0013 | 45 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 5 | 1.02 | 0.663 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0922 | 0.0014 | 45 | 17 | 10 | 0.007 | 0.0002 | 0.001 | 5 | 1.02 | 0.662 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0926 | 0.0015 | 45 | 17 | 10 | 0.006 | 0.0001 | 0.001 | 5 | 1.02 | 0.666 |
| `725d165` | 2026-12-14 | 3/3 | 0.0926 | 0.0014 | 45 | 17 | 10 | 0.006 | 0.0001 | 0.001 | 5 | 1.02 | 0.666 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.09 | 0.0013 | 45 | 17 | 10 | 0.004 | 0.0001 | 0.001 | 5 | 0.974 | 0.621 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.0925 | 0.0015 | 45 | 17 | 10 | 0.006 | 0.0001 | 0.001 | 5 | 0.974 | 0.62 |
| `50acfac` | 2026-12-14 | 3/3 | 0.0915 | 0.0015 | 45 | 17 | 10 | 0.006 | 0.0001 | 0.001 | 5 | 0.974 | 0.621 |

### `test_ac6_007_validacion_nueva_clave_e_integridad_enlace`

| Campo | Valor |
| --- | --- |
| Salud | 95/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 435667d (2026-12-14 21:01:45) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Validación de nueva contraseña e integridad del enlace de recuperación (garantizar que el restablecimiento exige confirmación válida y que el enlace es seguro, temporal y de un solo uso) |
| Nota | Valida integridad criptográfica, vigencia temporal y propiedad de un solo uso (single-use) del token firmado de Django. El vencimiento se simula adelantando `PasswordResetTokenGenerator._now`, porque `PASSWORD_RESET_TIMEOUT=0` no vence un token generado en el mismo segundo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.044 | 0.0422 | 0.0445 | 0.0446 | 0.0445 | Mediana | 0.0477 | 100 |
| Verificación | 0.0003 | 0.0002 | 0.0002 | 0.000224 | 0.0002 | Mediana | 0.0003 | 100 |
| Consultas DB | 28 | 26 | 26 | 27 | 26 | Mediana | 30 | 50 |
| Lectura | 16 | 16 | 16 | 16.5 | 16 | Mediana | 20 | 100 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.004 | 0.004 | 0.006 | 0.00593 | 0.006 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000226 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 9 | 9 | 9 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 0.839 | 0.838 | 0.869 | 0.859 | 0.839 | Mín. especial | 0.884 | 100 |
| Mem. final | 0.51 | 0.503 | 0.535 | 0.526 | 0.509 | Mín. especial | 0.556 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.<br>✓ `uidb64` válido codificado para el usuario.<br>✓ Token válido generado con `default_token_generator`.<br>=================== | ===================<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar el usuario de prueba creado en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Subcaso A: abrir el enlace válido siguiendo la redirección del token<br>✓ enviar `POST` con contraseñas que no coinciden<br>✓ y registrar si la contraseña original se conserva.<br>===================<br>✓ Subcaso B: realizar `GET` a un enlace con token manipulado<br>✓ y a un enlace con `uidb64` y token inválidos.<br>===================<br>✓ Subcaso C: abrir el enlace válido con el reloj del generador de tokens adelantado más allá de `PASSWORD_RESET_TIMEOUT`.<br>===================<br>✓ Subcaso D: abrir nuevamente el enlace válido<br>✓ completar el cambio con contraseñas coincidentes<br>✓ y reutilizar el mismo enlace original.<br>=================== | ===================<br>✓ Subcaso A: responde código HTTP `200 OK` con error de validación en `new_password2`<br>✓ y la contraseña original se conserva.<br>===================<br>✓ Subcaso B: ambos enlaces inválidos responden código HTTP `200 OK` con `validlink` falso<br>✓ con el mensaje `"El enlace ya no sirve: se usó o venció. Pide uno nuevo."`<br>✓ con el enlace `"Pedir otro enlace"` hacia `/clave/`<br>✓ y sin campos de contraseña.<br>===================<br>✓ Subcaso C: el enlace vencido responde código HTTP `200 OK` con `validlink` falso.<br>===================<br>✓ Subcaso D: el cambio con el enlace válido redirige (`302`) a `/clave/lista/`<br>✓ y al reutilizar el enlace consumido responde código HTTP `200 OK` con `validlink` falso.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2197–2272)_

```python
def test_ac6_007_validacion_nueva_clave_e_integridad_enlace(fases):
    """[AC6-007] Contraseñas que no coinciden, enlace manipulado, vencido y reutilizado."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario registrado activo (`solicitante@uach.cl`, clave `"ClaveOriginal123"`) con rol `Solicitante`.
        usuario = _crear_usuario("solicitante@uach.cl", "ClaveOriginal123", roles=[Rol.SOLICITANTE])
        # `uidb64` válido codificado para el usuario.
        uidb64 = urlsafe_base64_encode(force_bytes(usuario.pk))
        # Token válido generado con `default_token_generator`.
        token = default_token_generator.make_token(usuario)

    try:
        with fases.ejecucion():
            # Subcaso A: abrir el enlace válido siguiendo la redirección del token
            abierto = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # enviar `POST` con contraseñas que no coinciden
            no_coinciden = client.post(abierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "OtraClaveDistinta789",
            })
            # y registrar si la contraseña original se conserva.
            conserva_original = Usuario.objects.get(pk=usuario.pk).check_password("ClaveOriginal123")
            # Subcaso B: realizar `GET` a un enlace con token manipulado
            manipulado = client.get(f"/clave/{uidb64}/token-invalido-manipulado/")
            # y a un enlace con `uidb64` y token inválidos.
            uid_invalido = client.get("/clave/uid-invalido/token-invalido/")
            # Subcaso C: abrir el enlace válido con el reloj del generador de tokens adelantado más allá de `PASSWORD_RESET_TIMEOUT`.
            futuro = datetime.now() + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT + 1)
            with mock.patch.object(PasswordResetTokenGenerator, "_now", return_value=futuro):
                vencido = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # Subcaso D: abrir nuevamente el enlace válido
            reabierto = client.get(f"/clave/{uidb64}/{token}/", follow=True)
            # completar el cambio con contraseñas coincidentes
            completado = client.post(reabierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # y reutilizar el mismo enlace original.
            reutilizado = client.get(f"/clave/{uidb64}/{token}/", follow=True)

        with fases.verificacion():
            # Subcaso A: responde código HTTP `200 OK` con error de validación en `new_password2`
            assert no_coinciden.status_code == 200
            assert "new_password2" in no_coinciden.context["form"].errors
            # y la contraseña original se conserva.
            assert conserva_original
            for response in (manipulado, uid_invalido):
                contenido = response.content.decode("utf-8")
                estructura = _extraer_estructura(contenido)
                # Subcaso B: ambos enlaces inválidos responden código HTTP `200 OK` con `validlink` falso
                assert response.status_code == 200
                assert response.context["validlink"] is False
                # con el mensaje `"El enlace ya no sirve: se usó o venció. Pide uno nuevo."`
                assert _mensaje_error(response) == "El enlace ya no sirve: se usó o venció. Pide uno nuevo."
                # con el enlace `"Pedir otro enlace"` hacia `/clave/`
                pedir = next((e for e in estructura["enlaces"] if e["texto"] == "Pedir otro enlace"), None)
                assert pedir is not None
                assert pedir["attrs"].get("href") == "/clave/"
                # y sin campos de contraseña.
                assert 'name="new_password1"' not in contenido
            # Subcaso C: el enlace vencido responde código HTTP `200 OK` con `validlink` falso.
            assert vencido.status_code == 200
            assert vencido.context["validlink"] is False
            # Subcaso D: el cambio con el enlace válido redirige (`302`) a `/clave/lista/`
            assert completado.status_code == 302
            assert completado["Location"] == "/clave/lista/"
            # y al reutilizar el enlace consumido responde código HTTP `200 OK` con `validlink` falso.
            assert reutilizado.status_code == 200
            assert reutilizado.context["validlink"] is False
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar el usuario de prueba creado en base de datos.
            usuario.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 5/5 | 0.0429 | 0.0002 | 26 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.838 | 0.503 |
| `ca284f5` | 2026-12-14 | 5/5 | 0.0437 | 0.0003 | 26 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.84 | 0.504 |
| `7bb0010` | 2026-12-14 | 5/5 | 0.0425 | 0.0002 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.84 | 0.504 |
| `945a7bd` | 2026-12-14 | 5/5 | 0.0433 | 0.0002 | 26 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.84 | 0.505 |
| `283a6c6` | 2026-12-14 | 5/5 | 0.0426 | 0.0002 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.84 | 0.505 |
| `56b1819` | 2026-12-14 | 3/3 | 0.0426 | 0.0002 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.841 | 0.506 |
| `aacc396` | 2026-12-14 | 3/3 | 0.0426 | 0.0002 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.841 | 0.505 |
| `f6ba198` | 2026-12-14 | 5/5 | 0.0476 | 0.0002 | 30 | 20 | 4 | 0.007 | 0.0002 | 0.001 | 9 | 0.853 | 0.52 |
| `c439918` | 2026-12-14 | 3/3 | 0.0476 | 0.0002 | 30 | 20 | 4 | 0.007 | 0.0002 | 0.001 | 9 | 0.853 | 0.52 |
| `fb76168` | 2026-12-14 | 3/3 | 0.0476 | 0.0002 | 30 | 20 | 4 | 0.007 | 0.0002 | 0.001 | 9 | 0.853 | 0.52 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0471 | 0.0002 | 30 | 20 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.851 | 0.517 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0477 | 0.0002 | 30 | 20 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.851 | 0.517 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0472 | 0.0002 | 30 | 20 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.85 | 0.517 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0424 | 0.0002 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.841 | 0.505 |
| `124ae67` | 2026-12-14 | 5/5 | 0.043 | 0.0003 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.842 | 0.506 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0427 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.842 | 0.506 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0426 | 0.0002 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.843 | 0.507 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0422 | 0.0002 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.843 | 0.507 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0422 | 0.0002 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.842 | 0.507 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.87 | 0.536 |
| `528b490` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.87 | 0.536 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.87 | 0.536 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0442 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0442 | 0.0002 | 26 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0441 | 0.0002 | 26 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `2865189` | 2026-12-14 | 5/5 | 0.0446 | 0.0003 | 26 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.869 | 0.536 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0444 | 0.0002 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.87 | 0.536 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0442 | 0.0003 | 26 | 16 | 4 | 0.004 | 0.0002 | 0.001 | 9 | 0.87 | 0.536 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0438 | 0.0002 | 26 | 16 | 4 | 0.009 | 0.0003 | 0.001 | 9 | 0.87 | 0.537 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.869 | 0.535 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.869 | 0.536 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0445 | 0.0002 | 26 | 16 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.87 | 0.537 |
| `b706282` | 2026-12-14 | 5/5 | 0.0446 | 0.0002 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.87 | 0.536 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0452 | 0.0003 | 26 | 16 | 4 | 0.007 | 0.0003 | 0.001 | 9 | 0.877 | 0.543 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0453 | 0.0002 | 28 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.878 | 0.549 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0453 | 0.0002 | 28 | 16 | 4 | 0.005 | 0.0002 | 0.001 | 9 | 0.878 | 0.549 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0468 | 0.0002 | 28 | 16 | 4 | 0.01 | 0.0004 | 0.001 | 9 | 0.879 | 0.55 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.045 | 0.0002 | 28 | 16 | 4 | 0.004 | 0.0001 | 0.001 | 9 | 0.879 | 0.55 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.0465 | 0.0003 | 28 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.878 | 0.549 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.0464 | 0.0003 | 28 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.884 | 0.556 |
| `725d165` | 2026-12-14 | 3/3 | 0.0456 | 0.0003 | 28 | 16 | 4 | 0.006 | 0.0002 | 0.001 | 9 | 0.883 | 0.556 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.046 | 0.0003 | 28 | 16 | 4 | 0.008 | 0.0003 | 0.001 | 9 | 0.84 | 0.51 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.044 | 0.0003 | 28 | 16 | 4 | 0.004 | 0.0001 | 0.001 | 9 | 0.839 | 0.509 |
| `50acfac` | 2026-12-14 | 3/3 | 0.044 | 0.0003 | 28 | 16 | 4 | 0.004 | 0.0001 | 0.001 | 9 | 0.839 | 0.51 |

### `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-14 22:10:32) |
| Commits ejecutados | 55 |
| Primer commit PASSED | b7b9a84 (2026-12-14 21:15:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. |
| Descripción del caso de prueba | Cambio de contraseña en cuentas con estado especial (asegurar un manejo coherente y seguro del flujo de recuperación para cuentas temporalmente bloqueadas y cuentas desactivadas) |
| Nota | Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.105 | 0.101 | 0.103 | 0.103 | 0.103 | Mediana | 0.107 | 100 |
| Verificación | 0.0037 | 0.0032 | 0.0036 | 0.00358 | 0.0036 | Mediana | 0.0039 | 100 |
| Consultas DB | 61 | 50 | 50 | 53.2 | 50 | Mediana | 61 | 0 |
| Lectura | 29 | 28 | 28 | 28.3 | 28 | Mediana | 29 | 0 |
| Escritura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| T. DB total | 0.01 | 0.004 | 0.006 | 0.00691 | 0.006 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0001 | 0.000126 | 0.0001 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 11 | 11 | 11 | 11 | ≤2 | Absoluta | 11 | 0 |
| Mem. peak | 0.994 | 0.994 | 1.04 | 1.03 | 0.994 | Mín. especial | 1.05 | 100 |
| Mem. final | 0.692 | 0.692 | 0.735 | 0.729 | 0.692 | Mín. especial | 0.749 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP (`client`)<br>✓ sin sesión autenticada.<br>===================<br>✓ Usuario A con rol `Solicitante` y bloqueo temporal activo de 15 minutos (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`).<br>✓ Usuario B con rol `Solicitante` y cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`).<br>✓ Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).<br>=================== | ===================<br>✓ Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).<br>✓ Limpiar cookies del cliente HTTP (`client.cookies.clear()`).<br>✓ Eliminar los usuarios de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista<br>✓ Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista<br>===================<br>✓ Escenario 1: enviar `POST` a `/clave/` con `email="bloqueado@uach.cl"`<br>✓ y registrar los correos enviados.<br>✓ Escenario 1: abrir el enlace del correo y completar el cambio a `"NuevaClaveSegura456"`.<br>✓ Escenario 1: durante el bloqueo, intentar ingresar con la contraseña nueva.<br>✓ Escenario 1: simular la expiración del bloqueo adelantando el reloj 15 minutos y 1 segundo<br>✓ e intentar ingresar con la contraseña anterior<br>✓ y con la contraseña nueva.<br>✓ Escenario 1: cerrar sesión del cliente HTTP.<br>===================<br>✓ Escenario 2: vaciar la bandeja y enviar `POST` a `/clave/` con `email="desactivado@uach.cl"`<br>✓ e intentar ingresar con la contraseña de la cuenta desactivada.<br>=================== | ===================<br>✓ Escenario 1: la solicitud redirige (`302`) a `/clave/enviada/`<br>✓ y envía exactamente 1 correo.<br>✓ Escenario 1: el cambio redirige a `/clave/lista/`<br>✓ y actualiza la contraseña en base de datos.<br>✓ Escenario 1: durante el bloqueo, el ingreso con la contraseña nueva es rechazado con código HTTP `200 OK`.<br>✓ Escenario 1: tras expirar el bloqueo, la contraseña anterior es rechazada con código HTTP `200 OK`<br>✓ y la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.<br>===================<br>✓ Escenario 2: la solicitud redirige (`302`) a la misma confirmación neutra `/clave/enviada/`<br>✓ sin enviar correo de recuperación.<br>✓ Escenario 2: la cuenta sigue desactivada<br>✓ y el ingreso es rechazado con código HTTP `200 OK` sin sesión.<br>=================== |

#### Código del test

_Archivo: `src/personas/tests/test_inicio_de_sesion.py` (líneas 2275–2363)_

```python
def test_ac6_008_cambio_contrasena_cuentas_estado_especial(fases):
    """[AC6-008] Recuperación en cuentas con bloqueo temporal activo y en cuentas desactivadas."""
    with fases.setup():
        # Cliente HTTP (`client`)
        client = Client()
        # sin sesión autenticada.
        client.cookies.clear()
        # Usuario A con rol `Solicitante` y bloqueo temporal activo de 15 minutos (`bloqueado@uach.cl`, clave `"ClaveAntigua123"`).
        ahora = timezone.now()
        usuario_a = _crear_usuario("bloqueado@uach.cl", "ClaveAntigua123", roles=[Rol.SOLICITANTE])
        Usuario.objects.filter(pk=usuario_a.pk).update(bloqueado_hasta=ahora + timedelta(minutes=15))
        # Usuario B con rol `Solicitante` y cuenta desactivada (`desactivado@uach.cl`, clave `"ClaveAntigua123"`).
        usuario_b = _crear_usuario("desactivado@uach.cl", "ClaveAntigua123", roles=[Rol.SOLICITANTE], is_active=False)
        # Bandeja de salida de correos de prueba vacía (`mail.outbox.clear()`).
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Resuelve dinámicamente la ruta /clave/ a partir del nombre de vista
            url_clave = reverse("password_reset")
            # Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
            url_login = reverse("login_solicitante")
            # Escenario 1: enviar `POST` a `/clave/` con `email="bloqueado@uach.cl"`
            pedido_a = client.post(url_clave, {"email": "bloqueado@uach.cl"})
            # y registrar los correos enviados.
            correos_a = len(mail.outbox)
            # Escenario 1: abrir el enlace del correo y completar el cambio a `"NuevaClaveSegura456"`.
            enlace = RE_ENLACE_CLAVE.search(mail.outbox[0].body).group(0)
            abierto = client.get(enlace, follow=True)
            cambio = client.post(abierto.redirect_chain[-1][0], {
                "new_password1": "NuevaClaveSegura456", "new_password2": "NuevaClaveSegura456",
            })
            # Escenario 1: durante el bloqueo, intentar ingresar con la contraseña nueva.
            durante = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "NuevaClaveSegura456"})
            # Escenario 1: simular la expiración del bloqueo adelantando el reloj 15 minutos y 1 segundo
            with mock.patch("django.utils.timezone.now", return_value=ahora + timedelta(minutes=15, seconds=1)):
                # e intentar ingresar con la contraseña anterior
                anterior = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "ClaveAntigua123"})
                # y con la contraseña nueva.
                nueva = client.post(url_login, {"username": "bloqueado@uach.cl", "password": "NuevaClaveSegura456"})
            # Escenario 1: cerrar sesión del cliente HTTP.
            client.logout()
            # Escenario 2: vaciar la bandeja y enviar `POST` a `/clave/` con `email="desactivado@uach.cl"`
            mail.outbox.clear()
            pedido_b = client.post(url_clave, {"email": "desactivado@uach.cl"})
            # e intentar ingresar con la contraseña de la cuenta desactivada.
            login_b = client.post(url_login, {"username": "desactivado@uach.cl", "password": "ClaveAntigua123"})

        with fases.verificacion():
            # Escenario 1: la solicitud redirige (`302`) a `/clave/enviada/`
            assert pedido_a.status_code == 302
            assert pedido_a["Location"] == "/clave/enviada/"
            # y envía exactamente 1 correo.
            assert correos_a == 1
            # Escenario 1: el cambio redirige a `/clave/lista/`
            assert cambio.status_code == 302
            assert cambio["Location"] == "/clave/lista/"
            # y actualiza la contraseña en base de datos.
            usuario_a.refresh_from_db()
            assert usuario_a.check_password("NuevaClaveSegura456")
            # Escenario 1: durante el bloqueo, el ingreso con la contraseña nueva es rechazado con código HTTP `200 OK`.
            assert durante.status_code == 200
            assert not durante.has_header("HX-Redirect")
            # Escenario 1: tras expirar el bloqueo, la contraseña anterior es rechazada con código HTTP `200 OK`
            assert anterior.status_code == 200
            assert _mensaje_error(anterior) == MENSAJE_GENERICO
            # y la contraseña nueva responde `204` con `HX-Redirect: /solicitar/`.
            assert nueva.status_code == 204
            assert nueva.get("HX-Redirect") == "/solicitar/"
            # Escenario 2: la solicitud redirige (`302`) a la misma confirmación neutra `/clave/enviada/`
            assert pedido_b.status_code == 302
            assert pedido_b["Location"] == "/clave/enviada/"
            # sin enviar correo de recuperación.
            assert len(mail.outbox) == 0
            # Escenario 2: la cuenta sigue desactivada
            usuario_b.refresh_from_db()
            assert not usuario_b.is_active
            # y el ingreso es rechazado con código HTTP `200 OK` sin sesión.
            assert login_b.status_code == 200
            assert "_auth_user_id" not in client.session
    finally:
        with fases.teardown():
            # Vaciar la bandeja de salida de correos de prueba (`mail.outbox.clear()`).
            mail.outbox.clear()
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
            # Eliminar los usuarios de prueba creados en base de datos.
            usuario_a.delete()
            usuario_b.delete()
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-12-14 | 0/5 | 0.0003 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | 0.003 |
| `ca284f5` | 2026-12-14 | 0/5 | 0.0003 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | 0.003 |
| `7bb0010` | 2026-12-14 | 0/5 | 0.0003 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | 0.003 |
| `945a7bd` | 2026-12-14 | 0/5 | 0.0003 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | 0.003 |
| `283a6c6` | 2026-12-14 | 0/5 | 0.0998 | 0.0016 | 46 | 24 | 12 | 0.005 | 0.0001 | 0.001 | 7 | 1.01 | 0.702 |
| `56b1819` | 2026-12-14 | 0/2 | 0.102 | 0.0015 | 46 | 24 | 12 | 0.006 | 0.0001 | 0.001 | 7 | 1.01 | 0.702 |
| `aacc396` | 2026-12-14 | 0/2 | 0.102 | 0.0017 | 46 | 24 | 12 | 0.01 | 0.0002 | 0.001 | 7 | 1.01 | 0.703 |
| `f6ba198` | 2026-12-14 | 0/5 | 0.0991 | 0.0015 | 46 | 24 | 12 | 0.005 | 0.0001 | 0.001 | 7 | 1.02 | 0.711 |
| `c439918` | 2026-12-14 | 0/2 | 0.103 | 0.0018 | 46 | 24 | 12 | 0.014 | 0.0003 | 0.001 | 7 | 1.02 | 0.711 |
| `fb76168` | 2026-12-14 | 0/2 | 0.102 | 0.0018 | 46 | 24 | 12 | 0.006 | 0.0001 | 0.001 | 7 | 1.02 | 0.712 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.1 | 0.0016 | 46 | 24 | 12 | 0.005 | 0.0001 | 0.001 | 7 | 1.02 | 0.71 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0997 | 0.0016 | 46 | 24 | 12 | 0.008 | 0.0002 | 0.001 | 7 | 1.02 | 0.71 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.103 | 0.0032 | 50 | 28 | 12 | 0.004 | 0.0001 | 0.001 | 11 | 1.02 | 0.717 |
| `78208b6` | 2026-12-14 | 5/5 | 0.101 | 0.0036 | 50 | 28 | 12 | 0.004 | 0.0001 | 0.001 | 11 | 1.02 | 0.713 |
| `124ae67` | 2026-12-14 | 5/5 | 0.102 | 0.0034 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.02 | 0.712 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.102 | 0.0037 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.02 | 0.718 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.102 | 0.0039 | 50 | 28 | 12 | 0.011 | 0.0002 | 0.001 | 11 | 1.02 | 0.718 |
| `c199a04` | 2026-12-14 | 3/3 | 0.102 | 0.0037 | 50 | 28 | 12 | 0.011 | 0.0002 | 0.001 | 11 | 1.02 | 0.718 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.102 | 0.0035 | 50 | 28 | 12 | 0.011 | 0.0002 | 0.001 | 11 | 1.02 | 0.718 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.102 | 0.0034 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.734 |
| `528b490` | 2026-12-14 | 3/3 | 0.102 | 0.0034 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `45106e9` | 2026-12-14 | 5/5 | 0.103 | 0.0036 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.736 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.102 | 0.0036 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.736 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.102 | 0.0036 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.102 | 0.0036 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.102 | 0.0036 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `94b675a` | 2026-12-14 | 5/5 | 0.103 | 0.0038 | 50 | 28 | 12 | 0.008 | 0.0002 | 0.001 | 11 | 1.04 | 0.733 |
| `2865189` | 2026-12-14 | 5/5 | 0.102 | 0.0037 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.734 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.101 | 0.0038 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.737 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.102 | 0.0033 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.04 | 0.738 |
| `da01bef` | 2026-12-14 | 5/5 | 0.103 | 0.0035 | 50 | 28 | 12 | 0.008 | 0.0002 | 0.001 | 11 | 1.04 | 0.738 |
| `29a9106` | 2026-12-14 | 5/5 | 0.103 | 0.0036 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.738 |
| `48375c8` | 2026-12-14 | 5/5 | 0.103 | 0.0036 | 50 | 28 | 12 | 0.009 | 0.0002 | 0.001 | 11 | 1.05 | 0.744 |
| `b906a21` | 2026-12-14 | 3/3 | 0.102 | 0.0036 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.05 | 0.744 |
| `b706282` | 2026-12-14 | 5/5 | 0.103 | 0.0035 | 50 | 28 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.05 | 0.744 |
| `e61af05` | 2026-12-14 | 5/5 | 0.103 | 0.0035 | 50 | 28 | 12 | 0.005 | 0.0001 | 0.001 | 11 | 1.05 | 0.749 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.106 | 0.0035 | 61 | 29 | 12 | 0.009 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.106 | 0.0035 | 61 | 29 | 12 | 0.008 | 0.0001 | 0.001 | 11 | 1.04 | 0.734 |
| `561bba1` | 2026-12-14 | 5/5 | 0.106 | 0.0036 | 61 | 29 | 12 | 0.007 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `d7a12ff` | 2026-12-14 | 5/5 | 0.105 | 0.0036 | 61 | 29 | 12 | 0.007 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `72ac1e6` | 2026-12-14 | 5/5 | 0.105 | 0.0037 | 61 | 29 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.735 |
| `0190b2b` | 2026-12-14 | 5/5 | 0.105 | 0.0035 | 61 | 29 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.738 |
| `725d165` | 2026-12-14 | 3/3 | 0.105 | 0.0035 | 61 | 29 | 12 | 0.006 | 0.0001 | 0.001 | 11 | 1.04 | 0.738 |
| `9d2b77c` | 2026-12-14 | 5/5 | 0.107 | 0.0038 | 61 | 29 | 12 | 0.011 | 0.0002 | 0.001 | 11 | 0.994 | 0.694 |
| `fe9d8f1` | 2026-12-14 | 5/5 | 0.105 | 0.0037 | 61 | 29 | 12 | 0.01 | 0.0002 | 0.001 | 11 | 0.994 | 0.692 |
| `50acfac` | 2026-12-14 | 3/3 | 0.105 | 0.0037 | 61 | 29 | 12 | 0.01 | 0.0002 | 0.001 | 11 | 0.994 | 0.692 |
