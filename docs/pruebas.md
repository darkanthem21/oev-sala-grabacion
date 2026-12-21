# 1. Índice de Pruebas

El detalle de los casos de prueba, sus precondiciones y su trazabilidad paso a paso se documentan en `docs/tests/`, junto con los archivos de métricas generados tras la ejecución de la batería automatizada.

## Historias de Usuario y Suites

| Historia | Documento de pruebas | Implementación | Marcador |
|---|---|---|---|
| US-01 Inicio de sesión | [us-01-inicio-de-sesion.md](tests/us-01-inicio-de-sesion.md) | `src/personas/tests/test_inicio_de_sesion.py` | `us01` |
| US-02 Solicitud de reserva | [us-02-solicitud-de-reserva.md](tests/us-02-solicitud-de-reserva.md) | `src/solicitudes/tests/test_solicitud_reserva.py` | `us02` |
| US-03 Notificación para confirmar la reserva | [us-03-notificacion-para-confirmar-la-reserva.md](tests/us-03-notificacion-para-confirmar-la-reserva.md) | `src/solicitudes/tests/test_confirmacion_de_reserva.py` | `us03` |
| US-04 Panel de administrador | [us-04-panel-de-administrador.md](tests/us-04-panel-de-administrador.md) | `src/configuracion/tests/test_panel_de_administrador.py` | `us04` |
| US-05 Definición de áreas académicas | [us-05-definicion-de-areas-academicas.md](tests/us-05-definicion-de-areas-academicas.md) | `src/personas/tests/test_areas_academicas.py` | `us05` |
| US-07 Panel de validación de solicitudes | [us-07-panel-de-validacion.md](tests/us-07-panel-de-validacion.md) | `src/solicitudes/tests/test_validacion_de_solicitudes.py` | `us07` |
| US-08 Gestión de roles y usuarios | [us-08-gestion-de-roles-y-usuarios.md](tests/us-08-gestion-de-roles-y-usuarios.md) | `src/personas/tests/test_gestion_de_usuarios.py` | `us08` |
| US-09 Historial de solicitudes | [us-09-historial-de-solicitudes-para-el-solicitante.md](tests/us-09-historial-de-solicitudes-para-el-solicitante.md) | `src/solicitudes/tests/test_historial_de_solicitudes.py` | `us09` |
| US-10 Historial de sanciones | [us-10-historial-de-sanciones-para-el-solicitante.md](tests/us-10-historial-de-sanciones-para-el-solicitante.md) | `src/solicitudes/tests/test_historial_de_sanciones.py` | `us10` |
| US-11 Historial de solicitudes (Validador) | [us-11-historial-de-solicitudes-validador.md](tests/us-11-historial-de-solicitudes-validador.md) | `src/solicitudes/tests/test_historial_de_resoluciones.py` | `us11` |
| US-12 Historial de sanciones (Administrador) | [us-12-historial-de-sanciones-administrador.md](tests/us-12-historial-de-sanciones-administrador.md) | `src/uso/tests/test_historial_de_sanciones_administrador.py` | `us12` |
| US-14 Bloques del personal de apoyo | [us-14-bloques-del-personal-de-apoyo.md](tests/us-14-bloques-del-personal-de-apoyo.md) | `src/uso/tests/test_bloques_personal_apoyo.py` | `us14` |
| US-15 Checkout de constancia | [us-15-checkout-de-constancia.md](tests/us-15-checkout-de-constancia.md) | `src/uso/checkout/tests/test_checkout_de_constancia.py` | `us15` |
| US-17 Restringir bloques | [us-17-restringir-bloques.md](tests/us-17-restringir-bloques.md) | `src/agenda/tests/test_restringir_bloques.py` | `us17` |
| US-20 Modificar el formulario de check-out | [us-20-modificar-el-formulario-de-check-out.md](tests/us-20-modificar-el-formulario-de-check-out.md) | `src/uso/tests/test_formulario_de_checkout.py` | `us20` |

> **Ayudas compartidas:** las pruebas de todas las historias importan de `src/utiles_pruebas.py` la lectura del HTML, la creación de datos de prueba y la limpieza. No es un archivo de pruebas.

> **Nota:** Los documentos de prueba siguen la convención de nombres `docs/tests/us-XX-<slug>.md`, tomando como referencia [`docs/tests/us-01-inicio-de-sesion.md`](tests/us-01-inicio-de-sesion.md).

## Estructura de los Documentos de Prueba

Cada documento en `docs/tests/` sigue un formato estándar para asegurar la trazabilidad entre los requisitos, el código de pruebas y la herramienta de auditoría QA:

1. **Historia de Usuario y Ruta de Implementación:** definición formal (*Como / Quiero / Para*) y ruta relativa exacta del archivo de pruebas (ej. `**Ruta Implementación:** \`src/personas/tests/test_inicio_de_sesion.py\``).
2. **Criterios de Aceptación (AC):** listado de criterios (`AC1`, `AC2`, ...) desglosados en sus casos numerados (`[001]`, `[002]`, ...) con el objetivo de cada uno.
3. **Casos de Prueba (`[ACX-NNN]`):** cada caso declara su `Firma Implementación` (`test_acX_NNN_<descripcion>`) y consta de los siguientes apartados:
   - **1. Setup (Precondiciones):** estado inicial requerido antes de ejecutar la acción principal.
   - **2. Ejecución (Pasos a seguir):** acciones exactas que se efectúan sobre el sistema.
   - **3. Verificación (Resultado Esperado / Oráculo):** aserciones observables sobre código HTTP, estructura HTML, sesión, correos o base de datos.
   - **4. Teardown (Postcondiciones/Limpieza):** limpieza explícita posterior a la prueba (cookies/sesión de clientes HTTP, registros creados en base de datos, mocks o archivos temporales), complementando la reversión transaccional automática de `pytest-django`.
   - **5. Métricas (No aplicables):** métricas excluidas de evaluación para el caso (`Ninguna.` por defecto).
   - **6. Diagnóstico (Detalle por métrica):** anotaciones de análisis de rendimiento o estabilidad (`Ninguna.` por defecto).
   - **7. Ajustes de gráficos (Parámetros manuales):** *(opcional)* umbrales u objetivos manuales para los gráficos de la herramienta QA (ej. `duracion_setup: obj=0.24519`).
   - **Notas:** contexto técnico o aclaraciones relevantes del caso.

---

# 2. Lineamientos de Diseño e Implementación de Pruebas

Las pruebas nuevas y las migradas al formato actual deben cumplir los siguientes lineamientos para garantizar la compatibilidad con la herramienta QA y la confiabilidad de los oráculos.

## 2.1. Separación en 4 Fases con la Fixture `fases`

Todo caso de prueba documentado debe recibir la fixture `fases` (definida en `src/conftest.py`) y delimitar explícitamente sus cuatro fases:

- `with fases.setup():` preparación de clientes HTTP, usuarios, fixtures de datos y precondiciones.
- `with fases.ejecucion():` invocación de la acción bajo prueba (peticiones HTTP, llamadas a servicios, parseo de respuesta).
- `with fases.verificacion():` aserciones que comprueban el resultado esperado.
- `with fases.teardown():` limpieza final, siempre dentro de un bloque `finally:` para asegurar su ejecución y medición incluso si falla una verificación.

## 2.2. Trazabilidad 1 a 1 entre Documentación y Código

Cada ítem con guión (`-`) declarado en las cuatro fases (**Setup**, **Ejecución**, **Verificación** y **Teardown**) del documento Markdown debe describir una **acción concreta y verificable en el código**, y esa misma acción debe estar comentada (`# ...`) en la implementación utilizando **exactamente el mismo texto**.

- **Motivo:** la herramienta QA empareja automáticamente los guiones documentados en `docs/tests/*.md` con los comentarios presentes en el código de `src/<modulo>/tests/test_*.py` para auditar correspondencia y cobertura paso a paso.
- **Granularidad:** cada guión debe corresponder a un paso verificable concreto. Evitar descripciones genéricas o que agrupen múltiples verificaciones sin reflejarlas individualmente en comentarios idénticos.
- **Teardown explícito (sin `pass`):** no se debe dejar la fase de *Teardown* con `pass`, ya que la herramienta QA marca los pasos sin sentencias ejecutables como no verificados (`(?)`). Todo caso implementado debe ejecutar limpieza explícita de los recursos creados o usados durante la prueba (ej. `client.cookies.clear()`, cierre de sesión, eliminación de entidades de prueba o restauración de mocks).
- **Agrupación visual:** los separadores `- ===================` en Markdown pueden utilizarse para agrupar bloques lógicos dentro de una fase sin afectar la coincidencia literal de los guiones de acción.

## 2.3. Literales Explícitos (*Hardcoding*) y Semántica HTML

1. **Cadenas esperadas literales (*hardcodeadas*):**
   Todo texto, etiqueta visible, nombre de campo, tipo o mensaje que forme parte de lo que se verifica debe escribirse de forma literal (*hardcodeada*) en las aserciones del test —por ejemplo, `"Iniciar sesión"`, `"Correo electrónico"`, `"Contraseña"`, `"username"`, `"password"`, `"email"`—. Estos valores no deben obtenerse dinámicamente desde formularios, modelos o constantes del propio código bajo prueba, ya que ello acopla el oráculo a la implementación y puede ocultar regresiones ante cambios accidentales.

2. **Búsqueda y verificación acordes a la semántica HTML:**
   Al inspeccionar el HTML renderizado (por ejemplo, mediante `_extraer_estructura` en `test_inicio_de_sesion.py`), la localización de elementos y sus aserciones deben respetar la relación semántica real del estándar HTML:
   - **Correcto:** localizar primero el `<label>` por su atributo `for`, verificar su texto visible, buscar después el `<input>` cuyo atributo **`id`** coincide con `label["attrs"]["for"]` (que es el vínculo semántico real para accesibilidad y foco en HTML) y, sobre ese elemento, verificar su atributo `name`, `type`, `required`, `autocomplete`, entre otros.
   - **Incorrecto (antipatrón a evitar):** localizar el `<input>` por su atributo `name` y luego verificar su `id`. Invertir esa búsqueda no valida adecuadamente la asociación `<label for="...">` → `<input id="...">` y debilita la verificación semántica del documento.

## 2.4. Ejemplo de Referencia (`test_ac1_001_visualizar_formulario`)

Extracto del caso `[AC1-001]` en [`docs/tests/us-01-inicio-de-sesion.md`](tests/us-01-inicio-de-sesion.md):

```markdown
1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`)
    - sin sesión autenticada.
2. **Ejecución (Pasos a seguir):**
    - Resuelve dinámicamente la ruta /solicitante/entrar/ a partir del nombre de vista
    - Realizar una petición `GET` a `/solicitante/entrar/`
    - y parsear la estructura HTML del formulario.
3. **Verificación (Resultado Esperado / Oráculo):**
    - La respuesta retorna código HTTP `200 OK`
    - Existe el formulario de ingreso (`<form id="ingreso"...>`)
    - Existe `<label for="username">`
    - con texto `"Correo electrónico"`
    - vinculado al `<input id="username" name="username">`
    - el cual posee `type="email"`
    - atributo `required` y `autocomplete="username"`.
4. **Teardown (Postcondiciones/Limpieza):**
    - Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
```

Implementación correspondiente en `src/personas/tests/test_inicio_de_sesion.py`:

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

            # Existe el formulario de ingreso (`<form id="ingreso"...>`)
            form = next((f for f in estructura["formularios"] if f["attrs"].get("id") == "ingreso"), None)
            assert form is not None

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
    finally:
        with fases.teardown():
            # Limpiar cookies del cliente HTTP (`client.cookies.clear()`).
            client.cookies.clear()
```

---

# 3. Estrategia, Ejecución y Métricas de Pruebas

## Stack de Pruebas

Las pruebas automatizadas están construidas con **`pytest`** y **`pytest-django`**, con configuración base en `pytest.ini` (raíz del repositorio) e instrumentación común en `src/conftest.py`.

- Las pruebas de cada módulo viven en `src/<modulo>/tests/` (ej. `src/personas/tests/`, `src/solicitudes/tests/`, `src/uso/tests/`).
- El subpaquete `src/uso/checkout/tests/` utiliza `django.test.TestCase` y puede ejecutarse tanto con `pytest` como con `python src/manage.py test uso.checkout.tests`.

## Ejecución

Desde la raíz del repositorio (con el entorno virtual y la base de datos activos):

```sh
# Ejecutar toda la batería de pruebas
pytest

# Ejecutar solo las pruebas de una historia mediante su marcador
pytest -m us01

# Incluir pruebas marcadas como pendientes de decisión (@pytest.mark.decision_pendiente)
pytest --run-decision-pendiente
```

En integración continua (`.github/workflows/imagen.yml`), cada pull request y push a `main` verifica que no existan migraciones pendientes (`python src/manage.py makemigrations --check --dry-run`) y ejecuta la suite con `pytest` contra PostgreSQL 17.

> **Casos omitidos (`SKIPPED`):** las pruebas decoradas con `@pytest.mark.decision_pendiente` se saltan automáticamente salvo que se indique `--run-decision-pendiente`. Asimismo, los casos documentados pendientes de implementación mantienen su estructura de 4 fases con `pytest.skip("Pendiente de implementación")` dentro de `fases.ejecucion()`.

## Códigos de Estado HTTP

El servidor utiliza los siguientes códigos de estado HTTP como parte del contrato verificado por las pruebas:

- `200 OK`: petición procesada correctamente (incluye renderizado inicial y re-renderizado de formularios con errores de validación).
- `204 No Content`: petición exitosa sin cuerpo de respuesta (habitual en respuestas HTMX acompañadas de cabeceras como `HX-Redirect`).
- `301 Moved Permanently` / `302 Found`: redirección hacia otra URL (ej. rutas heredadas como `/login/`, redirección al ingreso por falta de sesión o patrón Post/Redirect/Get).
- `400 Bad Request`: parámetros, datos o acción inválidos en la petición.
- `403 Forbidden`: petición rechazada por falta de permisos, plazo vencido o fallo de validación CSRF.
- `404 Not Found`: recurso no encontrado o fuera del alcance autorizado.
- `405 Method Not Allowed`: método HTTP no permitido para la vista solicitada.

## Recolección Automática de Métricas (`src/conftest.py`)

Durante cada sesión de `pytest`, los hooks y fixtures definidos en `src/conftest.py` instrumentan automáticamente las pruebas sin requerir configuración adicional por caso:

- **Hasher de contraseñas rápido (`pytest_configure`):** durante las pruebas `PASSWORD_HASHERS` se reemplaza por `MD5PasswordHasher`. El hasher por defecto de Django 5.2 (PBKDF2 con 1.000.000 de iteraciones) tarda ~0,46 s por hash, y cada creación de usuario o inicio de sesión hace uno: en US-01 representaba el 85 % del tiempo de CPU de la suite y casi toda la `duracion_ejecucion` medida (54,5 s de 54,5 s frente a 1,6 s con MD5), de modo que las métricas medían el costo fijo de la configuración de seguridad y no el código de la aplicación. Con MD5 los resultados y las consultas a la base de datos son idénticos y una ejecución de US-01 pasa de ~104 s a ~27 s. Solo afecta a las pruebas; producción conserva PBKDF2.
  - **Consecuencia para el historial:** las filas de los CSV generadas antes de este cambio miden también el hash PBKDF2 y no son comparables con las nuevas. Cada historia debe regenerarse con la herramienta QA (`--reemplazar`).
- **Precalentamiento de sesión (`preparar_entorno_pruebas`):** ejecuta `django_db_setup` y precarga el resolvedor de URLs, middlewares y motores de plantillas una sola vez por sesión para evitar que el primer test absorba costos de carga perezosa en tiempo y memoria.
- **Medición de las 4 fases:** mide únicamente las fixtures de `scope="function"` (excluyendo costos de sesión/módulo) y las combina con los bloques `fases.setup()`, `fases.ejecucion()`, `fases.verificacion()` y `fases.teardown()`. En pruebas que no usan la fixture `fases`, el tiempo de `call` se registra en `duracion_ejecucion` y `duracion_verificacion` queda en `0.0`.
- **Métricas capturadas por ejecución:**
  - **Tiempos por fase:** `duracion_setup`, `duracion_ejecucion`, `duracion_verificacion`, `duracion_teardown`.
  - **Base de datos (`CaptureQueriesContext`):** `consultas_db`, `consultas_lectura` (`SELECT`), `consultas_escritura` (`INSERT`/`UPDATE`/`DELETE`), `tiempo_db_total_s`, `tiempo_db_promedio_s`, `consulta_mas_lenta_s` y `consultas_duplicadas` (detección de consultas idénticas / N+1).
  - **Memoria RAM (`tracemalloc`):** `memoria_peak_mb` y `memoria_final_mb`.
  - **Trazabilidad:** `fecha_ejecucion`, `modulo_archivo`, `nombre_caso_prueba`, `resultado_final`, `mensaje_error`, `marcadores`, `ruta_completa` y `git_version` (hash `HEAD` de Git).

### Almacenamiento de Resultados CSV

Al finalizar la sesión (`pytest_sessionfinish`), los resultados se exportan automáticamente en `docs/tests/`, separados por historia de usuario según el marcador `@pytest.mark.usXX`:

- Pruebas con marcador `usXX` → `docs/tests/1-us-XX.csv` (ej. `@pytest.mark.us01` → `docs/tests/1-us-01.csv`).
- Pruebas sin marcador de historia → `docs/tests/otros.csv`.

Cada sesión agrega sus resultados al historial existente del archivo. Estos archivos CSV, junto con los documentos `docs/tests/*.md` y los comentarios en el código, sirven de entrada a la herramienta QA para auditar cobertura, trazabilidad y rendimiento histórico.
