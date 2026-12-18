# Protocolo QA: casos de prueba, ejecución histórica y auditoría

Este documento es la norma para cualquier persona o IA que diseñe casos de prueba, los implemente, los ejecute con la herramienta QA o audite sus resultados en este proyecto (sistema de reservas de la sala de grabación).

Los formatos de este protocolo no son de estilo: la herramienta QA (`qa-metricas`) lee los `.md` y los `.py` con expresiones regulares. Un encabezado mal numerado, un guion sin su comentario en el código o una etiqueta mal escrita hacen que un caso desaparezca del informe, que su salud se calcule mal o que la trazabilidad quede en rojo. Ante la duda, copiar la forma exacta de `us-01-inicio-de-sesion.md` y `us-02-solicitud-de-reserva.md`, que son la referencia.

> **Nota sobre este archivo.** Vive en `docs/tests/`, donde la herramienta busca los `.md` de las historias. Por eso no contiene ninguno de los encabezados que la herramienta usa para reconocer un `.md` de historia, y la plantilla de la sección 4.1 va anidada en una lista y con un marcador `<FIRMA>`. Los informes de auditoría (`qa-us-XX-*.md`) siguen la misma regla (ver 8.4).

---

## Contenido

1. Resumen del proceso
2. Archivos y nombres
3. Etapa 1: diseño narrativo de los casos
4. Etapa 2: las cuatro fases en el `.md` de la historia
5. Etapa 3: implementación en `.py` con correspondencia 1 a 1
6. Etapa 4: ejecución histórica con la herramienta QA
7. Etapa 5: auditoría y cruce de resultados
8. Etapa 6: informe QA (`qa-us-XX-<slug>.md`)
9. Etapa 7: Etiqueta QA y Observación QA en el `.md` de la historia
10. Protocolo de ramas y commits
11. Listas de control
12. Reglas adicionales para IAs
13. Herramientas de verificación

---

## 1. Resumen del proceso

| Etapa | Qué se hace | Entrada | Salida |
| --- | --- | --- | --- |
| 1 | Diseñar los casos de prueba en forma narrativa, `Título (objetivo)`, cubriendo cada criterio de aceptación | Historia de usuario y criterios de aceptación del backlog | Índice de casos `[NNN]` bajo cada `ACn` en `docs/tests/us-XX-<slug>.md` |
| 2 | Definir las 4 fases de cada caso (Setup, Ejecución, Verificación, Teardown) | Índice de casos | Un bloque por caso en el mismo `.md` |
| 3 | Implementar cada caso en Python, con un comentario idéntico por cada guion de las fases | Fases del `.md` | `src/<modulo>/tests/test_<tema>.py` |
| 4 | Ejecutar las pruebas de la rama local sobre el historial de commits de `main` con la Consola Pytest de la herramienta | `.md` y `.py` de la rama local | `docs/tests/1-us-XX.csv` e `informe_us-XX_<hash>.md` |
| 5 | Cruzar CSV, informe, `.md`, `.py`, código de `main` e historia git | Todo lo anterior | Diagnóstico por test |
| 6 | Redactar el informe de auditoría para QA | Diagnóstico | `docs/tests/qa-us-XX-<slug>.md` |
| 7 | Escribir Etiqueta QA y Observación QA de cada caso para el desarrollador | Diagnóstico | Campos 6 y 7 de cada caso en `us-XX-<slug>.md` |

Las etapas 1 a 3 las hace quien escribe las pruebas. Las etapas 4 a 7 las hace el QA (persona o IA). Todo ocurre en una rama local (sección 10).

---

## 2. Archivos y nombres

| Archivo | Ruta y nombre | Lo escribe | Se versiona |
| --- | --- | --- | --- |
| Documento de la historia | `docs/tests/us-XX-<slug>.md` (ej. `us-02-solicitud-de-reserva.md`) | Autor de las pruebas; la herramienta y el QA escriben los campos 5 a 8 | Sí |
| Pruebas | `src/<modulo>/tests/test_<tema>.py` (ej. `src/solicitudes/tests/test_solicitud_reserva.py`) | Autor de las pruebas | Sí |
| Ayudas compartidas | `src/utiles_pruebas.py` (no es un archivo de pruebas; el runner lo copia en cada commit, ver 6.1) | Autor de las pruebas | Sí |
| Instrumentación y métricas | `src/conftest.py` (fixture `fases`, exportación CSV) | Solo con acuerdo del equipo: cambia la comparabilidad del historial | Sí |
| Marcador de la historia | `pytest.ini`, sección `markers` (ej. `us02: Pruebas de la Historia de Usuario US-02 (...)`) | Autor de las pruebas | Sí |
| Índice de historias | `docs/pruebas.md`, tabla "Historias de Usuario y Suites" | Autor de las pruebas | Sí |
| Resultados de ejecución | `docs/tests/1-us-XX.csv` | Solo `conftest.py` y la herramienta. Nunca a mano | No (`*.csv` está en `.gitignore`) |
| Informe de la herramienta | `docs/tests/informe_us-XX_<hash7>.md`, con `<hash7>` el último commit de `main` medido | Herramienta QA (descarga Markdown) | Sí |
| Informe de auditoría QA | `docs/tests/qa-us-XX-<slug>.md`, con el mismo `<slug>` que el `.md` de la historia | QA | Sí |

Reglas de nombre:

- `XX` son siempre dos dígitos (`us-03`, no `us-3`). El marcador de pytest no lleva guion: `us03`.
- `<slug>` es el título de la historia en minúsculas, sin tildes, con guiones (`us-15-checkout-de-constancia`).
- Un único `.md` de historia por historia en `docs/tests/`. Si hay dos que la herramienta reconozca como de la misma historia, se queda con el que documenta más casos.

---

## 3. Etapa 1: diseño narrativo de los casos

### 3.1. De dónde salen

La historia (*Como / Quiero / Para*) y sus criterios de aceptación vienen del backlog definido en fases previas del proyecto. Se copian **literalmente**: no se reescribe el texto del criterio ni se renumera. Si la numeración tiene huecos (US-02 salta de AC1 a AC3), se conserva el hueco y se deja anotado en el informe QA.

### 3.2. Formato del índice

Bajo cada criterio, un caso por línea, con el formato `descripción (detalle)`:

```markdown
- **AC3: Inicio de sesión exitoso:** Si las credenciales son correctas, el sistema debe redirigir al usuario al panel principal de reservas.
  - **[001]:** Inicio de sesión exitoso con credenciales válidas y redirección al panel principal (confirmar el flujo principal donde un solicitante válido accede directamente a su espacio de reservas)
  - **[002]:** Creación, persistencia y cierre efectivo de la sesión (garantizar que la autenticación se mantiene en las vistas protegidas y se revoca por completo al cerrar sesión)
```

- **Descripción:** qué situación se prueba, en una frase nominal.
- **Detalle (entre paréntesis):** para qué, es decir, qué riesgo cubre o qué garantiza. Empieza con un verbo en infinitivo: *confirmar, garantizar, asegurar, verificar, impedir, prevenir, comprobar, validar*.
- Numeración `[001]`, `[002]`, ... reiniciada en cada criterio. El identificador completo del caso es `ACn-NNN`.
- Sangría exacta: el criterio empieza con `- `, el caso con dos espacios y `- `.

### 3.3. Cómo elegir los casos

El objetivo es cubrir **todo** el criterio con el menor número de casos que todavía puedan fallar por razones distintas. Se prefiere un caso bien redactado a varios que midan lo mismo.

Recorrer, para cada criterio, estas preguntas. Cada respuesta "sí" es candidata a un caso:

1. **Flujo principal:** ¿cuál es el camino feliz que el criterio describe? Siempre es el `[001]`.
2. **Presencia y semántica:** si el criterio menciona campos, textos o botones, ¿existen, con su etiqueta, su `<label for>` y sus atributos?
3. **Valores límite:** ¿hay un umbral, un máximo, un plazo? Probar justo antes y justo en el límite.
4. **Entradas inválidas en servidor:** ¿qué pasa si se eluden los controles del navegador (vacío, mal formado, fuera de rango, identificador manipulado)?
5. **Acceso y permisos:** ¿quién no debería poder hacerlo (sin sesión, otro rol, otro dueño)?
6. **Seguridad:** CSRF, enumeración de cuentas, redirección abierta, inyección de HTML o SQL, según aplique al criterio.
7. **Estado y concurrencia:** ¿qué pasa si el estado cambia a mitad del flujo, si se reenvía, si se hace doble clic?
8. **Persistencia y atomicidad:** ¿queda guardado exactamente lo esperado, y nada a medias si falla?
9. **Configuración:** si el criterio depende de un parámetro del administrador, ¿responde al valor configurado y no a uno fijo?

Reglas para no inflar la batería:

- **Un caso, un comportamiento.** Si dos candidatos fallarían por el mismo defecto, son el mismo caso: se fusionan y el caso verifica las variantes en su fase 3 (ej. US-01 AC4-005 agrupa "campos vacíos o incompletos").
- **No partir por campo** cuando la regla es la misma para todos los campos. Sí partir cuando la regla cambia (obligatorio frente a opcional).
- **No repetir entre criterios.** Si una comprobación pertenece a otro criterio, va allí.
- **No probar lo que no pide el criterio** salvo que sea un riesgo de seguridad evidente del mismo flujo. Lo demás se anota como sugerencia de cobertura en el informe QA (sección "Falsos negativos").
- **Cada caso debe poder fallar.** Si no se imagina un defecto realista que lo haga fallar, el caso sobra o su oráculo es débil.
- Lo que aún no existe en el sistema se documenta igual y se implementa con `pytest.skip("Pendiente de implementación")` (ver 5.5).

---

## 4. Etapa 2: las cuatro fases en el `.md` de la historia

### 4.1. Estructura del documento

La plantilla va anidada en esta lista para que la herramienta no confunda este archivo con una historia: al copiarla, las líneas empiezan en la columna 0 (sin los dos espacios de sangría) y `<FIRMA>` se reemplaza por el texto `Firma Implementación:` en negrita, escrito igual que en `us-01`: dos asteriscos, ese texto con los dos puntos dentro, y dos asteriscos.

- Plantilla:

  ```markdown
  # Documentación de Pruebas: US-XX: <Título de la historia>

  ## Historia de Usuario
  > **Como** <rol>,
  <br>
  > **Quiero** <acción>,
  <br>
  > **Para** <beneficio>.

  ---

  **Ruta Implementación:** `src/<modulo>/tests/test_<tema>.py`

  ## Criterios de Aceptación
  - **AC1: <Nombre del criterio>:** <Texto literal del criterio.>
    - **[001]:** <Descripción> (<detalle>)
    - **[002]:** <Descripción> (<detalle>)

  ---

  ## Casos de Prueba

  ### [AC1-001]
  > <FIRMA> `test_ac1_001_<descripcion_en_snake_case>`

  1. **Setup (Precondiciones):**
      - ===================
      - <Precondición concreta.>
      - ===================
  2. **Ejecución (Pasos a seguir):**
      - ===================
      - <Acción concreta.>
      - ===================
  3. **Verificación (Resultado Esperado / Oráculo):**
      - ===================
      - <Aserción observable.>
      - ===================
  4. **Teardown (Postcondiciones/Limpieza):**
      - ===================
      - <Limpieza concreta.>
      - ===================

  #### Notas:
  >

  ### [AC1-002]
  ...
  ```

Detalles que la herramienta exige:

| Elemento | Forma exacta | Por qué importa |
| --- | --- | --- |
| Título | `# Documentación de Pruebas: US-XX: <Título>` | De ahí saca el número de historia para asociar `.md`, `.csv` y `.py` |
| Ruta | `**Ruta Implementación:**` seguido de la ruta relativa entre comillas invertidas | Asocia el `.py`; con `/`, nunca `\` |
| Encabezado de caso | `### [ACn-NNN]`, sin texto después | Separa los casos; el id se pasa a `acn_nnn` para unirlo con el test |
| Firma | `test_acn_nnn_<descripcion>`: el nombre exacto de la función en el `.py` | Une el caso con su función y con sus filas del CSV |
| Campos | `1.` a `8.` con el texto en negrita exactamente como en la tabla de 4.2 | La herramienta busca cada campo por su texto |
| Guiones de las fases | Cuatro espacios, `- `, texto | Cada guion se busca como comentario en el código (sección 5) |
| Separadores | `- ===================` | Agrupan visualmente; no son pasos y no necesitan comentario |
| Notas | `#### Notas:` y en la línea siguiente `> <texto>` (o `>` solo si no hay nota), precedido de una línea en blanco | Es la descripción del caso en el informe |

Lo que **rompe** un caso:

- Una línea `---` o cualquier encabezado `##` o `###` dentro del bloque de un caso: la herramienta corta el caso ahí y pierde los campos siguientes.
- Cambiar el texto de los encabezados de campo (por ejemplo `3. **Verificación:**`).
- Tabular con tabuladores en vez de espacios, o usar `*` en un caso y `-` en otro dentro del mismo archivo.

### 4.2. Campos de un caso y quién los escribe

| Campo (texto exacto) | Obligatorio | Lo escribe | Contenido |
| --- | --- | --- | --- |
| `1. **Setup (Precondiciones):**` | Sí | Autor | Estado previo: clientes HTTP, usuarios, roles, datos, parámetros |
| `2. **Ejecución (Pasos a seguir):**` | Sí | Autor | Solo la acción bajo prueba y el parseo de su respuesta |
| `3. **Verificación (Resultado Esperado / Oráculo):**` | Sí | Autor | Aserciones observables: código HTTP, HTML, sesión, correos, base de datos |
| `4. **Teardown (Postcondiciones/Limpieza):**` | Sí | Autor | Limpieza explícita de todo lo creado o usado |
| `5. **Ajustes de gráficos (Parámetros manuales):**` | No | La herramienta, cuando el QA fija a mano objetivo, máximo, mínimo o umbrales de un gráfico (ej. `- duracion_ejecucion: obj=0.0237, max=0.02931`) | No se escribe a mano |
| `6. **Etiqueta QA (Prioridad):**` | Tras la auditoría | QA | Una sola línea: `- Crítica`, `- Alta`, `- Media`, `- Baja`, `- Sano` u `- Omitido` (sección 9) |
| `7. **Observación QA (Comentario):**` | Tras la auditoría | QA | Para el desarrollador (sección 9) |
| `8. **Etiquetas:**` | No | La herramienta las agrega; el QA puede negarlas con `!` | `sin_db`, `sin_passed`, `!sin_db`, `!sin_passed` |
| `#### Notas:` | Sí (puede ir vacío) | Autor o QA | Contexto técnico del caso, qué fiscaliza o por qué falla hoy |

Orden fijo: 1, 2, 3, 4, (5), (6), (7), (8), línea en blanco, `#### Notas:`. Los campos opcionales que no existen simplemente no aparecen; no se renumeran los demás.

Las etiquetas del campo 8:

- `sin_db`: la herramienta la agrega si `consultas_db` y `tiempo_db_total_s` valen 0 en todas las repeticiones PASSED. Las métricas de base de datos pasan a "no aplica".
- `sin_passed`: la agrega si el test no tiene ninguna repetición PASSED en todo el historial. **Excluye el test de la salud global y del informe.**
- `!etiqueta`: la herramienta no la verifica ni la aplica. `!sin_passed` se usa cuando el test falla siempre por un defecto real del código: así entra a la salud con 0 y aparece en el informe (ver 7.3).
- La herramienta solo verifica las etiquetas que no están escritas. Una etiqueta escrita a mano, afirmada o negada, se respeta.

### 4.3. Cómo escribir los guiones

Cada guion de las fases 1 a 4 es **una acción concreta y verificable en el código**, que tendrá un comentario idéntico en el `.py`.

- **Granularidad:** un guion por paso que tenga su propia línea (o pocas líneas) de código. Si un guion necesita tres aserciones independientes, son tres guiones. Un guion puede continuar la frase del anterior (`- Existe <label for="username">` / `- con texto "Correo electrónico"`), como en US-01.
- **Literales:** los textos, nombres de campo, códigos HTTP y mensajes esperados se escriben tal cual, entre comillas invertidas o dobles: `"Iniciar sesión"`, `200 OK`, `name="password"`.
- **Rutas:** se nombra la ruta resuelta (`/solicitante/entrar/`) y en el código se resuelve con `reverse()` o `url()` por nombre de vista.
- **Semántica HTML:** se localiza primero el `<label>` por su `for`, se verifica su texto y luego se busca el `<input>` cuyo `id` coincide. Nunca al revés (detalle en `docs/pruebas.md`, sección 2.3).
- **Setup separa lo que se mide de lo que no:** todo lo que no es la acción bajo prueba (crear usuarios, crear la fila de `Parametros`, iniciar sesión, recorrer pasos previos del asistente) va en Setup. Si va en Ejecución, sus consultas, tiempo y memoria se cuentan como si fueran de la funcionalidad (en US-01, la primera carga de `Parametros` dentro de Ejecución sumaba un `INSERT` que no era del ingreso).
- **Ejecución no verifica y Verificación no ejecuta:** nada de `assert` en Ejecución ni peticiones HTTP en Verificación. Si la verificación necesita consultar la base de datos, la consulta es parte de la verificación, no una nueva acción.
- **Teardown explícito:** cerrar sesión o limpiar cookies de cada cliente HTTP y eliminar lo creado. No se deja vacío ni con `pass`.
- **Sin dependencia de la fecha:** si el caso depende del día de ejecución (semana pedible, plazos), la fecha se fija en Setup y se nombra en el guion. Nada de aserciones condicionales del tipo "si la fecha cae en el mes, verificar...".
- **Estados posibles:** el Setup no crea estados que el modelo rechazaría (ej. `Bloque` con `dia=5` creado con `objects.create`, que salta la validación). Si hace falta un estado límite, se crea por la vía que usaría el sistema.

---

## 5. Etapa 3: implementación en `.py` con correspondencia 1 a 1

### 5.1. Estructura del archivo

```python
"""US-XX: <Título de la historia>."""

import pytest

from utiles_pruebas import cerrar, cliente, crear_usuario, dom, eliminar, url

pytestmark = [pytest.mark.django_db, pytest.mark.usXX]


# ---------------------------------------------------------------------------
# AC1 — <Nombre del criterio>
# ---------------------------------------------------------------------------

def test_ac1_001_<descripcion>(fases):
    """[AC1-001] <Descripción del índice> (Happy Path si corresponde)."""
    with fases.setup():
        # <guion 1 de Setup, texto idéntico>
        ...

    try:
        with fases.ejecucion():
            # <guion 1 de Ejecución, texto idéntico>
            ...

        with fases.verificacion():
            # <guion 1 de Verificación, texto idéntico>
            assert ...
    finally:
        with fases.teardown():
            # <guion 1 de Teardown, texto idéntico>
            ...
```

- `pytestmark` con `django_db` y el marcador de la historia. Sin el marcador, las filas van a `docs/tests/otros.csv` y la herramienta no las asocia.
- Nombre de la función idéntico a la firma del `.md`. Docstring con el id entre corchetes y la descripción del índice.
- Setup fuera del `try`; Ejecución y Verificación dentro; Teardown en `finally`, para que se ejecute y se mida aunque falle una aserción.
- Las ayudas comunes (crear usuarios y áreas, leer HTML, cerrar sesión, eliminar) vienen de `src/utiles_pruebas.py`; ningún archivo de pruebas las vuelve a definir. Si una variable local del test se llama igual que la ayuda (`bloque`, `url`…), se importa con alias (`from utiles_pruebas import bloque as _bloque`), como en US-02. Las ayudas propias de una sola historia van al principio de su archivo, con prefijo `_`.

### 5.2. Correspondencia guion ↔ comentario

La herramienta toma cada guion de las fases 1 a 4 y lo busca como comentario `#` dentro de la función del test. Para cada guion muestra:

| Estado | Significado |
| --- | --- |
| ✓ | Está como comentario y tiene código ejecutable debajo |
| ? | Está como comentario, pero debajo no hay código (o solo `pass`, `...` o `pytest.skip("Pendiente...")`) |
| ✕ | No está como comentario en la función |

Reglas:

- **Mismo texto.** La comparación ignora mayúsculas y espacios repetidos, y en un segundo intento ignora `*`, `_`, comillas invertidas y la puntuación final. No hay que contar con eso: se copia el guion tal cual, con sus comillas invertidas y su punto final.
- **Misma fase.** El comentario de un guion de Verificación va dentro de `with fases.verificacion():`. La herramienta prefiere la coincidencia en la fase correcta.
- **Mismo orden.** Los comentarios aparecen en el orden de los guiones.
- **Código debajo de cada comentario.** El código de un paso va entre su comentario y el del paso siguiente.
- **Los separadores** `- ===================` no se comentan.
- Comentarios adicionales que no son guiones están permitidos, pero no deben repetir el texto de un guion de otra fase.
- Si se cambia un guion, se cambia el comentario en el mismo commit, y viceversa. Lo mismo vale para el QA cuando corrige una prueba (sección 8).

### 5.3. Oráculos

- **Literales en las aserciones.** Los textos esperados se escriben en el test (`assert label["texto"] == "Correo electrónico"`), no se leen de formularios, modelos o constantes del código bajo prueba. Si el oráculo depende del código, un cambio accidental en el código cambia también lo esperado y la prueba no lo ve.
- **Literales de lo que todavía no existe.** Si el caso se escribe antes que la funcionalidad, su oráculo dice qué se acepta o se rechaza sin el texto exacto. Quien implementa la funcionalidad escribe los literales en el caso (`.md` y `.py`) en el mismo pull request, antes de medir, y QA los revisa en ese pull request (ADR-G-14).
- **El oráculo es el criterio, no la implementación.** Si el código actual hace algo distinto a lo que pide el criterio, la prueba espera lo que pide el criterio y falla. No se ajusta la prueba al defecto (en US-02, el oráculo de AC6-003 llegó a repetir el mensaje erróneo del código).
- **Aserciones con mensaje** cuando el fallo no se explica solo: `assert campo is not None, "El formulario no ofrece un campo de requerimientos"`. El mensaje llega a la columna `mensaje_error` del CSV y es lo que el QA lee para decidir si un fallo es un defecto (7.3).

### 5.4. Pensar en el historial

La herramienta ejecuta las pruebas **actuales** de la rama local sobre **cada commit anterior** de `main`. Una prueba que solo funciona con el código de hoy produce fallos "por anacronismo" en todos los commits viejos, que ensucian el historial y retrasan el primer PASSED.

- Preferir la interfaz pública: peticiones HTTP, rutas por nombre de vista, el HTML devuelto.
- Evitar que las ayudas dependan de campos o funciones recientes si no hace falta. Si es inevitable, el QA lo clasifica como anacronismo (7.2), no como defecto.
- En `src/utiles_pruebas.py`, los modelos se importan **dentro de cada función**, nunca al principio del archivo: lo importan todas las historias, y un modelo que todavía no existe en un commit antiguo haría fallar la colección de todas, aunque sus pruebas no lo usen. Por la misma razón, una ayuda no envía campos opcionales recientes cuando vienen vacíos (`crear_area` sin `nota`, `crear_usuario` sin nombre) y salta los modelos que aún no existen (`eliminar`).
- No importar en el nivel del módulo cosas que no existían cuando la historia empezó, si se pueden importar dentro de la función que las usa.

### 5.5. Casos sin implementar, en espera o que fallan en `main`

| Situación | Qué se hace | Etiqueta resultante |
| --- | --- | --- |
| La funcionalidad no existe todavía | Las 4 fases se escriben completas. En Ejecución, `pytest.skip("Pendiente de implementación")` | `sin_passed` (la agrega la herramienta) |
| El equipo no ha decidido el comportamiento | Decorador `@pytest.mark.decision_pendiente`; se salta salvo con `--run-decision-pendiente` | `sin_passed` |
| El test documenta un defecto real | Se deja activo, igual que cualquier otro test: nunca se comenta ni se salta. Falla en `main` (también en el CI) hasta que se corrija el código | `!sin_passed` si el QA lo decide en la auditoría (7.3) |
| QA decide sacar el test de la salud | Etiqueta QA `Omitido` desde la herramienta, que agrega `@pytest.mark.skip` | Omitido |

Nunca se agrega `@pytest.mark.skip` a mano: lo agrega y lo quita la herramienta al poner o cambiar la etiqueta Omitido.

### 5.6. Registro de una historia nueva

1. Marcador en `pytest.ini` (`usXX: Pruebas de la Historia de Usuario US-XX (<Título>)`).
2. Fila en la tabla de `docs/pruebas.md` con el documento, la implementación y el marcador.
3. Verificar la correspondencia 1 a 1 con el script de 13.1 antes del commit.

---

## 6. Etapa 4: ejecución histórica con la herramienta QA

### 6.1. Qué hace la Consola Pytest

La herramienta vive en `qa-metricas/` (repositorio aparte). Su pestaña Consola Pytest ejecuta `features/runner/pytest_history_oev.sh`, que:

- toma las pruebas, `conftest.py` y ayudas **de la rama local** (el árbol de trabajo). Las rutas fijas son `pytest.ini`, `src/utiles_pruebas.py` (variable `ARCHIVOS_FIJOS` del script, porque no es un archivo de pruebas y el descubrimiento no lo toma) y todo lo que el descubrimiento reconoce como prueba (`test_*.py`, `conftest.py`, carpetas `tests`). `--listar` muestra la lista;
- las aplica sobre cada commit de la primera línea de `main` (por defecto la rama configurada en `features/runner/config.json`), sin tocar `main` ni la rama local;
- repite cada test varias veces por commit (valor `ejecuciones` del mismo archivo) y escribe las filas en `docs/tests/1-us-XX.csv` en orden cronológico.

Así se puede trabajar en una rama propia y medir el código de `main` sin afectar el desarrollo.

Requisito de una sola vez: instalar el aislador con `sudo bash features/runner/aislar.sh --instalar`. Después, el script se ejecuta **sin** `sudo`.

### 6.2. Opciones según la situación

| Situación | Opciones |
| --- | --- |
| Primera medición de la historia, o cambió `conftest.py` | `--us usXX --reemplazar` (rehace todo el CSV) |
| Cambió una ayuda de `src/utiles_pruebas.py` que corre en Ejecución (`post_horario`, `enviar_solicitud`…) | `--us usXX --reemplazar` en **cada** historia que la usa |
| Llegaron commits nuevos a `main` | `--us usXX` (solo agrega los commits que faltan) |
| Se corrigió o agregó un test | `--us usXX --test <nombre> --reemplazar` (rehace solo ese test en toda la rama) |
| Revisar un tramo concreto | `--us usXX --commit A^..B --test <nombre>` |

### 6.3. Cuidados

- **Ejecutar `pytest` a mano también escribe en el CSV** (`pytest_sessionfinish` agrega filas siempre). Antes de una prueba manual, respaldar `docs/tests/1-us-XX.csv` y restaurarlo después.
- **El CSV no se edita a mano**: no se borran filas, no se corrigen valores. Si está mal, se regenera.
- Las filas generadas con otra configuración de `conftest.py` (por ejemplo, antes del hasher MD5) no son comparables con las nuevas: regenerar con `--reemplazar`. Lo mismo vale para un cambio en una ayuda compartida que corre en Ejecución: cambia lo medido en todas las historias que la usan.
- **Un CSV con todas sus filas en `ERROR` y métricas en 0 no es una medición**: son filas que el runner escribe cuando pytest no llegó a ejecutar nada. Revisar el log del commit en `~/pytest_history_oev_*/logs/` (pytest corre con `--tb=no`; el detalle se ve ejecutando la colección a mano). Causas vistas: la BD del aislador sin conexión (interfaz `docker0` caída) y un import que no existe en los commits de `main` (por ejemplo, `utiles_pruebas.py` antes de ser ruta fija). No se audita: se corrige la causa y se regenera.

### 6.4. Del CSV al informe

1. Cargar la historia en la herramienta (ruta del proyecto → historia). La herramienta asocia `.md`, `.csv` y `.py` por el número de historia, las firmas y la ruta de implementación.
2. Al cargar, la herramienta verifica las etiquetas no escritas y agrega `sin_db` y `sin_passed` en el campo 8 de los casos que correspondan. Revisar ese cambio en el `.md` antes de seguir.
3. Revisar la trazabilidad (✓ / ? / ✕) de cada caso. Todo ✕ o ? es una corrección pendiente de la etapa 3.
4. Descargar el informe en Markdown y guardarlo como `docs/tests/informe_us-XX_<hash7>.md`, donde `<hash7>` es el último commit de `main` incluido en el CSV.

Cómo calcula la salud la herramienta (resumen; el detalle está en la sección "Metodología" de cada informe):

- Salud de una métrica (0 a 100) = posición del último valor entre un objetivo (la mediana histórica de los commits PASSED, por defecto) y el máximo histórico.
- Tiempos con tolerancia fija (`PISO`), memoria y tiempos de base de datos con tolerancia estimada (2σ), **conteos de consultas sin tolerancia**.
- Salud del test = promedio de sus métricas aplicables. Salud global = promedio de los tests, sin los `sin_passed` ni los Omitido.
- Las consultas duplicadas son una métrica absoluta: no entran en la salud, pero salen en el "top 10" del informe.

---

## 7. Etapa 5: auditoría y cruce de resultados

La salud del informe dice "este test cambió respecto de su propio historial". No dice "el código tiene un defecto". El trabajo del QA es separar una cosa de la otra cruzando:

- el CSV (`docs/tests/1-us-XX.csv`): valores por commit y mensajes de error;
- el informe (`informe_us-XX_<hash7>.md`): salud, mapa de calor, métricas débiles, duplicadas;
- el `.md` de la historia y el `.py`: qué pretende probar el caso y qué prueba de verdad;
- el código de `main` y `git log`: qué commit causó cada salto y si toca la historia.

### 7.1. Procedimiento por test

1. Anotar la salud del test y sus métricas bajas.
2. Para cada métrica baja, ubicar el commit del salto (script 13.2) y mirar qué toca (`git show --stat <hash>`).
3. Clasificar el salto:

   | Código | Causa | Va a |
   | --- | --- | --- |
   | `R-n` | Costo o defecto **real** del código de esta historia | Observación QA del caso (Baja, o más si es grave) |
   | `X-n` | Código de **otra historia** que se ejecuta dentro del test (avisos, middleware, cambios de modelo compartidos) | Solo informe QA. El caso queda Sano |
   | `V-n` | Costo **necesario** de esta historia: lo exige un criterio | Solo informe QA. El caso queda Sano |
   | `FP-n` | Artefacto de la **metodología**: tolerancia, ventana de referencia, memoria global, anacronismo, muestras copiadas | Solo informe QA, con la corrección propuesta para la prueba o la herramienta |

4. Revisar la prueba en sí (riesgo de falso positivo o negativo de la propia prueba): ¿el oráculo puede fallar por algo distinto del defecto?, ¿mide en Ejecución cosas de Setup?, ¿depende de la fecha?, ¿crea estados imposibles?, ¿repite el error del código?, ¿realmente ejerce el escenario que dice (ej. el token CSRF manipulado de US-01 AC1-002 que nunca llegaba a validarse)?
5. Decidir la etiqueta QA del caso (sección 9).

### 7.2. Falsos positivos ya conocidos

Antes de buscar causas nuevas, descartar estas, ya vistas en auditorías anteriores:

- Métricas de conteo sin tolerancia: +1 consulta puede llevar la métrica a 0.
- `SAVEPOINT` y `RELEASE` de `transaction.atomic()` contados como consultas.
- Duplicadas contadas entre peticiones distintas dentro del mismo test.
- Memoria penalizada por saltos globales del proyecto de 1 a 10 KB.
- Ventanas de referencia distintas según cuándo empezó a pasar cada test (un 100 con pocos commits puede ser "por construcción").
- Anacronismo: fallos por `ImportError`, `FieldError`, `NoReverseMatch`, `TypeError` del constructor de un modelo o errores de colección en commits anteriores a la funcionalidad.
- Fallos por cambio de requisito o de formato en un tramo intermedio.
- Escalón de la tolerancia de tiempo: +40 % puede dar 100 y +32 % puede dar 7.
- Muestras copiadas del commit anterior cuando el código del que depende el test no cambió.
- Fechas del informe de ejecución, no de commit.

### 7.3. `sin_passed`: ¿falta la funcionalidad o está mal?

`sin_passed` mezcla dos cosas distintas, y la segunda queda oculta si no se revisa:

1. Ver los mensajes de error por commit (script 13.3).
2. Descartar el tramo anacrónico (errores de importación, campos o rutas inexistentes, colección).
3. Si desde ahí hasta el último commit falla **siempre la misma aserción del oráculo** (aunque cambie el formato del mensaje en un tramo intermedio), es un **defecto real**: cambiar a `!sin_passed` y escribir Etiqueta y Observación QA.
4. Si el test está en `skip` ("Pendiente de implementación") y no tiene ninguna fila FAILED, la funcionalidad **no existe**: queda `sin_passed`, con observación solo si el criterio la exige (prioridad según su peso en la historia). No se usa Omitido.

### 7.4. Reproducir antes de afirmar

Todo defecto que se reporte al desarrollador se confirma de una segunda forma, además del fallo del test: leyendo el código de `main` (archivo y función), reproduciéndolo con la app levantada (`curl`) o con un script que no pase por pytest. La forma de reproducirlo queda en la sección 7 del informe QA.

---

## 8. Etapa 6: informe QA (`qa-us-XX-<slug>.md`)

El informe QA es para QA y para quien mantiene las pruebas y la herramienta. Contiene todo lo que **no** es un defecto del código: qué parte del informe no se puede creer, por qué, cómo comprobarlo y cómo corregir la prueba o la herramienta.

### 8.1. Encabezado

```markdown
# Auditoría QA de US-XX: falsos positivos y fiabilidad del informe `<hash7>`

| Campo | Valor |
| --- | --- |
| Historia | US-XX <Título> |
| Informe auditado | `docs/tests/informe_us-XX_<hash7>.md` (salud global NN/100, N tests incluidos, M excluidos por `sin_passed`) |
| Datos | `docs/tests/1-us-XX.csv`: N filas, N tests, N commits (primera línea de `main`, de `<primer hash>` a `<hash7>`) |
| Código bajo prueba | `main` en `<hash7>`. La rama `<rama local>` solo cambia pruebas, `conftest.py` y documentación |
| Documentación de casos | `docs/tests/us-XX-<slug>.md` (ahí quedan la Etiqueta QA y la Observación QA de cada caso, para el desarrollador) |
| Fecha | AAAA-MM-DD |

Este documento es para QA. Las observaciones del `.md` de la historia hablan solo de defectos reales del código y de cómo corregirlos. Aquí está el resto: qué parte del informe no se puede creer, por qué, cómo comprobarlo y cómo corregir la prueba o la herramienta.
```

### 8.2. Secciones, en este orden

1. **`## 1. Conclusiones`**: lista numerada, de lo más importante a lo menos. Cada punto empieza con una frase en negrita que se entiende sola. Siempre se dice cuántos `sin_passed` eran defectos reales, cuál es la mayor causa de la salud baja y cuánto cambia la salud global con los `!sin_passed`.
2. **`## 2. Criterios usados`**: definiciones de falso positivo, falso negativo, riesgo de falso positivo y "¿Refleja la realidad?" (copiar las de abajo), y la lista de causas `R-n`, `X-n` y `V-n` de esta historia con su evidencia (commit, función, conteo de consultas).
   ```markdown
   - **Falso positivo (FP):** un hallazgo del informe (fallo, puntuación baja o métrica en rojo) que no corresponde a un defecto del código de US-XX. Incluye artefactos del entorno de pruebas, de la metodología o de código de otras historias medido dentro del test.
   - **Falso negativo (FN):** el informe o la prueba no muestran un problema que sí existe.
   - **Riesgo de FP:**
     - Alto: la puntuación del test está dominada por un FP.
     - Medio: hay un hallazgo real, pero su severidad está exagerada.
     - Bajo: la puntuación se puede tomar tal cual.
   - **¿Refleja la realidad?:** compara la salud asignada con lo que se observa al cruzar el CSV, el código de `main` y la historia git.
   ```

3. **`## 3. Matriz por test`**: una fila por caso, todos los casos.

   | Caso | Salud | Riesgo FP | ¿Refleja la realidad? | Motivo | Etiqueta QA |
   | --- | --- | --- | --- | --- | --- |
   | AC1-001 | 80 | Alto | No, subestima | Consultas 35 → 43 por `da01bef` +2 (X-1) y `d7a12ff` +5 (V-1). | Sano |

   - Salud: la del mapa de calor del informe, o `excluido` si es `sin_passed`.
   - Riesgo FP: `Alto` (la puntuación está dominada por un falso positivo), `Medio` (hallazgo real con severidad exagerada), `Bajo` (se puede tomar tal cual), `Ninguno desde <commit>` o `—`.
   - ¿Refleja la realidad?: `Sí`, `Sí en dirección`, `Sí, por ventana`, `Parcial`, `No, subestima`, `Sobreestima`, `No: oculta un defecto`, `Sí (no implementado)`.
   - Motivo: cifras concretas (antes → después, commit, causa con su código).
   - Etiqueta QA: la misma que se escribe en el `.md`; si cambia el campo 8, se agrega (`Alta, !sin_passed`).
   - Al final, una línea con el total y la distribución de etiquetas.
4. **`## 4. Falsos positivos y riesgos de la metodología`**: un `### FP-n. <título>` por cada causa, con los apartados **Qué pasa**, **Tests afectados**, **Evidencia**, **Cómo comprobarlo** y **Cómo solucionarlo**. Aquí van las correcciones de las **pruebas** con riesgo de falso positivo: qué guion cambia, con el texto nuevo, recordando que se cambia igual en el `.md` y en el `.py`.
5. **`## 5. Falsos negativos`**: `### FN-n` con lo que el informe o las pruebas no muestran: `sin_passed` que ocultaban defectos (tabla: caso, aplicable desde, mensaje del último tramo, causa en `main`, prioridad), escenarios no cubiertos, coberturas parciales, dependencia de la fecha.
6. **`## 6. Cambios aplicados al .md de la historia`**: qué se escribió (distribución de etiquetas, `sin_passed` que pasaron a `!sin_passed`), cómo se verificó con la herramienta y cuánto cambia la salud global.
7. **`## 7. Cómo verificar`**: scripts y comandos reproducibles para cada afirmación con cifras (los de la sección 13 sirven de base). Avisar al principio que ejecutar `pytest` agrega filas al CSV.

### 8.3. Redacción

- Cada cifra sale del CSV, del informe o de una medición descrita en la sección 7 del informe. No se estima ni se redondea sin decirlo.
- Los commits se citan con 7 caracteres entre comillas invertidas, y cuando importa la posición, con su número de orden en la rama (`8d11c4c` (commit 38)).
- Un falso positivo que aparece en varios tests se describe una vez como `FP-n` y en la matriz solo se referencia.
- Si una conclusión depende de una suposición, se dice cuál y cómo comprobarla.

### 8.4. Lo que el informe QA no puede contener

Igual que este archivo, el informe QA vive en `docs/tests/` y no debe parecer un `.md` de historia. No puede tener, al comienzo de una línea, los encabezados de segundo nivel de Historia de Usuario, Criterios de Aceptación o Casos de Prueba, ni encabezados de caso con la forma `### [ACn-NNN]`, ni la negrita de la firma de implementación en ningún lugar. Los casos se nombran como `AC1-003`, sin corchetes ni almohadillas.

---

## 9. Etapa 7: Etiqueta QA y Observación QA en el `.md` de la historia

Estos dos campos son para el **desarrollador**. Hablan solo de defectos reales del código bajo prueba y de cómo corregirlos. Lo que es de la metodología, de la herramienta o de las pruebas va en el informe QA.

Se pueden escribir desde la herramienta (botón "Observación QA" del espacio de trabajo del test) o a mano respetando el formato. Todos los casos llevan los dos campos al cerrar la auditoría, incluidos los Sano.

### 9.1. Prioridades

Una sola etiqueta por caso, escrita exactamente así:

| Etiqueta | Cuándo | Ejemplos reales |
| --- | --- | --- |
| `Crítica` | El defecto anula un control de seguridad, expone datos o permite perderlos o corromperlos | US-01 AC5-009: el bloqueo por intentos fallidos se evade con espacios en el correo |
| `Alta` | Un criterio no se cumple en su flujo principal, falta una funcionalidad que el criterio exige, o hay una exposición de seguridad acotada | US-01 AC2-004: el formulario sin `method` deja la contraseña en la URL. US-02 AC3-001: no existe el campo de requerimientos |
| `Media` | Defecto real en un flujo secundario, un borde o una entrada manipulada, sin riesgo de seguridad ni de datos; o funcionalidad faltante que depende de otra | US-01 AC1-003: `/login/?next=` pierde el destino. US-02 AC7-004: `month=13` produce un 500 |
| `Baja` | Costo real y atribuible a la historia, pero pequeño (consultas redundantes, recálculos), o defecto de usabilidad sin riesgo | US-02: el paso 3 revisa el mismo horario cuatro veces (R-1) |
| `Sano` | No hay hallazgos en el código. El test está bien y no requiere acción. No altera la salud | La mayoría de los casos |
| `Omitido` | QA decide sacar el test de la salud global (por ejemplo, quedó obsoleto por decisión del equipo). **Agrega `@pytest.mark.skip` al código** | No se usa para funcionalidad sin implementar ni para tests que fallan |

Si duda entre dos niveles, elegir el que justifique el impacto descrito en la observación, no el que sugiera la salud numérica.

### 9.2. Cuándo escribir sugerencias y cuándo no

**Solo hay sugerencias donde hay un descubrimiento.** Muchos tests no tienen nada que hacer, y eso se dice en una línea. Cuentan como descubrimiento:

- un defecto real (el test falla por el oráculo, o pasa pero se comprobó un problema por otra vía);
- un costo real y medido atribuible al código de esta historia (`R-n`);
- un requisito del criterio que no está implementado.

**No** son descubrimientos y no van a la observación: bajas de salud explicadas por otras historias (`X-n`) o por costos necesarios (`V-n`), artefactos de la herramienta (`FP-n`), preferencias de estilo, refactorizaciones sin efecto medible, mejoras hipotéticas.

### 9.3. Formato

Caso Sano:

```markdown
6. **Etiqueta QA (Prioridad):**
    - Sano
7. **Observación QA (Comentario):**
    - Sin hallazgos en el código: <evidencia breve de que cumple>. No requiere acción.
```

Si el informe muestra una baja que no es de esta historia, se dice para que el desarrollador no la investigue:

```markdown
    - Sin hallazgos en el código. La baja de Consultas del informe viene del aviso de US-03 (`da01bef`, +1 por página) y no de esta historia. No requiere acción.
```

Caso con hallazgo (un guion por apartado, en este orden):

```markdown
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `73fdaab` hasta hoy: <qué pasa, observable por el usuario o en la respuesta>.
    - Causa: <archivo y función o línea en `main`, y por qué ocurre>.
    - Corrección: <cambio concreto y mínimo; si hay un precedente en el mismo código, citarlo>.
    - Impacto: <a quién afecta y qué no cambia con la corrección>.
```

Para un costo de rendimiento (`Baja`), el primer guion da las cifras exactas del test (consultas antes y después, commit) y la corrección dice cuánto se espera ahorrar. Para funcionalidad sin implementar, el primer guion dice qué parte del criterio falta.

Reglas de formato:

- Los campos 6 y 7 van después del 4 (o del 5 si existe) y antes del 8 o de `#### Notas:`.
- Cada línea de la observación es un guion con cuatro espacios de sangría. Sin líneas en blanco, sin `---` y sin encabezados dentro.
- Si se cambia `sin_passed` por `!sin_passed`, se hace en el campo 8 del mismo caso.
- Las fases 1 a 4 no se tocan al escribir observaciones. Si la auditoría concluye que la prueba está mal, la corrección se aplica en el `.md` y en el `.py` con el mismo texto, se documenta en el informe QA (sección 4 o 5) y se vuelve a medir ese test con `--test <nombre> --reemplazar`.

---

## 10. Protocolo de ramas y commits

Todos trabajan en una rama local, con commits locales **sin hacer push** hasta el momento de integrar. Los conflictos se resuelven en local, antes de abrir el pull request, nunca al hacer merge en GitHub.

### 10.1. Durante el trabajo

- Una rama por tarea, sacada de `main` (`feat/us-XX-...`, `fix/...`, `docs/...`; para pruebas, por ejemplo `fix/casos-prueba`).
- Commits en Conventional Commits, en español, con el módulo como *scope* (ver `CONTRIBUTING.md`). Para este proceso:
  - `test(<modulo>): implementar y documentar casos de us-XX` (etapas 1 a 3);
  - `docs(pruebas): auditoría QA de us-XX` (informe de la herramienta, informe QA y etiquetas y observaciones del `.md`);
  - `test(<modulo>): corregir <caso> de us-XX` si la auditoría cambia una prueba.
- Los CSV no se commitean (están en `.gitignore`).

### 10.2. Antes de integrar: rebase sobre `main`

```sh
# 1. Traer los cambios de GitHub
git fetch origin
git switch main
git pull --ff-only origin main

# 2. Aplicar los commits de la rama local encima de main actualizado
git switch <rama-local>
git rebase main
#    Si hay conflictos: resolverlos, `git add <archivo>` y `git rebase --continue`.
#    (Equivalente desde la rama: `git pull --rebase origin main`.)

# 3. Comprobar que las pruebas pasan contra el código actual de main
pytest -m usXX        # respaldar antes docs/tests/1-us-XX.csv (6.3)

# 4. Publicar y abrir el pull request
git push -u origin <rama-local>          # si la rama ya estaba publicada: --force-with-lease
```

- Las pruebas que documentan defectos reales todavía sin corregir se integran activas: el CI de `main` las muestra fallando hasta que se corrija el código. No se comentan ni se saltan para dejarlo en verde.
- Conflictos en un `.md` de historia: conservar el formato de ambos lados y volver a pasar el script de 13.1. Conflictos en un CSV local: no se resuelven a mano, se regenera con la herramienta.
- Si el rebase trae commits nuevos de `main`, la medición queda desactualizada: volver a ejecutar la Consola Pytest (`--us usXX`) antes de una nueva auditoría.

---

## 11. Listas de control

### 11.1. Al terminar las etapas 1 a 3 (antes del commit `test(...)`)

- [ ] El título del `.md` tiene la forma `# Documentación de Pruebas: US-XX: <Título>` y el nombre de archivo sigue `us-XX-<slug>.md`.
- [ ] Historia y criterios copiados literalmente del backlog, sin renumerar.
- [ ] Cada criterio tiene casos `[NNN]` en formato `descripción (detalle)`, empezando por el flujo principal.
- [ ] No hay dos casos que fallarían por el mismo defecto.
- [ ] Cada caso tiene encabezado `### [ACn-NNN]`, firma, campos 1 a 4 y `#### Notas:`.
- [ ] Ningún caso contiene `---` ni encabezados `##` o `###` dentro.
- [ ] Cada guion de las fases tiene su comentario idéntico, en la fase correcta y con código debajo (script 13.1 sin problemas).
- [ ] Setup contiene todo lo que no es la acción medida; Teardown limpia todo explícitamente.
- [ ] Literales esperados escritos en el test; nada leído del código bajo prueba.
- [ ] `pytestmark` con `django_db` y `usXX`; marcador en `pytest.ini`; fila en `docs/pruebas.md`.

### 11.2. Al terminar la auditoría (antes del commit `docs(pruebas)`)

- [ ] `informe_us-XX_<hash7>.md` guardado con el hash del último commit medido.
- [ ] Todos los `sin_passed` revisados con los mensajes por commit; los defectos reales pasaron a `!sin_passed`.
- [ ] Cada caso tiene Etiqueta QA y Observación QA; los Sano en una línea, sin sugerencias.
- [ ] Toda observación con hallazgo tiene qué pasa, causa, corrección e impacto, y el defecto se confirmó por una segunda vía.
- [ ] Ninguna observación habla de la herramienta, de la metodología ni de otras historias como si fueran defectos.
- [ ] `qa-us-XX-<slug>.md` tiene el encabezado y las siete secciones de la sección 8, y no contiene los patrones prohibidos de 8.4.
- [ ] La matriz tiene una fila por caso y la distribución de etiquetas coincide con el `.md`.
- [ ] Las pruebas corregidas por la auditoría cambiaron igual en el `.md` y en el `.py`, y se volvieron a medir.
- [ ] La herramienta carga el `.md` sin perder casos y muestra los campos 6 y 7 en cada uno.

---

## 12. Reglas adicionales para IAs

- **No inventar resultados.** Ninguna cifra, salud, commit o mensaje de error se escribe sin haberlo leído del CSV, del informe, del código o de una ejecución hecha en la sesión. Si no se pudo medir, se dice.
- **No ejecutar `pytest` sin respaldar el CSV** de la historia, y restaurarlo al terminar.
- **No editar el CSV ni el informe de la herramienta.**
- **No modificar el código bajo prueba** (`src/` fuera de `tests/`) durante una auditoría: los defectos se describen en la observación para el desarrollador.
- **No cambiar el texto de un guion sin cambiar su comentario**, ni al revés.
- **No reescribir la historia ni los criterios**: vienen del backlog.
- **Editar con reemplazos acotados.** En los `.md` de historia, cambiar solo las líneas necesarias: no reformatear, no cambiar sangrías, no reordenar casos ni normalizar comillas o tildes.
- **No usar Omitido** para casos sin implementar o que fallan; no agregar `@pytest.mark.skip` a mano.
- **Ante una duda de prioridad o de si algo es defecto**, dejar la evidencia en el informe QA y preguntar al responsable antes de marcar Crítica o Alta.
- **Verificar al final** con el script 13.1 y, si es posible, cargando la historia en la herramienta.

---

## 13. Herramientas de verificación

Todos los scripts se ejecutan desde la raíz del repositorio y no escriben en ningún archivo.

### 13.1. Correspondencia 1 a 1 entre el `.md` y el `.py`

Revisa que cada guion de las fases 1 a 4 de cada caso esté como comentario en su función y que cada firma tenga su función. Es una aproximación de lo que muestra la herramienta: no revisa la fase ni si hay código debajo.

```sh
python3 - docs/tests/us-XX-<slug>.md <<'EOF'
import re, sys
from pathlib import Path

md = Path(sys.argv[1]).read_text(encoding="utf-8")
ruta = re.search(r"\*\*Ruta Implementaci[oó]n:\*\*\s*`([^`]+)`", md).group(1)
py = Path(ruta).read_text(encoding="utf-8")

norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
loose = lambda s: re.sub(r"[.:;]+$", "", re.sub(r"[*_`]", "", norm(s))).strip()
campos = {"1": "setup", "2": "ejecucion", "3": "verificacion", "4": "teardown"}
funciones = {m.group(1): m.group(0) for m in
             re.finditer(r"^def (test_\w+)\(.*?(?=^def |^class |\Z)", py, re.M | re.S)}

errores = 0
casos = re.split(r"^### \[", md, flags=re.M)[1:]
for caso in casos:
    cid = caso.split("]", 1)[0]
    firma = re.search(r"Implementaci[oó]n:\*\*\s*`([^`]+)`", caso)
    if not firma or firma.group(1) not in funciones:
        print(f"[{cid}] sin función en {ruta}: {firma.group(1) if firma else '(sin firma)'}")
        errores += 1
        continue
    comentarios = [norm(c) for c in re.findall(r"^\s*#\s?(.*)$", funciones[firma.group(1)], re.M)]
    sueltos = [loose(c) for c in comentarios]
    fase = None
    for linea in caso.splitlines():
        cab = re.match(r"^(\d)\. \*\*", linea)
        if cab:
            fase = campos.get(cab.group(1))
            continue
        paso = re.match(r"^\s+[-*] (.*)$", linea)
        if not fase or not paso or len(set(paso.group(1).replace(" ", ""))) <= 1:
            continue
        if norm(paso.group(1)) not in comentarios and loose(paso.group(1)) not in sueltos:
            print(f"[{cid}] {fase}: falta el comentario «{paso.group(1)}»")
            errores += 1
print(f"{len(casos)} casos revisados, {errores} problema(s).")
sys.exit(1 if errores else 0)
EOF
```

### 13.2. Serie de un test por commit (saltos de consultas, tiempo y memoria)

```sh
python3 - docs/tests/1-us-XX.csv test_acN_NNN <<'EOF'
import csv, statistics as st, sys
from collections import OrderedDict, defaultdict
ruta, pref = sys.argv[1], sys.argv[2]
filas = list(csv.DictReader(open(ruta, encoding="utf-8")))
commits = list(OrderedDict((f["git_version"][:7], 1) for f in filas))
por = defaultdict(list)
for f in filas:
    if f["nombre_caso_prueba"].startswith(pref) and f["resultado_final"] == "PASSED":
        por[f["git_version"][:7]].append(f)
previo = None
for i, c in enumerate(commits):
    fs = por.get(c)
    if not fs:
        continue
    q = st.median(int(f["consultas_db"]) for f in fs)
    t = min(float(f["duracion_ejecucion"]) for f in fs)
    # la memoria se mide en una sola repetición por commit: las demás quedan en 0
    mem = [float(f["memoria_peak_mb"]) for f in fs if float(f["memoria_peak_mb"] or 0) > 0]
    mem = round(st.median(mem), 4) if mem else "—"
    marca = "" if previo is None or q == previo else f"  <-- {q - previo:+g}"
    print(i, c, "consultas", q, "t", round(t, 4), "mem", mem, marca)
    previo = q
EOF
```

Cruzar cada salto con `git show --stat <hash>`: si el commit no toca el módulo de la historia, es candidato a `X-n`.

### 13.3. Mensajes de error por commit (para decidir `sin_passed` o `!sin_passed`)

```sh
python3 - docs/tests/1-us-XX.csv test_acN_NNN <<'EOF'
import csv, sys
from collections import Counter, OrderedDict
ruta, test = sys.argv[1], sys.argv[2]
filas = [f for f in csv.DictReader(open(ruta, encoding="utf-8"))
         if f["nombre_caso_prueba"].startswith(test)]
previo = None
for i, c in enumerate(OrderedDict((f["git_version"][:7], 1) for f in filas)):
    msj = Counter((f["resultado_final"], f["mensaje_error"][:100]) for f in filas if f["git_version"][:7] == c)
    if set(msj) != previo:
        print(i, c, dict(msj))
    previo = set(msj)
EOF
```

Solo imprime los commits donde cambia el resultado o el mensaje (no la cantidad de repeticiones): los tramos (anacronismo, cambio de formato, defecto) se leen de un vistazo.
