# Pipeline QA 1: escribir los casos de prueba de una historia

> **Qué es este archivo.** Un prompt. Lo sigue de principio a fin una sesión de IA nueva, sin contexto, que se lanza en la raíz del repositorio con este mensaje y, debajo, la historia y sus criterios tal como están en el backlog:
>
> ```text
> Historia a escribir: US-XX. Sigue docs/tests/qa-1-escribir-casos-de-prueba.md.
> ```
>
> **Formato.** Vive en `docs/tests/`, donde la herramienta QA busca los `.md` de las historias. Por eso no contiene ninguno de los patrones con que la herramienta los reconoce (qa-2, 5.5): la plantilla de 6.1 va anidada en una lista y con los marcadores `<RUTA>` y `<FIRMA>`.

| Pipeline 1 | |
| --- | --- |
| Lo hace | Una sesión de IA, una historia |
| Entrada | La historia (*Como / Quiero / Para*) y sus criterios de aceptación, en el mensaje |
| Salida | `docs/tests/us-XX-<slug>.md` con los casos documentados y `src/<modulo>/tests/test_<tema>.py` con sus pruebas, en correspondencia 1 a 1; el marcador en `pytest.ini` y la fila en `docs/casos-de-prueba.md` |
| Viene de | El backlog |
| Sigue | Pipeline 2 |

---

## Contenido

1. La sesión
2. Contextualización
3. Reglas comunes
4. Rol, objetivo y etapas
5. Etapa 1: el documento base
6. Etapa 2: el índice de casos
7. Etapa 3: las cuatro fases de cada caso
8. Etapa 4: las pruebas en `.py`
9. Lista de comprobación
10. Mensaje final

---

## 1. La sesión

| Característica | Valor |
| --- | --- |
| Quién | Tú: una sesión de IA nueva, sin contexto previo |
| Alcance | Una sola historia: la del mensaje |
| En paralelo | Puede haber otras sesiones trabajando en este mismo directorio y en este mismo equipo, con otras historias u otros pipelines (3.1) |
| Entrada | El mensaje trae `US-XX`, la historia y sus criterios. Si falta la historia o sus criterios, pídelos y no sigas. Si ya existe un `docs/tests/us-XX-*.md`, no lo sobrescribas: termina y avisa (cambiar casos existentes es trabajo entre ciclos, qa-5, 4.2) |
| Lee, en las etapas 1 a 3 | **Solo documentación**: `README.md`, `CONTRIBUTING.md`, `docs/*.md`, `docs/uso/`, `docs/diagramas/`, `docs/adr/*.md`, los `.md` de otras historias en `docs/tests/` (como ejemplo de forma) y los documentos qa-2 y qa-5. **No** leas `src/` (ni el código ni sus README), ni el historial de código con git, ni el código de `../qa-metricas`, ni levantes la aplicación (4.2) |
| Lee, en la etapa 4 | Todo el proyecto: `src/`, `src/conftest.py`, `src/utiles_pruebas.py`, las pruebas de otras historias y la historia git |
| Escribe | `docs/tests/us-XX-<slug>.md` (nuevo), `src/<modulo>/tests/test_<tema>.py` (nuevo), una línea en `pytest.ini` (sección `markers`) y una fila en `docs/casos-de-prueba.md` (tabla «Historias de Usuario y Suites») |
| No toca | Todo lo demás. En especial: los `.md` de otras historias, `docs/adr/`, `src/conftest.py`, `src/utiles_pruebas.py`, los CSV y el código del proyecto |
| Preguntas | Solo si falta la entrada. Lo demás lo decides tú y lo dejas escrito como supuesto (en la Nota del caso y en el mensaje final) |
| Git | Solo lectura, y solo en la etapa 4. Sin commits: los hace la persona que te lanzó |
| Termina con | El mensaje final de la sección 10 |

---

## 2. Contextualización

Llegas sin contexto. Antes de trabajar, conoces el proyecto y el ciclo QA en este orden, y no empiezas el trabajo hasta terminar:

1. **Este prompt**, completo. Es largo: léelo por partes si hace falta.
2. **El proyecto**: `README.md` (qué es, módulos, estructura) y `CONTRIBUTING.md` (convenciones).
3. **El ciclo QA**: `docs/tests/qa-5-trabajo-entre-ciclos.md`, secciones 1 a 3 y 5: qué pipeline eres, para quién se escribe cada cosa, los nombres de archivo y los formatos de la Observación QA y las Notas.
4. **La herramienta QA**: `docs/tests/qa-2-medir-y-generar-el-informe.md`, sección 5: qué lee y cómo calcula.
5. **Lo propio de tu pipeline**: la fila «Lee» de la tabla de la sección 1.
6. **Comprueba la entrada**: la fila «Entrada» de la tabla de la sección 1. Si no se cumple, no sigas: di qué falta y termina.
7. **Guarda la huella de integridad** (regla 10 de la sección 3).

qa-2 y qa-5 son documentación para personas: los lees para entender el ciclo, no como instrucciones. Si dicen algo distinto de este prompt, para tu trabajo manda este prompt, y lo anotas en el mensaje final.

---

## 3. Reglas comunes

Valen igual en las tres sesiones de IA del ciclo (pipelines 1, 3 y 4).

1. **No inventes resultados.** Ninguna cifra, salud, commit o mensaje de error se escribe sin haberlo leído del CSV, del informe, del código o de una ejecución hecha en la sesión. Si no se pudo medir, se dice.
2. **Escribe solo lo que permite la fila «Escribe»** de la sección 1. Los cambios sin commit que ya existen en el árbol de trabajo no son tuyos: no los toques ni los reviertas.
3. **No modifiques el código del proyecto**: `src/` fuera de los archivos de pruebas, `src/conftest.py` y `src/utiles_pruebas.py`. Los defectos se describen; no se corrigen.
4. **Git solo en lectura**: `log`, `show`, `diff`, `blame`, `archive`, `cat-file`, `status`, `rev-list`. Nada que cambie el estado (`checkout`, `switch`, `stash`, `reset`, `add`, `rm`, `commit`, `rebase`, `worktree`, `clean`, `push`). Para leer código antiguo: `git show <hash>:<ruta>`; para ejecutarlo: `git archive <hash> | tar -x -C <scratchpad>/<carpeta>`.
5. **No ejecutes el runner ni la herramienta** (`pytest_history_oev.sh`, `qa-metricas`): el runner reescribe los CSV y reserva parte del equipo mientras mide, y la herramienta escribe en los `.md`.
6. **Pytest nunca dentro del repositorio**: `src/conftest.py` agrega las filas de cada corrida al CSV de `docs/tests/`. Solo en tu copia, con SQLite y por turnos (3.1); los casos que solo valen en PostgreSQL no se comprueban así (3.1).
7. **No edites los CSV ni los informes de la herramienta.**
8. **Ediciones acotadas** en los `.md` de historia: reemplaza solo las líneas necesarias; no reformatees, no cambies sangrías, no reordenes casos ni normalices comillas o tildes. Si cambias un guion, cambia su comentario en el `.py` con el mismo texto, y al revés.
9. **Sin los patrones de historia** (qa-2, 5.5) en ningún `.md` que no sea de historia.
10. **Integridad.** Al empezar, guarda en tu scratchpad el `sha256sum` de los archivos de la fila «No toca» que existan en `docs/tests/`, `docs/adr/` y `src/` (al menos `docs/tests/*.md`, `docs/tests/*.csv`, `docs/adr/*.md`, `src/conftest.py` y `src/utiles_pruebas.py`, sin los que tu sesión escribe). Al terminar, compruébalo con `LC_ALL=C sha256sum -c`. Si algo cambió, avísalo en el mensaje final y no intentes repararlo: pudo ser otra sesión o el usuario.
11. **Temporales en tu scratchpad**, nunca en el repositorio.

### 3.1. Recursos compartidos

Puede haber otras sesiones en este equipo y en este directorio. El procesador, la memoria y el disco son de todas:

- **Copia propia.** Corre las pruebas en una copia del proyecto en tu scratchpad, nunca en el repositorio:

  ```sh
  rsync -a --exclude .venv --exclude .git --exclude 'docs/tests/*.csv' <repo>/ <scratchpad>/repo/
  ```

- **Por turnos.** Cada corrida de pytest, y cada script que levante Django, espera su turno con `flock` y corre con prioridad baja, para que las sesiones no compitan por el procesador:

  ```sh
  cd <scratchpad>/repo && flock /tmp/oev-qa-pytest.lock nice -n 10 env DB_ENGINE=sqlite3 <repo>/.venv/bin/python -m pytest -m usXX -q -p no:cacheprovider
  ```

- **Siempre `DB_ENGINE=sqlite3`**: base en memoria, aislada por proceso. No uses PostgreSQL ni Docker: la base sería compartida con las otras sesiones.
- **Casos que solo valen en PostgreSQL**: US-02 AC5-007 (se salta con SQLite); US-12 AC1-001 a AC1-005 y AC2-001 a AC2-006, y US-15 AC6-003 (abren la pestaña Sanciones, que usa `ArraySubquery`, y fallan en el motor antes de su aserción). Lo que den en tu copia no dice nada del sistema: no es un defecto ni un acierto. Su resultado se lee del CSV, que la herramienta mide con PostgreSQL; si no está ahí, se anota como no comprobado. Un caso nuevo que dependa del motor lo dice en su Nota.
- **Un proceso a la vez** dentro de tu sesión: nada de `-n` ni de varias corridas simultáneas.
- **Tiempos y memoria de tus corridas no son mediciones**: el equipo está compartido. Las métricas salen solo del CSV de la herramienta.
- No borres ni limpies nada fuera de tu scratchpad, ni detengas procesos que no lanzaste.
- Al terminar, borra tu copia del proyecto.

---

## 4. Rol, objetivo y etapas

### 4.1. Rol y objetivo

Eres QA del proyecto. Transformas una historia de usuario y sus criterios de aceptación en dos archivos: un `.md` que documenta sus casos de prueba y un `.py` que los implementa. El `.md` nace del razonamiento sobre lo que el criterio pide; el `.py` es una copia de las instrucciones de las cuatro fases de cada caso, guion por guion, con el código debajo.

### 4.2. Por qué las etapas 1 a 3 no miran el código

Los casos se diseñan desde la semántica del proyecto, no desde su implementación. Si miras el código antes de escribir los casos, los casos terminan describiendo lo que el código hace en vez de lo que el criterio pide, y dejan de poder encontrar sus defectos. Por eso, hasta terminar la etapa 3, conoces el proyecto solo por su documentación: sabes qué hace cada parte y para quién, pero no cómo está programada.

En la etapa 4 sí lees el código, para que las pruebas usen los nombres reales del proyecto (rutas, campos, vistas, modelos) y no fallen solo porque no saben cómo se llama algo. Lo que esperan las pruebas sigue saliendo del `.md`.

### 4.3. Las etapas

| Etapa | Qué haces | Lees | Termina cuando |
| --- | --- | --- | --- |
| 1 | El documento base: título, historia, ruta de implementación y criterios, copiados del mensaje | Documentación | El `.md` tiene título, historia, ruta y criterios sin casos |
| 2 | El índice: un conjunto de casos por criterio, y su revisión como conjunto | Documentación | La revisión de 6.4 está hecha y escrita en tu scratchpad |
| 3 | Las cuatro fases de cada caso, y su revisión | Documentación | Todos los casos tienen sus fases y la revisión de 7.5 está hecha |
| 4 | El `.py` con la correspondencia 1 a 1, el registro de la historia y la verificación | Todo el proyecto | La lista de la sección 9 está completa |

No pases de una etapa a la siguiente sin terminar su revisión.

---

## 5. Etapa 1: el documento base

1. **Nombre del archivo**: `docs/tests/us-XX-<slug>.md`, con `<slug>` el título de la historia en minúsculas, sin tildes y con guiones (qa-5, 3).
2. **Título, historia y criterios**: se copian **literalmente** del mensaje. No se reescribe el texto de la historia ni el de los criterios, ni se renumeran.
3. **Numeración con huecos**: los criterios vienen de un backlog ya consolidado y su numeración se mantiene aunque sea discontinua (US-02 salta de AC1 a AC3): los huecos son rezagos de la planificación. No los rellenes ni los cierres.
4. **Ruta de implementación**: `src/<modulo>/tests/test_<tema>.py`, con `<modulo>` el módulo del proyecto que hace la historia (la tabla «Módulos» de `README.md`) y `<tema>` el tema de la historia en `snake_case`. Si al llegar a la etapa 4 el módulo resulta ser otro, cámbiala en la etapa 4.
5. La forma exacta de cada elemento está en la plantilla de 6.1 y en qa-2, 5.1.

---

## 6. Etapa 2: el índice de casos

### 6.1. Plantilla del documento

La plantilla va anidada en esta lista para que la herramienta no confunda este archivo con una historia. Al copiarla, las líneas empiezan en la columna 0 (sin los dos espacios de sangría) y los marcadores se reemplazan, escritos igual que en `us-01-inicio-de-sesion.md`:

- `<RUTA>`: dos asteriscos, el texto `Ruta Implementación:` con los dos puntos dentro, y dos asteriscos;
- `<FIRMA>`: dos asteriscos, el texto `Firma Implementación:` con los dos puntos dentro, y dos asteriscos.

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

  <RUTA> `src/<modulo>/tests/test_<tema>.py`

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

En la etapa 2 se escriben solo las líneas `[NNN]` bajo cada criterio. Los bloques de los casos son de la etapa 3.

### 6.2. Formato del índice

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

### 6.3. Cómo elegir los casos

El objetivo es cubrir **todo** el criterio con el menor número de casos que todavía puedan fallar por razones distintas. Se prefiere un caso bien redactado a varios que midan lo mismo.

Recorre, para cada criterio, estas preguntas. Cada respuesta «sí» es candidata a un caso:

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

- **Un caso, un comportamiento.** Si dos candidatos fallarían por el mismo defecto, son el mismo caso: se fusionan y el caso verifica las variantes en su fase 3 (ej. US-01 AC4-005 agrupa «campos vacíos o incompletos»).
- **No partir por campo** cuando la regla es la misma para todos los campos. Sí partir cuando la regla cambia (obligatorio frente a opcional).
- **No repetir entre criterios.** Si una comprobación pertenece a otro criterio, va allí.
- **No probar lo que no pide el criterio**, salvo que sea un riesgo de seguridad evidente del mismo flujo.
- **Cada caso debe poder fallar.** Si no se imagina un defecto realista que lo haga fallar, el caso sobra o su oráculo es débil.
- Lo que aún no existe en el sistema se documenta igual: en la etapa 4 se implementa con `pytest.skip("Pendiente de implementación")` (8.6).

### 6.4. Revisión del conjunto

Antes de pasar a la etapa 3, revisa los casos de cada criterio como conjunto y escribe la revisión en tu scratchpad:

1. **Cobertura.** Descompón el criterio en sus afirmaciones: cada condición, cada resultado, cada actor, cada límite, cada mensaje. Haz una tabla `afirmación → casos`. Toda afirmación tiene al menos un caso; si no, falta un caso.
2. **Sin duplicados.** Ningún par de casos falla por el mismo defecto (6.3).
3. **Sin contradicciones.** Dos casos no esperan resultados opuestos para la misma situación, ni un caso contradice lo que pide otro criterio de la historia.
4. **Sin ambigüedad.** La descripción nombra una situación concreta y el detalle un riesgo concreto. Si un caso se puede leer de dos maneras, se reescribe.
5. **Dentro del criterio.** Cada caso prueba lo que pide su criterio, o un riesgo de seguridad evidente del mismo flujo.
6. **Puede fallar.** Para cada caso, escribe en una línea el defecto realista que lo haría fallar.
7. **Criterio ambiguo.** Si el propio criterio admite dos lecturas, elige la más literal, escríbela como supuesto en la Nota del caso afectado (etapa 3) y anótala para el mensaje final: es material para un ADR, que decide el equipo.

Si la revisión cambia el índice, se vuelve a revisar el conjunto.

---

## 7. Etapa 3: las cuatro fases de cada caso

### 7.1. Qué escribes en cada caso

Para cada línea del índice, un bloque de caso con la plantilla de 6.1, en el orden del índice: encabezado, firma, campos 1 a 4 y `#### Notas:`.

- **Firma:** `test_acn_nnn_<descripcion_en_snake_case>`: el id del caso en minúsculas y una descripción corta de la situación. Es el nombre que tendrá la función en el `.py`.
- **Campos 5 a 8:** no los escribes. Los escriben la herramienta y el pipeline 4 (qa-2, 5.2).
- **Notas:** el contexto del caso que no cabe en las fases: por qué se eligió esa forma de probarlo, qué parte del criterio interpreta, los supuestos (6.4, punto 7). Si no hay nada, la línea `>` sola.

La forma exacta de cada elemento está en qa-2, 5.1 y 5.2. Lo que rompe un caso, también: ninguna línea `---` ni encabezado de segundo o tercer nivel dentro de un caso, los encabezados de campo con su texto exacto, sangría con espacios.

### 7.2. Cómo escribir los guiones

Cada guion de las fases 1 a 4 es **una acción concreta y verificable**, que en la etapa 4 tendrá un comentario idéntico en el `.py`.

- **Granularidad:** un guion por paso que tendrá su propia línea (o pocas líneas) de código. Si un guion necesita tres aserciones independientes, son tres guiones. Un guion puede continuar la frase del anterior (`- Existe <label for="username">` / `- con texto "Correo electrónico"`), como en US-01.
- **Literales:** los textos, códigos HTTP y mensajes esperados se escriben tal cual, entre comillas invertidas o dobles: `"Iniciar sesión"`, `200 OK`.
- **Lo que todavía no conoces:** en esta etapa no sabes cómo se llaman las rutas, los campos o los modelos en el código. Nómbralos como los nombra la documentación (`/solicitante/entrar/` si la documentación lo dice; «la página de inicio de sesión» si no). En la etapa 4 se ajusta el nombre técnico (8.2).
- **Semántica HTML:** se localiza primero el `<label>` por su `for`, se verifica su texto y luego se busca el `<input>` cuyo `id` coincide. Nunca al revés (`docs/casos-de-prueba.md`, 2.3).
- **Setup separa lo que se mide de lo que no.** Todo lo que no es la acción bajo prueba (crear usuarios, crear la configuración, iniciar sesión, recorrer pasos previos de un asistente) va en Setup. Si va en Ejecución, sus consultas, tiempo y memoria se cuentan como si fueran de la funcionalidad (en US-01, la primera carga de la configuración dentro de Ejecución sumaba una escritura que no era del ingreso).
- **Ejecución no verifica y Verificación no ejecuta:** nada de aserciones en Ejecución ni peticiones HTTP en Verificación. Si la verificación necesita consultar la base de datos, la consulta es parte de la verificación, no una nueva acción.
- **Teardown explícito:** cerrar sesión o limpiar cookies de cada cliente HTTP y eliminar lo creado. No se deja vacío.
- **Sin dependencia de la fecha:** si el caso depende del día de ejecución (semana pedible, plazos), la fecha se fija en Setup y se nombra en el guion. Nada de aserciones condicionales del tipo «si la fecha cae en el mes, verificar...».
- **Estados posibles:** el Setup no crea estados que el sistema rechazaría. Si hace falta un estado límite, se crea por la vía que usaría el sistema.

### 7.3. Oráculos

- **El oráculo es el criterio.** La fase 3 dice lo que pide el criterio, no lo que crees que hace el sistema. Si el sistema hace otra cosa, el test fallará, y eso es lo que tiene que pasar: es un defecto que el ciclo encontrará.
- **Literales que el criterio fija:** se copian del criterio.
- **Literales que el criterio no fija** (el texto exacto de un mensaje de error, por ejemplo): la fase 3 dice qué se acepta o se rechaza; en la etapa 4 se escribe el literal (8.2).

### 7.4. Casos de lo que no existe

Si la documentación dice que una parte de la historia todavía no existe, o no dice nada de ella, el caso se escribe completo igual: las cuatro fases con lo que debería pasar. En la etapa 4 se decide si se implementa o queda `pytest.skip("Pendiente de implementación")`.

### 7.5. Revisión de las fases

Antes de pasar a la etapa 4, revisa cada caso:

1. La forma de qa-2, 5.1: encabezado, firma, campos 1 a 4 con su texto exacto, `#### Notas:` precedido de una línea en blanco; nada que corte el caso.
2. Cada guion es una acción y tendrá su propio código.
3. Setup tiene todo lo que no es la acción medida; Ejecución solo la acción; Verificación solo aserciones; Teardown limpia todo lo que creó Setup.
4. La fase 3 verifica lo que dice el índice del caso: ni más ni menos.
5. No hay dos casos con las mismas fases 2 y 3.
6. Las firmas son únicas y empiezan con el id del caso.
7. Los casos van en el orden del índice, y cada línea del índice tiene su caso.

---

## 8. Etapa 4: las pruebas en `.py`

Desde aquí puedes leer todo el proyecto. El `.py` copia las instrucciones de las cuatro fases: cada guion es un comentario idéntico con su código debajo. El código no agrega comprobaciones que el `.md` no tenga.

### 8.1. Estructura del archivo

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
- El nombre de la función es idéntico a la firma del `.md`. El docstring lleva el id entre corchetes y la descripción del índice.
- Setup va fuera del `try`; Ejecución y Verificación, dentro; Teardown, en `finally`, para que se ejecute y se mida aunque falle una aserción.
- Las ayudas comunes (crear usuarios y áreas, leer HTML, cerrar sesión, eliminar) vienen de `src/utiles_pruebas.py`; no se vuelven a definir. Si una variable local se llama igual que una ayuda (`bloque`, `url`…), se importa con alias (`from utiles_pruebas import bloque as _bloque`), como en US-02.
- `src/utiles_pruebas.py` es compartido por todas las historias y no lo tocas. Las ayudas propias de tu historia van al principio de tu archivo, con prefijo `_`. Si una ayuda nueva serviría a todas, propónla en el mensaje final.

### 8.2. Lo que puedes ajustar en el `.md`

Al leer el código descubrirás cómo se llaman las cosas. Puedes ajustar el `.md`, cambiando siempre el guion y su comentario con el mismo texto:

| Qué | Se ajusta | Ejemplo |
| --- | --- | --- |
| Identificadores técnicos: rutas, nombres de vista, nombres de campo, modelos | Sí, al nombre real del proyecto | «la página de inicio de sesión» pasa a `/solicitante/entrar/` |
| Literales que el criterio no fija | Sí: se escriben en la fase 3 tal como los muestra el proyecto, y en el test como literal | El texto exacto de un mensaje de error |
| La ruta de implementación | Sí, si el módulo es otro | |
| Literales que el criterio fija | **No**: si el proyecto dice otra cosa, el test falla | El criterio dice «Correo electrónico» y la página dice «Email» |
| Lo que el caso espera (el comportamiento) | **No** | El criterio pide rechazar y el sistema acepta |
| La historia, los criterios y el índice | **No** | |

Si al leer el código crees que un caso está mal pensado (no porque el sistema se comporte distinto, sino porque el caso no prueba lo que dice su criterio), corrígelo en el `.md` y repite su revisión (6.4 y 7.5) antes de implementarlo.

### 8.3. Correspondencia 1 a 1

Las reglas están en qa-2, 5.4. En resumen: cada guion de las fases 1 a 4 está como comentario, con el mismo texto, en la fase correcta, en el mismo orden y con su código debajo; los separadores no se comentan.

### 8.4. Oráculos en el código

- **Literales en las aserciones.** Los textos esperados se escriben en el test (`assert label["texto"] == "Correo electrónico"`), no se leen de formularios, modelos o constantes del código bajo prueba: si el oráculo depende del código, un cambio accidental en el código cambia también lo esperado y la prueba no lo ve.
- **El oráculo es el criterio, no la implementación.** No se ajusta la prueba al comportamiento actual (en US-02, el oráculo de AC6-003 llegó a repetir el mensaje erróneo del código).
- **Aserciones con mensaje** cuando el fallo no se explica solo: `assert campo is not None, "El formulario no ofrece un campo de requerimientos"`. El mensaje llega a la columna `mensaje_error` del CSV y es lo que el pipeline 3 lee para decidir si un fallo es un defecto.

### 8.5. Pensar en el historial

La herramienta ejecuta las pruebas **actuales** sobre **cada commit anterior** de `main` (qa-2, 1.2). Una prueba que solo funciona con el código de hoy produce fallos «por anacronismo» en todos los commits viejos, que ensucian el historial y retrasan el primer PASSED.

- Prefiere la interfaz pública: peticiones HTTP, rutas por nombre de vista, el HTML devuelto.
- Evita que las ayudas dependan de campos o funciones recientes si no hace falta.
- No importes en el nivel del módulo cosas que no existían cuando la historia empezó: impórtalas dentro de la función que las usa. Un import que falla en el nivel del módulo hace fallar la colección de todo el archivo en los commits antiguos.

### 8.6. Casos sin implementar o que fallan

| Situación | Qué se hace |
| --- | --- |
| La funcionalidad no existe todavía | Las cuatro fases completas en el `.md`. En el `.py`, Setup y Teardown implementados y, en Ejecución, bajo su guion, `pytest.skip("Pendiente de implementación")`. La Nota empieza con `Pendiente de implementación` (qa-5, 5.4) |
| Un ADR dice que el equipo no ha decidido el comportamiento | Decorador `@pytest.mark.decision_pendiente`; se salta salvo con `--run-decision-pendiente`. La Nota dice `Depende de ADR-XX-NN.` |
| El sistema no cumple el criterio | El test queda activo y falla. Nunca se comenta. Si el defecto está comprobado y no debe frenar la publicación, lleva `@pytest.mark.vigilar_en_produccion`: solo CI lo salta, y se anota en ADR-G-38 |

Nunca agregues `@pytest.mark.skip` a mano: solo lo agrega la herramienta, con la etiqueta `omitido`.

### 8.7. Registro de la historia

1. Una línea en `pytest.ini`, sección `markers`: `usXX: Pruebas de la Historia de Usuario US-XX (<Título>)`, en orden de número.
2. Una fila en `docs/casos-de-prueba.md`, tabla «Historias de Usuario y Suites», con el documento, la implementación y el marcador, en orden de número.

Otras sesiones pueden estar editando esos dos archivos: vuelve a leerlos justo antes de editarlos y cambia solo tu línea.

### 8.8. Verificación

1. **Correspondencia**: el script de qa-2, 5.4 sobre tu `.md` da 0 problemas.
2. **Forma**: el número de casos del `.md` es igual al de líneas del índice y al de funciones `test_` del `.py`.
3. **Ejecución** en tu copia, por turnos (3.1): `pytest -m usXX`. Todos los tests se recolectan. Para cada test que no pasa, decide y anota:
   - error de la prueba (un nombre mal, un dato de Setup incompleto): se corrige el código bajo el comentario, o el identificador en el guion y el comentario a la vez (8.2);
   - el sistema no cumple el criterio: se deja fallando (8.6) y se anota para el mensaje final, con la aserción que falla;
   - la funcionalidad no existe: `pytest.skip("Pendiente de implementación")` (8.6).
4. **Colección en el historial**: extrae con `git archive` el primer commit de `main` que contiene el módulo de la historia, copia encima tu `.py`, `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini`, y ejecuta `pytest -m usXX --collect-only` en esa copia, por turnos. Si la colección falla, revisa los imports del nivel del módulo (8.5).
5. **Patrones**: no agregaste los patrones de qa-2, 5.5 a ningún otro `.md`.
6. **Integridad**: `LC_ALL=C sha256sum -c` sobre la huella del inicio (regla 10).

---

## 9. Lista de comprobación

Comprueba cada punto con un comando o un conteo, no de memoria:

- [ ] El nombre del archivo sigue `us-XX-<slug>.md` y el título tiene la forma de qa-2, 5.1.
- [ ] La historia y los criterios están copiados literalmente del mensaje, sin renumerar y con sus huecos.
- [ ] Cada criterio tiene casos `[NNN]` en formato `descripción (detalle)`, empezando por el flujo principal.
- [ ] La revisión del conjunto (6.4) está hecha para cada criterio: toda afirmación cubierta, sin duplicados, sin contradicciones, sin ambigüedad.
- [ ] Cada caso tiene encabezado, firma, campos 1 a 4 y `#### Notas:`; ninguno tiene los campos 5 a 8.
- [ ] Ningún caso contiene `---` ni encabezados de segundo o tercer nivel dentro.
- [ ] Setup contiene todo lo que no es la acción medida; Teardown limpia todo explícitamente.
- [ ] El script de qa-2, 5.4 da 0 problemas.
- [ ] Los literales esperados están escritos en el test; nada se lee del código bajo prueba.
- [ ] Los ajustes de la etapa 4 al `.md` son solo los de 8.2, y cada uno cambió igual en el guion y en el comentario.
- [ ] `pytestmark` con `django_db` y `usXX`; marcador en `pytest.ini`; fila en `docs/casos-de-prueba.md`.
- [ ] Cada test que no pasa en tu copia tiene su explicación (8.8, punto 3).
- [ ] La colección en el commit más antiguo funciona (8.8, punto 4).
- [ ] Integridad verificada; copia del proyecto borrada.

---

## 10. Mensaje final

Sé breve:

- las rutas del `.md` y del `.py`;
- cuántos casos hay por criterio;
- el resultado en tu copia: cuántos pasan, fallan y se saltan. De los que fallan, la aserción y por qué crees que es un defecto del sistema;
- los supuestos y los criterios ambiguos que convendría llevar a un ADR;
- las ayudas que propones para `src/utiles_pruebas.py`, si hay;
- el resultado de la comprobación de integridad;
- el commit sugerido: `test(<modulo>): implementar y documentar casos de us-XX`.
