# Auditoría QA de pruebas: US-01 Inicio de sesión

Informe para el equipo QA: revisión de los oráculos de cada test (riesgo de falso positivo), mejoras de los tests y problemas de medición o de la herramienta. Lo dirigido al desarrollo de la historia está en la Observación QA de cada caso en `docs/tests/us-01-inicio-de-sesion.md`.

| Campo | Valor |
| --- | --- |
| Historia | US-01: Inicio de sesión |
| Implementación de pruebas | `src/personas/tests/test_inicio_de_sesion.py` |
| Commit auditado | `50acfac` |
| Informe de referencia | Salud de métricas generado el 14-12-2026 (referencia mediana, tolerancia fija para tiempos) |
| Casos revisados | 43 (40 en el informe y 3 omitidos con `@pytest.mark.skip`) |
| Fecha de la auditoría | 2026-12-14 |

Los hallazgos marcados como confirmados se verificaron ejecutando la suite sobre PostgreSQL 16 con Django 5.2.20, con capturas de consultas y pruebas ad hoc (sin modificar el repositorio).

---

## 1. Resumen

- **Falsos positivos:** ningún test pasa en verde ocultando un defecto en lo que asevera, salvo AC1-002, que es parcial: el escenario de token CSRF manipulado nunca llega a validar el token. Tienen oráculos incompletos AC3-006 (acepta 200 o 302), AC4-002 (sin control positivo), AC6-001 (aserción tautológica) y AC4-006 (no distingue el motivo del rechazo).
- **Verdaderos negativos ocultos:** AC1-003, AC2-004 y AC5-009 fallan por defectos reales del código, pero tienen `@pytest.mark.skip(reason="Omitido por QA")` en el `.py` sin la Etiqueta QA "Omitido" en el `.md`. La herramienta los trata como `sin_passed`, los excluye y el informe declara "Omitidos: 0".
- **Hueco de cobertura:** ningún caso prueba intentos simultáneos; con 8 fallos concurrentes la cuenta no se bloquea (AC5-001).
- **Medición:** la mayoría de los puntajes bajos que quedan provienen de cómo se mide (sección 2), no de los tests ni del login.

## 2. Hallazgos transversales de medición y herramienta

1. **Marcas skip huérfanas.** AC1-003, AC2-004 y AC5-009 tienen `@pytest.mark.skip(reason="Omitido por QA")` sin Etiqueta QA "Omitido". Si se quieren omitir, la etiqueta debe estar en el `.md`. Si deben verse en CI, quitar la marca o usar `xfail(strict=True)` hasta que el desarrollo los corrija. Hoy la salud global (76) y "Omitidos: 0" no reflejan tres fallos reales, uno crítico.
2. **`consultas_db` cuenta control transaccional.** Desde `2aa7fc9`, cada `Usuario.save()` agrega `SAVEPOINT`/`RELEASE` (el `transaction.atomic()` del modelo) y eso explica casi todos los "Consultas DB 0" que quedan. Lectura y Escritura no cambian. Propuesta para `src/conftest.py`: contar solo `SELECT/INSERT/UPDATE/DELETE` en `consultas_db` y reportar el control transaccional en una columna aparte.
3. **Tiempos de BD cuantizados a 1 ms.** Django guarda el tiempo de cada consulta con 3 decimales. Con consultas de menos de 1 ms, "Consulta lenta" vale 0,001 en todos los commits y "T. DB total" se comporta como un conteo de consultas, por lo que sube cuando aumentan. Propuesta: medir con `connection.execute_wrapper` y `time.perf_counter()`.
4. **Tolerancia fija de 0,01 s en tiempos.** El cambio de reglas eliminó el ruido sub-milisegundo (todas las Verificación quedan en 100), pero los casos dominados por PBKDF2 (unos 0,455 s por hash) siguen penalizados por variaciones menores al 1 %: AC4-008 (51, 10 hashes), AC5-006 (30, 9), AC5-010 (38, 12), AC5-011 (12, 5) y AC6-008 (0, 5). Propuesta: tolerancia relativa a la mediana (por ejemplo, el mayor entre el PISO y el 0,5 % de la mediana), o `PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]` en la configuración de pruebas para que Ejecución mida la lógica del flujo; esto último exige regenerar el historial con `--reemplazar`.
5. **Memoria.** `tracemalloc` abarca setup, ejecución y teardown, y se mide en una sola repetición. Crece en los mismos commits (`2865189`, `0036d3b`, `2aa7fc9`, `72ac1e6`) en casi todos los tests, incluso en AC5-003, cuyo flujo es constante (6 consultas y 0,46 s). Propuesta: limitar `tracemalloc` a `fases.ejecucion()` y medirla en más de una repetición, o excluir la memoria de la salud mientras tanto.
6. **Duplicadas por diseño.** El conteo compara el SQL de toda la ejecución, así que repetir N peticiones iguales genera duplicadas aunque no haya N+1 (AC5-006: 37; AC5-010: 36; AC4-008: 22). Propuesta: segmentar por petición con las señales `request_started`/`request_finished`. Mientras tanto, registrar en "5. Ajustes de gráficos" los umbrales `ok`/`risk` por diseño con su motivo.
7. **Arnés dentro de `fases.ejecucion()`.** `client.force_login` (AC3-006), `client.logout` (AC3-003, AC3-005, AC3-006, AC3-007), `client.session` (AC3-003, AC3-006, AC4-009, AC5-005, AC5-011), `refresh_from_db` (AC5-001, AC5-002, AC5-006, AC5-011) y `check_password` (AC6-007) suman consultas y tiempo que no son del sistema bajo prueba.
8. **Vistas de otras historias dentro de la medición.** AC3-001, AC3-002, AC3-004 y AC3-006 miden GET a `/solicitar/`, mis-solicitudes y mis-sanciones (US-02); sus caídas de Ejecución, Consultas DB y memoria pertenecen a esas vistas. Propuesta: agregar a `FasesTest` un contexto no medido (por ejemplo, `fases.auxiliar()`) para comprobaciones de navegación.
9. **`client.session` sin sesión activa crea una fila en BD.** Leerlo en la verificación hace E/S de BD (AC1-002, AC6-001 y los casos de error) y, sin una cookie previa, la aserción "sin `_auth_user_id`" no puede fallar si no hubo ingreso (AC6-001).
10. **Comparación en coma flotante en la herramienta.** Con referencia Promedio, una serie constante (AC5-011, Verificación 0,0002 × 34) obtenía 0 porque el promedio da 0,00019999999999999987 y se compara sin margen. Con mediana no se manifiesta, pero sigue latente: usar `approxEq` (ya existe en `components/common.js`) al comparar con el objetivo.
11. **Formato documentado.** `docs/pruebas.md` describe las secciones 5 a 7 de cada caso (Métricas, Diagnóstico, Ajustes) con una numeración distinta de la que usa la herramienta (5 Ajustes, 6 Etiqueta QA, 7 Observación QA, 8 Etiquetas).

## 3. Revisión por caso

### AC1-001 · `test_ac1_001_visualizar_formulario`

- Falso positivo: No. Verifica con literales y con la semántica label for -> input id todo lo que exige AC1 (form #ingreso, un único botón submit "Iniciar sesión", correo type=email/required/autocomplete=username, contraseña type=password/required/autocomplete=current-password) y la ausencia de p.error. Pasa 5/5 en los 25 commits desde 45106e9.
- Mejoras del test: Completar la sección Notas, hoy vacía. AC2-001, AC2-002 y AC6-001 repiten exactamente el mismo GET; mantenerlos independientes es válido, pero sus métricas deben leerse como equivalentes.

### AC1-002 · `test_ac1_002_contrato_envio_y_proteccion_csrf`

- Falso positivo: Parcial. El POST sin token es válido, pero el POST con token manipulado no prueba lo que declara: cliente_csrf nunca hace GET, no tiene cookie csrftoken y ambos 403 salen por "CSRF cookie not set" (confirmado con el log django.security.csrf). La comparación del token no se alcanza, así que si esa validación se rompiera el test seguiría en verde. Tampoco hay control positivo (con token válido la misma petición responde 204).
- Mejoras del test: En setup, hacer GET con cliente_csrf para obtener la cookie; enviar después el token manipulado (403 por "CSRF token from POST incorrect", verificable con caplog) y agregar un POST con el token de la cookie que debe responder 204. Comprobar la ausencia de la cookie sessionid en la respuesta en lugar de leer cliente_csrf.session, que crea una sesión en BD dentro de la verificación.

### AC1-003 · `test_ac1_003_redireccion_login_heredado_con_next`

- Falso positivo: No aplica: es un verdadero negativo oculto por @pytest.mark.skip(reason="Omitido por QA"). Sin la marca falla por un defecto real (la redirección de /login/ descarta next).
- Mejoras del test: Quitar el skip (o usar xfail(strict=True) mientras se corrige) para que el defecto se vea en CI. Si se decide omitirlo, registrar la Etiqueta QA "Omitido" en el .md en vez de dejar la marca huérfana en el .py.

### AC1-004 · `test_ac1_004_conservacion_correo_y_foco_tras_error`

- Falso positivo: No. Verifica con literales el p.error, la conservación del correo y el traslado de autofocus de username a password, tal como lo implementa la plantilla.
- Mejoras del test: Ninguna en el oráculo. Es el mismo POST de AC4-001 con otro oráculo; sus métricas de BD deben coincidir.

### AC2-001 · `test_ac2_001_enmascaramiento_por_defecto_contrasena`

- Falso positivo: No. El input se entrega con type="password" y sin value. Por sí solo no detectaría que Alpine cambie el campo a texto al cargar, pero eso lo cubre AC2-002 al fijar x-data="{ ver: false }".
- Mejoras del test: Ninguna.

### AC2-002 · `test_ac2_002_control_visibilidad_cliente_no_enviado`

- Falso positivo: No. Verifica estáticamente x-data, el enlace :type, type="password" por defecto y la casilla sin name ni checked. La comparación exacta del texto de x-data puede dar falsos negativos ante un cambio de formato, no falsos positivos.
- Mejoras del test: Opcional: una prueba de navegador (Playwright) que marque la casilla, confirme type="text" y verifique que el POST no lleva el campo.

### AC2-003 · `test_ac2_003_no_exposicion_contrasena_tras_error`

- Falso positivo: No. Las tres claves se comprueban ausentes del cuerpo crudo y escapado, de las cabeceras y del value del input.
- Mejoras del test: Ninguna.

### AC2-004 · `test_ac2_004_proteccion_credenciales_envio_post`

- Falso positivo: No aplica: es un verdadero negativo oculto por @pytest.mark.skip(reason="Omitido por QA"). Sin la marca falla solo en la aserción de method="post", por un defecto real del formulario.
- Mejoras del test: Quitar el skip (o usar xfail(strict=True) mientras se corrige). Cuando el desarrollo agregue el modo sin htmx, extender el caso con un POST sin cabecera HX-Request que espere 302 en el éxito y la página completa en el error.

### AC3-001 · `test_ac3_001_inicio_sesion_exitoso_redireccion_panel`

- Falso positivo: No. Verifica 204, HX-Redirect literal, la sesión del usuario correcto y que el destino responde 200. Matiz: "panel principal de reservas" se comprueba solo por el código 200, sin validar título ni plantilla de /solicitar/.
- Mejoras del test: Dejar en fases.ejecucion() solo el POST de ingreso: el GET /solicitar/ aporta 22 de las 35 consultas y el crecimiento de Ejecución, y es una vista de US-02. Hacerlo fuera de la medición (por ejemplo, un contexto no medido fases.auxiliar() en FasesTest) y verificar además el título o la plantilla del destino.

### AC3-002 · `test_ac3_002_persistencia_sesion_y_cierre_efectivo`

- Falso positivo: No. Comprueba persistencia en tres vistas protegidas, cierre por POST /logout/ y redirección posterior. El POST de ingreso no se asevera, pero si fallara el test fallaría igual por los 200 esperados.
- Mejoras del test: Medir solo el ingreso y el cierre de sesión; las navegaciones a vistas de US-02 aportan 38 de 55 consultas. Si se mantienen, registrar en 5. Ajustes de gráficos consultas_duplicadas: ok=14, risk=20 con su motivo.

### AC3-003 · `test_ac3_003_normalizacion_correo_al_autenticar`

- Falso positivo: No para su objetivo. Debe leerse junto a AC5-009: prueba que AuthenticationForm normaliza el correo, mientras el conteo de fallos no lo hace.
- Mejoras del test: Sacar de la medición client.session.get y client.logout (5 de las 18 consultas por variante). Agregar una variante con la s de ancho completo (U+FF53), que UsernameField normaliza con NFKC.

### AC3-004 · `test_ac3_004_redireccion_post_login_con_next_valido`

- Falso positivo: No. El next del POST se escribe a mano en vez de tomarse del input parseado, pero antes se asevera que ese input tiene el mismo valor, así que no queda brecha.
- Mejoras del test: Tomar next del input oculto parseado para cerrar el circuito y medir solo el POST de ingreso (mis-solicitudes es de US-02).

### AC3-005 · `test_ac3_005_proteccion_contra_redireccion_abierta`

- Falso positivo: No. La cobertura es mejorable: faltan variantes clásicas de evasión (barra invertida, https: sin barras, tres barras, //evil.com codificado) y no se prueba que un next malicioso reflejado en el input oculto del GET salga escapado.
- Mejoras del test: Agregar esas variantes y un GET /solicitante/entrar/ con un next que incluya comillas y una etiqueta script. Registrar en 5. Ajustes de gráficos consultas_duplicadas: ok=12, risk=16 (4 ingresos idénticos) o calcular duplicadas por petición.

### AC3-006 · `test_ac3_006_acceso_login_con_sesion_activa`

- Falso positivo: Posible en el escenario 1: el oráculo acepta 200 o 302 al abrir la puerta con sesión activa, así que no fija el comportamiento y un cambio pasaría inadvertido. El escenario 2 sí es estricto.
- Mejoras del test: Fijar el resultado que decida el desarrollo y comprobar que la sesión sigue siendo del mismo usuario. Crear en setup dos clientes ya autenticados: client.force_login dentro de la ejecución aporta 34 de 69 consultas. Sacar /solicitar/ del bloque medido.

### AC3-007 · `test_ac3_007_redireccion_coherente_multiples_roles`

- Falso positivo: No. Matiz: no se comprueba qué ocurre al seguir HX-Redirect con val_sol y apoyo_sol, que no tienen área.
- Mejoras del test: Opcional: cubrir ese seguimiento. Sacar client.logout() del bloque medido.

### AC4-001 · `test_ac4_001_contrasena_incorrecta_correo_registrado`

- Falso positivo: No. Mensaje genérico literal, 200 sin HX-Redirect, sin sesión y contador de 0 a 1.
- Mejoras del test: Ninguna.

### AC4-002 · `test_ac4_002_sensibilidad_mayusculas_contrasena`

- Falso positivo: No para lo que asevera, pero le falta el control positivo: "distingue exactamente la capitalización" exige también que la clave exacta entre. Sin ese paso, el caso pasaría aunque toda autenticación fallara.
- Mejoras del test: Aseverar intentos_fallidos == 3 y agregar un 4.º POST con ClaveMixta2026 que responda 204 con sesión.

### AC4-003 · `test_ac4_003_correo_no_registrado_y_ambos_incorrectos`

- Falso positivo: No. El caso B cubre en la práctica la combinación de credenciales incorrectas; la comparación con una cuenta existente está en AC4-004.
- Mejoras del test: Ninguna.

### AC4-004 · `test_ac4_004_prevencion_enumeracion_usuarios`

- Falso positivo: No; es el oráculo anti-enumeración más fuerte del conjunto. Si cambiara el orden de atributos del input, _normalizar dejaría de aplicar y el test fallaría (falso negativo).
- Mejoras del test: Opcional: verificar con un mock del hasher que ambos caminos calculan el hash.

### AC4-005 · `test_ac4_005_envio_campos_vacios_o_incompletos`

- Falso positivo: No. Queda sin fijar que, con correo existente y clave vacía, la vista registra un fallo.
- Mejoras del test: Aseverar el valor de intentos_fallidos que decida el desarrollo (hoy 1) y explicarlo en Notas.

### AC4-006 · `test_ac4_006_envio_correo_formato_invalido`

- Falso positivo: No respecto a su oráculo (respuesta controlada y genérica), pero el oráculo no distingue "rechazado por formato" de "rechazado por cuenta inexistente": hoy el servidor no valida el formato y este caso no lo detectaría.
- Mejoras del test: Si el desarrollo agrega la validación de formato, aseverar que no se consulta la cuenta (por ejemplo, con un mock de authenticate no invocado); si no, ajustar la descripción del caso.

### AC4-007 · `test_ac4_007_cuenta_desactivada_o_sin_rol_solicitante`

- Falso positivo: No. Falta fijar que la cuenta desactivada (A) sí suma un fallo, como una clave mala.
- Mejoras del test: Aseverar intentos_fallidos == 1 para A.

### AC4-008 · `test_ac4_008_robustez_entradas_maliciosas_sqli_xss`

- Falso positivo: No. Efecto no documentado: las 5 cargas en password contra la cuenta real la bloquean en la 5.ª, así que el caso también atraviesa el umbral de AC5.
- Mejoras del test: Documentarlo en Notas o usar una cuenta distinta por bloque de cargas. Opcional: aseverar que el payload aparece escapado en el value (control positivo del autoescape).

### AC4-009 · `test_ac4_009_reintento_exitoso_tras_intento_fallido`

- Falso positivo: No.
- Mejoras del test: client.session.get() dentro de la ejecución crea una sesión vacía antes del ingreso exitoso, así que el flujo medido incluye rotarla. Registrar el estado desde la respuesta o la cookie.

### AC5-001 · `test_ac5_001_bloqueo_temporal_tras_cinco_fallos`

- Falso positivo: No en el escenario secuencial. Hay un hueco de cobertura relevante: ningún caso prueba intentos simultáneos, y con 8 fallos concurrentes la cuenta no se bloquea (defecto real).
- Mejoras del test: Agregar un caso con pytest.mark.django_db(transaction=True), hilos y threading.Barrier que envíe N fallos simultáneos y exija el bloqueo. Sacar refresh_from_db de la ejecución.

### AC5-002 · `test_ac5_002_cuatro_fallos_no_bloquean_cuenta`

- Falso positivo: No; prueba bien la frontera inferior.
- Mejoras del test: Ninguna.

### AC5-003 · `test_ac5_003_rechazo_credenciales_correctas_durante_bloqueo`

- Falso positivo: No.
- Mejoras del test: Ninguna (la variante con espacios o NFKC es AC5-009).

### AC5-004 · `test_ac5_004_intentos_durante_bloqueo_no_extienden_plazo`

- Falso positivo: No. Bloquear en setup, fuera de la medición, es correcto.
- Mejoras del test: Ninguna.

### AC5-005 · `test_ac5_005_expiracion_bloqueo_y_rehabilitacion_acceso`

- Falso positivo: No. El instante exacto t0 + 15:00 no se prueba; es un complemento, no una brecha.
- Mejoras del test: Opcional: agregar t0 + 15:00 para fijar si el desbloqueo es inclusivo.

### AC5-006 · `test_ac5_006_reinicio_contador_tras_login_exitoso`

- Falso positivo: No; fija la semántica de "consecutivos".
- Mejoras del test: Sacar de la ejecución los refresh_from_db y el logout del arnés. Registrar consultas_duplicadas: ok=37, risk=45 hasta que conftest calcule duplicadas por petición.

### AC5-007 · `test_ac5_007_aislamiento_bloqueo_por_cuenta`

- Falso positivo: No.
- Mejoras del test: Ninguna.

### AC5-008 · `test_ac5_008_persistencia_bloqueo_entre_sesiones`

- Falso positivo: No.
- Mejoras del test: Ninguna.

### AC5-009 · `test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo`

- Falso positivo: No aplica: es un verdadero negativo oculto por @pytest.mark.skip(reason="Omitido por QA"). Sin la marca falla por un defecto real de seguridad (el conteo y el bloqueo ignoran el correo normalizado).
- Mejoras del test: Quitar el skip para que falle en CI hasta corregirlo. Agregar la variante con la s de ancho completo (U+FF53) y un intento con la clave correcta sobre la cuenta ya bloqueada usando el correo con espacios (hoy entra).

### AC5-010 · `test_ac5_010_no_filtracion_existencia_multiples_fallos`

- Falso positivo: No.
- Mejoras del test: Opcional: comparar también los intentos 1 a 4.

### AC5-011 · `test_ac5_011_respeto_parametros_configurables_seguridad`

- Falso positivo: No; el mensaje literal confirma que los parámetros se leen de la configuración.
- Mejoras del test: Ninguna.

### AC6-001 · `test_ac6_001_visibilidad_opcion_cambio_contrasena`

- Falso positivo: No en lo esencial, pero la última aserción ("_auth_user_id" ausente de client.session) es tautológica: no hubo ingreso y client.session crea una sesión nueva y vacía, así que no puede fallar.
- Mejoras del test: Reemplazarla por una aserción que aporte (por ejemplo, que la respuesta no fija la cookie sessionid).

### AC6-002 · `test_ac6_002_navegacion_formulario_solicitud_clave`

- Falso positivo: No.
- Mejoras del test: Ninguna.

### AC6-003 · `test_ac6_003_solicitud_cambio_correo_registrado`

- Falso positivo: No.
- Mejoras del test: Opcional: comparar el HTML normalizado de la confirmación con el de AC6-004, como hace AC4-004.

### AC6-004 · `test_ac6_004_solicitud_cambio_correo_no_registrado`

- Falso positivo: No.
- Mejoras del test: Ver AC6-003.

### AC6-005 · `test_ac6_005_validacion_correo_vacio_o_invalido_recuperacion`

- Falso positivo: No.
- Mejoras del test: Ninguna.

### AC6-006 · `test_ac6_006_flujo_completo_restablecimiento_e_ingreso`

- Falso positivo: No; es un recorrido completo a nivel HTTP.
- Mejoras del test: Ninguna.

### AC6-007 · `test_ac6_007_validacion_nueva_clave_e_integridad_enlace`

- Falso positivo: No. Fragilidad: el subcaso C parchea PasswordResetTokenGenerator._now, un método privado de Django; si cambiara, el parche fallaría con error (no pasaría en falso).
- Mejoras del test: Sacar de la ejecución el check_password de "conserva la contraseña original" (agrega un hash de unos 0,45 s). Encapsular el parche de _now en un helper con la versión de Django, o usar un reloj controlado (freezegun o time-machine).

### AC6-008 · `test_ac6_008_cambio_contrasena_cuentas_estado_especial`

- Falso positivo: No. Matiz: el intento durante el bloqueo solo verifica 200 sin HX-Redirect, no el mensaje genérico.
- Mejoras del test: Aseverar el mensaje genérico en ese intento. Quitar check_password de la verificación (la clave nueva ya queda probada por el ingreso exitoso): hoy la Verificación de 0,449 s es un hash PBKDF2, no aserciones.
