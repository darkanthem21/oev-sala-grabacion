# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-01: Inicio de sesión |
| Último commit | de79529 |
| Criterios de aceptación | 7 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-20 15:59:10 |
| Tests incluidos | 51 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 20-12-2026, 9:31:11 p. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 76/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac5_006_reinicio_contador_tras_login_exitoso | 7 | 38 | 7 |
| 2 | test_ac4_008_robustez_entradas_maliciosas_sqli_xss | 5 | 63 | 5 |
| 3 | test_ac5_001_bloqueo_temporal_tras_cinco_fallos | 5 | 63 | 5 |
| 4 | test_ac5_007_aislamiento_bloqueo_por_cuenta | 5 | 63 | 5 |
| 5 | test_ac5_008_persistencia_bloqueo_entre_sesiones | 5 | 63 | 5 |
| 6 | test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo | 5 | 63 | 5 |
| 7 | test_ac5_010_no_filtracion_existencia_multiples_fallos | 5 | 63 | 5 |
| 8 | test_ac5_002_cuatro_fallos_no_bloquean_cuenta | 4 | 75 | 4 |
| 9 | test_ac2_003_no_exposicion_contrasena_tras_error | 3 | 88 | 3 |
| 10 | test_ac3_002_persistencia_sesion_y_cierre_efectivo | 3 | 88 | 3 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac5_009_prevencion_evasion_bloqueo_variaciones_correo | Crítica | Defecto real en `main` (`d9c19fc`): el bloqueo de AC5 se evita escribiendo el correo con espacios. Cinco fallos con `"  solicitante@uach.cl  "` dejan `intentos_fallidos` en 0, y una cuenta ya bloqueada entra con la clave correcta si el correo lleva un espacio delante (`204` con `HX-Redirect: /solicitar/`).<br>Causa: en `personas/views.py`, `entrar` busca la cuenta para contar el fallo y revisar el bloqueo con `email__iexact=request.POST.get("username", "")`, sin quitar los espacios, mientras la autenticación usa el correo limpio.<br>Corrección: buscar la cuenta con el mismo correo normalizado que usa la autenticación (quitar los espacios antes de `email__iexact`), para que el conteo de fallos y el bloqueo vean siempre la misma cuenta.<br>Impacto: hoy se pueden probar claves sin límite y saltar un bloqueo vigente, lo que anula AC5. La corrección no cambia el ingreso con el correo bien escrito. |
| ac1_003_redireccion_login_heredado_con_next | Media | Defecto real en `main` (`d9c19fc`): `GET /login/?next=/solicitar/mis-solicitudes/` responde `301` a `/solicitante/entrar/` sin `next`, así que después de ingresar el usuario no llega a la página que pidió.<br>Causa: en `oev/urls.py`, la ruta `login/` usa `RedirectView.as_view(pattern_name="login_solicitante", permanent=True)` sin `query_string=True`.<br>Corrección: agregar `query_string=True`, como ya hace la ruta `admin/login/` del mismo archivo (`/admin/login/?next=/admin/` conserva el destino).<br>Impacto: afecta a los enlaces y marcadores antiguos que apuntan a `/login/`. Si el equipo decide que la ruta heredada no es parte de US-01 (ADR-01-03), el caso se retira o pasa a otra historia. |
| ac2_004_proteccion_credenciales_envio_post | Media | Defecto real en `main` (`d9c19fc`): el formulario de ingreso no declara `method="post"`. Si htmx no carga (sin JavaScript, por un error de red o por la política de contenido), el navegador lo envía por `GET` y la contraseña queda en la URL, en el historial y en los registros del proxy.<br>Causa: `personas/templates/personas/_formulario_ingreso.html` declara `hx-post`, `hx-target` y `hx-swap`, pero no `method` ni `action`.<br>Corrección: agregar `method="post"` y `action` con la misma ruta de `hx-post`, para que el envío sin htmx también vaya por `POST`.<br>Impacto: el servidor no autentica por `GET`, así que no se abre ninguna sesión; el riesgo es la exposición de la contraseña. Que sea un defecto de AC2 depende de si el ingreso debe funcionar sin JavaScript, decisión pendiente del equipo (ADR-01-04). |
| ac4_001_contrasena_incorrecta_correo_registrado | Baja | Costo evitable en `main` (`d9c19fc`): cada intento fallido lee `Parametros` dos veces. Un ingreso fallido con una cuenta existente hace 7 consultas, y dos son el mismo `SELECT` de `Parametros`.<br>Causa: en `personas/views.py`, `_registrar_fallo` (línea 72) y `_con_error` (línea 55) llaman cada una a `Parametros.cargar()` en el mismo intento.<br>Corrección: cargar los parámetros una sola vez en `entrar` y pasárselos a las dos funciones.<br>Impacto: una consulta menos por intento fallido. No cambia el bloqueo, los mensajes ni la respuesta. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 51 |
| `53e9928` | 2026-09-08 | 51 |
| `f357707` | 2026-09-08 | 51 |
| `02652a7` | 2026-09-08 | 51 |
| `52134d7` | 2026-09-08 | 51 |
| `236d796` | 2026-09-08 | 51 |
| `812240f` | 2026-09-22 | 51 |
| `ee7f036` | 2026-09-22 | 51 |
| `47e7649` | 2026-09-22 | 51 |
| `435667d` | 2026-09-26 | 51 |
| `ca284f5` | 2026-09-26 | 51 |
| `7bb0010` | 2026-09-28 | 51 |
| `945a7bd` | 2026-09-28 | 51 |
| `283a6c6` | 2026-09-29 | 51 |
| `56b1819` | 2026-10-02 | 51 |
| `aacc396` | 2026-10-02 | 51 |
| `f6ba198` | 2026-10-03 | 51 |
| `c439918` | 2026-10-04 | 51 |
| `fb76168` | 2026-10-04 | 51 |
| `dc057b4` | 2026-10-04 | 51 |
| `23d383d` | 2026-10-04 | 51 |
| `b7b9a84` | 2026-10-04 | 51 |
| `78208b6` | 2026-10-05 | 51 |
| `124ae67` | 2026-10-05 | 51 |
| `73fdaab` | 2026-10-05 | 51 |
| `4ce86c7` | 2026-10-05 | 51 |
| `c199a04` | 2026-10-05 | 51 |
| `9e699cd` | 2026-10-05 | 51 |
| `09db5d1` | 2026-10-06 | 51 |
| `528b490` | 2026-10-06 | 51 |
| `45106e9` | 2026-10-09 | 51 |
| `27d62e3` | 2026-10-09 | 51 |
| `f8fdf0a` | 2026-10-09 | 51 |
| `5f0ab22` | 2026-10-09 | 51 |
| `5980ffd` | 2026-10-09 | 51 |
| `94b675a` | 2026-10-09 | 51 |
| `2865189` | 2026-10-20 | 51 |
| `0036d3b` | 2026-10-30 | 51 |
| `8d11c4c` | 2026-11-02 | 51 |
| `da01bef` | 2026-11-02 | 51 |
| `29a9106` | 2026-11-02 | 51 |
| `48375c8` | 2026-11-02 | 51 |
| `b906a21` | 2026-11-02 | 51 |
| `b706282` | 2026-11-02 | 51 |
| `e61af05` | 2026-11-03 | 51 |
| `2aa7fc9` | 2026-11-09 | 51 |
| `be6edc7` | 2026-11-09 | 51 |
| `561bba1` | 2026-11-09 | 51 |
| `d7a12ff` | 2026-11-09 | 51 |
| `72ac1e6` | 2026-11-10 | 51 |
| `0190b2b` | 2026-11-10 | 51 |
| `725d165` | 2026-11-10 | 51 |
| `9d2b77c` | 2026-11-10 | 51 |
| `fe9d8f1` | 2026-11-23 | 51 |
| `50acfac` | 2026-11-23 | 51 |
| `63c714a` | 2026-12-10 | 51 |
| `e6f50ac` | 2026-12-10 | 51 |
| `287be7d` | 2026-12-10 | 51 |
| `69c938b` | 2026-12-15 | 51 |
| `eed76db` | 2026-12-15 | 51 |
| `7770bef` | 2026-12-15 | 51 |
| `d9c19fc` | 2026-12-15 | 51 |
| `0ee34aa` | 2026-12-20 | 51 |
| `5f55e1f` | 2026-12-20 | 51 |
| `758fc2d` | 2026-12-20 | 51 |
| `de79529` | 2026-12-20 | 51 |

---

## Detalle por test

### `test_ac1_001_visualizar_formulario`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Visualización, semántica y accesibilidad del formulario (garantizar que la pantalla inicial presenta todos los elementos exigidos por el criterio, correctamente etiquetados y accesibles desde el primer ingreso) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0059 | 0.0055 | 0.0058 | 0.00591 | 0.0058 | Mediana | 0.0081 | 100 |
| Verificación | 0 | 0 | 0 | 4.0e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.151 | 0.14 | 0.144 | 0.214 | 0.144 | Mediana | 1.98 | 100 |
| Mem. final | 0.142 | 0.131 | 0.135 | 0.205 | 0.135 | Mediana | 1.97 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.0037 | 0.0024 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.0037 | 0.0024 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.0037 | 0.0024 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.0037 | 0.0024 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0055 | 0 | 0.141 | 0.132 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.14 | 0.131 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0057 | 0.0001 | 0.141 | 0.132 |
| `c439918` | 2026-10-04 | 3/3 | 0.0057 | 0.0001 | 0.141 | 0.132 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0057 | 0 | 0.141 | 0.132 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0057 | 0 | 0.142 | 0.132 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0056 | 0.0001 | 0.141 | 0.132 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0058 | 0.0001 | 0.142 | 0.132 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0055 | 0.0001 | 0.141 | 0.132 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.142 | 0.132 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0056 | 0 | 0.141 | 0.132 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0056 | 0 | 0.141 | 0.132 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0056 | 0 | 0.143 | 0.135 |
| `528b490` | 2026-10-06 | 3/3 | 0.0056 | 0 | 0.143 | 0.135 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0058 | 0.0001 | 0.144 | 0.135 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0057 | 0.0001 | 0.144 | 0.135 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0057 | 0.0001 | 0.144 | 0.135 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0057 | 0.0001 | 0.144 | 0.135 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0056 | 0.0001 | 0.144 | 0.135 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `2865189` | 2026-10-20 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0058 | 0.0001 | 0.144 | 0.135 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0058 | 0.0001 | 0.144 | 0.135 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0058 | 0.0001 | 0.144 | 0.135 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0058 | 0 | 0.144 | 0.135 |
| `b706282` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0059 | 0.0001 | 0.146 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0059 | 0 | 0.145 | 0.136 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0059 | 0 | 0.145 | 0.136 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0081 | 0.0001 | 1.98 | 1.97 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0081 | 0 | 1.98 | 1.97 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.006 | 0.0001 | 0.146 | 0.137 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.006 | 0.0001 | 0.147 | 0.138 |
| `725d165` | 2026-11-10 | 3/3 | 0.006 | 0.0001 | 0.147 | 0.137 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0061 | 0 | 0.151 | 0.141 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0062 | 0.0001 | 0.15 | 0.141 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0062 | 0.0001 | 0.15 | 0.141 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0062 | 0 | 0.151 | 0.141 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.151 | 0.141 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.15 | 0.141 |
| `69c938b` | 2026-12-15 | 5/5 | 0.006 | 0.0001 | 0.151 | 0.142 |
| `eed76db` | 2026-12-15 | 3/3 | 0.006 | 0 | 0.151 | 0.141 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0061 | 0 | 0.151 | 0.142 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0062 | 0 | 0.151 | 0.142 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0061 | 0 | 0.151 | 0.142 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0061 | 0 | 0.15 | 0.141 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0059 | 0 | 0.152 | 0.143 |
| `de79529` | 2026-12-20 | 3/3 | 0.0059 | 0 | 0.151 | 0.142 |

### `test_ac1_002_contrato_envio_y_proteccion_csrf`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Contrato de envío del formulario y protección CSRF activa (asegurar que el formulario puede enviarse de forma estándar y mediante teclado, y que el servidor rechaza envíos falsificados sin protección anti-CSRF) |
| Nota | Eleva el contrato de envío a prueba activa de seguridad, verificando en tiempo de ejecución el rechazo por `CsrfViewMiddleware` ante tokens ausentes o manipulados. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0076 | 0.0071 | 0.0074 | 0.00754 | 0.0074 | Mediana | 0.0081 | 100 |
| Verificación | 0.0012 | 0.0012 | 0.0015 | 0.00147 | 0.0015 | Mediana | 0.0017 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.201 | 0.189 | 0.194 | 0.195 | 0.194 | Mediana | 0.201 | 100 |
| Mem. final | 0.167 | 0.157 | 0.161 | 0.162 | 0.161 | Mediana | 0.167 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0071 | 0.0014 | 0.189 | 0.157 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0071 | 0.0014 | 0.189 | 0.157 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0071 | 0.0014 | 0.189 | 0.157 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `c439918` | 2026-10-04 | 3/3 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0075 | 0.0015 | 0.189 | 0.157 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0074 | 0.0015 | 0.19 | 0.157 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0074 | 0.0016 | 0.19 | 0.157 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0073 | 0.0015 | 0.19 | 0.158 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0073 | 0.0016 | 0.191 | 0.159 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0073 | 0.0016 | 0.192 | 0.159 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0073 | 0.0015 | 0.192 | 0.159 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0074 | 0.0015 | 0.196 | 0.164 |
| `528b490` | 2026-10-06 | 3/3 | 0.0074 | 0.0015 | 0.196 | 0.163 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0074 | 0.0016 | 0.197 | 0.164 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0074 | 0.0016 | 0.196 | 0.164 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0074 | 0.0016 | 0.196 | 0.164 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0074 | 0.0016 | 0.196 | 0.164 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0074 | 0.0016 | 0.196 | 0.163 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0074 | 0.0016 | 0.196 | 0.164 |
| `2865189` | 2026-10-20 | 5/5 | 0.0073 | 0.0016 | 0.193 | 0.16 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0073 | 0.0016 | 0.194 | 0.161 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0074 | 0.0017 | 0.193 | 0.161 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0074 | 0.0016 | 0.193 | 0.161 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0075 | 0.0016 | 0.193 | 0.16 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0076 | 0.0017 | 0.194 | 0.161 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0075 | 0.0017 | 0.193 | 0.161 |
| `b706282` | 2026-11-02 | 5/5 | 0.0074 | 0.0017 | 0.194 | 0.161 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0076 | 0.0017 | 0.194 | 0.161 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0076 | 0.0013 | 0.194 | 0.161 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0076 | 0.0013 | 0.194 | 0.161 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0076 | 0.0013 | 0.194 | 0.161 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0076 | 0.0013 | 0.194 | 0.161 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0077 | 0.0014 | 0.194 | 0.162 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0074 | 0.0013 | 0.195 | 0.162 |
| `725d165` | 2026-11-10 | 3/3 | 0.0074 | 0.0013 | 0.194 | 0.162 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0079 | 0.0014 | 0.199 | 0.166 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.008 | 0.0014 | 0.2 | 0.166 |
| `50acfac` | 2026-11-23 | 3/3 | 0.008 | 0.0014 | 0.2 | 0.166 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0079 | 0.0014 | 0.2 | 0.167 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0079 | 0.0014 | 0.2 | 0.167 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0079 | 0.0014 | 0.2 | 0.167 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0079 | 0.0014 | 0.2 | 0.167 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0079 | 0.0014 | 0.2 | 0.166 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0081 | 0.0013 | 0.2 | 0.166 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.008 | 0.0013 | 0.199 | 0.165 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.008 | 0.0013 | 0.2 | 0.167 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.008 | 0.0013 | 0.2 | 0.167 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0076 | 0.0012 | 0.201 | 0.167 |
| `de79529` | 2026-12-20 | 3/3 | 0.0076 | 0.0012 | 0.201 | 0.167 |

### `test_ac1_003_redireccion_login_heredado_con_next`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0ee34aa (2026-12-20 02:52:23) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Acceso desde ruta heredada y preservación de destino (garantizar compatibilidad con enlaces antiguos de ingreso sin perder la página a la que el usuario intentaba acceder) |
| Nota | Fiscaliza que la redirección heredada desde `/login/` no descarte la query string `?next=` al transferir hacia `/solicitante/entrar/`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0091 | 0.0091 | 0.0093 | 0.0093 | 0.0093 | Mediana | 0.0095 | 100 |
| Verificación | 0 | 0 | 0 | 2.5e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.251 | 0.251 | 0.251 | 0.251 | 0.251 | Mediana | 0.251 | 100 |
| Mem. final | 0.234 | 0.233 | 0.233 | 0.233 | 0.233 | Mediana | 0.234 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): `GET /login/?next=/solicitar/mis-solicitudes/` responde `301` a `/solicitante/entrar/` sin `next`, así que después de ingresar el usuario no llega a la página que pidió.<br>Causa: en `oev/urls.py`, la ruta `login/` usa `RedirectView.as_view(pattern_name="login_solicitante", permanent=True)` sin `query_string=True`.<br>Corrección: agregar `query_string=True`, como ya hace la ruta `admin/login/` del mismo archivo (`/admin/login/?next=/admin/` conserva el destino).<br>Impacto: afecta a los enlaces y marcadores antiguos que apuntan a `/login/`. Si el equipo decide que la ruta heredada no es parte de US-01 (ADR-01-03), el caso se retira o pasa a otra historia. |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00373 | 0.00242 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00373 | 0.00242 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.008 | 0.0002 | 0.194 | 0.177 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0082 | 0.0002 | 0.194 | 0.177 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0081 | 0.0003 | 0.194 | 0.177 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0084 | 0.0002 | 0.196 | 0.178 |
| `c439918` | 2026-10-04 | 0/2 | 0.0086 | 0.0003 | 0.196 | 0.178 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0085 | 0.0003 | 0.196 | 0.178 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0084 | 0.0003 | 0.195 | 0.178 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0085 | 0.0003 | 0.195 | 0.178 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0085 | 0.0002 | 0.195 | 0.178 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0081 | 0.0002 | 0.195 | 0.177 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0081 | 0.0003 | 0.195 | 0.177 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0083 | 0.0003 | 0.197 | 0.179 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0082 | 0.0003 | 0.196 | 0.179 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0085 | 0.0003 | 0.196 | 0.179 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0083 | 0.0003 | 0.196 | 0.179 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `528b490` | 2026-10-06 | 0/2 | 0.0092 | 0.0003 | 0.201 | 0.184 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0084 | 0.0003 | 0.201 | 0.185 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0086 | 0.0003 | 0.201 | 0.184 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0084 | 0.0003 | 0.201 | 0.184 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0084 | 0.0003 | 0.202 | 0.185 |
| `2865189` | 2026-10-20 | 0/5 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0084 | 0.0003 | 0.201 | 0.184 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0083 | 0.0003 | 0.201 | 0.184 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0085 | 0.0003 | 0.201 | 0.184 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0087 | 0.0003 | 0.201 | 0.184 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0088 | 0.0003 | 0.201 | 0.184 |
| `b706282` | 2026-11-02 | 0/5 | 0.0086 | 0.0003 | 0.202 | 0.185 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0089 | 0.0003 | 0.205 | 0.187 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0089 | 0.0003 | 0.204 | 0.186 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0088 | 0.0003 | 0.204 | 0.186 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0111 | 0.0003 | 2.04 | 2.02 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0111 | 0.0003 | 2.04 | 2.02 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.009 | 0.0003 | 0.204 | 0.187 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0089 | 0.0003 | 0.206 | 0.189 |
| `725d165` | 2026-11-10 | 0/2 | 0.0089 | 0.0003 | 0.206 | 0.188 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0092 | 0.0003 | 0.21 | 0.192 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0091 | 0.0003 | 0.21 | 0.193 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0091 | 0.0003 | 0.21 | 0.192 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0092 | 0.0003 | 0.211 | 0.193 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0091 | 0.0003 | 0.21 | 0.192 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0089 | 0.0003 | 0.21 | 0.192 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0089 | 0.0003 | 0.21 | 0.192 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0092 | 0.0003 | 0.21 | 0.193 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0092 | 0.0003 | 0.21 | 0.193 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0091 | 0.0003 | 0.211 | 0.193 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0095 | 0.0001 | 0.251 | 0.233 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0095 | 0 | 0.251 | 0.233 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0091 | 0 | 0.251 | 0.233 |
| `de79529` | 2026-12-20 | 3/3 | 0.0091 | 0 | 0.251 | 0.234 |

### `test_ac1_004_conservacion_correo_y_foco_tras_error`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 48375c8 (2026-11-02 11:05:33) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC1: Formulario de inicio de sesión |
| Descripción del criterio | La página debe mostrar un formulario con los campos "Correo electrónico" y "Contraseña", y un botón "Iniciar sesión". |
| Descripción del caso de prueba | Comportamiento visual del formulario tras un error (verificar que tras un fallo el formulario facilita la corrección inmediata sin obligar a reingresar el correo) |
| Nota | Valida el contrato HTML que permite a HTMX reenfocar el campo de contraseña sin obligar al usuario a reescribir el correo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0102 | 0.0102 | 0.0108 | 0.011 | 0.0108 | Mediana | 0.0132 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Lectura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.003 | 0.002 | 0.002 | 0.0024 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0004 | 0.00048 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.187 | 0.179 | 0.185 | 0.33 | 0.185 | Mediana | 2.01 | 100 |
| Mem. final | 0.17 | 0.163 | 0.169 | 0.314 | 0.169 | Mediana | 2 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.01 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.175 | 0.161 |
| `56b1819` | 2026-10-02 | 0/2 | 0.01 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.175 | 0.161 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0102 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.175 | 0.16 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0102 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.175 | 0.16 |
| `c439918` | 2026-10-04 | 0/2 | 0.0098 | 0.0003 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.175 | 0.16 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0103 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.175 | 0.161 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0099 | 0.0004 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.175 | 0.161 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0097 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.175 | 0.161 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0105 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0107 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0107 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.178 | 0.162 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0108 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0106 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.18 | 0.163 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0107 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0108 | 0.0003 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.179 | 0.163 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0106 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.18 | 0.164 |
| `528b490` | 2026-10-06 | 0/2 | 0.0116 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.179 | 0.163 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0105 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.18 | 0.164 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0108 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0105 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0109 | 0.0004 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.164 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0108 | 0.0003 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0104 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `2865189` | 2026-10-20 | 0/5 | 0.0108 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.18 | 0.164 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0106 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0107 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0106 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0105 | 0.0003 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.18 | 0.164 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0104 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.163 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0104 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.179 | 0.164 |
| `b706282` | 2026-11-02 | 5/5 | 0.0108 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.18 | 0.164 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.179 | 0.163 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0112 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.18 | 0.164 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0112 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.18 | 0.164 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0132 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 2.01 | 2 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0132 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 2.01 | 2 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0112 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.181 | 0.165 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0112 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.181 | 0.165 |
| `725d165` | 2026-11-10 | 3/3 | 0.0112 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.18 | 0.164 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.184 | 0.168 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0105 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0105 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0107 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.184 | 0.169 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0107 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0106 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0108 | 0 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.185 | 0.169 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0109 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.186 | 0.17 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0109 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.186 | 0.169 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0102 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.187 | 0.17 |
| `de79529` | 2026-12-20 | 3/3 | 0.0102 | 0 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.187 | 0.17 |

### `test_ac2_001_enmascaramiento_por_defecto_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | Enmascaramiento por defecto del campo de contraseña (garantizar que la contraseña permanezca oculta desde la carga inicial para protegerla ante observación directa) |
| Nota | Happy Path del criterio AC2: garantiza el enmascaramiento nativo del navegador desde el renderizado inicial del servidor. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0059 | 0.0055 | 0.0058 | 0.00591 | 0.0058 | Mediana | 0.0081 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.152 | 0.141 | 0.144 | 0.214 | 0.144 | Mediana | 1.98 | 100 |
| Mem. final | 0.143 | 0.132 | 0.135 | 0.205 | 0.135 | Mediana | 1.97 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00237 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00237 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00237 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00237 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0057 | 0 | 0.141 | 0.132 |
| `c439918` | 2026-10-04 | 3/3 | 0.0057 | 0 | 0.141 | 0.132 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0057 | 0 | 0.141 | 0.132 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0058 | 0 | 0.142 | 0.133 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0059 | 0 | 0.141 | 0.132 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0057 | 0 | 0.141 | 0.132 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0055 | 0 | 0.141 | 0.132 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0057 | 0 | 0.143 | 0.134 |
| `528b490` | 2026-10-06 | 3/3 | 0.0057 | 0 | 0.143 | 0.135 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0056 | 0 | 0.144 | 0.135 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `2865189` | 2026-10-20 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0056 | 0 | 0.144 | 0.135 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0056 | 0 | 0.144 | 0.135 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0059 | 0 | 0.144 | 0.135 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0058 | 0 | 0.144 | 0.135 |
| `b706282` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0059 | 0 | 0.146 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.006 | 0 | 0.145 | 0.136 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.006 | 0 | 0.145 | 0.136 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0081 | 0 | 1.98 | 1.97 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.008 | 0 | 1.98 | 1.97 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0058 | 0 | 0.146 | 0.137 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.006 | 0 | 0.147 | 0.138 |
| `725d165` | 2026-11-10 | 3/3 | 0.006 | 0 | 0.146 | 0.137 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0061 | 0 | 0.151 | 0.142 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0062 | 0 | 0.151 | 0.141 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0062 | 0 | 0.15 | 0.141 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0062 | 0 | 0.151 | 0.142 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.151 | 0.141 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.151 | 0.141 |
| `69c938b` | 2026-12-15 | 5/5 | 0.006 | 0 | 0.151 | 0.141 |
| `eed76db` | 2026-12-15 | 3/3 | 0.006 | 0 | 0.151 | 0.141 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0062 | 0 | 0.152 | 0.142 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0061 | 0 | 0.151 | 0.142 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0062 | 0 | 0.151 | 0.142 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0062 | 0 | 0.151 | 0.142 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0059 | 0 | 0.151 | 0.142 |
| `de79529` | 2026-12-20 | 3/3 | 0.0059 | 0 | 0.152 | 0.143 |

### `test_ac2_002_control_visibilidad_cliente_no_enviado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | Control opcional de visibilidad en cliente (asegurar que la opción de mostrar la contraseña inicie desactivada y opere solo localmente sin exponerse en la comunicación con el servidor) |
| Nota | Verifica que la opción de mostrar contraseña sea estrictamente del lado del cliente (Alpine.js) y no forme parte del payload HTTP. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0058 | 0.0055 | 0.0058 | 0.00593 | 0.0058 | Mediana | 0.0082 | 100 |
| Verificación | 0 | 0 | 0 | 1.9e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.152 | 0.141 | 0.144 | 0.214 | 0.144 | Mediana | 1.98 | 100 |
| Mem. final | 0.143 | 0.132 | 0.135 | 0.205 | 0.135 | Mediana | 1.97 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00236 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00236 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00236 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00367 | 0.00236 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0055 | 0 | 0.141 | 0.132 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0055 | 0 | 0.141 | 0.132 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0058 | 0 | 0.141 | 0.132 |
| `c439918` | 2026-10-04 | 3/3 | 0.0058 | 0 | 0.141 | 0.132 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0058 | 0 | 0.142 | 0.132 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0057 | 0 | 0.142 | 0.133 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0058 | 0 | 0.142 | 0.132 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0057 | 0 | 0.141 | 0.132 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.142 | 0.132 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0056 | 0 | 0.141 | 0.132 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0056 | 0 | 0.141 | 0.132 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0056 | 0 | 0.141 | 0.132 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `528b490` | 2026-10-06 | 3/3 | 0.0057 | 0 | 0.143 | 0.135 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0057 | 0 | 0.144 | 0.135 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0057 | 0 | 0.144 | 0.135 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0056 | 0 | 0.144 | 0.135 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `2865189` | 2026-10-20 | 5/5 | 0.0057 | 0 | 0.144 | 0.135 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0059 | 0 | 0.144 | 0.135 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0058 | 0 | 0.144 | 0.135 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0058 | 0 | 0.144 | 0.135 |
| `b706282` | 2026-11-02 | 5/5 | 0.0059 | 0 | 0.144 | 0.135 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0059 | 0.0001 | 0.146 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.006 | 0 | 0.145 | 0.136 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.006 | 0 | 0.145 | 0.136 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0081 | 0 | 1.98 | 1.97 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0082 | 0 | 1.98 | 1.97 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.006 | 0 | 0.146 | 0.137 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.006 | 0 | 0.147 | 0.138 |
| `725d165` | 2026-11-10 | 3/3 | 0.006 | 0 | 0.146 | 0.137 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0062 | 0 | 0.151 | 0.142 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0061 | 0 | 0.151 | 0.141 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0061 | 0 | 0.15 | 0.141 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0062 | 0 | 0.151 | 0.142 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.151 | 0.142 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0062 | 0 | 0.151 | 0.141 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0062 | 0 | 0.151 | 0.141 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0062 | 0 | 0.151 | 0.141 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0062 | 0 | 0.152 | 0.142 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0061 | 0 | 0.152 | 0.142 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0062 | 0 | 0.152 | 0.142 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0062 | 0 | 0.151 | 0.142 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0058 | 0 | 0.151 | 0.142 |
| `de79529` | 2026-12-20 | 3/3 | 0.0058 | 0 | 0.152 | 0.143 |

### `test_ac2_003_no_exposicion_contrasena_tras_error`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | No exposición de la contraseña tras un intento fallido (prevenir fugas de credenciales en pantalla o en la respuesta tras un error, incluso ante claves complejas o extensas) |
| Nota | Previene fuga de credenciales en el DOM tras intentos fallidos, incluso con entradas con acentos, símbolos o longitudes elevadas. Son tres fallos, por debajo del umbral de bloqueo. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0208 | 0.0187 | 0.0209 | 0.021 | 0.0209 | Mediana | 0.0248 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0002 | 0.000168 | 0.0002 | Mediana | 0.0002 | 100 |
| Consultas DB | 15 | 12 | 15 | 14.5 | 15 | Mediana | 15 | 100 |
| Lectura | 12 | 9 | 12 | 11.5 | 12 | Mediana | 12 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.003 | 0.002 | 0.004 | 0.00392 | 0.004 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0003 | 0.000262 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 0 | 3 | 2.55 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.287 | 0.269 | 0.278 | 0.348 | 0.278 | Mediana | 2.11 | 99 |
| Mem. final | 0.268 | 0.25 | 0.259 | 0.329 | 0.259 | Mediana | 2.09 | 99 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00376 | 0.00245 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00376 | 0.00245 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00376 | 0.00245 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00376 | 0.00245 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0188 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.269 | 0.25 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0188 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.269 | 0.25 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0188 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.27 | 0.251 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0187 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.271 | 0.252 |
| `c439918` | 2026-10-04 | 3/3 | 0.0187 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.271 | 0.252 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0187 | 0.0001 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.272 | 0.253 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0188 | 0.0002 | 12 | 9 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.27 | 0.251 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0187 | 0.0002 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.271 | 0.252 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0207 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.275 | 0.256 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0215 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.275 | 0.255 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0207 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.276 | 0.256 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0206 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.276 | 0.257 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0203 | 0.0002 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.276 | 0.257 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0203 | 0.0002 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.279 | 0.259 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0202 | 0.0002 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.279 | 0.259 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.021 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `528b490` | 2026-10-06 | 3/3 | 0.021 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0211 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.28 | 0.261 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0206 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0206 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0206 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0206 | 0.0001 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.26 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0209 | 0.0002 | 15 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 3 | 0.279 | 0.26 |
| `2865189` | 2026-10-20 | 5/5 | 0.02 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0208 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.277 | 0.258 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0211 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.277 | 0.259 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0203 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.277 | 0.259 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0202 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.277 | 0.258 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0212 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0207 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.277 | 0.258 |
| `b706282` | 2026-11-02 | 5/5 | 0.0209 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.277 | 0.258 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0209 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.279 | 0.26 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0225 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.278 | 0.259 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0225 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.279 | 0.26 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0247 | 0.0002 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 2.11 | 2.09 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0248 | 0.0002 | 15 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 3 | 2.11 | 2.09 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.28 | 0.262 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.281 | 0.262 |
| `725d165` | 2026-11-10 | 3/3 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.279 | 0.261 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0213 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.285 | 0.266 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0219 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.285 | 0.266 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0219 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.284 | 0.265 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.286 | 0.267 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.286 | 0.267 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0223 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.285 | 0.266 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0214 | 0.0001 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.284 | 0.265 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0214 | 0.0001 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.286 | 0.267 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0222 | 0.0002 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.285 | 0.266 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0215 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.286 | 0.267 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0224 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.286 | 0.267 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0224 | 0.0002 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.287 | 0.268 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0208 | 0.0001 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.287 | 0.268 |
| `de79529` | 2026-12-20 | 3/3 | 0.0208 | 0.0001 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.287 | 0.268 |

### `test_ac2_004_proteccion_credenciales_envio_post`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0ee34aa (2026-12-20 02:52:23) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC2: Ocultamiento de la contraseña |
| Descripción del criterio | El campo de contraseña debe ocultar los caracteres ingresados con asteriscos (***) o puntos (●●●). |
| Descripción del caso de prueba | Protección de credenciales en tránsito mediante envío POST (impedir que la contraseña pueda autenticarse o quedar expuesta en la dirección URL y en historiales de navegación) |
| Nota | Garantiza que las credenciales no puedan autenticarse ni exponerse a través de parámetros GET en la URL. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0062 | 0.0062 | 0.00625 | 0.00625 | 0.00625 | Mediana | 0.0063 | 100 |
| Verificación | 0.0024 | 0.0024 | 0.00245 | 0.00245 | 0.00245 | Mediana | 0.0025 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.191 | 0.191 | 0.191 | 0.191 | 0.191 | Mediana | 0.192 | 100 |
| Mem. final | 0.182 | 0.181 | 0.182 | 0.182 | 0.182 | Mediana | 0.182 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): el formulario de ingreso no declara `method="post"`. Si htmx no carga (sin JavaScript, por un error de red o por la política de contenido), el navegador lo envía por `GET` y la contraseña queda en la URL, en el historial y en los registros del proxy.<br>Causa: `personas/templates/personas/_formulario_ingreso.html` declara `hx-post`, `hx-target` y `hx-swap`, pero no `method` ni `action`.<br>Corrección: agregar `method="post"` y `action` con la misma ruta de `hx-post`, para que el envío sin htmx también vaya por `POST`.<br>Impacto: el servidor no autentica por `GET`, así que no se abre ninguna sesión; el riesgo es la exposición de la contraseña. Que sea un defecto de AC2 depende de si el ingreso debe funcionar sin JavaScript, decisión pendiente del equipo (ADR-01-04). |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00374 | 0.00244 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00374 | 0.00244 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00374 | 0.00244 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00374 | 0.00244 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0056 | 0.0029 | 0.145 | 0.136 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0057 | 0.0029 | 0.145 | 0.136 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0057 | 0.003 | 0.145 | 0.136 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0059 | 0.0029 | 0.146 | 0.137 |
| `c439918` | 2026-10-04 | 0/2 | 0.0058 | 0.003 | 0.146 | 0.137 |
| `fb76168` | 2026-10-04 | 0/2 | 0.006 | 0.0028 | 0.146 | 0.137 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0058 | 0.003 | 0.146 | 0.137 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0059 | 0.0028 | 0.146 | 0.137 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0059 | 0.003 | 0.146 | 0.137 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0058 | 0.0029 | 0.146 | 0.136 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0057 | 0.0028 | 0.145 | 0.136 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.006 | 0.0028 | 0.18 | 0.171 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0059 | 0.0029 | 0.18 | 0.171 |
| `c199a04` | 2026-10-05 | 0/2 | 0.006 | 0.003 | 0.18 | 0.171 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0061 | 0.0031 | 0.18 | 0.171 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.006 | 0.0028 | 0.183 | 0.174 |
| `528b490` | 2026-10-06 | 0/2 | 0.0067 | 0.0031 | 0.182 | 0.174 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0061 | 0.0029 | 0.183 | 0.174 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0061 | 0.0029 | 0.183 | 0.174 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0062 | 0.003 | 0.183 | 0.174 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0061 | 0.0031 | 0.183 | 0.174 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0062 | 0.0031 | 0.182 | 0.174 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0061 | 0.003 | 0.183 | 0.174 |
| `2865189` | 2026-10-20 | 0/5 | 0.0062 | 0.003 | 0.182 | 0.174 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0061 | 0.0029 | 0.183 | 0.174 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0061 | 0.0028 | 0.183 | 0.174 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0061 | 0.0028 | 0.183 | 0.174 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0061 | 0.0027 | 0.183 | 0.174 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0061 | 0.003 | 0.183 | 0.174 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0062 | 0.0029 | 0.183 | 0.174 |
| `b706282` | 2026-11-02 | 0/5 | 0.0061 | 0.0029 | 0.183 | 0.174 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0063 | 0.0032 | 0.185 | 0.176 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0063 | 0.0028 | 0.185 | 0.176 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0063 | 0.0029 | 0.185 | 0.176 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0086 | 0.0028 | 2.02 | 2.01 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0086 | 0.0029 | 2.02 | 2.01 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0064 | 0.0028 | 0.186 | 0.176 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0063 | 0.0028 | 0.187 | 0.177 |
| `725d165` | 2026-11-10 | 0/2 | 0.0064 | 0.003 | 0.186 | 0.177 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0065 | 0.0027 | 0.191 | 0.181 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0065 | 0.0028 | 0.191 | 0.181 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0067 | 0.003 | 0.19 | 0.181 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0065 | 0.0029 | 0.19 | 0.181 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0065 | 0.003 | 0.19 | 0.181 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0064 | 0.0029 | 0.191 | 0.181 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0064 | 0.0028 | 0.191 | 0.181 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0065 | 0.0028 | 0.191 | 0.181 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0066 | 0.0029 | 0.191 | 0.182 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0065 | 0.0028 | 0.191 | 0.182 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0063 | 0.0025 | 0.191 | 0.182 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0063 | 0.0025 | 0.191 | 0.181 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0062 | 0.0024 | 0.192 | 0.182 |
| `de79529` | 2026-12-20 | 3/3 | 0.0062 | 0.0024 | 0.191 | 0.182 |

### `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (confirmar el flujo principal donde un solicitante válido accede directamente a su espacio de reservas) |
| Nota | Happy Path del criterio AC3. El inicio de sesión exitoso en este sistema utiliza HTMX respondiendo `204` + `HX-Redirect: /solicitar/`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0103 | 0.0103 | 0.0121 | 0.012 | 0.0121 | Mediana | 0.0144 | 100 |
| Verificación | 0.0013 | 0.0013 | 0.0013 | 0.00134 | 0.0013 | Mediana | 0.0014 | 100 |
| Consultas DB | 6 | 6 | 7 | 6.92 | 6 | Mín. especial | 7 | 100 |
| Lectura | 3 | 3 | 4 | 3.92 | 3 | Mín. especial | 4 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00306 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.00044 | 0.0004 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.424 | 0.423 | 0.429 | 0.499 | 0.429 | Mediana | 2.26 | 100 |
| Mem. final | 0.116 | 0.115 | 0.12 | 0.189 | 0.12 | Mediana | 1.95 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00368 | 0.00238 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0119 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.428 | 0.118 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0119 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.428 | 0.118 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0119 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.428 | 0.118 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0116 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.428 | 0.119 |
| `c439918` | 2026-10-04 | 3/3 | 0.0116 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.428 | 0.119 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0116 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.428 | 0.119 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0121 | 0.0014 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.429 | 0.119 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0118 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.428 | 0.119 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0122 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.428 | 0.119 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0114 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.429 | 0.12 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0118 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.429 | 0.12 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0119 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.429 | 0.12 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0121 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `c199a04` | 2026-10-05 | 3/3 | 0.012 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.012 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0123 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `528b490` | 2026-10-06 | 3/3 | 0.0123 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0123 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0121 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0121 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0121 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0119 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0117 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `2865189` | 2026-10-20 | 5/5 | 0.012 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.429 | 0.12 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0122 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0121 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.429 | 0.12 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0121 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.12 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0122 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.43 | 0.12 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0122 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.43 | 0.12 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0122 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.43 | 0.119 |
| `b706282` | 2026-11-02 | 5/5 | 0.0118 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.43 | 0.12 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0118 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.43 | 0.12 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0123 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.118 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0123 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.429 | 0.119 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0144 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 2.26 | 1.95 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0138 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 2.26 | 1.95 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0123 | 0.0014 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.43 | 0.12 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0123 | 0.0014 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.43 | 0.119 |
| `725d165` | 2026-11-10 | 3/3 | 0.0122 | 0.0013 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.429 | 0.119 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0121 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0118 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.433 | 0.122 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0118 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.433 | 0.122 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0122 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0122 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0122 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `69c938b` | 2026-12-15 | 5/5 | 0.012 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `eed76db` | 2026-12-15 | 3/3 | 0.012 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.433 | 0.123 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0121 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.124 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0113 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.123 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0112 | 0.0014 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.424 | 0.115 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0112 | 0.0014 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.423 | 0.115 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0103 | 0.0013 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.424 | 0.116 |
| `de79529` | 2026-12-20 | 3/3 | 0.0103 | 0.0013 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.424 | 0.116 |

### `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

| Campo | Valor |
| --- | --- |
| Salud | 77/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Creación, persistencia y cierre efectivo de la sesión (garantizar que la autenticación se mantiene en las vistas protegidas y se revoca por completo al cerrar sesión) |
| Nota | En Django 5.2, `LogoutView` exige método `POST` para ejecutar el cierre de sesión.<br><br>Ajuste de salud: El caso abre `/solicitar/` (US-02) para comprobar que la sesión persiste, así que mide también esa página. De los avisos de US-03 (`da01bef`), de la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +153 KB, `memoria_final_mb` +79 KB, que no son de US-01. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_80`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.05 | 0.0345 | 0.0451 | 0.043 | 0.0451 | Mediana | 0.0508 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 31 | 20 | 27 | 26.1 | 27 | Mediana | 31 | 70 |
| Lectura | 25 | 15 | 21 | 20.2 | 21 | Mediana | 25 | 62 |
| Escritura | 6 | 5 | 6 | 5.94 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.014 | 0.007 | 0.012 | 0.0121 | 0.012 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000449 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 0 | 2 | 1.6 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.797 | 0.54 | 0.681 | 0.738 | 0.681 | Mediana | 2.53 | 37 |
| Mem. final | 0.417 | 0.31 | 0.379 | 0.44 | 0.31 | Mín. especial | 2.22 | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0451 | 0.0001 | 20 | 15 | 5 | 0.007 | 0.0003 | 0.001 | 0 | 0.541 | 0.494 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0451 | 0.0001 | 20 | 15 | 5 | 0.007 | 0.0003 | 0.001 | 0 | 0.541 | 0.494 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0451 | 0.0001 | 20 | 15 | 5 | 0.007 | 0.0003 | 0.001 | 0 | 0.54 | 0.494 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0345 | 0.0001 | 23 | 17 | 6 | 0.007 | 0.0003 | 0.001 | 1 | 0.61 | 0.31 |
| `c439918` | 2026-10-04 | 3/3 | 0.0345 | 0.0001 | 23 | 17 | 6 | 0.007 | 0.0003 | 0.001 | 1 | 0.61 | 0.31 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0345 | 0.0001 | 23 | 17 | 6 | 0.007 | 0.0003 | 0.001 | 1 | 0.611 | 0.31 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0377 | 0.0001 | 26 | 20 | 6 | 0.008 | 0.0003 | 0.001 | 2 | 0.638 | 0.334 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0382 | 0.0001 | 26 | 20 | 6 | 0.012 | 0.0005 | 0.001 | 2 | 0.638 | 0.334 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0389 | 0.0001 | 26 | 20 | 6 | 0.011 | 0.0004 | 0.001 | 2 | 0.637 | 0.333 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 1 | 0.627 | 0.325 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0369 | 0.0001 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 1 | 0.627 | 0.325 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0369 | 0.0001 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 1 | 0.628 | 0.326 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0375 | 0.0001 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 1 | 0.627 | 0.325 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0375 | 0.0001 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 1 | 0.629 | 0.326 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0369 | 0.0001 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 1 | 0.629 | 0.326 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.631 | 0.33 |
| `528b490` | 2026-10-06 | 3/3 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.631 | 0.329 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.631 | 0.329 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.631 | 0.33 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0373 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.631 | 0.33 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0371 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.63 | 0.328 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0371 | 0.0001 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 1 | 0.63 | 0.328 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0375 | 0.0001 | 23 | 17 | 6 | 0.012 | 0.0005 | 0.001 | 1 | 0.631 | 0.33 |
| `2865189` | 2026-10-20 | 5/5 | 0.0402 | 0.0001 | 25 | 19 | 6 | 0.013 | 0.0005 | 0.001 | 2 | 0.649 | 0.345 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0398 | 0.0001 | 25 | 19 | 6 | 0.013 | 0.0005 | 0.001 | 2 | 0.65 | 0.346 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0416 | 0.0001 | 26 | 20 | 6 | 0.013 | 0.0005 | 0.001 | 2 | 0.653 | 0.349 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0445 | 0.0001 | 27 | 21 | 6 | 0.014 | 0.0005 | 0.001 | 2 | 0.681 | 0.375 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0453 | 0.0001 | 28 | 22 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.685 | 0.379 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0453 | 0.0001 | 28 | 22 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.684 | 0.379 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0453 | 0.0001 | 28 | 22 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.685 | 0.379 |
| `b706282` | 2026-11-02 | 5/5 | 0.0453 | 0.0001 | 28 | 22 | 6 | 0.014 | 0.0005 | 0.001 | 2 | 0.685 | 0.379 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0458 | 0.0001 | 28 | 22 | 6 | 0.016 | 0.0006 | 0.001 | 2 | 0.692 | 0.386 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0456 | 0.0001 | 28 | 22 | 6 | 0.012 | 0.0004 | 0.001 | 2 | 0.69 | 0.383 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0444 | 0.0001 | 28 | 22 | 6 | 0.012 | 0.0004 | 0.001 | 2 | 0.69 | 0.384 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0488 | 0.0001 | 28 | 22 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 2.52 | 2.22 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0495 | 0.0001 | 29 | 23 | 6 | 0.014 | 0.0005 | 0.001 | 2 | 2.53 | 2.22 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.047 | 0.0001 | 29 | 23 | 6 | 0.013 | 0.0004 | 0.001 | 2 | 0.694 | 0.388 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0476 | 0.0001 | 29 | 23 | 6 | 0.016 | 0.0006 | 0.001 | 2 | 0.695 | 0.388 |
| `725d165` | 2026-11-10 | 3/3 | 0.0476 | 0.0001 | 29 | 23 | 6 | 0.016 | 0.0006 | 0.001 | 2 | 0.695 | 0.388 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0478 | 0.0001 | 29 | 23 | 6 | 0.013 | 0.0004 | 0.001 | 2 | 0.697 | 0.391 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0482 | 0.0001 | 29 | 23 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.697 | 0.391 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0482 | 0.0001 | 29 | 23 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.697 | 0.39 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0467 | 0.0001 | 29 | 23 | 6 | 0.013 | 0.0004 | 0.001 | 2 | 0.697 | 0.391 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0474 | 0.0001 | 29 | 23 | 6 | 0.012 | 0.0004 | 0.001 | 2 | 0.698 | 0.392 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0474 | 0.0001 | 29 | 23 | 6 | 0.012 | 0.0004 | 0.001 | 2 | 0.698 | 0.392 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0472 | 0.0001 | 29 | 23 | 6 | 0.014 | 0.0005 | 0.001 | 2 | 0.697 | 0.392 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0472 | 0.0001 | 29 | 23 | 6 | 0.014 | 0.0005 | 0.001 | 2 | 0.698 | 0.391 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0508 | 0.0001 | 30 | 24 | 6 | 0.016 | 0.0005 | 0.001 | 2 | 0.796 | 0.416 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0507 | 0.0001 | 30 | 24 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.797 | 0.417 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0498 | 0.0001 | 29 | 23 | 6 | 0.015 | 0.0005 | 0.001 | 2 | 0.789 | 0.409 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.05 | 0.0001 | 30 | 24 | 6 | 0.017 | 0.0006 | 0.001 | 2 | 0.792 | 0.412 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0507 | 0.0001 | 31 | 25 | 6 | 0.016 | 0.0005 | 0.001 | 3 | 0.797 | 0.416 |
| `de79529` | 2026-12-20 | 3/3 | 0.05 | 0.0001 | 31 | 25 | 6 | 0.014 | 0.0005 | 0.001 | 3 | 0.797 | 0.417 |

### `test_ac3_003_normalizacion_correo_al_autenticar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Normalización del correo electrónico al autenticarse (asegurar que diferencias de mayúsculas o espacios accidentales en el correo no impidan el acceso legítimo) |
| Nota | Evalúa insensibilidad a mayúsculas/minúsculas (`get_by_natural_key`) y tolerancia a espacios accidentales antes o después del correo. La sesión de cada variante se lee en Ejecución porque se cierra antes de la siguiente; suma una lectura constante por variante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0422 | 0.0422 | 0.0477 | 0.0476 | 0.0477 | Mediana | 0.0513 | 100 |
| Verificación | 0.0011 | 0.0011 | 0.0011 | 0.00113 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 44 | 44 | 48 | 47.6 | 44 | Mín. especial | 48 | 100 |
| Lectura | 28 | 28 | 32 | 31.6 | 28 | Mín. especial | 32 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.003 | 0.003 | 0.009 | 0.00987 | 0.009 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000207 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.529 | 0.528 | 0.55 | 0.627 | 0.529 | Mín. especial | 2.37 | 100 |
| Mem. final | 0.204 | 0.203 | 0.223 | 0.3 | 0.204 | Mín. especial | 2.04 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0417 | 0.0005 | 39 | 25 | 14 | 0.005 | 0.0001 | 0.001 | 0 | 0.627 | 0.314 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0413 | 0.0004 | 39 | 25 | 14 | 0.007 | 0.0002 | 0.001 | 0 | 0.627 | 0.314 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0431 | 0.0005 | 39 | 25 | 14 | 0.016 | 0.0004 | 0.001 | 0 | 0.626 | 0.313 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0418 | 0.0005 | 39 | 25 | 14 | 0.007 | 0.0002 | 0.001 | 0 | 0.629 | 0.316 |
| `c439918` | 2026-10-04 | 0/2 | 0.0413 | 0.0005 | 39 | 25 | 14 | 0.009 | 0.0002 | 0.001 | 0 | 0.629 | 0.316 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0411 | 0.0005 | 39 | 25 | 14 | 0.008 | 0.0002 | 0.001 | 0 | 0.629 | 0.316 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0418 | 0.0004 | 39 | 25 | 14 | 0.011 | 0.0003 | 0.001 | 0 | 0.629 | 0.317 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0405 | 0.0005 | 39 | 25 | 14 | 0.008 | 0.0002 | 0.001 | 0 | 0.631 | 0.318 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0473 | 0.0011 | 48 | 32 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.547 | 0.22 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0478 | 0.0011 | 48 | 32 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.549 | 0.222 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.548 | 0.221 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0489 | 0.0011 | 48 | 32 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.551 | 0.223 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0486 | 0.0012 | 48 | 32 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.552 | 0.223 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0486 | 0.0012 | 48 | 32 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.551 | 0.224 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0486 | 0.0012 | 48 | 32 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.551 | 0.224 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.551 | 0.223 |
| `528b490` | 2026-10-06 | 3/3 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.552 | 0.224 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.551 | 0.224 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.552 | 0.224 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0474 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.552 | 0.224 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0469 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.551 | 0.224 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0469 | 0.0011 | 48 | 32 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.55 | 0.223 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0477 | 0.0012 | 48 | 32 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.551 | 0.224 |
| `2865189` | 2026-10-20 | 5/5 | 0.0484 | 0.0011 | 48 | 32 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.552 | 0.225 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0483 | 0.0011 | 48 | 32 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.555 | 0.228 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.048 | 0.0012 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.554 | 0.227 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0483 | 0.0012 | 48 | 32 | 16 | 0.015 | 0.0003 | 0.001 | 0 | 0.555 | 0.228 |
| `29a9106` | 2026-11-02 | 5/5 | 0.048 | 0.0012 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.556 | 0.229 |
| `48375c8` | 2026-11-02 | 3/3 | 0.048 | 0.0012 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.555 | 0.227 |
| `b906a21` | 2026-11-02 | 3/3 | 0.048 | 0.0011 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.555 | 0.227 |
| `b706282` | 2026-11-02 | 5/5 | 0.0474 | 0.0012 | 48 | 32 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.557 | 0.229 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0474 | 0.0012 | 48 | 32 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.557 | 0.23 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0491 | 0.0012 | 48 | 32 | 16 | 0.016 | 0.0003 | 0.001 | 0 | 0.537 | 0.209 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0491 | 0.0011 | 48 | 32 | 16 | 0.015 | 0.0003 | 0.001 | 0 | 0.537 | 0.21 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0513 | 0.0011 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 2.37 | 2.04 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0504 | 0.0011 | 48 | 32 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 2.37 | 2.04 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0476 | 0.0011 | 48 | 32 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.539 | 0.212 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0476 | 0.0011 | 48 | 32 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.538 | 0.211 |
| `725d165` | 2026-11-10 | 3/3 | 0.0476 | 0.0011 | 48 | 32 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.536 | 0.209 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0476 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.541 | 0.215 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0479 | 0.0012 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.541 | 0.214 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0479 | 0.0012 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.542 | 0.215 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0481 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.542 | 0.216 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0481 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.541 | 0.215 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0481 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.542 | 0.216 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0477 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.541 | 0.214 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0477 | 0.0011 | 48 | 32 | 16 | 0.007 | 0.0001 | 0.001 | 0 | 0.542 | 0.216 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0485 | 0.0011 | 48 | 32 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.542 | 0.215 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0466 | 0.0011 | 48 | 32 | 16 | 0.006 | 0.0001 | 0.001 | 0 | 0.542 | 0.216 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0437 | 0.0011 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.529 | 0.204 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0437 | 0.0011 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.528 | 0.203 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0433 | 0.0011 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.529 | 0.204 |
| `de79529` | 2026-12-20 | 3/3 | 0.0422 | 0.0011 | 44 | 28 | 16 | 0.003 | 0.0001 | 0.001 | 0 | 0.529 | 0.204 |

### `test_ac3_004_redireccion_post_login_con_next_valido`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 73fdaab (2026-10-05 12:11:34) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Redirección post-login al destino original solicitado (comprobar que un usuario interceptado en una vista privada regresa automáticamente al recurso que intentaba abrir tras autenticarse) |
| Nota | Valida flujos como enlaces de correo de confirmación o acceso directo a vistas internas del solicitante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.015 | 0.015 | 0.0161 | 0.0161 | 0.0161 | Mediana | 0.0186 | 100 |
| Verificación | 0.0012 | 0.0012 | 0.0014 | 0.00137 | 0.0014 | Mediana | 0.0015 | 100 |
| Consultas DB | 6 | 6 | 7 | 6.9 | 6 | Mín. especial | 7 | 100 |
| Lectura | 3 | 3 | 4 | 3.9 | 3 | Mín. especial | 4 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.003 | 0.002 | 0.0035 | 0.00343 | 0.0035 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.00055 | 0.000502 | 0.00055 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.506 | 0.505 | 0.52 | 0.606 | 0.505 | Mín. especial | 2.34 | 100 |
| Mem. final | 0.199 | 0.198 | 0.21 | 0.296 | 0.198 | Mín. especial | 2.03 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0054 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.159 | 0.13 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0054 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.16 | 0.13 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0055 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.161 | 0.13 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0054 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.161 | 0.13 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.017 | 0.0004 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.564 | 0.24 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0175 | 0.0004 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.564 | 0.24 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0177 | 0.0005 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.565 | 0.24 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0167 | 0.0004 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.569 | 0.244 |
| `c439918` | 2026-10-04 | 0/2 | 0.0171 | 0.0005 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.569 | 0.244 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0172 | 0.0004 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.569 | 0.244 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0172 | 0.0004 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.569 | 0.244 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0178 | 0.0005 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.57 | 0.244 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0175 | 0.0005 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.57 | 0.245 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0157 | 0.0003 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.519 | 0.209 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0159 | 0.0003 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.519 | 0.208 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0161 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.52 | 0.21 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0163 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.52 | 0.21 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0163 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.52 | 0.21 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0163 | 0.0013 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.52 | 0.21 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0154 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.523 | 0.213 |
| `528b490` | 2026-10-06 | 3/3 | 0.0154 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.523 | 0.213 |
| `45106e9` | 2026-10-09 | 5/5 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.523 | 0.213 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.523 | 0.213 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.523 | 0.213 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.523 | 0.213 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.523 | 0.213 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0156 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.524 | 0.213 |
| `2865189` | 2026-10-20 | 5/5 | 0.0161 | 0.0014 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.524 | 0.214 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0164 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.527 | 0.217 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0161 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.527 | 0.217 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0161 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.527 | 0.217 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0156 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.527 | 0.218 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0163 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.528 | 0.218 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0163 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.528 | 0.218 |
| `b706282` | 2026-11-02 | 5/5 | 0.016 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.528 | 0.219 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0165 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.53 | 0.221 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0161 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.51 | 0.2 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0161 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.51 | 0.2 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0182 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 2.34 | 2.03 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0186 | 0.0013 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 2.34 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0164 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.512 | 0.202 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0162 | 0.0014 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.512 | 0.202 |
| `725d165` | 2026-11-10 | 3/3 | 0.0156 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.512 | 0.201 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0163 | 0.0013 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.516 | 0.206 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0164 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.516 | 0.206 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0164 | 0.0013 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.516 | 0.205 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0163 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.516 | 0.206 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0165 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.516 | 0.206 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0165 | 0.0014 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.516 | 0.205 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0155 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.516 | 0.206 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0155 | 0.0014 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.516 | 0.206 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0166 | 0.0013 | 7 | 4 | 3 | 0.005 | 0.0007 | 0.001 | 0 | 0.517 | 0.206 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0165 | 0.0014 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.517 | 0.206 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0154 | 0.0015 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.506 | 0.198 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0153 | 0.0013 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.505 | 0.198 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.015 | 0.0013 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.505 | 0.198 |
| `de79529` | 2026-12-20 | 3/3 | 0.015 | 0.0012 | 6 | 3 | 3 | 0.003 | 0.0005 | 0.001 | 0 | 0.506 | 0.199 |

### `test_ac3_005_proteccion_contra_redireccion_abierta`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Protección contra redirección abierta (evitar que el parámetro de retorno pueda explotarse para desviar a usuarios autenticados hacia sitios externos maliciosos) |
| Nota | Prueba de seguridad contra vulnerabilidad Open Redirect (CWE-601). Valores: `https://sitio-malicioso.example/phishing`, `http://evil.com`, `//evil.com/steal` y `javascript:alert(1)`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.04 | 0.04 | 0.0447 | 0.0446 | 0.0447 | Mediana | 0.0484 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 40 | 40 | 44 | 43.7 | 40 | Mín. especial | 44 | 100 |
| Lectura | 24 | 24 | 28 | 27.7 | 24 | Mín. especial | 28 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.004 | 0.004 | 0.008 | 0.00866 | 0.008 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000206 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.53 | 0.53 | 0.547 | 0.615 | 0.53 | Mín. especial | 2.37 | 100 |
| Mem. final | 0.204 | 0.204 | 0.219 | 0.287 | 0.204 | Mín. especial | 2.04 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00365 | 0.00235 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0452 | 0 | 44 | 28 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.545 | 0.217 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0452 | 0 | 44 | 28 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.545 | 0.217 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0452 | 0 | 44 | 28 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.544 | 0.216 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0454 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.547 | 0.219 |
| `c439918` | 2026-10-04 | 3/3 | 0.0449 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.547 | 0.219 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0449 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.546 | 0.218 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0447 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.547 | 0.219 |
| `23d383d` | 2026-10-04 | 5/5 | 0.045 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.548 | 0.22 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0446 | 0 | 44 | 28 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.548 | 0.22 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0441 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.547 | 0.219 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0455 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.549 | 0.22 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.046 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.55 | 0.222 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0444 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.549 | 0.221 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0444 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.55 | 0.222 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0444 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.55 | 0.222 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0445 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.551 | 0.223 |
| `528b490` | 2026-10-06 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.551 | 0.223 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.552 | 0.223 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.551 | 0.223 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.551 | 0.223 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.552 | 0.223 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0445 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.551 | 0.222 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0456 | 0 | 44 | 28 | 16 | 0.011 | 0.0003 | 0.001 | 0 | 0.55 | 0.222 |
| `2865189` | 2026-10-20 | 5/5 | 0.0447 | 0 | 44 | 28 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.553 | 0.225 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0454 | 0 | 44 | 28 | 16 | 0.011 | 0.0003 | 0.001 | 0 | 0.556 | 0.228 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0448 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.554 | 0.226 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0453 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.555 | 0.227 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0443 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.556 | 0.228 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0443 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.555 | 0.227 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0443 | 0 | 44 | 28 | 16 | 0.01 | 0.0002 | 0.001 | 0 | 0.555 | 0.227 |
| `b706282` | 2026-11-02 | 5/5 | 0.0452 | 0 | 44 | 28 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.557 | 0.23 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0452 | 0 | 44 | 28 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 0.557 | 0.229 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0444 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.537 | 0.208 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0444 | 0 | 44 | 28 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.537 | 0.209 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0479 | 0 | 44 | 28 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 2.37 | 2.04 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0484 | 0 | 44 | 28 | 16 | 0.012 | 0.0003 | 0.001 | 0 | 2.37 | 2.04 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0443 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.538 | 0.211 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0443 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.537 | 0.21 |
| `725d165` | 2026-11-10 | 3/3 | 0.0443 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.537 | 0.209 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0451 | 0 | 44 | 28 | 16 | 0.011 | 0.0003 | 0.001 | 0 | 0.542 | 0.215 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0449 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.542 | 0.214 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0447 | 0 | 44 | 28 | 16 | 0.008 | 0.0002 | 0.001 | 0 | 0.543 | 0.215 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0451 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.542 | 0.214 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0451 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.543 | 0.215 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0451 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.542 | 0.214 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0446 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.542 | 0.215 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0446 | 0 | 44 | 28 | 16 | 0.009 | 0.0002 | 0.001 | 0 | 0.542 | 0.214 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0465 | 0 | 44 | 28 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.541 | 0.214 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0448 | 0 | 44 | 28 | 16 | 0.007 | 0.0002 | 0.001 | 0 | 0.542 | 0.214 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.041 | 0 | 40 | 24 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.53 | 0.204 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.041 | 0 | 40 | 24 | 16 | 0.005 | 0.0001 | 0.001 | 0 | 0.53 | 0.204 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.04 | 0 | 40 | 24 | 16 | 0.004 | 0.0001 | 0.001 | 0 | 0.53 | 0.204 |
| `de79529` | 2026-12-20 | 3/3 | 0.04 | 0 | 40 | 24 | 16 | 0.004 | 0.0001 | 0.001 | 0 | 0.53 | 0.204 |

### `test_ac3_006_acceso_login_con_sesion_activa`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Acceso a la puerta de inicio de sesión con una sesión ya activa (verificar un comportamiento seguro y sin elevación de privilegios cuando ya existe una sesión abierta del mismo rol o de otro) |
| Nota | Considera la arquitectura de puertas separadas por rol definida en `src/oev/urls.py` y `docs/diagramas.md`. La regla de las puertas frente a los roles está escrita en US-08 AC5 (ADR-G-10): la raíz `/` y el panel de cada rol se prueban allí, y aquí solo la puerta del solicitante. La sesión del Usuario A se lee en Ejecución porque el escenario 2 la cierra; suma una lectura constante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0278 | 0.0278 | 0.0294 | 0.0298 | 0.0294 | Mediana | 0.0339 | 100 |
| Verificación | 0 | 0 | 0 | 5.7e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 26 | 26 | 26 | 26.5 | 26 | Mediana | 30 | 100 |
| Lectura | 15 | 15 | 15 | 15.5 | 15 | Mediana | 19 | 100 |
| Escritura | 11 | 11 | 11 | 11 | 11 | Mediana | 11 | 100 |
| T. DB total | 0.003 | 0.003 | 0.006 | 0.0064 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.00023 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.487 | 0.476 | 0.482 | 0.551 | 0.482 | Mediana | 2.32 | 100 |
| Mem. final | 0.23 | 0.216 | 0.224 | 0.295 | 0.224 | Mediana | 2.06 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00236 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00236 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00236 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00236 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0281 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.476 | 0.217 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0281 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.476 | 0.217 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0281 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.476 | 0.216 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0332 | 0 | 30 | 19 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.486 | 0.236 |
| `c439918` | 2026-10-04 | 3/3 | 0.0332 | 0 | 30 | 19 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.486 | 0.236 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0332 | 0 | 30 | 19 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.486 | 0.235 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0328 | 0 | 30 | 19 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.486 | 0.235 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0336 | 0 | 30 | 19 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.486 | 0.235 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0339 | 0 | 30 | 19 | 11 | 0.007 | 0.0002 | 0.001 | 0 | 0.486 | 0.236 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0291 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.477 | 0.218 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0287 | 0 | 26 | 15 | 11 | 0.007 | 0.0003 | 0.001 | 0 | 0.477 | 0.217 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0292 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.477 | 0.218 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.028 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.476 | 0.217 |
| `c199a04` | 2026-10-05 | 3/3 | 0.028 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.477 | 0.218 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.028 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.477 | 0.218 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.03 | 0 | 26 | 15 | 11 | 0.007 | 0.0003 | 0.001 | 0 | 0.48 | 0.223 |
| `528b490` | 2026-10-06 | 3/3 | 0.03 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.48 | 0.222 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0289 | 0.0001 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.48 | 0.223 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0287 | 0.0001 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.48 | 0.223 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0287 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.48 | 0.223 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0287 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.48 | 0.222 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0287 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0278 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `2865189` | 2026-10-20 | 5/5 | 0.029 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.029 | 0 | 26 | 15 | 11 | 0.007 | 0.0003 | 0.001 | 0 | 0.48 | 0.223 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0284 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0293 | 0 | 26 | 15 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.48 | 0.223 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0301 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0292 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0292 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.479 | 0.222 |
| `b706282` | 2026-11-02 | 5/5 | 0.0298 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.479 | 0.222 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0295 | 0 | 26 | 15 | 11 | 0.009 | 0.0003 | 0.001 | 0 | 0.481 | 0.225 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0306 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.482 | 0.224 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0306 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.482 | 0.224 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0329 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 2.32 | 2.06 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0319 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 2.32 | 2.06 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0289 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.483 | 0.225 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0304 | 0 | 26 | 15 | 11 | 0.007 | 0.0003 | 0.001 | 0 | 0.484 | 0.227 |
| `725d165` | 2026-11-10 | 3/3 | 0.0298 | 0 | 26 | 15 | 11 | 0.007 | 0.0003 | 0.001 | 0 | 0.483 | 0.226 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0301 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0294 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0294 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0292 | 0.0001 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0306 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.488 | 0.23 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0306 | 0 | 26 | 15 | 11 | 0.008 | 0.0003 | 0.001 | 0 | 0.487 | 0.23 |
| `69c938b` | 2026-12-15 | 5/5 | 0.03 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `eed76db` | 2026-12-15 | 3/3 | 0.03 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.488 | 0.23 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0297 | 0 | 26 | 15 | 11 | 0.004 | 0.0002 | 0.001 | 0 | 0.488 | 0.231 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0296 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.488 | 0.23 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.03 | 0 | 26 | 15 | 11 | 0.005 | 0.0002 | 0.001 | 0 | 0.488 | 0.23 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0304 | 0 | 26 | 15 | 11 | 0.006 | 0.0002 | 0.001 | 0 | 0.487 | 0.23 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0278 | 0 | 26 | 15 | 11 | 0.003 | 0.0001 | 0.001 | 0 | 0.488 | 0.231 |
| `de79529` | 2026-12-20 | 3/3 | 0.0278 | 0 | 26 | 15 | 11 | 0.003 | 0.0001 | 0.001 | 0 | 0.487 | 0.23 |

### `test_ac3_007_redireccion_coherente_multiples_roles`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC3: Inicio de sesión exitoso |
| Descripción del criterio | Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas. |
| Descripción del caso de prueba | Redirección coherente para usuarios con múltiples roles (asegurar que el panel de destino respeta la puerta de entrada utilizada y la jerarquía de roles al entrar por la raíz) |
| Nota | Fiscaliza la separación entre destino de puerta al autenticarse y prioridad de redirección desde la raíz `/`. La regla está escrita en US-08 AC5 (ADR-G-10). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0416 | 0.0416 | 0.0473 | 0.047 | 0.0473 | Mediana | 0.0499 | 100 |
| Verificación | 0 | 0 | 0 | 5.7e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 42 | 42 | 45 | 44.8 | 42 | Mín. especial | 45 | 100 |
| Lectura | 30 | 30 | 33 | 32.8 | 30 | Mín. especial | 33 | 100 |
| Escritura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| T. DB total | 0.008 | 0.008 | 0.014 | 0.0131 | 0.014 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0002 | 0.0002 | 0.0003 | 0.000298 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.527 | 0.526 | 0.546 | 0.612 | 0.527 | Mín. especial | 2.37 | 100 |
| Mem. final | 0.219 | 0.218 | 0.236 | 0.302 | 0.219 | Mín. especial | 2.06 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00234 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00234 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00234 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00234 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.046 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.543 | 0.232 |
| `56b1819` | 2026-10-02 | 3/3 | 0.046 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.543 | 0.232 |
| `aacc396` | 2026-10-02 | 3/3 | 0.046 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.543 | 0.233 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0463 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.546 | 0.235 |
| `c439918` | 2026-10-04 | 3/3 | 0.0463 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.546 | 0.235 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0463 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.546 | 0.236 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0464 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.546 | 0.236 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0466 | 0 | 45 | 33 | 12 | 0.011 | 0.0002 | 0.001 | 0 | 0.546 | 0.236 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0472 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.546 | 0.236 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0466 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.545 | 0.235 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0472 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.546 | 0.235 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0475 | 0 | 45 | 33 | 12 | 0.013 | 0.0003 | 0.001 | 0 | 0.547 | 0.237 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0465 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.547 | 0.237 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0465 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.548 | 0.238 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0465 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.548 | 0.238 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0478 | 0 | 45 | 33 | 12 | 0.017 | 0.0004 | 0.001 | 0 | 0.549 | 0.239 |
| `528b490` | 2026-10-06 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.017 | 0.0004 | 0.001 | 0 | 0.548 | 0.238 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.549 | 0.238 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.549 | 0.238 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.549 | 0.238 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.549 | 0.238 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0478 | 0 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.55 | 0.239 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0479 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.549 | 0.238 |
| `2865189` | 2026-10-20 | 5/5 | 0.0481 | 0 | 45 | 33 | 12 | 0.017 | 0.0004 | 0.001 | 0 | 0.549 | 0.238 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0466 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.554 | 0.243 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.046 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.553 | 0.243 |
| `da01bef` | 2026-11-02 | 5/5 | 0.047 | 0 | 45 | 33 | 12 | 0.013 | 0.0003 | 0.001 | 0 | 0.552 | 0.242 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0473 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.553 | 0.242 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0473 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.553 | 0.242 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0473 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.553 | 0.241 |
| `b706282` | 2026-11-02 | 5/5 | 0.0479 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.553 | 0.242 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0479 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.554 | 0.243 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0479 | 0.0001 | 45 | 33 | 12 | 0.016 | 0.0004 | 0.001 | 0 | 0.534 | 0.223 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0479 | 0.0001 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.534 | 0.224 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0499 | 0 | 45 | 33 | 12 | 0.01 | 0.0002 | 0.001 | 0 | 2.37 | 2.06 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0498 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 2.37 | 2.06 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0484 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.534 | 0.224 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0484 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.535 | 0.224 |
| `725d165` | 2026-11-10 | 3/3 | 0.0483 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.535 | 0.225 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0478 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.538 | 0.228 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0476 | 0 | 45 | 33 | 12 | 0.015 | 0.0003 | 0.001 | 0 | 0.538 | 0.228 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0476 | 0 | 45 | 33 | 12 | 0.014 | 0.0003 | 0.001 | 0 | 0.538 | 0.228 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0479 | 0 | 45 | 33 | 12 | 0.011 | 0.0002 | 0.001 | 0 | 0.539 | 0.229 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0479 | 0 | 45 | 33 | 12 | 0.009 | 0.0002 | 0.001 | 0 | 0.538 | 0.228 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0479 | 0 | 45 | 33 | 12 | 0.009 | 0.0002 | 0.001 | 0 | 0.539 | 0.229 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0465 | 0 | 45 | 33 | 12 | 0.01 | 0.0002 | 0.001 | 0 | 0.538 | 0.228 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0465 | 0 | 45 | 33 | 12 | 0.01 | 0.0002 | 0.001 | 0 | 0.538 | 0.228 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0462 | 0 | 45 | 33 | 12 | 0.009 | 0.0002 | 0.001 | 0 | 0.539 | 0.228 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0471 | 0 | 45 | 33 | 12 | 0.012 | 0.0003 | 0.001 | 0 | 0.538 | 0.229 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0451 | 0.0001 | 42 | 30 | 12 | 0.011 | 0.0003 | 0.001 | 0 | 0.527 | 0.219 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0451 | 0 | 42 | 30 | 12 | 0.011 | 0.0003 | 0.001 | 0 | 0.526 | 0.218 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0416 | 0 | 42 | 30 | 12 | 0.008 | 0.0002 | 0.001 | 0 | 0.527 | 0.219 |
| `de79529` | 2026-12-20 | 3/3 | 0.0416 | 0 | 42 | 30 | 12 | 0.008 | 0.0002 | 0.001 | 0 | 0.527 | 0.219 |

### `test_ac4_001_contrasena_incorrecta_correo_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Contraseña incorrecta con correo registrado (confirmar que ante una clave errónea se rechaza el acceso y se informa el fallo sin revelar cuál campo fue incorrecto) |
| Nota | Happy Path del escenario de error de autenticación (AC4). `MENSAJE_GENERICO` es un literal del módulo de pruebas, no una constante del código bajo prueba. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0101 | 0.0101 | 0.0104 | 0.0106 | 0.0104 | Mediana | 0.0132 | 100 |
| Verificación | 0.0032 | 0.0032 | 0.0035 | 0.00351 | 0.0035 | Mediana | 0.0037 | 100 |
| Consultas DB | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Lectura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.002 | 0.002 | 0.002 | 0.00231 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000462 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.177 | 0.17 | 0.171 | 0.254 | 0.171 | Mediana | 2.01 | 100 |
| Mem. final | 0.161 | 0.154 | 0.155 | 0.238 | 0.155 | Mediana | 1.99 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable en `main` (`d9c19fc`): cada intento fallido lee `Parametros` dos veces. Un ingreso fallido con una cuenta existente hace 7 consultas, y dos son el mismo `SELECT` de `Parametros`.<br>Causa: en `personas/views.py`, `_registrar_fallo` (línea 72) y `_con_error` (línea 55) llaman cada una a `Parametros.cargar()` en el mismo intento.<br>Corrección: cargar los parámetros una sola vez en `entrar` y pasárselos a las dos funciones.<br>Impacto: una consulta menos por intento fallido. No cambia el bloqueo, los mensajes ni la respuesta. |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00359 | 0.00229 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00359 | 0.00229 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00359 | 0.00229 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00359 | 0.00229 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0097 | 0.0006 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.167 | 0.152 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0099 | 0.0006 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.167 | 0.152 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0097 | 0.0007 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.166 | 0.152 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.01 | 0.0007 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.167 | 0.152 |
| `c439918` | 2026-10-04 | 0/2 | 0.0101 | 0.0006 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.167 | 0.152 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0099 | 0.0007 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.167 | 0.152 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0098 | 0.0006 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.166 | 0.152 |
| `23d383d` | 2026-10-04 | 0/5 | 0.01 | 0.0006 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.167 | 0.152 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0102 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0102 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0106 | 0.0034 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.17 | 0.154 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0105 | 0.0035 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.154 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0107 | 0.0037 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0104 | 0.0037 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0104 | 0.0037 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0106 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.154 |
| `528b490` | 2026-10-06 | 3/3 | 0.0106 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0103 | 0.0036 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.154 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0103 | 0.0035 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.155 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0103 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0102 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0102 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0104 | 0.0035 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.155 |
| `2865189` | 2026-10-20 | 5/5 | 0.0107 | 0.0037 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.155 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0104 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0106 | 0.0034 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.154 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0106 | 0.0034 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.17 | 0.154 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0106 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0106 | 0.0033 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.154 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0105 | 0.0033 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.154 |
| `b706282` | 2026-11-02 | 5/5 | 0.0102 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.17 | 0.154 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0102 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0111 | 0.0033 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0111 | 0.0033 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.171 | 0.155 |
| `561bba1` | 2026-11-09 | 5/5 | 0.013 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 2.01 | 1.99 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0132 | 0.0035 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 2 | 1.99 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0109 | 0.0036 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.172 | 0.156 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0109 | 0.0036 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.172 | 0.156 |
| `725d165` | 2026-11-10 | 3/3 | 0.0109 | 0.0034 | 5 | 4 | 1 | 0.003 | 0.0006 | 0.001 | 1 | 0.171 | 0.155 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0105 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0103 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.159 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0103 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0103 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.159 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0103 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0103 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.159 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0104 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0104 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0107 | 0.0036 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.176 | 0.16 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0104 | 0.0037 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.177 | 0.161 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0105 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.177 | 0.16 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0105 | 0.0035 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.177 | 0.16 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0101 | 0.0032 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.178 | 0.161 |
| `de79529` | 2026-12-20 | 3/3 | 0.0101 | 0.0032 | 5 | 4 | 1 | 0.002 | 0.0004 | 0.001 | 1 | 0.177 | 0.161 |

### `test_ac4_002_sensibilidad_mayusculas_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Sensibilidad a mayúsculas y minúsculas en la contraseña (garantizar que la validación de la clave distingue exactamente la capitalización sin filtrar pistas en el error) |
| Nota | Confirma que, a diferencia del correo electrónico, la contraseña es estrictamente sensible a mayúsculas y minúsculas. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0207 | 0.0197 | 0.0207 | 0.021 | 0.0207 | Mediana | 0.024 | 100 |
| Verificación | 0.0028 | 0.0025 | 0.0028 | 0.00278 | 0.0028 | Mediana | 0.003 | 100 |
| Consultas DB | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Lectura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.003 | 0.002 | 0.004 | 0.00387 | 0.004 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0003 | 0.000251 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.271 | 0.26 | 0.263 | 0.346 | 0.263 | Mediana | 2.1 | 100 |
| Mem. final | 0.246 | 0.236 | 0.239 | 0.322 | 0.239 | Mediana | 2.07 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00233 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00233 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00233 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00364 | 0.00233 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0185 | 0.0007 | 12 | 9 | 3 | 0.003 | 0.0003 | 0.001 | 0 | 0.254 | 0.231 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0191 | 0.0006 | 12 | 9 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.254 | 0.231 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0183 | 0.0007 | 12 | 9 | 3 | 0.001 | 0.0001 | 0.001 | 0 | 0.254 | 0.231 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0185 | 0.0007 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.255 | 0.232 |
| `c439918` | 2026-10-04 | 0/2 | 0.0188 | 0.0007 | 12 | 9 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.255 | 0.232 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0193 | 0.0007 | 12 | 9 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.255 | 0.232 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0187 | 0.0007 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.254 | 0.231 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0189 | 0.0007 | 12 | 9 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.254 | 0.231 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0208 | 0.0028 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.261 | 0.237 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0204 | 0.0025 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.26 | 0.236 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0204 | 0.0029 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.26 | 0.236 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0206 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.261 | 0.236 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0206 | 0.0027 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.262 | 0.238 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0206 | 0.0027 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.263 | 0.239 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0206 | 0.0027 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.263 | 0.239 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0208 | 0.0027 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `528b490` | 2026-10-06 | 3/3 | 0.0208 | 0.0027 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0202 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.264 | 0.239 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0202 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.262 | 0.238 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0202 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.262 | 0.238 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0202 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.238 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0202 | 0.0028 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.263 | 0.238 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0199 | 0.0027 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.263 | 0.239 |
| `2865189` | 2026-10-20 | 5/5 | 0.0207 | 0.0029 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0208 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.261 | 0.237 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0204 | 0.0028 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.261 | 0.237 |
| `da01bef` | 2026-11-02 | 5/5 | 0.021 | 0.0028 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.262 | 0.238 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0207 | 0.003 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.261 | 0.237 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0202 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.262 | 0.238 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0202 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.262 | 0.238 |
| `b706282` | 2026-11-02 | 5/5 | 0.0197 | 0.0027 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.262 | 0.238 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0197 | 0.0027 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.263 | 0.239 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.022 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.022 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `561bba1` | 2026-11-09 | 5/5 | 0.024 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 2.1 | 2.07 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0239 | 0.0029 | 15 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 3 | 2.1 | 2.07 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0216 | 0.0028 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.265 | 0.241 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0216 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.265 | 0.241 |
| `725d165` | 2026-11-10 | 3/3 | 0.0216 | 0.0028 | 15 | 12 | 3 | 0.004 | 0.0003 | 0.001 | 3 | 0.263 | 0.239 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0217 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.269 | 0.245 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0216 | 0.0028 | 15 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 3 | 0.268 | 0.245 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0216 | 0.0028 | 15 | 12 | 3 | 0.006 | 0.0004 | 0.001 | 3 | 0.268 | 0.244 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0205 | 0.0026 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.269 | 0.245 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0205 | 0.0026 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.269 | 0.245 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0205 | 0.0026 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.269 | 0.245 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0213 | 0.0027 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.268 | 0.244 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0213 | 0.0027 | 15 | 12 | 3 | 0.002 | 0.0001 | 0.001 | 3 | 0.27 | 0.246 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0217 | 0.0027 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.268 | 0.245 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0214 | 0.0026 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.27 | 0.246 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0223 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.269 | 0.245 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0223 | 0.0029 | 15 | 12 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.27 | 0.246 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0207 | 0.0028 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.27 | 0.246 |
| `de79529` | 2026-12-20 | 3/3 | 0.0207 | 0.0028 | 15 | 12 | 3 | 0.003 | 0.0002 | 0.001 | 3 | 0.271 | 0.246 |

### `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Correo no registrado y combinación de credenciales incorrectas (verificar que el sistema rechaza cuentas inexistentes con el mismo aviso genérico que ante una clave errónea) |
| Nota | Complementa la cobertura de entradas no registradas antes de la comparación de enumeración de usuarios. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0127 | 0.0127 | 0.0131 | 0.0132 | 0.0131 | Mediana | 0.0156 | 100 |
| Verificación | 0.0035 | 0.0034 | 0.0036 | 0.00359 | 0.0036 | Mediana | 0.0038 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.003 | 0.001 | 0.002 | 0.00184 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0003 | 0.000302 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.216 | 0.208 | 0.21 | 0.292 | 0.21 | Mediana | 2.04 | 100 |
| Mem. final | 0.196 | 0.188 | 0.19 | 0.273 | 0.19 | Mediana | 2.02 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0116 | 0.0007 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.201 | 0.185 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0121 | 0.0007 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.201 | 0.185 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0118 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.201 | 0.185 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0116 | 0.0007 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.202 | 0.185 |
| `c439918` | 2026-10-04 | 0/2 | 0.0118 | 0.0006 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.202 | 0.185 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0118 | 0.0007 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.201 | 0.185 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0116 | 0.0007 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.201 | 0.185 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0119 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.202 | 0.185 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0131 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.208 | 0.189 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0131 | 0.0035 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.208 | 0.188 |
| `124ae67` | 2026-10-05 | 5/5 | 0.013 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.208 | 0.188 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0131 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.208 | 0.189 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.209 | 0.189 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.209 | 0.19 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.209 | 0.19 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0134 | 0.0035 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.209 | 0.19 |
| `528b490` | 2026-10-06 | 3/3 | 0.0134 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.21 | 0.19 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0131 | 0.0034 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.21 | 0.19 |
| `2865189` | 2026-10-20 | 5/5 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.21 | 0.19 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.013 | 0.0034 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.189 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.013 | 0.0036 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.208 | 0.189 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0132 | 0.0036 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.209 | 0.19 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.189 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0132 | 0.0037 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0132 | 0.0037 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.19 |
| `b706282` | 2026-11-02 | 5/5 | 0.013 | 0.0034 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.209 | 0.189 |
| `e61af05` | 2026-11-03 | 3/3 | 0.013 | 0.0034 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.21 | 0.191 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.013 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.208 | 0.189 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.013 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.209 | 0.189 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0152 | 0.0037 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 2.04 | 2.02 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0156 | 0.0035 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 2.04 | 2.02 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.211 | 0.191 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.21 | 0.191 |
| `725d165` | 2026-11-10 | 3/3 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.21 | 0.19 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0132 | 0.0035 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.214 | 0.195 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.213 | 0.194 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0129 | 0.0038 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.213 | 0.194 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.214 | 0.195 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.214 | 0.194 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0131 | 0.0036 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.214 | 0.195 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0129 | 0.0035 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.213 | 0.194 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0129 | 0.0035 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.214 | 0.195 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0132 | 0.0036 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.214 | 0.195 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0132 | 0.0038 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.215 | 0.195 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.013 | 0.0037 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.215 | 0.195 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.013 | 0.0037 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.215 | 0.195 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0127 | 0.0035 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.216 | 0.196 |
| `de79529` | 2026-12-20 | 3/3 | 0.0127 | 0.0035 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.216 | 0.196 |

### `test_ac4_004_prevencion_enumeracion_usuarios`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Prevención de enumeración de usuarios (asegurar que las respuestas entre cuentas existentes e inexistentes sean indistinguibles para impedir descubrir correos registrados) |
| Nota | Fiscaliza la defensa anti-enumeración (CWE-204) a nivel de código de estado, mensaje y estructura DOM. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0144 | 0.0142 | 0.0147 | 0.0148 | 0.0147 | Mediana | 0.0173 | 100 |
| Verificación | 0.0004 | 0.0003 | 0.0004 | 0.00036 | 0.0004 | Mediana | 0.0004 | 100 |
| Consultas DB | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00282 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000382 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.228 | 0.218 | 0.22 | 0.303 | 0.22 | Mediana | 2.05 | 100 |
| Mem. final | 0.204 | 0.195 | 0.197 | 0.28 | 0.197 | Mediana | 2.03 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00371 | 0.00241 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00371 | 0.00241 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00371 | 0.00241 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00371 | 0.00241 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0133 | 0.0008 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.212 | 0.191 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0133 | 0.0008 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.212 | 0.191 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0134 | 0.0009 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.212 | 0.191 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0132 | 0.0008 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.212 | 0.192 |
| `c439918` | 2026-10-04 | 0/2 | 0.0132 | 0.0008 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.212 | 0.192 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0132 | 0.0008 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.213 | 0.192 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0134 | 0.0008 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.212 | 0.192 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0128 | 0.0008 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.212 | 0.192 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 1 | 0.218 | 0.195 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.218 | 0.195 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.218 | 0.195 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0142 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.219 | 0.195 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.219 | 0.195 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.22 | 0.197 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.22 | 0.197 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.015 | 0.0003 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.219 | 0.196 |
| `528b490` | 2026-10-06 | 3/3 | 0.015 | 0.0003 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.22 | 0.197 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0148 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0148 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0146 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0146 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.219 | 0.196 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0146 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.22 | 0.197 |
| `2865189` | 2026-10-20 | 5/5 | 0.015 | 0.0004 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.22 | 0.197 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0146 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.219 | 0.196 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.219 | 0.196 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0147 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.196 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.219 | 0.195 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0145 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.22 | 0.196 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0145 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.219 | 0.196 |
| `b706282` | 2026-11-02 | 5/5 | 0.0143 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0143 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0152 | 0.0003 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.219 | 0.196 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0152 | 0.0003 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 1 | 0.22 | 0.196 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0173 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 2.05 | 2.03 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0173 | 0.0003 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 2.05 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.015 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.221 | 0.198 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.015 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.222 | 0.198 |
| `725d165` | 2026-11-10 | 3/3 | 0.015 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.22 | 0.197 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.015 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.225 | 0.201 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.201 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.201 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.202 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.226 | 0.202 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0148 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.202 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.226 | 0.202 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0144 | 0.0003 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.202 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0147 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.202 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0147 | 0.0004 | 8 | 7 | 1 | 0.002 | 0.0003 | 0.001 | 1 | 0.225 | 0.202 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0147 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.226 | 0.202 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0147 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.226 | 0.202 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.228 | 0.204 |
| `de79529` | 2026-12-20 | 3/3 | 0.0144 | 0.0004 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 1 | 0.228 | 0.204 |

### `test_ac4_005_envio_campos_vacios_o_incompletos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Envío del formulario con campos vacíos o incompletos (garantizar que la validación en servidor rechaza entradas incompletas de forma segura si se eluden los controles del navegador) |
| Nota | Verifica que la validación del servidor no dependa exclusivamente del atributo HTML `required`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0182 | 0.0179 | 0.0183 | 0.0185 | 0.0183 | Mediana | 0.0213 | 100 |
| Verificación | 0.0027 | 0.0027 | 0.0029 | 0.00289 | 0.0029 | Mediana | 0.0031 | 100 |
| Consultas DB | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Lectura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.003 | 0.002 | 0.004 | 0.00369 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0004 | 0.000369 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.295 | 0.281 | 0.286 | 0.369 | 0.286 | Mediana | 2.12 | 98 |
| Mem. final | 0.274 | 0.261 | 0.265 | 0.348 | 0.265 | Mediana | 2.1 | 99 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00362 | 0.00232 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0156 | 0.0007 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.271 | 0.255 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0154 | 0.0007 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.271 | 0.255 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0156 | 0.0007 | 6 | 5 | 1 | 0.006 | 0.001 | 0.001 | 0 | 0.271 | 0.255 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0157 | 0.0007 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.271 | 0.255 |
| `c439918` | 2026-10-04 | 0/2 | 0.0158 | 0.0007 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.271 | 0.255 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0159 | 0.0006 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.27 | 0.255 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0156 | 0.0007 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.271 | 0.255 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0153 | 0.0007 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.271 | 0.255 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0179 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.282 | 0.262 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0182 | 0.0028 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.281 | 0.261 |
| `124ae67` | 2026-10-05 | 5/5 | 0.018 | 0.003 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.282 | 0.261 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0184 | 0.003 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.284 | 0.263 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0183 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.284 | 0.263 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0182 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.285 | 0.265 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0182 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.285 | 0.265 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0182 | 0.0028 | 10 | 9 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.285 | 0.264 |
| `528b490` | 2026-10-06 | 3/3 | 0.0182 | 0.0028 | 10 | 9 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.286 | 0.265 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.287 | 0.266 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.285 | 0.265 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.285 | 0.265 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.286 | 0.265 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.285 | 0.264 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0182 | 0.0028 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.286 | 0.265 |
| `2865189` | 2026-10-20 | 5/5 | 0.0185 | 0.003 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.286 | 0.265 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0181 | 0.0028 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.286 | 0.265 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0185 | 0.003 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.285 | 0.264 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0182 | 0.0029 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.285 | 0.264 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0182 | 0.003 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.285 | 0.265 |
| `48375c8` | 2026-11-02 | 5/5 | 0.018 | 0.0031 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.285 | 0.264 |
| `b906a21` | 2026-11-02 | 3/3 | 0.018 | 0.0031 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.285 | 0.265 |
| `b706282` | 2026-11-02 | 5/5 | 0.0186 | 0.0029 | 10 | 9 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.286 | 0.265 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0186 | 0.0028 | 10 | 9 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.286 | 0.265 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0188 | 0.003 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.286 | 0.265 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0188 | 0.003 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.286 | 0.265 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0211 | 0.0028 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 2.12 | 2.1 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0213 | 0.0028 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 2.12 | 2.1 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0189 | 0.003 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.287 | 0.266 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0189 | 0.003 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.287 | 0.266 |
| `725d165` | 2026-11-10 | 3/3 | 0.0189 | 0.003 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.286 | 0.265 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0184 | 0.003 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.271 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0184 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.27 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0184 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.27 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0188 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.27 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0188 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.292 | 0.272 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0188 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.27 |
| `69c938b` | 2026-12-15 | 5/5 | 0.018 | 0.003 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.291 | 0.271 |
| `eed76db` | 2026-12-15 | 3/3 | 0.018 | 0.0029 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 1 | 0.291 | 0.271 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0184 | 0.0029 | 10 | 9 | 1 | 0.002 | 0.0002 | 0.001 | 1 | 0.291 | 0.271 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0185 | 0.0029 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.293 | 0.272 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0192 | 0.0028 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.294 | 0.273 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0192 | 0.0028 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 1 | 0.293 | 0.272 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0182 | 0.0027 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.294 | 0.273 |
| `de79529` | 2026-12-20 | 3/3 | 0.0182 | 0.0027 | 10 | 9 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.295 | 0.274 |

### `test_ac4_006_envio_correo_formato_invalido`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Envío con correo electrónico de formato inválido (asegurar que correos mal formados son rechazados de manera controlada en servidor sin provocar fallos internos) |
| Nota | Valida el rechazo seguro en backend cuando se elude la validación `type="email"` del navegador. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0237 | 0.0234 | 0.0241 | 0.0241 | 0.0241 | Mediana | 0.0267 | 100 |
| Verificación | 0.003 | 0.0028 | 0.003 | 0.00304 | 0.003 | Mediana | 0.0033 | 100 |
| Consultas DB | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Lectura | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.003 | 0.001 | 0.004 | 0.00313 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0003 | 0.000222 | 0.0003 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.341 | 0.33 | 0.334 | 0.416 | 0.334 | Mediana | 2.17 | 100 |
| Mem. final | 0.318 | 0.307 | 0.311 | 0.393 | 0.311 | Mediana | 2.14 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00363 | 0.00232 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00363 | 0.00232 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00363 | 0.00232 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00363 | 0.00232 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0204 | 0.0007 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.32 | 0.3 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0209 | 0.0007 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.32 | 0.3 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0211 | 0.0007 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.321 | 0.3 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0208 | 0.0006 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.32 | 0.299 |
| `c439918` | 2026-10-04 | 0/2 | 0.0213 | 0.0007 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.32 | 0.299 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0212 | 0.0006 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.321 | 0.301 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0206 | 0.0006 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.32 | 0.299 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0209 | 0.0007 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.32 | 0.3 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0234 | 0.0029 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.33 | 0.307 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0244 | 0.003 | 15 | 15 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.33 | 0.307 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0235 | 0.0031 | 15 | 15 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.331 | 0.308 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.024 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.332 | 0.309 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.332 | 0.309 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.333 | 0.309 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.333 | 0.309 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.31 |
| `528b490` | 2026-10-06 | 3/3 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.335 | 0.312 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.335 | 0.312 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.334 | 0.31 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.334 | 0.311 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0241 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `2865189` | 2026-10-20 | 5/5 | 0.0248 | 0.0028 | 15 | 15 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.333 | 0.31 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0236 | 0.003 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.335 | 0.311 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0241 | 0.0033 | 15 | 15 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.333 | 0.31 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0235 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0244 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.335 | 0.312 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0246 | 0.003 | 15 | 15 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `b906a21` | 2026-11-02 | 3/3 | 0.024 | 0.003 | 15 | 15 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.332 | 0.309 |
| `b706282` | 2026-11-02 | 5/5 | 0.0239 | 0.0029 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.333 | 0.31 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0239 | 0.0029 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0243 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.33 | 0.307 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0243 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.331 | 0.308 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0267 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 2.17 | 2.14 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0263 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 2.17 | 2.14 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0241 | 0.0032 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.332 | 0.309 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0241 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.334 | 0.311 |
| `725d165` | 2026-11-10 | 3/3 | 0.0241 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.333 | 0.31 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0241 | 0.0029 | 15 | 15 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.338 | 0.315 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0243 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.337 | 0.314 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0243 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.337 | 0.314 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0241 | 0.0033 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.338 | 0.315 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0241 | 0.0033 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.337 | 0.314 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0241 | 0.0033 | 15 | 15 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.336 | 0.313 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0239 | 0.0031 | 15 | 15 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.336 | 0.313 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0239 | 0.0031 | 15 | 15 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.338 | 0.315 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0245 | 0.003 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.338 | 0.315 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0239 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.338 | 0.315 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0243 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.339 | 0.316 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0243 | 0.0031 | 15 | 15 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.339 | 0.315 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0237 | 0.0031 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.34 | 0.317 |
| `de79529` | 2026-12-20 | 3/3 | 0.0237 | 0.003 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.341 | 0.318 |

### `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Cuenta desactivada o sin rol Solicitante con credenciales correctas (impedir que la pantalla de ingreso revele si una cuenta está inactiva o qué roles posee) |
| Nota | Evita que la puerta `/solicitante/entrar/` actúe como oráculo de estado de cuenta o pertenencia de roles.<br><br>Ajuste de salud: Guardar una cuenta inactiva suma una lectura `SELECT … FOR UPDATE`; en `consultas_db` también los SAVEPOINT de `Usuario.save`, que el conftest ya no cuenta y desaparecen al volver a correr la historia. De la regla del último administrador de US-08 (`2aa7fc9`) vienen `consultas_db` +5, `consultas_lectura` +1, que no son de US-01. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0249 | 0.0248 | 0.0255 | 0.026 | 0.0255 | Mediana | 0.0297 | 100 |
| Verificación | 0.0044 | 0.0044 | 0.0046 | 0.00458 | 0.0046 | Mediana | 0.0049 | 100 |
| Consultas DB | 17 | 17 | 18 | 18.3 | 17 | Mín. especial | 19 | 100 |
| Lectura | 15 | 15 | 16 | 16.3 | 15 | Mín. especial | 17 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.007 | 0.004 | 0.007 | 0.0068 | 0.007 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000362 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.29 | 0.278 | 0.283 | 0.366 | 0.283 | Mediana | 2.12 | 100 |
| Mem. final | 0.265 | 0.253 | 0.257 | 0.341 | 0.257 | Mediana | 2.1 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0222 | 0.0028 | 14 | 12 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.271 | 0.247 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0231 | 0.0031 | 14 | 12 | 2 | 0.008 | 0.0006 | 0.001 | 0 | 0.271 | 0.247 |
| `aacc396` | 2026-10-02 | 0/2 | 0.023 | 0.0029 | 14 | 12 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.271 | 0.248 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0229 | 0.0027 | 14 | 12 | 2 | 0.003 | 0.0002 | 0.001 | 0 | 0.272 | 0.248 |
| `c439918` | 2026-10-04 | 0/2 | 0.0229 | 0.0029 | 14 | 12 | 2 | 0.008 | 0.0006 | 0.001 | 0 | 0.272 | 0.248 |
| `fb76168` | 2026-10-04 | 0/2 | 0.023 | 0.0029 | 14 | 12 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.272 | 0.248 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0225 | 0.0029 | 14 | 12 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.271 | 0.247 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0228 | 0.003 | 14 | 12 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.271 | 0.248 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0251 | 0.0044 | 18 | 16 | 2 | 0.004 | 0.0002 | 0.001 | 2 | 0.278 | 0.253 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0251 | 0.0045 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.279 | 0.254 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0255 | 0.0047 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.28 | 0.255 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0255 | 0.0046 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.279 | 0.254 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0253 | 0.0044 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0253 | 0.0044 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.28 | 0.255 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0253 | 0.0044 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.28 | 0.255 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.025 | 0.0044 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `528b490` | 2026-10-06 | 3/3 | 0.025 | 0.0044 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0252 | 0.0045 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0251 | 0.0045 | 18 | 16 | 2 | 0.004 | 0.0002 | 0.001 | 2 | 0.282 | 0.257 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0251 | 0.0045 | 18 | 16 | 2 | 0.004 | 0.0002 | 0.001 | 2 | 0.282 | 0.257 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0251 | 0.0044 | 18 | 16 | 2 | 0.004 | 0.0002 | 0.001 | 2 | 0.281 | 0.256 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0251 | 0.0044 | 18 | 16 | 2 | 0.004 | 0.0002 | 0.001 | 2 | 0.282 | 0.257 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0255 | 0.0045 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `2865189` | 2026-10-20 | 5/5 | 0.0255 | 0.0047 | 18 | 16 | 2 | 0.005 | 0.0003 | 0.001 | 2 | 0.282 | 0.256 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0252 | 0.0045 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0253 | 0.0045 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.282 | 0.257 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0256 | 0.0045 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.282 | 0.257 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0253 | 0.0047 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.282 | 0.257 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0248 | 0.0046 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.282 | 0.257 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0248 | 0.0046 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.281 | 0.256 |
| `b706282` | 2026-11-02 | 5/5 | 0.0254 | 0.0047 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.283 | 0.258 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0254 | 0.0047 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.283 | 0.257 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0274 | 0.0046 | 19 | 17 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.286 | 0.261 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0274 | 0.0046 | 19 | 17 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.286 | 0.262 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0297 | 0.0046 | 19 | 17 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 2.12 | 2.1 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0295 | 0.0045 | 19 | 17 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 2.12 | 2.1 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0276 | 0.0047 | 19 | 17 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 0.287 | 0.262 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0276 | 0.0047 | 19 | 17 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 0.288 | 0.263 |
| `725d165` | 2026-11-10 | 3/3 | 0.0272 | 0.0047 | 19 | 17 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 0.287 | 0.262 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0265 | 0.0046 | 19 | 17 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.29 | 0.266 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0272 | 0.0045 | 19 | 17 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.29 | 0.265 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0272 | 0.0045 | 19 | 17 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.291 | 0.266 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0261 | 0.0049 | 19 | 17 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.291 | 0.267 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0261 | 0.0049 | 19 | 17 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.291 | 0.266 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0261 | 0.0049 | 19 | 17 | 2 | 0.006 | 0.0003 | 0.001 | 2 | 0.292 | 0.267 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0266 | 0.0047 | 19 | 17 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.292 | 0.267 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0266 | 0.0047 | 19 | 17 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.292 | 0.268 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0272 | 0.0046 | 19 | 17 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.29 | 0.266 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0268 | 0.0047 | 19 | 17 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.291 | 0.266 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0257 | 0.0047 | 17 | 15 | 2 | 0.005 | 0.0003 | 0.001 | 2 | 0.29 | 0.265 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0257 | 0.0047 | 17 | 15 | 2 | 0.005 | 0.0003 | 0.001 | 2 | 0.289 | 0.264 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0249 | 0.0044 | 17 | 15 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.291 | 0.266 |
| `de79529` | 2026-12-20 | 3/3 | 0.0249 | 0.0044 | 17 | 15 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.29 | 0.265 |

### `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Robustez ante entradas maliciosas o caracteres especiales (proteger la autenticación y la vista frente a intentos básicos de inyección de código o consultas) |
| Nota | Evalúa sanitización/autoescape en plantillas Django y consultas parametrizadas del ORM frente a inyecciones básicas. Cargas: `' OR '1'='1`, `solicitante@uach.cl' --`, `admin@uach.cl'; DROP TABLE personas_usuario; --`, `<script>alert('xss')</script>@uach.cl` y `"><img src=x onerror=alert(1)>`. Las 5 cargas en la clave son 5 fallos seguidos sobre la cuenta existente y la dejan bloqueada; el caso no lo afirma porque el bloqueo es de AC5, y el mensaje esperado es el mismo con la cuenta bloqueada o sin bloquear. La parte de inyección SQL es un control de regresión: a través del ORM solo puede fallar si cambia el total de usuarios. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0481 | 0.0402 | 0.048 | 0.0477 | 0.048 | Mediana | 0.0538 | 100 |
| Verificación | 0.0034 | 0.0033 | 0.0036 | 0.00357 | 0.0036 | Mediana | 0.0038 | 100 |
| Consultas DB | 40 | 30 | 40 | 38.5 | 40 | Mediana | 40 | 100 |
| Lectura | 35 | 25 | 35 | 33.5 | 35 | Mediana | 35 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.003 | 0.003 | 0.009 | 0.00915 | 0.009 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000247 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 0 | 5 | 4.25 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.552 | 0.51 | 0.536 | 0.604 | 0.536 | Mediana | 2.37 | 94 |
| Mem. final | 0.529 | 0.487 | 0.511 | 0.581 | 0.511 | Mediana | 2.35 | 92 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.00239 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0403 | 0.0033 | 30 | 25 | 5 | 0.006 | 0.0002 | 0.001 | 0 | 0.51 | 0.487 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0403 | 0.0033 | 30 | 25 | 5 | 0.006 | 0.0002 | 0.001 | 0 | 0.51 | 0.487 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0403 | 0.0033 | 30 | 25 | 5 | 0.006 | 0.0002 | 0.001 | 0 | 0.511 | 0.489 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0412 | 0.0035 | 30 | 25 | 5 | 0.01 | 0.0003 | 0.001 | 0 | 0.511 | 0.489 |
| `c439918` | 2026-10-04 | 3/3 | 0.0412 | 0.0035 | 30 | 25 | 5 | 0.01 | 0.0003 | 0.001 | 0 | 0.511 | 0.489 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0412 | 0.0035 | 30 | 25 | 5 | 0.01 | 0.0003 | 0.001 | 0 | 0.511 | 0.489 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0409 | 0.0034 | 30 | 25 | 5 | 0.008 | 0.0003 | 0.001 | 0 | 0.511 | 0.489 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0402 | 0.0036 | 30 | 25 | 5 | 0.006 | 0.0002 | 0.001 | 0 | 0.512 | 0.489 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.047 | 0.0038 | 40 | 35 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.526 | 0.502 |
| `78208b6` | 2026-10-05 | 5/5 | 0.048 | 0.0035 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.527 | 0.502 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0461 | 0.0035 | 40 | 35 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.526 | 0.502 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0476 | 0.0034 | 40 | 35 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.531 | 0.507 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0477 | 0.0037 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.533 | 0.508 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0477 | 0.0035 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.534 | 0.509 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0477 | 0.0035 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.534 | 0.509 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0484 | 0.0035 | 40 | 35 | 5 | 0.012 | 0.0003 | 0.001 | 5 | 0.536 | 0.511 |
| `528b490` | 2026-10-06 | 3/3 | 0.0479 | 0.0035 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.535 | 0.511 |
| `45106e9` | 2026-10-09 | 5/5 | 0.048 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.535 | 0.51 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0478 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.536 | 0.511 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0478 | 0.0036 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.536 | 0.511 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0478 | 0.0036 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.535 | 0.51 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0476 | 0.0036 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.536 | 0.511 |
| `94b675a` | 2026-10-09 | 5/5 | 0.047 | 0.0037 | 40 | 35 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.535 | 0.51 |
| `2865189` | 2026-10-20 | 5/5 | 0.049 | 0.0037 | 40 | 35 | 5 | 0.014 | 0.0003 | 0.001 | 5 | 0.534 | 0.509 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0486 | 0.0033 | 40 | 35 | 5 | 0.011 | 0.0003 | 0.001 | 5 | 0.535 | 0.511 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0472 | 0.0038 | 40 | 35 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.531 | 0.507 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0475 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.535 | 0.51 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0479 | 0.0036 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.534 | 0.51 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0473 | 0.0035 | 40 | 35 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.535 | 0.51 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0473 | 0.0035 | 40 | 35 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.536 | 0.511 |
| `b706282` | 2026-11-02 | 5/5 | 0.048 | 0.0036 | 40 | 35 | 5 | 0.013 | 0.0003 | 0.001 | 5 | 0.538 | 0.514 |
| `e61af05` | 2026-11-03 | 3/3 | 0.048 | 0.0036 | 40 | 35 | 5 | 0.013 | 0.0003 | 0.001 | 5 | 0.538 | 0.513 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0505 | 0.0038 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.541 | 0.518 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0505 | 0.0038 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.541 | 0.518 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0538 | 0.0036 | 40 | 35 | 5 | 0.016 | 0.0004 | 0.001 | 5 | 2.37 | 2.35 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0517 | 0.0035 | 40 | 35 | 5 | 0.011 | 0.0003 | 0.001 | 5 | 2.37 | 2.35 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0509 | 0.0038 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.542 | 0.519 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0509 | 0.0038 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.543 | 0.52 |
| `725d165` | 2026-11-10 | 3/3 | 0.0501 | 0.0037 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.541 | 0.518 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0502 | 0.0037 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.548 | 0.525 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0505 | 0.0036 | 40 | 35 | 5 | 0.011 | 0.0003 | 0.001 | 5 | 0.549 | 0.526 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0501 | 0.0036 | 40 | 35 | 5 | 0.011 | 0.0003 | 0.001 | 5 | 0.548 | 0.525 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0491 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.548 | 0.525 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0491 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.548 | 0.525 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0491 | 0.0036 | 40 | 35 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.546 | 0.523 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0502 | 0.0036 | 40 | 35 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.548 | 0.525 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0502 | 0.0036 | 40 | 35 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.547 | 0.524 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0499 | 0.0034 | 40 | 35 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.549 | 0.526 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0498 | 0.0034 | 40 | 35 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.549 | 0.526 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0515 | 0.0037 | 40 | 35 | 5 | 0.015 | 0.0004 | 0.001 | 5 | 0.55 | 0.527 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0515 | 0.0037 | 40 | 35 | 5 | 0.015 | 0.0004 | 0.001 | 5 | 0.548 | 0.525 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0481 | 0.0034 | 40 | 35 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.553 | 0.53 |
| `de79529` | 2026-12-20 | 3/3 | 0.0481 | 0.0034 | 40 | 35 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.552 | 0.529 |

### `test_ac4_009_reintento_exitoso_tras_intento_fallido`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-009] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC4: Mensaje de error genérico |
| Descripción del criterio | Si el correo o la contraseña son incorrectos, el sistema debe mostrar un mensaje de error genérico. |
| Descripción del caso de prueba | Reintento exitoso tras un intento fallido (verificar que un error aislado no deja la cuenta ni el formulario en un estado inconsistente que impida el acceso posterior) |
| Nota | Verifica recuperación inmediata del flujo de inicio de sesión tras un error aislado. La sesión tras el error se lee en Ejecución porque el ingreso siguiente la crea; suma una lectura constante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0216 | 0.0216 | 0.0231 | 0.0232 | 0.0231 | Mediana | 0.0264 | 100 |
| Verificación | 0.0023 | 0.0023 | 0.0023 | 0.00234 | 0.0023 | Mediana | 0.0025 | 100 |
| Consultas DB | 17 | 17 | 18 | 17.9 | 17 | Mín. especial | 18 | 100 |
| Lectura | 10 | 10 | 11 | 10.9 | 10 | Mín. especial | 11 | 100 |
| Escritura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| T. DB total | 0.005 | 0.003 | 0.005 | 0.00467 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0003 | 0.000262 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.521 | 0.515 | 0.517 | 0.6 | 0.517 | Mediana | 2.35 | 100 |
| Mem. final | 0.206 | 0.199 | 0.201 | 0.284 | 0.201 | Mediana | 2.04 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0217 | 0.0007 | 17 | 10 | 7 | 0.004 | 0.0002 | 0.001 | 0 | 0.514 | 0.198 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0229 | 0.0007 | 17 | 10 | 7 | 0.008 | 0.0005 | 0.001 | 0 | 0.514 | 0.198 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0224 | 0.0007 | 17 | 10 | 7 | 0.006 | 0.0004 | 0.001 | 0 | 0.514 | 0.197 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0221 | 0.0007 | 17 | 10 | 7 | 0.005 | 0.0003 | 0.001 | 0 | 0.514 | 0.198 |
| `c439918` | 2026-10-04 | 0/2 | 0.0219 | 0.0007 | 17 | 10 | 7 | 0.006 | 0.0004 | 0.001 | 0 | 0.514 | 0.198 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0222 | 0.0007 | 17 | 10 | 7 | 0.003 | 0.0002 | 0.001 | 0 | 0.514 | 0.198 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0221 | 0.0007 | 17 | 10 | 7 | 0.004 | 0.0002 | 0.001 | 0 | 0.514 | 0.197 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0219 | 0.0007 | 17 | 10 | 7 | 0.004 | 0.0002 | 0.001 | 0 | 0.514 | 0.198 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0228 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.516 | 0.199 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0225 | 0.0023 | 18 | 11 | 7 | 0.003 | 0.0002 | 0.001 | 1 | 0.515 | 0.199 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0228 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.516 | 0.2 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0226 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.516 | 0.2 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0229 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.516 | 0.2 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0229 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0229 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0231 | 0.0024 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `528b490` | 2026-10-06 | 3/3 | 0.0231 | 0.0024 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0229 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.517 | 0.201 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0229 | 0.0024 | 18 | 11 | 7 | 0.003 | 0.0002 | 0.001 | 1 | 0.517 | 0.201 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0229 | 0.0024 | 18 | 11 | 7 | 0.003 | 0.0002 | 0.001 | 1 | 0.517 | 0.201 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0225 | 0.0023 | 18 | 11 | 7 | 0.003 | 0.0002 | 0.001 | 1 | 0.517 | 0.201 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0225 | 0.0023 | 18 | 11 | 7 | 0.003 | 0.0002 | 0.001 | 1 | 0.516 | 0.2 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0231 | 0.0024 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `2865189` | 2026-10-20 | 5/5 | 0.0236 | 0.0023 | 18 | 11 | 7 | 0.007 | 0.0004 | 0.001 | 1 | 0.517 | 0.2 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.023 | 0.0024 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.2 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0231 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0228 | 0.0024 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0227 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.516 | 0.2 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0223 | 0.0024 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.516 | 0.2 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0223 | 0.0024 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.516 | 0.2 |
| `b706282` | 2026-11-02 | 5/5 | 0.0235 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0233 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.517 | 0.201 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0238 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.518 | 0.202 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0238 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.518 | 0.202 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0264 | 0.0023 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 2.35 | 2.04 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0261 | 0.0023 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 2.35 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0236 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.518 | 0.203 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0236 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.519 | 0.203 |
| `725d165` | 2026-11-10 | 3/3 | 0.0236 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.517 | 0.201 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.023 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.522 | 0.206 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0233 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.522 | 0.206 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0233 | 0.0024 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.523 | 0.206 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0235 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.523 | 0.206 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0235 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.523 | 0.206 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0235 | 0.0023 | 18 | 11 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.522 | 0.206 |
| `69c938b` | 2026-12-15 | 5/5 | 0.024 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.522 | 0.206 |
| `eed76db` | 2026-12-15 | 3/3 | 0.024 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.523 | 0.207 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0231 | 0.0023 | 18 | 11 | 7 | 0.006 | 0.0003 | 0.001 | 1 | 0.522 | 0.206 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0237 | 0.0023 | 18 | 11 | 7 | 0.004 | 0.0002 | 0.001 | 1 | 0.523 | 0.207 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0225 | 0.0025 | 17 | 10 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.519 | 0.205 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0225 | 0.0025 | 17 | 10 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.52 | 0.205 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0216 | 0.0023 | 17 | 10 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.521 | 0.207 |
| `de79529` | 2026-12-20 | 3/3 | 0.0216 | 0.0023 | 17 | 10 | 7 | 0.005 | 0.0003 | 0.001 | 1 | 0.521 | 0.206 |

### `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Bloqueo temporal tras 5 intentos fallidos consecutivos (confirmar el flujo principal de seguridad que activa la restricción al alcanzar el umbral de fallos seguidos) |
| Nota | Happy Path del criterio AC5: verifica activación exacta en el 5.º fallo consecutivo. El estado del usuario se lee en Ejecución, entre el 5.º fallo y el 6.º intento, para que lo afirmado sea el bloqueo y no lo que deje el intento siguiente; suma una lectura constante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0346 | 0.0336 | 0.035 | 0.0356 | 0.035 | Mediana | 0.0403 | 100 |
| Verificación | 0.0029 | 0.0029 | 0.0031 | 0.00313 | 0.0031 | Mediana | 0.0034 | 100 |
| Consultas DB | 28 | 28 | 29 | 28.9 | 28 | Mín. especial | 29 | 100 |
| Lectura | 23 | 23 | 24 | 23.9 | 23 | Mín. especial | 24 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.005 | 0.003 | 0.007 | 0.0072 | 0.007 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000247 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.408 | 0.386 | 0.398 | 0.481 | 0.398 | Mediana | 2.24 | 98 |
| Mem. final | 0.377 | 0.352 | 0.365 | 0.447 | 0.365 | Mediana | 2.2 | 96 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.03 | 0.0003 | 22 | 17 | 5 | 0.008 | 0.0004 | 0.001 | 0 | 0.373 | 0.341 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0307 | 0.0004 | 22 | 17 | 5 | 0.011 | 0.0005 | 0.001 | 0 | 0.373 | 0.341 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0293 | 0.0004 | 22 | 17 | 5 | 0.004 | 0.0002 | 0.001 | 0 | 0.374 | 0.341 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0294 | 0.0003 | 22 | 17 | 5 | 0.003 | 0.0001 | 0.001 | 0 | 0.375 | 0.343 |
| `c439918` | 2026-10-04 | 0/2 | 0.0293 | 0.0003 | 22 | 17 | 5 | 0.003 | 0.0001 | 0.001 | 0 | 0.375 | 0.343 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0301 | 0.0003 | 22 | 17 | 5 | 0.005 | 0.0002 | 0.001 | 0 | 0.375 | 0.342 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0293 | 0.0003 | 22 | 17 | 5 | 0.007 | 0.0003 | 0.001 | 0 | 0.377 | 0.344 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0294 | 0.0004 | 22 | 17 | 5 | 0.005 | 0.0002 | 0.001 | 0 | 0.377 | 0.344 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0344 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.389 | 0.354 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0342 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.389 | 0.354 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0336 | 0.0031 | 29 | 24 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.386 | 0.352 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0342 | 0.0031 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.391 | 0.357 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0356 | 0.0032 | 29 | 24 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.393 | 0.358 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0346 | 0.0032 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.391 | 0.357 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0346 | 0.0032 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.391 | 0.357 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.035 | 0.003 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.392 | 0.358 |
| `528b490` | 2026-10-06 | 3/3 | 0.0348 | 0.003 | 29 | 24 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.393 | 0.359 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0355 | 0.0034 | 29 | 24 | 5 | 0.011 | 0.0004 | 0.001 | 5 | 0.392 | 0.358 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0353 | 0.0034 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.392 | 0.358 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0343 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.392 | 0.358 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0343 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.393 | 0.359 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0343 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.393 | 0.359 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0348 | 0.003 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.394 | 0.359 |
| `2865189` | 2026-10-20 | 5/5 | 0.034 | 0.0031 | 29 | 24 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.395 | 0.361 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0343 | 0.0032 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.395 | 0.362 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0341 | 0.0031 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.396 | 0.361 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0346 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.395 | 0.36 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0342 | 0.0032 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.397 | 0.362 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0349 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.398 | 0.364 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0349 | 0.003 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.397 | 0.363 |
| `b706282` | 2026-11-02 | 5/5 | 0.0346 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.398 | 0.365 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0346 | 0.0031 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.4 | 0.366 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0379 | 0.0032 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.402 | 0.368 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0379 | 0.0031 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.403 | 0.369 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0403 | 0.0032 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 2.24 | 2.2 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0381 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 2.24 | 2.2 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0366 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.403 | 0.37 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0366 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.404 | 0.37 |
| `725d165` | 2026-11-10 | 3/3 | 0.0366 | 0.0031 | 29 | 24 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.403 | 0.369 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0362 | 0.0031 | 29 | 24 | 5 | 0.011 | 0.0004 | 0.001 | 5 | 0.408 | 0.374 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0375 | 0.0033 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.408 | 0.374 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0374 | 0.0032 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.409 | 0.375 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0366 | 0.0033 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.409 | 0.376 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0366 | 0.0033 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.408 | 0.374 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0366 | 0.0033 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.41 | 0.376 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0364 | 0.0032 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.411 | 0.377 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0364 | 0.0032 | 29 | 24 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.408 | 0.374 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0373 | 0.0033 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.409 | 0.375 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.037 | 0.0031 | 29 | 24 | 5 | 0.01 | 0.0003 | 0.001 | 5 | 0.41 | 0.376 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0365 | 0.0032 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.407 | 0.375 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0365 | 0.0032 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.407 | 0.376 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0346 | 0.0029 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.408 | 0.376 |
| `de79529` | 2026-12-20 | 3/3 | 0.0346 | 0.0029 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.408 | 0.377 |

### `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Valor límite inferior de intentos antes del bloqueo (verificar la frontera exacta asegurando que cuatro fallos seguidos aún permiten acceder al quinto intento válido) |
| Nota | Análisis de valor límite inferior (`intentos_maximos - 1 = 4`). El estado tras el 4.º fallo se lee en Ejecución porque el ingreso siguiente reinicia el contador; suma una lectura constante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0348 | 0.0305 | 0.0348 | 0.0346 | 0.0348 | Mediana | 0.0385 | 100 |
| Verificación | 0.002 | 0.002 | 0.0022 | 0.00218 | 0.0022 | Mediana | 0.0023 | 100 |
| Consultas DB | 28 | 25 | 29 | 28.3 | 28 | Mín. especial | 29 | 100 |
| Lectura | 20 | 17 | 21 | 20.3 | 20 | Mín. especial | 21 | 100 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.007 | 0.002 | 0.007 | 0.00715 | 0.007 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0003 | 0.0001 | 0.0002 | 0.000245 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 0 | 4 | 3.4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.652 | 0.623 | 0.64 | 0.71 | 0.64 | Mediana | 2.48 | 97 |
| Mem. final | 0.197 | 0.173 | 0.185 | 0.255 | 0.185 | Mediana | 2.02 | 93 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00373 | 0.00242 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00373 | 0.00242 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00373 | 0.00242 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00373 | 0.00242 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0309 | 0.0022 | 25 | 17 | 8 | 0.007 | 0.0003 | 0.001 | 0 | 0.623 | 0.173 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0309 | 0.0022 | 25 | 17 | 8 | 0.007 | 0.0003 | 0.001 | 0 | 0.623 | 0.173 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0309 | 0.0022 | 25 | 17 | 8 | 0.007 | 0.0003 | 0.001 | 0 | 0.624 | 0.175 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0313 | 0.0022 | 25 | 17 | 8 | 0.007 | 0.0003 | 0.001 | 0 | 0.627 | 0.176 |
| `c439918` | 2026-10-04 | 3/3 | 0.0305 | 0.0022 | 25 | 17 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.627 | 0.176 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0305 | 0.0022 | 25 | 17 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.626 | 0.175 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0319 | 0.0022 | 25 | 17 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.626 | 0.176 |
| `23d383d` | 2026-10-04 | 5/5 | 0.031 | 0.0022 | 25 | 17 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.627 | 0.177 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0348 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.634 | 0.182 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0335 | 0.0021 | 29 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 4 | 0.634 | 0.182 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0336 | 0.0022 | 29 | 21 | 8 | 0.004 | 0.0001 | 0.001 | 4 | 0.633 | 0.181 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0351 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.636 | 0.182 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0349 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.637 | 0.182 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0346 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.636 | 0.182 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0346 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.636 | 0.182 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0333 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.636 | 0.182 |
| `528b490` | 2026-10-06 | 3/3 | 0.0333 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.637 | 0.182 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0352 | 0.0022 | 29 | 21 | 8 | 0.009 | 0.0003 | 0.001 | 4 | 0.637 | 0.182 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0341 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.636 | 0.181 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0341 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.636 | 0.181 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0341 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.636 | 0.181 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0341 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.636 | 0.181 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0346 | 0.0022 | 29 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 4 | 0.636 | 0.181 |
| `2865189` | 2026-10-20 | 5/5 | 0.0335 | 0.0021 | 29 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 4 | 0.638 | 0.183 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.034 | 0.0023 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.64 | 0.185 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0348 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.64 | 0.185 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0344 | 0.0022 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.641 | 0.186 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0332 | 0.0022 | 29 | 21 | 8 | 0.002 | 0.0001 | 0.001 | 4 | 0.639 | 0.185 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0348 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.641 | 0.186 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0348 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.64 | 0.186 |
| `b706282` | 2026-11-02 | 5/5 | 0.0349 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.642 | 0.187 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0349 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.642 | 0.187 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0352 | 0.0023 | 29 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 4 | 0.645 | 0.19 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0352 | 0.0021 | 29 | 21 | 8 | 0.006 | 0.0002 | 0.001 | 4 | 0.646 | 0.191 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0385 | 0.0023 | 29 | 21 | 8 | 0.01 | 0.0003 | 0.001 | 4 | 2.48 | 2.02 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0384 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 2.48 | 2.02 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0366 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.647 | 0.193 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0366 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.648 | 0.193 |
| `725d165` | 2026-11-10 | 3/3 | 0.0366 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.646 | 0.191 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0354 | 0.0022 | 29 | 21 | 8 | 0.005 | 0.0002 | 0.001 | 4 | 0.651 | 0.195 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0364 | 0.0021 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.651 | 0.195 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0364 | 0.0021 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.651 | 0.195 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0372 | 0.0022 | 29 | 21 | 8 | 0.01 | 0.0003 | 0.001 | 4 | 0.652 | 0.195 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0372 | 0.0022 | 29 | 21 | 8 | 0.01 | 0.0003 | 0.001 | 4 | 0.652 | 0.196 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0372 | 0.0022 | 29 | 21 | 8 | 0.009 | 0.0003 | 0.001 | 4 | 0.653 | 0.196 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0361 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.653 | 0.196 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0353 | 0.0021 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.652 | 0.196 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0367 | 0.0023 | 29 | 21 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.651 | 0.195 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.036 | 0.0022 | 29 | 21 | 8 | 0.007 | 0.0002 | 0.001 | 4 | 0.652 | 0.195 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0361 | 0.0022 | 28 | 20 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.65 | 0.194 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0361 | 0.0022 | 28 | 20 | 8 | 0.008 | 0.0003 | 0.001 | 4 | 0.649 | 0.193 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0348 | 0.002 | 28 | 20 | 8 | 0.007 | 0.0003 | 0.001 | 4 | 0.652 | 0.196 |
| `de79529` | 2026-12-20 | 3/3 | 0.0348 | 0.002 | 28 | 20 | 8 | 0.007 | 0.0003 | 0.001 | 4 | 0.652 | 0.197 |

### `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Rechazo de credenciales correctas durante la vigencia del bloqueo (garantizar que el bloqueo impide efectivamente el ingreso mientras esté activo, incluso con la clave correcta) |
| Nota | Verifica la efectividad del bloqueo independientemente de cómo se haya activado. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0073 | 0.0073 | 0.0089 | 0.00889 | 0.0089 | Mediana | 0.0113 | 100 |
| Verificación | 0.0033 | 0.0033 | 0.0036 | 0.00361 | 0.0036 | Mediana | 0.0038 | 100 |
| Consultas DB | 2 | 2 | 3 | 2.91 | 2 | Mín. especial | 3 | 100 |
| Lectura | 2 | 2 | 3 | 2.91 | 2 | Mín. especial | 3 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.001 | 0.00144 | 0.001 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000493 | 0.0005 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.152 | 0.152 | 0.159 | 0.24 | 0.159 | Mediana | 1.99 | 100 |
| Mem. final | 0.134 | 0.133 | 0.137 | 0.219 | 0.137 | Mediana | 1.97 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0036 | 0.00229 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0036 | 0.00229 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0036 | 0.00229 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0036 | 0.00229 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0072 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0072 | 0.0008 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0071 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0071 | 0.0006 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `c439918` | 2026-10-04 | 0/2 | 0.0072 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0072 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.147 | 0.129 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0072 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.146 | 0.129 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0073 | 0.0007 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.147 | 0.129 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0089 | 0.0038 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.157 | 0.136 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0091 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.157 | 0.136 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0091 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.137 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.138 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.138 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `528b490` | 2026-10-06 | 3/3 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.136 |
| `45106e9` | 2026-10-09 | 5/5 | 0.009 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.009 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.009 | 0.0036 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0088 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0088 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `2865189` | 2026-10-20 | 5/5 | 0.009 | 0.0036 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.138 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.009 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.158 | 0.137 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `29a9106` | 2026-11-02 | 5/5 | 0.009 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.158 | 0.137 |
| `b706282` | 2026-11-02 | 5/5 | 0.0089 | 0.0038 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.137 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0089 | 0.0038 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0091 | 0.0037 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.159 | 0.137 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0091 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.159 | 0.137 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0113 | 0.0034 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 1.99 | 1.97 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0112 | 0.0037 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.99 | 1.97 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.16 | 0.138 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.16 | 0.138 |
| `725d165` | 2026-11-10 | 3/3 | 0.0089 | 0.0037 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.159 | 0.137 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0087 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.141 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0088 | 0.0034 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.141 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0088 | 0.0034 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0088 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0088 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.141 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0088 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0088 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.141 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0088 | 0.0035 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0089 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0088 | 0.0036 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.163 | 0.142 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0078 | 0.0036 | 2 | 2 | 0 | 0.001 | 0.0005 | 0.001 | 0 | 0.152 | 0.134 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0078 | 0.0036 | 2 | 2 | 0 | 0.001 | 0.0005 | 0.001 | 0 | 0.152 | 0.133 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0073 | 0.0034 | 2 | 2 | 0 | 0.001 | 0.0005 | 0.001 | 0 | 0.153 | 0.134 |
| `de79529` | 2026-12-20 | 3/3 | 0.0073 | 0.0033 | 2 | 2 | 0 | 0.001 | 0.0005 | 0.001 | 0 | 0.152 | 0.134 |

### `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Inmutabilidad del plazo ante intentos adicionales durante el bloqueo (prevenir ataques de denegación de servicio que busquen extender indefinidamente la sanción con nuevos fallos) |
| Nota | Previene ataques de denegación de servicio donde un tercero extiende indefinidamente el bloqueo de una cuenta enviando fallos continuos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0103 | 0.0103 | 0.0118 | 0.0117 | 0.0118 | Mediana | 0.0123 | 100 |
| Verificación | 0.0034 | 0.0034 | 0.0036 | 0.00366 | 0.0036 | Mediana | 0.004 | 100 |
| Consultas DB | 8 | 8 | 9 | 8.91 | 8 | Mín. especial | 9 | 100 |
| Lectura | 8 | 8 | 9 | 8.91 | 8 | Mín. especial | 9 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.002 | 0.00233 | 0.002 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000244 | 0.0002 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.137 | 0.136 | 0.138 | 0.138 | 0.138 | Mediana | 0.14 | 100 |
| Mem. final | 0.109 | 0.106 | 0.109 | 0.109 | 0.109 | Mediana | 0.11 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0072 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.099 | 0.0731 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0076 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.099 | 0.0731 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0073 | 0.0003 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0.0987 | 0.0727 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.007 | 0.0003 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.0986 | 0.0725 |
| `c439918` | 2026-10-04 | 0/2 | 0.0072 | 0.0004 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.0986 | 0.0725 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0072 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.0994 | 0.0734 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0071 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.0987 | 0.0729 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0073 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.0991 | 0.0731 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0111 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.136 | 0.106 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0117 | 0.0037 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.136 | 0.106 |
| `124ae67` | 2026-10-05 | 5/5 | 0.012 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.137 | 0.107 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0114 | 0.0038 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.138 | 0.107 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0121 | 0.0035 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.138 | 0.108 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0121 | 0.0035 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.138 | 0.108 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0118 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.012 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `528b490` | 2026-10-06 | 3/3 | 0.012 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.109 |
| `45106e9` | 2026-10-09 | 5/5 | 0.012 | 0.0036 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.139 | 0.109 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0117 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0117 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0117 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0117 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.108 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0114 | 0.0036 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.138 | 0.108 |
| `2865189` | 2026-10-20 | 5/5 | 0.0119 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0119 | 0.0038 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.137 | 0.107 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0116 | 0.0035 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.138 | 0.108 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0118 | 0.0037 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.138 | 0.108 |
| `29a9106` | 2026-11-02 | 5/5 | 0.012 | 0.004 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.138 | 0.108 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0117 | 0.0039 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.138 | 0.108 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0117 | 0.0038 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.139 | 0.109 |
| `b706282` | 2026-11-02 | 5/5 | 0.0117 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.109 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0117 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.108 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.012 | 0.0036 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.139 | 0.109 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.012 | 0.0036 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.138 | 0.109 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0123 | 0.0038 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.108 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0121 | 0.0038 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.139 | 0.109 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0121 | 0.0038 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.139 | 0.109 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0121 | 0.0038 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.139 | 0.109 |
| `725d165` | 2026-11-10 | 3/3 | 0.0121 | 0.0038 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.139 | 0.109 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0121 | 0.0038 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.14 | 0.11 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0119 | 0.0037 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.14 | 0.11 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0119 | 0.0037 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.14 | 0.11 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0118 | 0.0038 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.14 | 0.11 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0116 | 0.0036 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.14 | 0.11 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0116 | 0.0036 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.14 | 0.11 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0121 | 0.0036 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.14 | 0.11 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0121 | 0.0036 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.14 | 0.109 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0116 | 0.0037 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.139 | 0.11 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0115 | 0.0034 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.14 | 0.11 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0112 | 0.0036 | 8 | 8 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.136 | 0.109 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0112 | 0.0036 | 8 | 8 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.136 | 0.108 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0103 | 0.0034 | 8 | 8 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.137 | 0.109 |
| `de79529` | 2026-12-20 | 3/3 | 0.0103 | 0.0034 | 8 | 8 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.137 | 0.109 |

### `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Expiración del bloqueo temporal y rehabilitación del acceso (validar la frontera temporal asegurando que el acceso sigue restringido antes del vencimiento y se restablece al cumplirse) |
| Nota | Evalúa ambos extremos de la frontera temporal del bloqueo (`minutos_bloqueo - 1s` vs `minutos_bloqueo + 1s`). La sesión antes del vencimiento se lee en Ejecución porque el ingreso siguiente la crea; suma una lectura constante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0148 | 0.0148 | 0.0167 | 0.0166 | 0.0167 | Mediana | 0.0177 | 100 |
| Verificación | 0.0022 | 0.0022 | 0.0024 | 0.00238 | 0.0024 | Mediana | 0.0025 | 100 |
| Consultas DB | 14 | 14 | 16 | 15.8 | 14 | Mín. especial | 16 | 100 |
| Lectura | 8 | 8 | 10 | 9.82 | 8 | Mín. especial | 10 | 100 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.002 | 0.001 | 0.003 | 0.00316 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000213 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.39 | 0.39 | 0.394 | 0.394 | 0.394 | Mediana | 0.395 | 100 |
| Mem. final | 0.0785 | 0.0783 | 0.0813 | 0.0811 | 0.0813 | Mediana | 0.0826 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.015 | 0.0007 | 14 | 8 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.391 | 0.0773 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0154 | 0.0007 | 14 | 8 | 6 | 0.005 | 0.0004 | 0.001 | 0 | 0.391 | 0.0773 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0152 | 0.0006 | 14 | 8 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.391 | 0.0776 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0145 | 0.0007 | 14 | 8 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.39 | 0.077 |
| `c439918` | 2026-10-04 | 0/2 | 0.0156 | 0.0007 | 14 | 8 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.39 | 0.077 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0152 | 0.0007 | 14 | 8 | 6 | 0.005 | 0.0004 | 0.001 | 0 | 0.391 | 0.0775 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0149 | 0.0007 | 14 | 8 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.39 | 0.0773 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0153 | 0.0007 | 14 | 8 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.391 | 0.0773 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.016 | 0.0024 | 16 | 10 | 6 | 0.001 | 0.0001 | 0.001 | 0 | 0.394 | 0.0808 |
| `78208b6` | 2026-10-05 | 5/5 | 0.016 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.393 | 0.08 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0166 | 0.0024 | 16 | 10 | 6 | 0.005 | 0.0003 | 0.001 | 0 | 0.394 | 0.0809 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0169 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0811 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0164 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0164 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0164 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0162 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.082 |
| `528b490` | 2026-10-06 | 3/3 | 0.0162 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0819 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0164 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0819 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0164 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0818 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0164 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0818 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0164 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0819 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0164 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0817 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0166 | 0.0024 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.395 | 0.0815 |
| `2865189` | 2026-10-20 | 5/5 | 0.0168 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.082 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0168 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0815 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0163 | 0.0023 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.395 | 0.0816 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0168 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0168 | 0.0023 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.395 | 0.0814 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0166 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0166 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0814 |
| `b706282` | 2026-11-02 | 5/5 | 0.0169 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0822 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0169 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.395 | 0.0826 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0169 | 0.0025 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.394 | 0.0814 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0169 | 0.0024 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.393 | 0.0804 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0177 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0809 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0168 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0815 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0173 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0813 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0173 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0807 |
| `725d165` | 2026-11-10 | 3/3 | 0.0169 | 0.0024 | 16 | 10 | 6 | 0.002 | 0.0001 | 0.001 | 0 | 0.394 | 0.0811 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0163 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.081 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.017 | 0.0025 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.081 |
| `50acfac` | 2026-11-23 | 3/3 | 0.017 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.081 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0176 | 0.0023 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.394 | 0.0809 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0174 | 0.0023 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.394 | 0.0809 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0174 | 0.0023 | 16 | 10 | 6 | 0.004 | 0.0003 | 0.001 | 0 | 0.394 | 0.081 |
| `69c938b` | 2026-12-15 | 5/5 | 0.017 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.0809 |
| `eed76db` | 2026-12-15 | 3/3 | 0.017 | 0.0023 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.394 | 0.081 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0167 | 0.0024 | 16 | 10 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.393 | 0.0805 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0173 | 0.0025 | 16 | 10 | 6 | 0.005 | 0.0003 | 0.001 | 0 | 0.394 | 0.0812 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0159 | 0.0023 | 14 | 8 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.39 | 0.0786 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0158 | 0.0023 | 14 | 8 | 6 | 0.003 | 0.0002 | 0.001 | 0 | 0.39 | 0.0783 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0148 | 0.0022 | 14 | 8 | 6 | 0.002 | 0.0001 | 0.001 | 0 | 0.39 | 0.0784 |
| `de79529` | 2026-12-20 | 3/3 | 0.0148 | 0.0022 | 14 | 8 | 6 | 0.002 | 0.0001 | 0.001 | 0 | 0.39 | 0.0785 |

### `test_ac5_006_reinicio_contador_tras_login_exitoso`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Reinicio del contador de intentos fallidos tras un ingreso exitoso (confirmar que el umbral aplica estrictamente a fallos consecutivos y no a errores acumulados en el tiempo) |
| Nota | Fiscaliza estrictamente la palabra "consecutivos" del criterio AC5. Los tres estados intermedios del usuario se leen en Ejecución porque cada paso siguiente los cambia; suman tres lecturas constantes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.062 | 0.0568 | 0.0621 | 0.0628 | 0.0621 | Mediana | 0.0695 | 100 |
| Verificación | 0.001 | 0.001 | 0.0011 | 0.00109 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 56 | 51 | 58 | 56.8 | 56 | Mín. especial | 58 | 100 |
| Lectura | 40 | 35 | 42 | 40.8 | 40 | Mín. especial | 42 | 100 |
| Escritura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| T. DB total | 0.009 | 0.002 | 0.013 | 0.0125 | 0.013 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0002 | 0 | 0.0002 | 0.000217 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 7 | 0 | 7 | 5.94 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 0.83 | 0.792 | 0.815 | 0.884 | 0.815 | Mediana | 2.66 | 96 |
| Mem. final | 0.238 | 0.205 | 0.22 | 0.293 | 0.22 | Mediana | 2.07 | 82 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00237 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00237 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00237 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00367 | 0.00237 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0575 | 0.001 | 51 | 35 | 16 | 0.013 | 0.0003 | 0.001 | 0 | 0.792 | 0.205 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0575 | 0.001 | 51 | 35 | 16 | 0.012 | 0.0002 | 0.001 | 0 | 0.792 | 0.205 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0575 | 0.001 | 51 | 35 | 16 | 0.012 | 0.0002 | 0.001 | 0 | 0.793 | 0.206 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0573 | 0.0011 | 51 | 35 | 16 | 0.015 | 0.0003 | 0.001 | 0 | 0.795 | 0.208 |
| `c439918` | 2026-10-04 | 3/3 | 0.0573 | 0.0011 | 51 | 35 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.795 | 0.208 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0573 | 0.0011 | 51 | 35 | 16 | 0.011 | 0.0002 | 0.001 | 0 | 0.794 | 0.207 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0572 | 0.0011 | 51 | 35 | 16 | 0.014 | 0.0003 | 0.001 | 0 | 0.796 | 0.209 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0568 | 0.0011 | 51 | 35 | 16 | 0.012 | 0.0002 | 0.001 | 0 | 0.796 | 0.209 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0619 | 0.0011 | 58 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 7 | 0.805 | 0.217 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0617 | 0.001 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.803 | 0.215 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0616 | 0.0011 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.804 | 0.216 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.06 | 0.0011 | 58 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 7 | 0.809 | 0.217 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0622 | 0.0012 | 58 | 42 | 16 | 0.011 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0621 | 0.0011 | 58 | 42 | 16 | 0.011 | 0.0002 | 0.001 | 7 | 0.809 | 0.215 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0621 | 0.0011 | 58 | 42 | 16 | 0.011 | 0.0002 | 0.001 | 7 | 0.809 | 0.215 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0623 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `528b490` | 2026-10-06 | 3/3 | 0.0623 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0627 | 0.001 | 58 | 42 | 16 | 0.016 | 0.0003 | 0.001 | 7 | 0.812 | 0.218 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0617 | 0.001 | 58 | 42 | 16 | 0.015 | 0.0003 | 0.001 | 7 | 0.811 | 0.217 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0617 | 0.001 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0615 | 0.001 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0615 | 0.001 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.812 | 0.218 |
| `94b675a` | 2026-10-09 | 5/5 | 0.062 | 0.0012 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.811 | 0.217 |
| `2865189` | 2026-10-20 | 5/5 | 0.0629 | 0.0012 | 58 | 42 | 16 | 0.017 | 0.0003 | 0.001 | 7 | 0.813 | 0.219 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0598 | 0.0011 | 58 | 42 | 16 | 0.002 | 0 | 0.001 | 7 | 0.816 | 0.222 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0622 | 0.0011 | 58 | 42 | 16 | 0.015 | 0.0003 | 0.001 | 7 | 0.815 | 0.22 |
| `da01bef` | 2026-11-02 | 5/5 | 0.062 | 0.0011 | 58 | 42 | 16 | 0.017 | 0.0003 | 0.001 | 7 | 0.815 | 0.22 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0628 | 0.0012 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.815 | 0.221 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0601 | 0.0011 | 58 | 42 | 16 | 0.007 | 0.0001 | 0.001 | 7 | 0.814 | 0.22 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0601 | 0.0011 | 58 | 42 | 16 | 0.007 | 0.0001 | 0.001 | 7 | 0.814 | 0.22 |
| `b706282` | 2026-11-02 | 5/5 | 0.0617 | 0.0011 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.816 | 0.221 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0617 | 0.0011 | 58 | 42 | 16 | 0.012 | 0.0002 | 0.001 | 7 | 0.817 | 0.222 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0679 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.822 | 0.232 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0658 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 0.821 | 0.231 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0691 | 0.0011 | 58 | 42 | 16 | 0.017 | 0.0003 | 0.001 | 7 | 2.66 | 2.07 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0695 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 2.66 | 2.07 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0659 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.824 | 0.234 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0659 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.824 | 0.235 |
| `725d165` | 2026-11-10 | 3/3 | 0.0659 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.823 | 0.233 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0662 | 0.0011 | 58 | 42 | 16 | 0.015 | 0.0003 | 0.001 | 7 | 0.83 | 0.238 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0668 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.83 | 0.238 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0668 | 0.0011 | 58 | 42 | 16 | 0.014 | 0.0002 | 0.001 | 7 | 0.83 | 0.238 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0665 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 0.83 | 0.238 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0665 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 0.83 | 0.238 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0665 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 0.831 | 0.238 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0656 | 0.0011 | 58 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 7 | 0.831 | 0.239 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0656 | 0.0011 | 58 | 42 | 16 | 0.01 | 0.0002 | 0.001 | 7 | 0.831 | 0.239 |
| `7770bef` | 2026-12-15 | 5/5 | 0.067 | 0.0012 | 58 | 42 | 16 | 0.015 | 0.0003 | 0.001 | 7 | 0.83 | 0.237 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.066 | 0.0011 | 58 | 42 | 16 | 0.013 | 0.0002 | 0.001 | 7 | 0.829 | 0.237 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0649 | 0.0011 | 56 | 40 | 16 | 0.014 | 0.0003 | 0.001 | 7 | 0.827 | 0.235 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0649 | 0.0011 | 56 | 40 | 16 | 0.014 | 0.0003 | 0.001 | 7 | 0.826 | 0.234 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.062 | 0.001 | 56 | 40 | 16 | 0.009 | 0.0002 | 0.001 | 7 | 0.831 | 0.239 |
| `de79529` | 2026-12-20 | 3/3 | 0.062 | 0.001 | 56 | 40 | 16 | 0.009 | 0.0002 | 0.001 | 7 | 0.83 | 0.238 |

### `test_ac5_007_aislamiento_bloqueo_por_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Aislamiento del bloqueo por cuenta (asegurar que bloquear a un usuario no interfiere con el acceso legítimo de otras cuentas) |
| Nota | Asegura que el bloqueo se aplique a nivel de cuenta y no por sesión o cliente compartido. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0376 | 0.0336 | 0.0382 | 0.038 | 0.0382 | Mediana | 0.0426 | 100 |
| Verificación | 0.0028 | 0.0028 | 0.0029 | 0.00293 | 0.0029 | Mediana | 0.0032 | 100 |
| Consultas DB | 31 | 27 | 32 | 31.2 | 31 | Mín. especial | 32 | 100 |
| Lectura | 23 | 19 | 24 | 23.2 | 23 | Mín. especial | 24 | 100 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.005 | 0.004 | 0.007 | 0.0076 | 0.007 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.000249 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 0 | 5 | 4.25 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.677 | 0.656 | 0.669 | 0.738 | 0.669 | Mediana | 2.51 | 100 |
| Mem. final | 0.187 | 0.172 | 0.181 | 0.25 | 0.181 | Mediana | 2.02 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0037 | 0.0024 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0338 | 0.003 | 27 | 19 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.656 | 0.173 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0338 | 0.003 | 27 | 19 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.656 | 0.173 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0338 | 0.003 | 27 | 19 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.656 | 0.173 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0337 | 0.0029 | 27 | 19 | 8 | 0.005 | 0.0002 | 0.001 | 0 | 0.658 | 0.175 |
| `c439918` | 2026-10-04 | 3/3 | 0.0337 | 0.0029 | 27 | 19 | 8 | 0.005 | 0.0002 | 0.001 | 0 | 0.658 | 0.175 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0337 | 0.0029 | 27 | 19 | 8 | 0.005 | 0.0002 | 0.001 | 0 | 0.658 | 0.174 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0338 | 0.0029 | 27 | 19 | 8 | 0.008 | 0.0003 | 0.001 | 0 | 0.657 | 0.174 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0336 | 0.0029 | 27 | 19 | 8 | 0.006 | 0.0002 | 0.001 | 0 | 0.656 | 0.172 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0377 | 0.003 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.664 | 0.179 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0368 | 0.003 | 32 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 5 | 0.664 | 0.179 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0371 | 0.003 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.663 | 0.178 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0387 | 0.0029 | 32 | 24 | 8 | 0.009 | 0.0003 | 0.001 | 5 | 0.667 | 0.18 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0382 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.668 | 0.18 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0374 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.668 | 0.179 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0374 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.668 | 0.179 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0379 | 0.0029 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.669 | 0.181 |
| `528b490` | 2026-10-06 | 3/3 | 0.0379 | 0.0029 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.669 | 0.181 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0382 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.669 | 0.181 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0375 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.67 | 0.182 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0375 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.67 | 0.182 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0375 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.668 | 0.18 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0375 | 0.0029 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.668 | 0.18 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0386 | 0.003 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.668 | 0.179 |
| `2865189` | 2026-10-20 | 5/5 | 0.0372 | 0.0031 | 32 | 24 | 8 | 0.009 | 0.0003 | 0.001 | 5 | 0.668 | 0.18 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.038 | 0.003 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.667 | 0.179 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0372 | 0.003 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.668 | 0.18 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0375 | 0.003 | 32 | 24 | 8 | 0.007 | 0.0002 | 0.001 | 5 | 0.667 | 0.179 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0378 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.667 | 0.179 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0384 | 0.0028 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.668 | 0.18 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0384 | 0.0028 | 32 | 24 | 8 | 0.009 | 0.0003 | 0.001 | 5 | 0.667 | 0.178 |
| `b706282` | 2026-11-02 | 5/5 | 0.0382 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.669 | 0.18 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0382 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.669 | 0.181 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0404 | 0.003 | 32 | 24 | 8 | 0.012 | 0.0004 | 0.001 | 5 | 0.671 | 0.183 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0404 | 0.003 | 32 | 24 | 8 | 0.012 | 0.0004 | 0.001 | 5 | 0.671 | 0.182 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0426 | 0.0032 | 32 | 24 | 8 | 0.009 | 0.0003 | 0.001 | 5 | 2.51 | 2.02 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.042 | 0.003 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 2.5 | 2.02 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0409 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.671 | 0.182 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0409 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.672 | 0.184 |
| `725d165` | 2026-11-10 | 3/3 | 0.0409 | 0.0029 | 32 | 24 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.669 | 0.181 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0392 | 0.003 | 32 | 24 | 8 | 0.004 | 0.0001 | 0.001 | 5 | 0.677 | 0.187 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0396 | 0.0029 | 32 | 24 | 8 | 0.005 | 0.0002 | 0.001 | 5 | 0.676 | 0.185 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0396 | 0.0029 | 32 | 24 | 8 | 0.005 | 0.0002 | 0.001 | 5 | 0.677 | 0.186 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0395 | 0.003 | 32 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 5 | 0.678 | 0.187 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0395 | 0.003 | 32 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 5 | 0.676 | 0.186 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0395 | 0.003 | 32 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 5 | 0.676 | 0.186 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0395 | 0.0028 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.678 | 0.187 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0393 | 0.0028 | 32 | 24 | 8 | 0.006 | 0.0002 | 0.001 | 5 | 0.676 | 0.186 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0395 | 0.0028 | 32 | 24 | 8 | 0.008 | 0.0003 | 0.001 | 5 | 0.676 | 0.185 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0397 | 0.003 | 32 | 24 | 8 | 0.009 | 0.0003 | 0.001 | 5 | 0.676 | 0.186 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0405 | 0.0029 | 31 | 23 | 8 | 0.012 | 0.0004 | 0.001 | 5 | 0.674 | 0.184 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0405 | 0.0029 | 31 | 23 | 8 | 0.01 | 0.0003 | 0.001 | 5 | 0.674 | 0.184 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0376 | 0.0028 | 31 | 23 | 8 | 0.005 | 0.0002 | 0.001 | 5 | 0.678 | 0.188 |
| `de79529` | 2026-12-20 | 3/3 | 0.0376 | 0.0028 | 31 | 23 | 8 | 0.005 | 0.0002 | 0.001 | 5 | 0.677 | 0.187 |

### `test_ac5_008_persistencia_bloqueo_entre_sesiones`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Persistencia del bloqueo en servidor entre sesiones distintas (garantizar que la restricción no puede evadirse borrando cookies o cambiando de navegador) |
| Nota | Garantiza que borrar cookies o abrir una ventana de incógnito no permite evadir el bloqueo temporal. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0342 | 0.0326 | 0.0345 | 0.0349 | 0.0345 | Mediana | 0.0391 | 100 |
| Verificación | 0.0034 | 0.0034 | 0.0035 | 0.00352 | 0.0035 | Mediana | 0.0038 | 100 |
| Consultas DB | 27 | 27 | 28 | 27.9 | 27 | Mín. especial | 28 | 100 |
| Lectura | 22 | 22 | 23 | 22.9 | 22 | Mín. especial | 23 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.004 | 0.003 | 0.007 | 0.00644 | 0.007 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0003 | 0.000233 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.4 | 0.384 | 0.39 | 0.475 | 0.39 | Mediana | 2.23 | 98 |
| Mem. final | 0.192 | 0.178 | 0.181 | 0.266 | 0.181 | Mediana | 2.02 | 94 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00361 | 0.00231 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0288 | 0.0006 | 21 | 16 | 5 | 0.003 | 0.0001 | 0.001 | 0 | 0.373 | 0.168 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0302 | 0.0006 | 21 | 16 | 5 | 0.011 | 0.0005 | 0.001 | 0 | 0.373 | 0.168 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0292 | 0.0007 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 0 | 0.373 | 0.168 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0287 | 0.0006 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 0 | 0.374 | 0.169 |
| `c439918` | 2026-10-04 | 0/2 | 0.0296 | 0.0007 | 21 | 16 | 5 | 0.007 | 0.0003 | 0.001 | 0 | 0.374 | 0.169 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0302 | 0.0007 | 21 | 16 | 5 | 0.011 | 0.0005 | 0.001 | 0 | 0.373 | 0.169 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0287 | 0.0007 | 21 | 16 | 5 | 0.003 | 0.0001 | 0.001 | 0 | 0.374 | 0.17 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0287 | 0.0006 | 21 | 16 | 5 | 0.005 | 0.0002 | 0.001 | 0 | 0.374 | 0.17 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0339 | 0.0038 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.18 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0334 | 0.0034 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.385 | 0.18 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0335 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.384 | 0.178 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0348 | 0.0036 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.387 | 0.18 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0344 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.388 | 0.179 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0344 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.388 | 0.18 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0344 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.388 | 0.18 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0345 | 0.0035 | 28 | 23 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.39 | 0.181 |
| `528b490` | 2026-10-06 | 3/3 | 0.0345 | 0.0035 | 28 | 23 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.39 | 0.181 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0336 | 0.0037 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.389 | 0.18 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0333 | 0.0037 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.39 | 0.181 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0333 | 0.0036 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.39 | 0.181 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0333 | 0.0036 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.39 | 0.181 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0333 | 0.0036 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.391 | 0.182 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0336 | 0.0034 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.389 | 0.18 |
| `2865189` | 2026-10-20 | 5/5 | 0.034 | 0.0034 | 28 | 23 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.389 | 0.181 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0339 | 0.0037 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.388 | 0.179 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0337 | 0.0035 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.389 | 0.181 |
| `da01bef` | 2026-11-02 | 5/5 | 0.033 | 0.0035 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.388 | 0.18 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0326 | 0.0037 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.388 | 0.18 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0345 | 0.0036 | 28 | 23 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.389 | 0.18 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0345 | 0.0036 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.388 | 0.18 |
| `b706282` | 2026-11-02 | 5/5 | 0.033 | 0.0034 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.39 | 0.181 |
| `e61af05` | 2026-11-03 | 3/3 | 0.033 | 0.0034 | 28 | 23 | 5 | 0.005 | 0.0002 | 0.001 | 5 | 0.39 | 0.181 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0368 | 0.0037 | 28 | 23 | 5 | 0.009 | 0.0003 | 0.001 | 5 | 0.394 | 0.185 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0368 | 0.0037 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.394 | 0.185 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0373 | 0.0036 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 2.23 | 2.02 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0391 | 0.0037 | 28 | 23 | 5 | 0.01 | 0.0004 | 0.001 | 5 | 2.23 | 2.02 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0361 | 0.0034 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.392 | 0.183 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0361 | 0.0034 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.394 | 0.186 |
| `725d165` | 2026-11-10 | 3/3 | 0.0361 | 0.0034 | 28 | 23 | 5 | 0.008 | 0.0003 | 0.001 | 5 | 0.391 | 0.183 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0365 | 0.0035 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.403 | 0.192 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0359 | 0.0035 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.403 | 0.192 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0359 | 0.0035 | 28 | 23 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.402 | 0.192 |
| `63c714a` | 2026-12-10 | 5/5 | 0.036 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.403 | 0.192 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.036 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.402 | 0.191 |
| `287be7d` | 2026-12-10 | 3/3 | 0.036 | 0.0035 | 28 | 23 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.403 | 0.192 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0362 | 0.0034 | 28 | 23 | 5 | 0.01 | 0.0004 | 0.001 | 5 | 0.403 | 0.193 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0362 | 0.0034 | 28 | 23 | 5 | 0.01 | 0.0004 | 0.001 | 5 | 0.403 | 0.192 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0369 | 0.0035 | 28 | 23 | 5 | 0.006 | 0.0002 | 0.001 | 5 | 0.402 | 0.191 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0361 | 0.0034 | 28 | 23 | 5 | 0.003 | 0.0001 | 0.001 | 5 | 0.403 | 0.193 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0356 | 0.0035 | 27 | 22 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.401 | 0.192 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0356 | 0.0035 | 27 | 22 | 5 | 0.007 | 0.0003 | 0.001 | 5 | 0.399 | 0.191 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0342 | 0.0034 | 27 | 22 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.403 | 0.194 |
| `de79529` | 2026-12-20 | 3/3 | 0.0342 | 0.0034 | 27 | 22 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.4 | 0.192 |

### `test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0ee34aa (2026-12-20 02:52:23) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-009] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Prevención de evasión del bloqueo mediante variaciones del correo (evitar que diferencias de mayúsculas o espacios permitan eludir el conteo de fallos o el bloqueo vigente) |
| Nota | Caso crítico de fiscalización de seguridad. Variantes: `"solicitante@uach.cl"`, `"SOLICITANTE@UACH.CL"`, `"Solicitante@Uach.Cl"`, `"  solicitante@uach.cl  "` y `"  SOLICITANTE@uach.cl "`. El segundo usuario prueba el otro lado del mismo defecto: un bloqueo vigente, hecho con el correo exacto, no debe poder saltarse escribiendo el correo con un espacio. El estado del primer usuario se lee en Ejecución porque los ingresos siguientes lo cambian. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0426 | 0.0426 | 0.044 | 0.044 | 0.044 | Mediana | 0.0455 | 100 |
| Verificación | 0.0026 | 0.0026 | 0.00275 | 0.00275 | 0.00275 | Mediana | 0.0029 | 100 |
| Consultas DB | 34 | 34 | 34 | 34 | 34 | Mediana | 34 | 100 |
| Lectura | 29 | 29 | 29 | 29 | 29 | Mediana | 29 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.002 | 0.002 | 0.005 | 0.005 | 0.005 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.00015 | 0.00015 | 0.00015 | Mediana | 0.0002 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.494 | 0.492 | 0.493 | 0.493 | 0.493 | Mediana | 0.494 | 100 |
| Mem. final | 0.285 | 0.282 | 0.284 | 0.284 | 0.284 | Mediana | 0.285 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Crítica | Defecto real en `main` (`d9c19fc`): el bloqueo de AC5 se evita escribiendo el correo con espacios. Cinco fallos con `"  solicitante@uach.cl  "` dejan `intentos_fallidos` en 0, y una cuenta ya bloqueada entra con la clave correcta si el correo lleva un espacio delante (`204` con `HX-Redirect: /solicitar/`).<br>Causa: en `personas/views.py`, `entrar` busca la cuenta para contar el fallo y revisar el bloqueo con `email__iexact=request.POST.get("username", "")`, sin quitar los espacios, mientras la autenticación usa el correo limpio.<br>Corrección: buscar la cuenta con el mismo correo normalizado que usa la autenticación (quitar los espacios antes de `email__iexact`), para que el conteo de fallos y el bloqueo vean siempre la misma cuenta.<br>Impacto: hoy se pueden probar claves sin límite y saltar un bloqueo vigente, lo que anula AC5. La corrección no cambia el ingreso con el correo bien escrito. |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0521 | 0.0001 | 44 | 29 | 15 | 0.015 | 0.0003 | 0.001 | 0 | 0.758 | 0.264 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0528 | 0.0001 | 44 | 29 | 15 | 0.012 | 0.0003 | 0.001 | 0 | 0.758 | 0.264 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0525 | 0.0001 | 44 | 29 | 15 | 0.017 | 0.0004 | 0.001 | 0 | 0.757 | 0.263 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0512 | 0.0001 | 44 | 29 | 15 | 0.01 | 0.0002 | 0.001 | 0 | 0.758 | 0.264 |
| `c439918` | 2026-10-04 | 0/2 | 0.0535 | 0.0001 | 44 | 29 | 15 | 0.015 | 0.0003 | 0.001 | 0 | 0.758 | 0.264 |
| `fb76168` | 2026-10-04 | 0/2 | 0.054 | 0.0001 | 44 | 29 | 15 | 0.021 | 0.0005 | 0.001 | 0 | 0.759 | 0.264 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.052 | 0.0001 | 44 | 29 | 15 | 0.009 | 0.0002 | 0.001 | 0 | 0.761 | 0.267 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0522 | 0.0001 | 44 | 29 | 15 | 0.009 | 0.0002 | 0.001 | 0 | 0.76 | 0.266 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0569 | 0.0001 | 50 | 35 | 15 | 0.012 | 0.0002 | 0.001 | 3 | 0.751 | 0.252 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0557 | 0.0001 | 50 | 35 | 15 | 0.004 | 0.0001 | 0.001 | 3 | 0.752 | 0.253 |
| `124ae67` | 2026-10-05 | 0/5 | 0.057 | 0.0001 | 50 | 35 | 15 | 0.011 | 0.0002 | 0.001 | 3 | 0.752 | 0.253 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0575 | 0.0001 | 50 | 35 | 15 | 0.01 | 0.0002 | 0.001 | 3 | 0.756 | 0.254 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0572 | 0.0001 | 50 | 35 | 15 | 0.012 | 0.0002 | 0.001 | 3 | 0.757 | 0.254 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0603 | 0.0001 | 50 | 35 | 15 | 0.025 | 0.0005 | 0.001 | 3 | 0.758 | 0.255 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0574 | 0.0001 | 50 | 35 | 15 | 0.008 | 0.0002 | 0.001 | 3 | 0.758 | 0.255 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0568 | 0.0001 | 50 | 35 | 15 | 0.009 | 0.0002 | 0.001 | 3 | 0.759 | 0.256 |
| `528b490` | 2026-10-06 | 0/2 | 0.0582 | 0.0001 | 50 | 35 | 15 | 0.016 | 0.0003 | 0.001 | 3 | 0.757 | 0.254 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0566 | 0.0001 | 50 | 35 | 15 | 0.01 | 0.0002 | 0.001 | 3 | 0.758 | 0.255 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0574 | 0.0001 | 50 | 35 | 15 | 0.014 | 0.0003 | 0.001 | 3 | 0.758 | 0.255 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0601 | 0.0001 | 50 | 35 | 15 | 0.015 | 0.0003 | 0.001 | 3 | 0.758 | 0.255 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0576 | 0.0001 | 50 | 35 | 15 | 0.018 | 0.0004 | 0.001 | 3 | 0.758 | 0.255 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0585 | 0.0001 | 50 | 35 | 15 | 0.014 | 0.0003 | 0.001 | 3 | 0.759 | 0.256 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0572 | 0.0001 | 50 | 35 | 15 | 0.011 | 0.0002 | 0.001 | 3 | 0.759 | 0.255 |
| `2865189` | 2026-10-20 | 0/5 | 0.0584 | 0.0001 | 50 | 35 | 15 | 0.015 | 0.0003 | 0.001 | 3 | 0.761 | 0.258 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0579 | 0.0001 | 50 | 35 | 15 | 0.015 | 0.0003 | 0.001 | 3 | 0.762 | 0.259 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.057 | 0.0001 | 50 | 35 | 15 | 0.013 | 0.0003 | 0.001 | 3 | 0.761 | 0.259 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0566 | 0.0001 | 50 | 35 | 15 | 0.013 | 0.0003 | 0.001 | 3 | 0.761 | 0.258 |
| `29a9106` | 2026-11-02 | 0/5 | 0.055 | 0.0001 | 50 | 35 | 15 | 0.007 | 0.0001 | 0.001 | 3 | 0.762 | 0.259 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0559 | 0.0001 | 50 | 35 | 15 | 0.008 | 0.0002 | 0.001 | 3 | 0.763 | 0.26 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0575 | 0.0001 | 50 | 35 | 15 | 0.02 | 0.0004 | 0.001 | 3 | 0.761 | 0.258 |
| `b706282` | 2026-11-02 | 0/5 | 0.0574 | 0.0001 | 50 | 35 | 15 | 0.013 | 0.0003 | 0.001 | 3 | 0.764 | 0.26 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0561 | 0.0001 | 50 | 35 | 15 | 0.008 | 0.0002 | 0.001 | 3 | 0.763 | 0.259 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0611 | 0.0001 | 50 | 35 | 15 | 0.015 | 0.0003 | 0.001 | 3 | 0.769 | 0.266 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0602 | 0.0001 | 50 | 35 | 15 | 0.013 | 0.0003 | 0.001 | 3 | 0.769 | 0.266 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0643 | 0.0001 | 50 | 35 | 15 | 0.017 | 0.0003 | 0.001 | 3 | 2.6 | 2.1 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0631 | 0.0001 | 50 | 35 | 15 | 0.015 | 0.0003 | 0.001 | 3 | 2.6 | 2.1 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0615 | 0.0001 | 50 | 35 | 15 | 0.019 | 0.0004 | 0.001 | 3 | 0.77 | 0.268 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.06 | 0.0001 | 50 | 35 | 15 | 0.009 | 0.0002 | 0.001 | 3 | 0.768 | 0.266 |
| `725d165` | 2026-11-10 | 0/2 | 0.0611 | 0.0001 | 50 | 35 | 15 | 0.017 | 0.0003 | 0.001 | 3 | 0.77 | 0.268 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0587 | 0.0001 | 50 | 35 | 15 | 0.007 | 0.0001 | 0.001 | 3 | 0.78 | 0.276 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0563 | 0.0001 | 50 | 35 | 15 | 0.003 | 0.0001 | 0.001 | 3 | 0.78 | 0.275 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0608 | 0.0001 | 50 | 35 | 15 | 0.017 | 0.0003 | 0.001 | 3 | 0.78 | 0.276 |
| `63c714a` | 2026-12-10 | 0/5 | 0.06 | 0.0001 | 50 | 35 | 15 | 0.01 | 0.0002 | 0.001 | 3 | 0.78 | 0.276 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0595 | 0.0001 | 50 | 35 | 15 | 0.008 | 0.0002 | 0.001 | 3 | 0.779 | 0.275 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0585 | 0.0001 | 50 | 35 | 15 | 0.01 | 0.0002 | 0.001 | 3 | 0.78 | 0.276 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0595 | 0.0001 | 50 | 35 | 15 | 0.009 | 0.0002 | 0.001 | 3 | 0.78 | 0.275 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0603 | 0.0001 | 50 | 35 | 15 | 0.014 | 0.0003 | 0.001 | 3 | 0.781 | 0.276 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0595 | 0.0001 | 50 | 35 | 15 | 0.013 | 0.0003 | 0.001 | 3 | 0.779 | 0.275 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0595 | 0.0001 | 50 | 35 | 15 | 0.012 | 0.0002 | 0.001 | 3 | 0.78 | 0.276 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0455 | 0.0029 | 34 | 29 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.493 | 0.283 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0455 | 0.0029 | 34 | 29 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.492 | 0.282 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0426 | 0.0026 | 34 | 29 | 5 | 0.002 | 0.0001 | 0.001 | 5 | 0.494 | 0.285 |
| `de79529` | 2026-12-20 | 3/3 | 0.0426 | 0.0026 | 34 | 29 | 5 | 0.002 | 0.0001 | 0.001 | 5 | 0.494 | 0.285 |

### `test_ac5_010_no_filtracion_existencia_multiples_fallos`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-010] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | No filtración de existencia de cuentas ante múltiples intentos fallidos (mantener la protección contra enumeración incluso bajo intentos repetidos que superan el umbral de bloqueo) |
| Nota | Fiscaliza la coherencia entre AC4 (anti-enumeración) y AC5 (bloqueo temporal) bajo ataques de fuerza bruta repetidos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0559 | 0.053 | 0.0559 | 0.0558 | 0.0559 | Mediana | 0.0599 | 100 |
| Verificación | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | Mediana | 0.0006 | 100 |
| Consultas DB | 46 | 46 | 46 | 46 | 46 | Mediana | 46 | 100 |
| Lectura | 41 | 41 | 41 | 41 | 41 | Mediana | 41 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.008 | 0.004 | 0.01 | 0.0101 | 0.01 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0002 | 0.00022 | 0.0002 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.633 | 0.607 | 0.618 | 0.702 | 0.618 | Mediana | 2.45 | 95 |
| Mem. final | 0.608 | 0.582 | 0.594 | 0.677 | 0.594 | Mediana | 2.43 | 96 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00366 | 0.00235 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00366 | 0.00235 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00366 | 0.00235 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00366 | 0.00235 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0457 | 0.0004 | 33 | 28 | 5 | 0.009 | 0.0003 | 0.001 | 0 | 0.575 | 0.551 |
| `56b1819` | 2026-10-02 | 0/2 | 0.047 | 0.0003 | 33 | 28 | 5 | 0.012 | 0.0004 | 0.001 | 0 | 0.575 | 0.551 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0479 | 0.0004 | 33 | 28 | 5 | 0.019 | 0.0006 | 0.001 | 0 | 0.576 | 0.553 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0466 | 0.0004 | 33 | 28 | 5 | 0.012 | 0.0004 | 0.001 | 0 | 0.575 | 0.551 |
| `c439918` | 2026-10-04 | 0/2 | 0.0474 | 0.0004 | 33 | 28 | 5 | 0.014 | 0.0004 | 0.001 | 0 | 0.575 | 0.551 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0463 | 0.0004 | 33 | 28 | 5 | 0.011 | 0.0003 | 0.001 | 0 | 0.576 | 0.553 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.045 | 0.0003 | 33 | 28 | 5 | 0.006 | 0.0002 | 0.001 | 0 | 0.577 | 0.554 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0469 | 0.0003 | 33 | 28 | 5 | 0.01 | 0.0003 | 0.001 | 0 | 0.577 | 0.554 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0541 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.607 | 0.583 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0554 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.607 | 0.582 |
| `124ae67` | 2026-10-05 | 5/5 | 0.055 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.607 | 0.582 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.053 | 0.0006 | 46 | 41 | 5 | 0.004 | 0.0001 | 0.001 | 5 | 0.612 | 0.587 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0545 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.615 | 0.591 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0545 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.616 | 0.592 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0545 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.616 | 0.592 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0557 | 0.0006 | 46 | 41 | 5 | 0.017 | 0.0004 | 0.001 | 5 | 0.617 | 0.593 |
| `528b490` | 2026-10-06 | 3/3 | 0.0557 | 0.0006 | 46 | 41 | 5 | 0.017 | 0.0004 | 0.001 | 5 | 0.617 | 0.593 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0547 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.618 | 0.593 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0547 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.617 | 0.593 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0547 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.617 | 0.593 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0547 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.616 | 0.592 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0547 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.618 | 0.593 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0544 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.617 | 0.592 |
| `2865189` | 2026-10-20 | 5/5 | 0.056 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 0.618 | 0.594 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0538 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.614 | 0.589 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0563 | 0.0006 | 46 | 41 | 5 | 0.013 | 0.0003 | 0.001 | 5 | 0.615 | 0.591 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0541 | 0.0006 | 46 | 41 | 5 | 0.006 | 0.0001 | 0.001 | 5 | 0.614 | 0.59 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0555 | 0.0006 | 46 | 41 | 5 | 0.014 | 0.0003 | 0.001 | 5 | 0.614 | 0.59 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0555 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.616 | 0.591 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0545 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.616 | 0.592 |
| `b706282` | 2026-11-02 | 5/5 | 0.0535 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.618 | 0.594 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0535 | 0.0006 | 46 | 41 | 5 | 0.007 | 0.0002 | 0.001 | 5 | 0.617 | 0.593 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0579 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.621 | 0.597 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0579 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.62 | 0.596 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0599 | 0.0006 | 46 | 41 | 5 | 0.011 | 0.0002 | 0.001 | 5 | 2.45 | 2.43 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0598 | 0.0006 | 46 | 41 | 5 | 0.014 | 0.0003 | 0.001 | 5 | 2.45 | 2.43 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0567 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.62 | 0.596 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0567 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.619 | 0.595 |
| `725d165` | 2026-11-10 | 3/3 | 0.0567 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.621 | 0.597 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0569 | 0.0006 | 46 | 41 | 5 | 0.012 | 0.0003 | 0.001 | 5 | 0.629 | 0.605 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.627 | 0.603 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.629 | 0.604 |
| `63c714a` | 2026-12-10 | 5/5 | 0.057 | 0.0006 | 46 | 41 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.628 | 0.603 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.057 | 0.0006 | 46 | 41 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.627 | 0.603 |
| `287be7d` | 2026-12-10 | 3/3 | 0.057 | 0.0006 | 46 | 41 | 5 | 0.009 | 0.0002 | 0.001 | 5 | 0.629 | 0.605 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0564 | 0.0006 | 46 | 41 | 5 | 0.012 | 0.0003 | 0.001 | 5 | 0.628 | 0.604 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0564 | 0.0006 | 46 | 41 | 5 | 0.012 | 0.0003 | 0.001 | 5 | 0.628 | 0.604 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0587 | 0.0006 | 46 | 41 | 5 | 0.015 | 0.0003 | 0.001 | 5 | 0.629 | 0.604 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0578 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.63 | 0.606 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.631 | 0.606 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0562 | 0.0006 | 46 | 41 | 5 | 0.01 | 0.0002 | 0.001 | 5 | 0.631 | 0.606 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.056 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.634 | 0.609 |
| `de79529` | 2026-12-20 | 3/3 | 0.0559 | 0.0006 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 5 | 0.633 | 0.608 |

### `test_ac5_011_respeto_parametros_configurables_seguridad`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b7b9a84 (2026-10-04 20:08:26) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-011] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC5: Bloqueo temporal de la cuenta |
| Descripción del criterio | El sistema debe bloquear temporalmente la cuenta durante 15 minutos después de 5 intentos fallidos consecutivos por motivos de seguridad. Los 5 intentos y los 15 minutos son valores por defecto que el administrador puede cambiar en el panel de Reglas (US-04). |
| Descripción del caso de prueba | Respeto a parámetros configurables de seguridad (comprobar que la política de bloqueo responde dinámicamente a las reglas configuradas por administración y no a valores fijos) |
| Nota | Verifica la integración entre US-01 y US-04 (`configuracion.models.Parametros`) sin valores fijos en el código. El usuario tras el 3.º fallo y la sesión durante el bloqueo se leen en Ejecución porque el paso siguiente los cambia; suman lecturas constantes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0359 | 0.0359 | 0.0377 | 0.038 | 0.0377 | Mediana | 0.0426 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.000209 | 0.0002 | Mediana | 0.0003 | 100 |
| Consultas DB | 30 | 30 | 32 | 31.8 | 30 | Mín. especial | 32 | 100 |
| Lectura | 21 | 21 | 23 | 22.8 | 21 | Mín. especial | 23 | 100 |
| Escritura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| T. DB total | 0.005 | 0.003 | 0.008 | 0.00749 | 0.008 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0003 | 0.000249 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.655 | 0.638 | 0.647 | 0.729 | 0.647 | Mediana | 2.48 | 100 |
| Mem. final | 0.341 | 0.323 | 0.333 | 0.415 | 0.333 | Mediana | 2.17 | 99 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00372 | 0.00242 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0338 | 0.0007 | 27 | 18 | 9 | 0.009 | 0.0003 | 0.001 | 0 | 0.628 | 0.313 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0344 | 0.0007 | 27 | 18 | 9 | 0.006 | 0.0002 | 0.001 | 0 | 0.628 | 0.313 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0344 | 0.0007 | 27 | 18 | 9 | 0.009 | 0.0003 | 0.001 | 0 | 0.628 | 0.314 |
| `f6ba198` | 2026-10-03 | 0/5 | 0.0342 | 0.0006 | 27 | 18 | 9 | 0.005 | 0.0002 | 0.001 | 0 | 0.629 | 0.315 |
| `c439918` | 2026-10-04 | 0/2 | 0.0355 | 0.0007 | 27 | 18 | 9 | 0.015 | 0.0006 | 0.001 | 0 | 0.629 | 0.315 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0345 | 0.0007 | 27 | 18 | 9 | 0.012 | 0.0004 | 0.001 | 0 | 0.63 | 0.315 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0332 | 0.0006 | 27 | 18 | 9 | 0.004 | 0.0001 | 0.001 | 0 | 0.631 | 0.316 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0341 | 0.0007 | 27 | 18 | 9 | 0.008 | 0.0003 | 0.001 | 0 | 0.63 | 0.316 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0366 | 0.0002 | 32 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 3 | 0.638 | 0.323 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0374 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.638 | 0.324 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0379 | 0.0002 | 32 | 23 | 9 | 0.01 | 0.0003 | 0.001 | 3 | 0.638 | 0.324 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0373 | 0.0003 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.64 | 0.326 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0374 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0374 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0374 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.036 | 0.0002 | 32 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 3 | 0.641 | 0.327 |
| `528b490` | 2026-10-06 | 3/3 | 0.036 | 0.0002 | 32 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 3 | 0.641 | 0.327 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0377 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.642 | 0.328 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0372 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0372 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0372 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.641 | 0.327 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0372 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.64 | 0.326 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0377 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.641 | 0.326 |
| `2865189` | 2026-10-20 | 5/5 | 0.0378 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.644 | 0.329 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0368 | 0.0002 | 32 | 23 | 9 | 0.006 | 0.0002 | 0.001 | 3 | 0.645 | 0.331 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.037 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.646 | 0.332 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0365 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.644 | 0.33 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0376 | 0.0002 | 32 | 23 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.645 | 0.331 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0377 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.646 | 0.331 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0377 | 0.0002 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.645 | 0.331 |
| `b706282` | 2026-11-02 | 5/5 | 0.0365 | 0.0002 | 32 | 23 | 9 | 0.003 | 0.0001 | 0.001 | 3 | 0.647 | 0.333 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0365 | 0.0002 | 32 | 23 | 9 | 0.003 | 0.0001 | 0.001 | 3 | 0.648 | 0.333 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0392 | 0.0003 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.648 | 0.334 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0392 | 0.0003 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.649 | 0.335 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0426 | 0.0002 | 32 | 23 | 9 | 0.012 | 0.0004 | 0.001 | 3 | 2.48 | 2.17 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0415 | 0.0002 | 32 | 23 | 9 | 0.01 | 0.0003 | 0.001 | 3 | 2.48 | 2.17 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0389 | 0.0002 | 32 | 23 | 9 | 0.01 | 0.0003 | 0.001 | 3 | 0.651 | 0.337 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0389 | 0.0002 | 32 | 23 | 9 | 0.01 | 0.0003 | 0.001 | 3 | 0.652 | 0.338 |
| `725d165` | 2026-11-10 | 3/3 | 0.0389 | 0.0002 | 32 | 23 | 9 | 0.01 | 0.0003 | 0.001 | 3 | 0.652 | 0.338 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0382 | 0.0002 | 32 | 23 | 9 | 0.004 | 0.0001 | 0.001 | 3 | 0.656 | 0.342 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.039 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.657 | 0.342 |
| `50acfac` | 2026-11-23 | 3/3 | 0.039 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.655 | 0.341 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0399 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.656 | 0.342 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0399 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.655 | 0.341 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0399 | 0.0002 | 32 | 23 | 9 | 0.007 | 0.0002 | 0.001 | 3 | 0.656 | 0.342 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0382 | 0.0002 | 32 | 23 | 9 | 0.005 | 0.0002 | 0.001 | 3 | 0.658 | 0.343 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0382 | 0.0002 | 32 | 23 | 9 | 0.005 | 0.0002 | 0.001 | 3 | 0.656 | 0.342 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0393 | 0.0002 | 32 | 23 | 9 | 0.005 | 0.0002 | 0.001 | 3 | 0.657 | 0.342 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0394 | 0.0003 | 32 | 23 | 9 | 0.009 | 0.0003 | 0.001 | 3 | 0.656 | 0.342 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.038 | 0.0002 | 30 | 21 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.654 | 0.34 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.038 | 0.0002 | 30 | 21 | 9 | 0.008 | 0.0003 | 0.001 | 3 | 0.654 | 0.34 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0362 | 0.0002 | 30 | 21 | 9 | 0.005 | 0.0002 | 0.001 | 3 | 0.655 | 0.341 |
| `de79529` | 2026-12-20 | 3/3 | 0.0359 | 0.0002 | 30 | 21 | 9 | 0.005 | 0.0002 | 0.001 | 3 | 0.655 | 0.341 |

### `test_ac6_001_visibilidad_opcion_cambio_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Visibilidad de la opción de cambio de contraseña (confirmar que cualquier usuario sin sesión puede encontrar fácilmente el acceso a la recuperación desde el inicio de sesión) |
| Nota | Happy Path de descubribilidad del flujo de recuperación desde la pantalla de inicio de sesión. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.006 | 0.0055 | 0.0058 | 0.00591 | 0.0058 | Mediana | 0.0082 | 100 |
| Verificación | 0.0026 | 0.0025 | 0.0027 | 0.00272 | 0.0027 | Mediana | 0.0029 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.152 | 0.141 | 0.144 | 0.214 | 0.144 | Mediana | 1.98 | 100 |
| Mem. final | 0.143 | 0.132 | 0.135 | 0.205 | 0.135 | Mediana | 1.97 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00364 | 0.00233 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0001 | 0 | 0.00364 | 0.00233 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00364 | 0.00233 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0001 | 0 | 0.00364 | 0.00233 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0055 | 0.0028 | 0.141 | 0.132 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0055 | 0.0028 | 0.141 | 0.132 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0055 | 0.0028 | 0.141 | 0.132 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0057 | 0.0027 | 0.141 | 0.132 |
| `c439918` | 2026-10-04 | 3/3 | 0.0057 | 0.0027 | 0.141 | 0.132 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0057 | 0.0027 | 0.142 | 0.132 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0056 | 0.0028 | 0.142 | 0.133 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0059 | 0.0027 | 0.142 | 0.132 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0056 | 0.0028 | 0.141 | 0.132 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0056 | 0.0026 | 0.141 | 0.132 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0055 | 0.0028 | 0.141 | 0.132 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0056 | 0.0028 | 0.142 | 0.132 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0056 | 0.0027 | 0.141 | 0.132 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0056 | 0.0027 | 0.141 | 0.132 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0055 | 0.0027 | 0.141 | 0.132 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0057 | 0.0028 | 0.144 | 0.135 |
| `528b490` | 2026-10-06 | 3/3 | 0.0057 | 0.0028 | 0.143 | 0.135 |
| `45106e9` | 2026-10-09 | 5/5 | 0.0056 | 0.0029 | 0.144 | 0.135 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0056 | 0.0028 | 0.144 | 0.135 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0056 | 0.0028 | 0.144 | 0.135 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0056 | 0.0028 | 0.144 | 0.135 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0056 | 0.0028 | 0.144 | 0.135 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0058 | 0.0028 | 0.144 | 0.135 |
| `2865189` | 2026-10-20 | 5/5 | 0.0058 | 0.0027 | 0.144 | 0.135 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0057 | 0.0027 | 0.144 | 0.135 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0058 | 0.0027 | 0.144 | 0.135 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0058 | 0.0025 | 0.144 | 0.135 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0057 | 0.0028 | 0.144 | 0.135 |
| `48375c8` | 2026-11-02 | 5/5 | 0.0058 | 0.0028 | 0.144 | 0.135 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0058 | 0.0027 | 0.144 | 0.135 |
| `b706282` | 2026-11-02 | 5/5 | 0.0058 | 0.0027 | 0.144 | 0.135 |
| `e61af05` | 2026-11-03 | 5/5 | 0.006 | 0.0028 | 0.146 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0059 | 0.0026 | 0.145 | 0.136 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0059 | 0.0026 | 0.145 | 0.136 |
| `561bba1` | 2026-11-09 | 5/5 | 0.008 | 0.0028 | 1.98 | 1.97 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0082 | 0.0028 | 1.98 | 1.97 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.006 | 0.0027 | 0.146 | 0.137 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0059 | 0.0028 | 0.147 | 0.138 |
| `725d165` | 2026-11-10 | 3/3 | 0.0059 | 0.0028 | 0.146 | 0.137 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0061 | 0.0025 | 0.151 | 0.142 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0062 | 0.0026 | 0.151 | 0.141 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0062 | 0.0026 | 0.15 | 0.141 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0062 | 0.0028 | 0.151 | 0.142 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0062 | 0.0028 | 0.151 | 0.142 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0062 | 0.0028 | 0.151 | 0.141 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0061 | 0.0026 | 0.151 | 0.141 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0061 | 0.0026 | 0.151 | 0.141 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0062 | 0.0026 | 0.152 | 0.142 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0061 | 0.0026 | 0.152 | 0.142 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0062 | 0.0027 | 0.152 | 0.142 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0062 | 0.0027 | 0.151 | 0.142 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.006 | 0.0026 | 0.151 | 0.142 |
| `de79529` | 2026-12-20 | 3/3 | 0.006 | 0.0026 | 0.152 | 0.143 |

### `test_ac6_002_navegacion_formulario_solicitud_clave`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 283a6c6 (2026-09-29 16:22:03) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Navegación y estructura del formulario de solicitud (verificar que el flujo de recuperación está accesible y ofrece los controles necesarios para solicitar el restablecimiento y volver atrás) |
| Nota | Comprueba la estructura completa y navegabilidad de `personas/clave_pedir.html`. El botón no declara `type`, así que su valor por defecto es `submit`. Su texto no se fija: el de hoy ("Enviar enlace") corresponde al enlace que ADR-01-01 reemplaza por el código de 6 dígitos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0088 | 0.0083 | 0.0086 | 0.00868 | 0.0086 | Mediana | 0.0108 | 100 |
| Verificación | 0 | 0 | 0 | 1.9e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.173 | 0.162 | 0.165 | 0.235 | 0.165 | Mediana | 2 | 100 |
| Mem. final | 0.163 | 0.152 | 0.155 | 0.226 | 0.155 | Mediana | 1.99 | 100 |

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
| `435667d` | 2026-09-26 | 0/5 | 0.0081 | 0.0004 | 0.161 | 0.152 |
| `ca284f5` | 2026-09-26 | 0/5 | 0.0082 | 0.0004 | 0.161 | 0.152 |
| `7bb0010` | 2026-09-28 | 0/5 | 0.0082 | 0.0004 | 0.161 | 0.152 |
| `945a7bd` | 2026-09-28 | 0/5 | 0.0083 | 0.0005 | 0.161 | 0.152 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0084 | 0 | 0.162 | 0.152 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0084 | 0 | 0.162 | 0.152 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0084 | 0 | 0.162 | 0.152 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0085 | 0 | 0.163 | 0.153 |
| `c439918` | 2026-10-04 | 3/3 | 0.0085 | 0 | 0.163 | 0.153 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0085 | 0 | 0.163 | 0.153 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0086 | 0 | 0.163 | 0.153 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0086 | 0 | 0.163 | 0.153 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0086 | 0 | 0.163 | 0.153 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0085 | 0 | 0.162 | 0.152 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0084 | 0 | 0.162 | 0.152 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0083 | 0 | 0.162 | 0.153 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0085 | 0 | 0.162 | 0.152 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0085 | 0 | 0.162 | 0.152 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0085 | 0 | 0.162 | 0.152 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0085 | 0 | 0.165 | 0.155 |
| `528b490` | 2026-10-06 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0085 | 0 | 0.164 | 0.155 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0085 | 0 | 0.165 | 0.155 |
| `2865189` | 2026-10-20 | 5/5 | 0.0087 | 0 | 0.165 | 0.155 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0087 | 0.0001 | 0.165 | 0.155 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0086 | 0 | 0.165 | 0.155 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0085 | 0 | 0.165 | 0.155 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0087 | 0 | 0.164 | 0.155 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0087 | 0 | 0.165 | 0.155 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0085 | 0 | 0.165 | 0.155 |
| `b706282` | 2026-11-02 | 5/5 | 0.0085 | 0 | 0.165 | 0.155 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0088 | 0 | 0.166 | 0.157 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0088 | 0 | 0.166 | 0.156 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0088 | 0 | 0.166 | 0.157 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0108 | 0 | 2 | 1.99 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0107 | 0 | 2 | 1.99 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0086 | 0 | 0.167 | 0.157 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0086 | 0 | 0.168 | 0.159 |
| `725d165` | 2026-11-10 | 3/3 | 0.0086 | 0 | 0.167 | 0.158 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0088 | 0 | 0.172 | 0.162 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0088 | 0 | 0.171 | 0.161 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0088 | 0 | 0.172 | 0.162 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0088 | 0 | 0.172 | 0.162 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0088 | 0 | 0.172 | 0.162 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0088 | 0 | 0.171 | 0.162 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0086 | 0 | 0.172 | 0.162 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0086 | 0 | 0.171 | 0.161 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0088 | 0 | 0.172 | 0.163 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0086 | 0 | 0.172 | 0.162 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0087 | 0 | 0.173 | 0.163 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0087 | 0 | 0.172 | 0.162 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0088 | 0 | 0.173 | 0.163 |
| `de79529` | 2026-12-20 | 3/3 | 0.0088 | 0 | 0.173 | 0.163 |

### `test_ac6_003_solicitud_cambio_correo_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Solicitud de cambio con un correo registrado (confirmar que una cuenta válida recibe el correo con el código de recuperación mientras la interfaz muestra una confirmación neutra) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac6_004_solicitud_cambio_correo_no_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 435667d (2026-09-26 15:02:09) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Solicitud de cambio con un correo no registrado (prevenir la enumeración de usuarios entregando la misma confirmación neutra sin emitir correos a direcciones inexistentes) |
| Nota | Previene enumeración de usuarios a través del formulario de recuperación de contraseña. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0482 | 0.0476 | 0.0481 | 0.0482 | 0.0481 | Mediana | 0.0508 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Lectura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| T. DB prom. | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.275 | 0.27 | 0.27 | 0.336 | 0.27 | Mediana | 2.1 | 100 |
| Mem. final | 0.157 | 0.148 | 0.152 | 0.217 | 0.152 | Mediana | 1.99 | 100 |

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
| `435667d` | 2026-09-26 | 5/5 | 0.0477 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `ca284f5` | 2026-09-26 | 5/5 | 0.048 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `7bb0010` | 2026-09-28 | 5/5 | 0.0481 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `945a7bd` | 2026-09-28 | 5/5 | 0.048 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0477 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0477 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.148 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0477 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.0484 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `c439918` | 2026-10-04 | 3/3 | 0.0482 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `fb76168` | 2026-10-04 | 3/3 | 0.0481 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0481 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.048 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0482 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `124ae67` | 2026-10-05 | 5/5 | 0.048 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.15 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.149 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.153 |
| `528b490` | 2026-10-06 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.153 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0476 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `2865189` | 2026-10-20 | 5/5 | 0.0477 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.048 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.153 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0478 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0481 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0483 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0483 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0483 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `b706282` | 2026-11-02 | 5/5 | 0.0484 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0485 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.154 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0476 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0476 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.27 | 0.152 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0508 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 2.1 | 1.99 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0502 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 2.1 | 1.99 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.271 | 0.152 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0491 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.271 | 0.154 |
| `725d165` | 2026-11-10 | 3/3 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.271 | 0.153 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0482 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0485 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0485 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0485 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0479 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0486 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.158 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0488 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.158 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0488 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0482 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |
| `de79529` | 2026-12-20 | 3/3 | 0.0482 | 0 | 1 | 1 | 0 | 0.001 | 0.001 | 0.001 | 0 | 0.275 | 0.157 |

### `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 435667d (2026-09-26 15:02:09) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Validación de correo vacío o con formato inválido en la recuperación (asegurar que el servidor rechaza solicitudes mal formadas sin emitir avisos ni fallar) |
| Nota | Verifica validación de formulario en el servidor al omitir controles HTML5 del navegador. Entradas: `""`, `"   "`, `"no-es-correo"`, `"usuario@"` y `"@uach.cl"`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0582 | 0.057 | 0.0584 | 0.0585 | 0.0584 | Mediana | 0.0613 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.474 | 0.455 | 0.464 | 0.529 | 0.464 | Mediana | 2.3 | 99 |
| Mem. final | 0.37 | 0.346 | 0.359 | 0.423 | 0.359 | Mediana | 2.2 | 97 |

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
| `435667d` | 2026-09-26 | 5/5 | 0.0573 | 0.0001 | 0.455 | 0.346 |
| `ca284f5` | 2026-09-26 | 5/5 | 0.0575 | 0.0001 | 0.456 | 0.346 |
| `7bb0010` | 2026-09-28 | 5/5 | 0.0575 | 0.0001 | 0.456 | 0.346 |
| `945a7bd` | 2026-09-28 | 5/5 | 0.057 | 0.0001 | 0.456 | 0.346 |
| `283a6c6` | 2026-09-29 | 5/5 | 0.0576 | 0.0001 | 0.456 | 0.346 |
| `56b1819` | 2026-10-02 | 3/3 | 0.0576 | 0.0001 | 0.456 | 0.346 |
| `aacc396` | 2026-10-02 | 3/3 | 0.0575 | 0.0001 | 0.456 | 0.347 |
| `f6ba198` | 2026-10-03 | 5/5 | 0.058 | 0.0001 | 0.458 | 0.349 |
| `c439918` | 2026-10-04 | 3/3 | 0.058 | 0.0001 | 0.458 | 0.349 |
| `fb76168` | 2026-10-04 | 3/3 | 0.058 | 0.0001 | 0.458 | 0.349 |
| `dc057b4` | 2026-10-04 | 5/5 | 0.0585 | 0.0001 | 0.458 | 0.349 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0587 | 0.0001 | 0.457 | 0.349 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0582 | 0.0001 | 0.458 | 0.349 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0578 | 0.0001 | 0.456 | 0.347 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0576 | 0.0001 | 0.457 | 0.347 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0578 | 0.0001 | 0.457 | 0.347 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0579 | 0.0001 | 0.457 | 0.348 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0576 | 0.0001 | 0.457 | 0.347 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0576 | 0.0001 | 0.457 | 0.347 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `528b490` | 2026-10-06 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0583 | 0.0001 | 0.464 | 0.359 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0581 | 0.0001 | 0.464 | 0.359 |
| `2865189` | 2026-10-20 | 5/5 | 0.0584 | 0.0001 | 0.464 | 0.359 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0585 | 0.0001 | 0.465 | 0.359 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0584 | 0.0001 | 0.464 | 0.359 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0588 | 0.0001 | 0.464 | 0.359 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0587 | 0.0001 | 0.465 | 0.359 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0587 | 0.0001 | 0.464 | 0.359 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0587 | 0.0001 | 0.465 | 0.359 |
| `b706282` | 2026-11-02 | 5/5 | 0.0589 | 0.0001 | 0.465 | 0.36 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0588 | 0.0001 | 0.467 | 0.362 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0587 | 0.0001 | 0.466 | 0.362 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0587 | 0.0001 | 0.466 | 0.362 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0607 | 0.0001 | 2.3 | 2.2 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0613 | 0.0001 | 2.3 | 2.2 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0588 | 0.0001 | 0.467 | 0.362 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0586 | 0.0001 | 0.468 | 0.364 |
| `725d165` | 2026-11-10 | 3/3 | 0.0586 | 0.0001 | 0.468 | 0.364 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0592 | 0.0001 | 0.474 | 0.37 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0595 | 0.0001 | 0.473 | 0.369 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0591 | 0.0001 | 0.473 | 0.37 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0587 | 0.0001 | 0.472 | 0.369 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0587 | 0.0001 | 0.473 | 0.37 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0587 | 0.0001 | 0.474 | 0.37 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0587 | 0.0001 | 0.473 | 0.37 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0587 | 0.0001 | 0.473 | 0.369 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0594 | 0.0001 | 0.474 | 0.37 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0595 | 0.0001 | 0.473 | 0.37 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0593 | 0.0001 | 0.474 | 0.37 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0593 | 0.0001 | 0.473 | 0.37 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0582 | 0.0001 | 0.474 | 0.37 |
| `de79529` | 2026-12-20 | 3/3 | 0.0582 | 0.0001 | 0.474 | 0.37 |

### `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Flujo completo de restablecimiento e inicio de sesión (validar de extremo a extremo que el cambio de clave con el código reemplaza la contraseña anterior y habilita el acceso con la nueva) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). Cierra el ciclo de recuperación: el pedido del código y el cambio con él van en el Setup, porque los miden AC6-003 y AC7-001, y la Ejecución mide solo los dos ingresos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac6_007_validacion_de_la_nueva_contrasena`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Validación de la nueva contraseña (garantizar que el cambio con el código exige que la nueva contraseña y su confirmación coincidan, y que si no coinciden la contraseña no cambia) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). La vigencia y el uso único que este caso probaba sobre el enlace pasaron a AC7-003 y AC7-004, y el token manipulado a AC7-006 y AC7-007. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC6: Solicitud de cambio de contraseña |
| Descripción del criterio | Se ofrece la posibilidad de solicitar un cambio de contraseña. El cambio se hace con el código de 6 dígitos de AC7, que se envía por correo y reemplaza al enlace de recuperación. |
| Descripción del caso de prueba | Cambio de contraseña en cuentas con estado especial (asegurar un manejo coherente y seguro del flujo de recuperación para cuentas temporalmente bloqueadas y cuentas desactivadas) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token y el código de 6 dígitos de AC7 lo reemplaza (ADR-01-01). Fiscaliza el comportamiento seguro de la recuperación frente a cuentas con bloqueo temporal activo y cuentas dadas de baja lógicamente. Al implementarlo, incluir la cuenta bloqueada pedida con el correo escrito con espacios laterales: es la variante que hoy salta el bloqueo en el ingreso (AC5-009). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00243 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00119 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |

### `test_ac7_001_cambio_de_contrasena_con_codigo_vigente`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-001] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Cambio de contraseña con un código vigente (confirmar el flujo principal: al pedir el cambio llega por correo un código de 6 dígitos que, ingresado dentro de su vigencia, permite definir la nueva contraseña e ingresar con ella) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El código reemplaza al enlace (ADR-01-01), así que AC6-003, AC6-006, AC6-007 y AC6-008 ya lo usan. Quien implemente el código escribe en los casos de AC7 los textos literales de aceptación y rechazo (ADR-G-14). El pedido del código y su correo los mide AC6-003, y el ingreso con la contraseña nueva, AC6-006: este caso mide solo el cambio con el código. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_002_formato_del_codigo`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-002] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Formato del código (verificar que cada código emitido tiene exactamente 6 dígitos, sin letras ni espacios, también cuando empieza con cero) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Con 100 códigos es casi seguro (1 − 0,9¹⁰⁰ ≈ 99,997 %) que alguno empiece con cero, que es el caso que falla si el código se genera como número sin rellenar con ceros; con 20 quedaba sin ejercitar en el 12 % de las ejecuciones. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0001 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_003_vencimiento_a_los_diez_minutos`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-003] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Vencimiento a los 10 minutos (asegurar que el código sirve justo antes de cumplir 10 minutos desde su emisión y se rechaza al cumplirlos, sin cambiar la contraseña) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El reloj se adelanta con `mock.patch` sobre `django.utils.timezone.now`, como en AC5-005. A los 10 minutos exactos el código ya no sirve (ADR-01-02). Se usan dos códigos porque cada uno sirve una sola vez (AC7-004) y pedir otro anula el anterior (AC7-005). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0001 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_004_codigo_de_un_solo_uso`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-004] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Código de un solo uso (impedir que un código ya usado vuelva a cambiar la contraseña) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El primer uso va en el Setup: que un código vigente se acepte lo mide AC7-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0001 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_005_codigo_nuevo_anula_el_anterior`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-005] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Código nuevo anula el anterior (garantizar que al pedir un segundo código el primero deja de servir y solo el último cambia la contraseña) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_006_codigo_incorrecto_o_mal_formado`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-006] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Código incorrecto o mal formado (asegurar que un código erróneo, vacío, con letras o con menos o más de 6 dígitos se rechaza en el servidor sin cambiar la contraseña) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Las variantes se envían eludiendo los controles del navegador. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |

### `test_ac7_007_codigo_ligado_a_su_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-007] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Código ligado a su cuenta (impedir que el código emitido para una cuenta sirva para cambiar la contraseña de otra) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. Si el formulario identifica la cuenta por la sesión del pedido, el caso manipula ese dato en la petición. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.0024 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac7_008_intentos_fallidos_sobre_el_codigo`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-008] |
| Archivo de implementación | src/personas/tests/test_inicio_de_sesion.py |
| Criterio de aceptación | AC7: Código de 6 dígitos de un solo uso |
| Descripción del criterio | El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior. El código llega por correo al pedir el cambio de contraseña, sirve solo para la cuenta que lo pidió y deja de servir al cumplirse los 10 minutos desde su emisión. Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado. |
| Descripción del caso de prueba | Intentos fallidos sobre el código (prevenir que el código se adivine por fuerza bruta durante su vigencia: tras 5 códigos incorrectos seguidos queda anulado) |
| Nota | Pendiente de implementación: la recuperación usa hoy un enlace con token (AC6), no un código de 6 dígitos. El umbral es el de AC5 (`intentos_maximos=5`), como fija AC7 (ADR-01-02). Si el formulario del código identifica la cuenta por el correo, la implementación envía parte de los códigos incorrectos con el correo escrito con espacios laterales: el conteo de AC5 hoy no reconoce esa variante (AC5-009) y el del código no debe heredarlo. Sin límite, un código de 6 dígitos con 10 minutos de vigencia se puede adivinar probando combinaciones. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00239 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00114 | - | - | - | - | - | - | 0 |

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
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00239 | 0.00114 |
