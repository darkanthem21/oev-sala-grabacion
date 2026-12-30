# 1. Índice de Pruebas

El detalle de los casos de prueba, sus precondiciones y su trazabilidad paso a paso se documentan en `docs/tests/`. Los CSV de métricas se generan localmente y Git los ignora.

La herramienta QA que se menciona en este documento, con la que se miden y auditan los casos, está en su propio repositorio: [DEV_QA_Metrics](https://github.com/ShutUp-Pls/DEV_QA_Metrics).

## Resultados de ejecución

El [resumen de la corrida](tests/ejecucion/resumen.md) enlaza cada ficha con los resultados por caso. Incluye las pruebas que CI omite por el ADR-G-38.

## Historias de Usuario y Suites

| Historia | Documento de pruebas | Implementación | Marcador |
|---|---|---|---|
| US-01 Inicio de sesión | [us-01-inicio-de-sesion.md](tests/us-01-inicio-de-sesion.md) | `src/personas/tests/test_inicio_de_sesion.py` | `us01` |
| US-02 Solicitud de reserva | [us-02-solicitud-de-reserva.md](tests/us-02-solicitud-de-reserva.md) | `src/solicitudes/tests/test_solicitud_reserva.py` | `us02` |
| US-03 Notificación para confirmar la reserva | [us-03-notificacion-para-confirmar-la-reserva.md](tests/us-03-notificacion-para-confirmar-la-reserva.md) | `src/solicitudes/tests/test_confirmacion_de_reserva.py` | `us03` |
| US-04 Panel de administrador | [us-04-panel-de-administrador.md](tests/us-04-panel-de-administrador.md) | `src/configuracion/tests/test_panel_de_administrador.py` | `us04` |
| US-05 Definición de áreas académicas | [us-05-definicion-de-areas-academicas.md](tests/us-05-definicion-de-areas-academicas.md) | `src/personas/tests/test_areas_academicas.py` | `us05` |
| US-06 Prioridad entre áreas y disputa hasta el corte | [us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md](tests/us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md) | `src/solicitudes/tests/test_prioridad_y_disputa.py` | `us06` |
| US-07 Panel de validación de solicitudes | [us-07-panel-de-validacion.md](tests/us-07-panel-de-validacion.md) | `src/solicitudes/tests/test_validacion_de_solicitudes.py` | `us07` |
| US-08 Gestión de roles y usuarios | [us-08-gestion-de-roles-y-usuarios.md](tests/us-08-gestion-de-roles-y-usuarios.md) | `src/personas/tests/test_gestion_de_usuarios.py` | `us08` |
| US-09 Historial de solicitudes | [us-09-historial-de-solicitudes-para-el-solicitante.md](tests/us-09-historial-de-solicitudes-para-el-solicitante.md) | `src/solicitudes/tests/test_historial_de_solicitudes.py` | `us09` |
| US-10 Historial de sanciones | [us-10-historial-de-sanciones-para-el-solicitante.md](tests/us-10-historial-de-sanciones-para-el-solicitante.md) | `src/solicitudes/tests/test_historial_de_sanciones.py` | `us10` |
| US-11 Historial de solicitudes (Validador) | [us-11-historial-de-solicitudes-validador.md](tests/us-11-historial-de-solicitudes-validador.md) | `src/solicitudes/tests/test_historial_de_resoluciones.py` | `us11` |
| US-12 Historial de sanciones (Administrador) | [us-12-historial-de-sanciones-administrador.md](tests/us-12-historial-de-sanciones-administrador.md) | `src/uso/tests/test_historial_de_sanciones_administrador.py` | `us12` |
| US-13 Revisar reportes de incidentes (Administrador) | [us-13-revisar-reportes-de-incidentes-administrador.md](tests/us-13-revisar-reportes-de-incidentes-administrador.md) | `src/uso/tests/test_reportes_de_incidentes.py` | `us13` |
| US-14 Bloques del personal de apoyo | [us-14-bloques-del-personal-de-apoyo.md](tests/us-14-bloques-del-personal-de-apoyo.md) | `src/uso/tests/test_bloques_personal_apoyo.py` | `us14` |
| US-15 Checkout de constancia | [us-15-checkout-de-constancia.md](tests/us-15-checkout-de-constancia.md) | `src/uso/checkout/tests/test_checkout_de_constancia.py` | `us15` |
| US-16 Generar reporte de incidentes (PA) | [us-16-generar-reporte-de-incidentes-pa.md](tests/us-16-generar-reporte-de-incidentes-pa.md) | `src/uso/checkout/tests/test_reporte_de_incidentes.py` | `us16` |
| US-17 Restringir bloques | [us-17-restringir-bloques.md](tests/us-17-restringir-bloques.md) | `src/agenda/tests/test_restringir_bloques.py` | `us17` |
| US-18 Indicador visual de ocupacion | [us-18-indicador-visual-de-ocupacion.md](tests/us-18-indicador-visual-de-ocupacion.md) | `src/uso/tests/test_indicadores_de_ocupacion.py` | `us18` |
| US-19 Exportar calendario y métricas | [us-19-exportar-calendario-y-metricas.md](tests/us-19-exportar-calendario-y-metricas.md) | `src/uso/tests/test_exportar_calendario_y_metricas.py` | `us19` |
| US-20 Modificar el formulario de check-out | [us-20-modificar-el-formulario-de-check-out.md](tests/us-20-modificar-el-formulario-de-check-out.md) | `src/uso/tests/test_formulario_de_checkout.py` | `us20` |

> **Ayudas compartidas:** las pruebas de todas las historias importan de `src/utiles_pruebas.py` la lectura del HTML, la creación de datos de prueba y la limpieza. No es un archivo de pruebas.

> **Pruebas sin historia:** las pruebas de carga de usuarios, vigencia de bloques e indicadores carecen de marcador de historia y de ficha. El [detalle de pruebas sin ficha](tests/ejecucion/resumen.md#pruebas-sin-ficha) las incluye en el total de pytest.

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
   - **5. Ajustes de gráficos (Parámetros manuales):** *(opcional)* objetivo, máximo o mínimo fijados a mano para un gráfico de la herramienta QA (ej. `duracion_ejecucion: obj=0.0237, max=0.02931`). Lo escribe la herramienta.
   - **6. Etiqueta QA (Prioridad):** *(solo con un hallazgo real)* `Crítica`, `Alta`, `Media` o `Baja`.
   - **7. Observación QA (Comentario):** *(solo con un hallazgo real)* qué pasa, su causa, la corrección propuesta y su impacto. Es para quien desarrolla.
   - **8. Etiquetas:** *(opcional)* las que lee la herramienta QA, como `sin_db` o `sin_implementacion`.
   - **Notas:** contexto técnico del caso y explicaciones para QA.

Un campo opcional que no se usa no aparece, y los demás conservan su número. La forma exacta de cada campo y quién lo escribe están en [qa-2, 5.2](tests/qa-2-medir-y-generar-el-informe.md#52-campos-de-un-caso-y-quién-los-escribe).

---

# 2. Lineamientos de Diseño e Implementación de Pruebas

Las pruebas nuevas y las migradas al formato actual deben cumplir los siguientes lineamientos para garantizar la compatibilidad con la herramienta QA y la confiabilidad de los oráculos.

## 2.1. Separación en 4 Fases con la Fixture `fases`

Todo caso de prueba documentado debe recibir la fixture `fases` (definida en `src/conftest.py`) y delimitar explícitamente sus cuatro fases:

- `with fases.setup():` preparación de clientes HTTP, usuarios, fixtures de datos y precondiciones.
- `with fases.ejecucion():` invocación de la acción bajo prueba (peticiones HTTP, llamadas a servicios, parseo de respuesta).
- `with fases.verificacion():` aserciones que comprueban el resultado esperado.
- `with fases.teardown():` limpieza final, siempre dentro de un bloque `finally:` para asegurar su ejecución incluso si falla una verificación.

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

Extracto del caso `[AC1-001]` en [`docs/tests/us-01-inicio-de-sesion.md`](tests/us-01-inicio-de-sesion.md), sin los separadores ni las comprobaciones del mensaje de error, del botón y de la contraseña:

```markdown
1. **Setup (Precondiciones):**
    - Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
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
        # Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.
        client = cliente()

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

- Las pruebas de cada módulo viven en `src/<modulo>/tests/` (ej. `src/personas/tests/`, `src/solicitudes/tests/`, `src/uso/tests/`). Las del check-out están en su subpaquete, `src/uso/checkout/tests/`.
- Todas son funciones de `pytest`: `python src/manage.py test` no las encuentra.
- La base de datos es PostgreSQL. Con `DB_ENGINE=sqlite3` se usa una base en memoria, que sirve para una revisión rápida, pero 13 casos solo valen en PostgreSQL. US-02 AC5-007 se salta. US-12 AC1-001 a AC1-005 y AC2-001 a AC2-006, y US-15 AC6-003, fallan sin que haya un defecto, porque la pestaña Sanciones usa `ArraySubquery`.
- Los casos del respaldo del check-out (US-15 AC8 y US-16 AC8) ejecutan el JavaScript de la página en Node, con `src/uso/checkout/tests/navegador.py`. Hace falta `node` en el PATH y no se instala ningún paquete; sin él, esos casos fallan y lo dicen (ADR-G-13).

## Ejecución

Desde la raíz del repositorio (con el entorno virtual y la base de datos activos):

```sh
# Ejecutar toda la batería de pruebas
pytest

# Ejecutar solo las pruebas de una historia mediante su marcador
pytest -m us01

# Incluir pruebas marcadas como pendientes de decisión (@pytest.mark.decision_pendiente)
pytest --run-decision-pendiente

# Ver cómo están los defectos conocidos (@pytest.mark.vigilar_en_produccion): deben fallar
pytest -m vigilar_en_produccion

# Ejecutar la batería como en integración continua, sin esos defectos
pytest --skip-vigilar-en-produccion
```

En integración continua (`.github/workflows/imagen.yml`), cada pull request y push a `main` verifica que no existan migraciones pendientes (`python src/manage.py makemigrations --check --dry-run`) y ejecuta la suite con `pytest --skip-vigilar-en-produccion` contra PostgreSQL 17.

> **Ojo con los defectos conocidos:** `pytest` a secas falla en las pruebas con `@pytest.mark.vigilar_en_produccion`. Documentan defectos comprobados que ya están en producción. CI las omite para no frenar la publicación. La lista, con su prioridad, está en [ADR-G-38](adr/adr-general.md). Una prueba que falla sin esa etiqueta es una regresión o quedó desactualizada.

> **Casos omitidos (`SKIPPED`):** las pruebas decoradas con `@pytest.mark.decision_pendiente` se saltan automáticamente salvo que se indique `--run-decision-pendiente`. Asimismo, los casos documentados pendientes de implementación mantienen su estructura de 4 fases con `pytest.skip("Pendiente de implementación")` dentro de `fases.ejecucion()`.

## Pruebas de carga y de concurrencia

Comprueban que un criterio se cumple igual con muchas personas a la vez, con muchos registros o con dos acciones en el mismo instante. Son casos de su historia, con su marcador, y su nombre lleva `carga` o `concurrencia` después del número del caso.

- **Servidor simulado:** corren en local con `src/oev/tests/servidor_simulado.py`, que imita el [servidor propio](despliegue.md#servidor-propio): 1 CPU, un worker y 4 hilos. No se conectan a ningún servidor real, y no deben hacerlo: la máquina se comparte con el WordPress de la profesora.
- **Tiempo máximo:** cada petición de un caso de carga debe responder en menos de 5 segundos, contando la espera. Ningún criterio lo pide: lo fija [ADR-G-40](adr/adr-general.md).
- **Base de datos:** requieren PostgreSQL. Con `DB_ENGINE=sqlite3` se saltan.

```sh
# También toma US-08 AC8-001 y AC8-004, que hablan de la carga de una planilla
pytest -k "_carga_ or _concurrencia_"
```

## Medición por commit (`medicion/`)

`pytest` a secas dice si las pruebas pasan en tu copia. Los CSV con que se evalúa el rendimiento de cada historia se generan con [`medicion/pytest_history_oev.sh`](../medicion/pytest_history_oev.sh): ejecuta las pruebas **actuales** sobre el código de uno o varios commits, repite cada una y guarda los resultados en `docs/tests/1-us-XX.csv`, en el orden de la rama. No cambia de rama ni toca tus archivos: cada commit se extrae en una carpeta temporal.

| Archivo de `medicion/` | Función |
|---|---|
| `pytest_history_oev.sh` | El comando que se ejecuta. `--help` muestra todas las opciones. |
| `aislar.sh` | Reserva núcleos y levanta un PostgreSQL desechable durante la medición. Con 8 o más núcleos físicos reserva cuatro (tres para las pruebas y uno para PostgreSQL); con menos, dos. Lo llama el script. |
| `qa_*.py` | Plugins de `pytest` y ayudas que carga el script. No se ejecutan a mano. |

Los ocho archivos se necesitan entre sí: deben quedar en la misma carpeta.

**De dónde salen.** Son la parte de la herramienta QA que ejecuta las mediciones, copiada sin cambios de su versión del 29 de diciembre de 2026. Se incluye para que cualquiera pueda repetirlas. El resto de la herramienta (la interfaz y los informes) queda fuera: no hace falta para medir y tiene más código que la aplicación. Los scripts se corrigen en la herramienta y se vuelven a copiar los ocho, no se editan aquí. Por eso algunos comentarios nombran su ruta de origen, `features/runner/`, que en este repositorio es `medicion/`.

### Requisitos

- Linux con systemd y cgroup v2, al menos 4 núcleos físicos, Docker y `sudo`. No funciona en Windows ni en macOS; ahí se puede usar `pytest`.
- Un entorno virtual en `.venv/` o `venv/`, en la raíz del repositorio, con [`requirements-dev.txt`](../requirements-dev.txt). El script lo activa solo.
- La rama `main` en tu copia local. Si solo tienes otra rama: `git fetch origin main:main`.

No hace falta `.env` ni tener levantada la base de datos del proyecto.

### Preparación (una vez por equipo)

```sh
sudo bash medicion/aislar.sh --instalar
```

Copia `aislar.sh` a `/usr/local/sbin/oev-aislar` y agrega una regla en `/etc/sudoers.d/oev-aislar` para que tu usuario lo ejecute sin clave. Hay que repetirlo si `aislar.sh` cambia; el script avisa y no mide hasta entonces. Para desinstalarlo: `sudo rm /usr/local/sbin/oev-aislar /etc/sudoers.d/oev-aislar`.

### Comandos

Desde la raíz del repositorio, con tu usuario y **sin `sudo`**:

```sh
# Una prueba en el último commit de main, 2 repeticiones (para comprobar que todo funciona)
bash medicion/pytest_history_oev.sh --repo . --us us01 --commit main \
  --test test_ac1_001_visualizar_formulario --ejecuciones 2

# Una historia completa en un commit, reemplazando lo que hubiera de ese commit
bash medicion/pytest_history_oev.sh --repo . --us us01 --commit main --reemplazar

# Una historia en los commits de main que aún no están en su CSV
bash medicion/pytest_history_oev.sh --repo . --us us01

# Rehacer desde cero el CSV de una historia, en todos los commits de main
bash medicion/pytest_history_oev.sh --repo . --us us01 --reemplazar

# Todas las historias en el último commit de main
bash medicion/pytest_history_oev.sh --repo . --commit main --reemplazar \
  --us us01,us02,us03,us04,us05,us06,us07,us08,us09,us10,us11,us12,us13,us14,us15,us16,us17,us18,us19,us20

# Todas las historias desde cero, en todos los commits de main
bash medicion/pytest_history_oev.sh --repo . --reemplazar \
  --us us01,us02,us03,us04,us05,us06,us07,us08,us09,us10,us11,us12,us13,us14,us15,us16,us17,us18,us19,us20
```

| Opción | Efecto | Por defecto |
|---|---|---|
| `--repo <ruta>` | Ruta del repositorio. Obligatoria. | — |
| `--us <marcador>` | Historia que se mide (`us01`, `us02`…), o varias separadas por coma. Conviene indicarla siempre. | — |
| `--commit <ref>` | Commits o rangos (`a1b2^..c3d4` incluye ambos extremos), separados por coma. Se miden aunque ya tengan resultados. | Los que faltan en el CSV |
| `--test <nombre>` | Solo esas pruebas, separadas por coma. No toca las filas de las demás. Requiere una sola historia en `--us`. | Todas las de la historia |
| `--reemplazar` | Descarta los resultados anteriores: los de los commits indicados o, sin `--commit`, los de toda la rama. | No |
| `--ejecuciones <n>` | Máximo de repeticiones de cada prueba por commit. El ciclo QA usa siempre 5 ([qa-2, 3.1](tests/qa-2-medir-y-generar-el-informe.md#31-valores-de-la-consola)): con otro número, los resultados no se comparan con los suyos. | `5` |
| `--rama <rama>` | Rama cuyo historial se recorre. | `main` |

### Qué tener en cuenta

- **Qué código se mide:** las pruebas, `conftest.py` y `pytest.ini` salen de tu carpeta, con sus cambios sin commit. El código de la aplicación sale del commit, así que un cambio de la aplicación sin commit no se mide.
- **Repeticiones:** una prueba que pasa se repite hasta que sus dos mejores tiempos coinciden, con `--ejecuciones` como máximo. Una que falla se repite una vez para confirmarlo, o ninguna si ya fallaba igual en el commit anterior. Una omitida corre una vez, y una que da resultados distintos en un mismo commit usa todas. Por eso cada prueba puede tener un número distinto de filas. Con `MOTOR=0` delante del comando se usa el método anterior: más lento, con todas las repeticiones y una prueba a la vez.
- **Duración:** medir todas las historias en un commit toma minutos; recorrer todo `main`, horas. Conviene pedir varias historias en un mismo comando: comparten la preparación de cada commit. Con menos de 8 núcleos físicos tarda más, porque corre una prueba a la vez en lugar de tres.
- **Durante la medición**, el resto de tus programas usa los demás núcleos. Solo puede haber una medición a la vez.
- **Para detenerla:** `Ctrl+C`; el equipo se restaura solo. Se conservan los commits ya terminados, salvo al rehacer desde cero toda la rama (`--reemplazar` sin `--commit`): ahí los CSV quedan como estaban y lo medido queda en `~/pytest_history_oev_<fecha>/acumulados/`. Si quedó a medias por un corte: `sudo /usr/local/sbin/oev-aislar --restaurar`.
- **Resultados:** los CSV están en `.gitignore`, así que quedan solo en tu equipo. Cada corrida guarda además sus registros y un respaldo del CSV anterior en `~/pytest_history_oev_<fecha>/`.
- **Filas copiadas:** si un commit no cambia nada que afecte a una prueba, el script la repite menos veces y agrega una fila del commit anterior, marcada en `mensaje_error` como `Muestra copiada de <commit>`.
- **Comparaciones:** los tiempos dependen del equipo. Compara solo resultados medidos en el mismo.

## Corte de la evaluación QA

La evaluación QA de este ciclo y sus conclusiones cubren `main` **hasta el commit `485e6c5`** (`485e6c52f395c689b73628afad5bbd788138626d`, PR #95, versión `v1.0.0`, 2026-12-29): 93 commits de la primera línea.

- **Qué incluye:** el código de `main` hasta ese commit, medido con las pruebas de la rama `fix/casos-prueba`.
- **Qué no incluye:** lo que entre a `main` después. Un defecto corregido o introducido más tarde no cambia las conclusiones de este ciclo: se evalúa en el siguiente.
- **Al empezar otro ciclo**, se cambia aquí el commit antes de medir.

## Métricas y análisis cuantitativo

Las métricas de las pruebas y su análisis cuantitativo están en una **hoja de cálculo en el Drive del equipo**, no en este repositorio. Los CSV de los que salen se generan en el equipo de quien mide y Git los ignora ([Almacenamiento de Resultados CSV](#almacenamiento-de-resultados-csv)).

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
- **Medición por fases:** el tiempo se mide en `fases.ejecucion()` y `fases.verificacion()`; las consultas y la memoria, solo en `fases.ejecucion()`. `fases.setup()` y `fases.teardown()` delimitan la preparación y la limpieza para dejarlas fuera de las métricas. En pruebas que no usan la fixture `fases`, el tiempo de `call` se registra en `duracion_ejecucion` y `duracion_verificacion` queda en `0.0`.
- **Métricas capturadas por ejecución:**
  - **Tiempos por fase (CPU):** `duracion_ejecucion` y `duracion_verificacion`.
  - **Base de datos (`CaptureQueriesContext`):** `consultas_db`, `consultas_lectura` (`SELECT`), `consultas_escritura` (`INSERT`/`UPDATE`/`DELETE`), `tiempo_db_total_s`, `tiempo_db_promedio_s`, `consulta_mas_lenta_s` y `consultas_duplicadas` (consultas idénticas dentro de una misma petición, señal de un N+1).
  - **Memoria RAM (`tracemalloc`):** `memoria_peak_mb` y `memoria_final_mb`. En la medición por commit se toma solo en la primera repetición, porque `tracemalloc` alarga los tiempos.
  - **Trazabilidad:** `fecha_ejecucion`, `modulo_archivo`, `nombre_caso_prueba`, `resultado_final`, `mensaje_error`, `marcadores`, `ruta_completa` y `git_version` (hash `HEAD` de Git).

### Almacenamiento de Resultados CSV

Al finalizar la sesión (`pytest_sessionfinish`), los resultados se exportan automáticamente en `docs/tests/`, separados por historia de usuario según el marcador `@pytest.mark.usXX`:

- Pruebas con marcador `usXX` → `docs/tests/1-us-XX.csv` (ej. `@pytest.mark.us01` → `docs/tests/1-us-01.csv`).
- Pruebas sin marcador de historia → `docs/tests/otros.csv`.

Cada sesión agrega sus resultados al historial existente del archivo, así que una corrida manual de `pytest` se mezcla con la medición. Cómo reconocer y quitar esas filas está en [qa-2, 3.4](tests/qa-2-medir-y-generar-el-informe.md#34-quitar-las-filas-de-una-corrida-manual). Estos archivos CSV, junto con los documentos `docs/tests/*.md` y los comentarios en el código, sirven de entrada a la herramienta QA para auditar cobertura, trazabilidad y rendimiento histórico.
