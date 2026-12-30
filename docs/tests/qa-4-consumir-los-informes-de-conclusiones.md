# Pipeline QA 4: consumir los informes de conclusiones del ciclo

> **Qué es este archivo.** Un prompt. Lo sigue de principio a fin una sesión de IA nueva, sin contexto, que se lanza en la raíz del repositorio con este mensaje y nada más:
>
> ```text
> Consume los informes de conclusiones del ciclo. Sigue docs/tests/qa-4-consumir-los-informes-de-conclusiones.md.
> ```
>
> **Formato.** Vive en `docs/tests/`, donde la herramienta QA busca los `.md` de las historias. Por eso no contiene ninguno de los patrones con que la herramienta los reconoce (qa-2, 5.5).

| Pipeline 4 | |
| --- | --- |
| Lo hace | Una sesión de IA, para todos los informes de conclusiones del ciclo |
| Entrada | Los informes de conclusiones de todas las historias medidas (`docs/tests/informe_us-XX_<hash7>_conclusiones.md`) |
| Salida | Observaciones QA, Notas y etiquetas en los `.md` de las historias; pruebas corregidas (`.md` y `.py`, `src/conftest.py`, `src/utiles_pruebas.py`, `pytest.ini`); ADR en `docs/adr/`; pendientes en `../qa-metricas/docs/pendientes-calculo-de-salud.md`, sin aplicar; un informe rezagado si queda algo sin destino. Los informes del ciclo, borrados |
| Viene de | Pipeline 3, terminado en todas las historias |
| Sigue | Pipeline 5 |

---

## Contenido

1. La sesión
2. Contextualización
3. Reglas comunes
4. Rol y objetivo
5. Orden de trabajo
6. Destinos
7. Reglas del consumo
8. Informe rezagado
9. Cierre
10. Lista de comprobación
11. Mensaje final

---

## 1. La sesión

| Característica | Valor |
| --- | --- |
| Quién | Tú: una sesión de IA nueva, sin contexto previo |
| Alcance | Todos los informes de conclusiones del ciclo, en esta misma sesión. Muchos repiten causas: las sintetizas (5.2) |
| En paralelo | Ninguna otra sesión del ciclo debería estar escribiendo en `docs/tests/` ni en `docs/adr/`: los pipelines 3 ya terminaron. Puede haber sesiones del pipeline 1 con historias nuevas, que escriben su propio `.md`, su `.py`, `pytest.ini` y `docs/casos-de-prueba.md` (3.1) |
| Entrada | Hay un informe de conclusiones por cada informe de la herramienta en `docs/tests/`. Si a un informe de la herramienta le falta el suyo, el pipeline 3 no terminó: di cuál falta y termina. Si no hay informes, no hay nada que consumir |
| Lee | Todo el repositorio y la historia git; `../qa-metricas` en lectura |
| Escribe | En los `.md` de las historias: los campos 6 a 8 y las Notas, y las fases solo en una corrección A.2 (junto con el `.py`). Los `.py` de pruebas. `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini`, solo para A.2. Los ADR de `docs/adr/`. `../qa-metricas/docs/pendientes-calculo-de-salud.md`. `docs/tests/informe_rezagado_NN.md`. Los informes de conclusiones, para borrar lo consumido. Al final, borra los informes del ciclo (sección 9) |
| No toca | El código del proyecto. Los CSV (no se editan ni se borran). Los informes de la herramienta (solo se borran al final). Cualquier documentación fuera de `docs/tests/` y `docs/adr/` (`README.md`, `docs/*.md`, `docs/casos-de-prueba.md`). El código de `../qa-metricas`. La plantilla y los documentos qa-1 a qa-5 |
| Preguntas | Solo cuando un destino no está claro o dos informes se contradicen. Lo mecánico no se pregunta: la prioridad y el destino los fijó el pipeline 3 |
| Git | Solo lectura. Los informes se borran con `rm`, no con `git rm`. Sin commits: los hace la persona que te lanzó |
| Termina con | El mensaje final de la sección 11 |

---

## 2. Contextualización

Llegas sin contexto. Antes de trabajar, conoces el proyecto y el ciclo QA en este orden, y no empiezas el trabajo hasta terminar:

1. **Este prompt**, completo. Es largo: léelo por partes si hace falta.
2. **El proyecto**: `README.md` (qué es, módulos, estructura) y `CONTRIBUTING.md` (convenciones).
3. **El ciclo QA**: `docs/tests/qa-5-trabajo-entre-ciclos.md`, secciones 1 a 3 y 5: qué pipeline eres, para quién se escribe cada cosa, los nombres de archivo y los formatos de la Observación QA y las Notas.
4. **La herramienta QA**: `docs/tests/qa-2-medir-y-generar-el-informe.md`, sección 5: qué lee y cómo calcula.
5. **Lo propio de tu pipeline**:
   - de `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, las secciones 10 (veredictos y destinos) y 11 (estructura del informe): es lo que vas a leer;
   - de `docs/tests/qa-1-escribir-casos-de-prueba.md`, las secciones 7 y 8: las reglas para corregir o agregar un caso (A.2);
   - el índice de `docs/adr/adr-general.md` y sus apartados «Formato de un ADR», «Cuándo se abre un ADR y cuándo se continúa» y «Cómo cerrar un ADR», y el índice de `docs/adr/adr-pruebas.md`;
   - `../qa-metricas/docs/pendientes-calculo-de-salud.md`;
   - el informe rezagado vigente, si existe (`docs/tests/informe_rezagado_*.md`).

   Lees qa-1 y qa-3 como referencia de formato y de reglas, no como instrucciones: tu trabajo es este prompt.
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

En este pipeline, la huella de la regla 10 cubre al menos los CSV, los informes de la herramienta (hasta que los borres), la plantilla y los documentos qa-1 a qa-5. Antes de empezar, guarda además en tu scratchpad una copia de los informes de conclusiones: los vas a vaciar y después a borrar.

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

En este pipeline, además: si una sesión del pipeline 1 puede estar editando `pytest.ini`, vuelve a leerlo justo antes de editarlo y cambia solo tus líneas. Haz una copia nueva del proyecto después de cada corrección A.2, antes de comprobarla.

---

## 4. Rol y objetivo

Eres QA del proyecto. Consumir es llevar cada hallazgo de los informes de conclusiones a su destino y borrarlo del informe: lo que se aplica o se mueve desaparece del informe. Es un trabajo más mecánico que de análisis: el análisis lo hizo el pipeline 3 y cada hallazgo trae su destino (qa-3, sección 10). Tu aporte propio es la síntesis: el mismo hallazgo aparece en varios informes y va una sola vez a su destino.

Tu misión principal es separar los destinatarios:

- **Los descubrimientos reales**, para los desarrolladores: Etiqueta y Observación QA, con su prioridad (A.1).
- **Los falsos positivos y posibles falsos positivos**, para el QA que no desarrolla: Notas, etiquetas y ajustes de salud (A.3, A.4), o corrección de las pruebas (A.2). Nada de esto va a la Observación QA: las Notas las lee el QA y las Observaciones QA, los desarrolladores.
- **Las decisiones pendientes**, para el equipo: ADR (A.5).
- **Las mejoras de la herramienta**, para quien la mantiene: pendientes, sin aplicarlas (B).

Qué pasa con cada sección de un informe:

| Sección del informe | Qué se hace |
| --- | --- |
| 1. Cómo leer este informe | Se mantiene |
| 2. Resumen | Se mantiene |
| 3. Método y pruebas realizadas | Se mantiene |
| 4. Causas transversales | Cada C-n va a sus destinos y se borra |
| 5. Defectos reales y observaciones reales menores | Cada D-n y R-n va a A.1 (y A.5 si corresponde) y se borra |
| 6. Análisis test por test | Cada caso se borra cuando todos sus destinos están hechos; un criterio se borra cuando no le quedan casos |
| 7. Salud global recalculada | «Lo que esto dice de la herramienta» va a B; después se borra la sección entera |
| 8. Recomendaciones ordenadas | Cada fila se ejecuta a través de su destino y se borra |
| 9. Referencias | Se mantiene |

**Informe consumido:** sus secciones 4 a 8 solo tienen el título, o puntos A.6 que esperan el informe rezagado. Borrar lo consumido sirve como registro del avance: si la sesión se corta, otra puede seguir desde donde quedó.

---

## 5. Orden de trabajo

### 5.1. Inventario

1. Lista los informes de conclusiones y comprueba la entrada (sección 1).
2. De cada informe, lee la sección 8 (el índice de lo que hay que hacer) y después las secciones 4 a 7.
3. Escribe en tu scratchpad una lista de trabajo con una fila por hallazgo: historia, código (C-n, D-n, R-n o caso), destino, acción, archivo de destino y estado.

### 5.2. Síntesis entre historias

Agrupa las filas que son lo mismo en varios informes: la misma causa en el mismo commit, el mismo archivo y función del código, el mismo pendiente de la herramienta, el mismo ADR, el mismo punto del rezagado. Cada grupo va **una sola vez** a su destino:

| Lo repetido | Va a |
| --- | --- |
| Una decisión que toca dos o más historias | Un solo ADR en `docs/adr/adr-general.md`, con los casos afectados de todas |
| Casos que hay que ajustar porque cambió el sistema y no su criterio | Un solo ADR en `docs/adr/adr-pruebas.md`, con los casos afectados de todas las historias |
| Una mejora de la herramienta | Un solo `P-n` en los pendientes, con la evidencia de todas las historias |
| Una corrección en `src/conftest.py`, `src/utiles_pruebas.py` o `pytest.ini` | Un solo cambio |
| Lo transversal sin destino | Un solo punto del rezagado |

Los destinos de cada caso (A.1, A.3, A.4, `sin_implementacion`) siguen siendo de cada caso aunque la causa sea compartida: su Nota u Observación puede citar el ADR o el pendiente común.

Si dos informes se contradicen sobre lo mismo (un destino distinto para la misma causa, cifras incompatibles), pregunta antes de aplicar.

### 5.3. Primero lo compartido

1. Las correcciones A.2 de `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini`.
2. Los ADR generales (A.5).
3. Los pendientes de la herramienta (B).

### 5.4. Después, historia por historia

1. Sección 5: escribe las Observaciones QA (A.1).
2. Sección 6, caso por caso: aplica sus destinos y borra el caso.
3. Sección 4: cada C-n se borra cuando no quedan casos que la citen y sus destinos propios están hechos.
4. Sección 7: los puntos B que no estaban ya, a los pendientes; borra la sección.
5. Sección 8: borra cada fila hecha.
6. Comprueba la historia (5.5).

### 5.5. Comprobar cada historia

- El script de qa-2, 5.4 sobre su `.md` da 0 problemas.
- El número de casos del `.md` es el mismo de antes, más los casos nuevos que agregaste: no se perdió ninguno.
- Las pruebas corregidas o nuevas, en tu copia y por turnos (3.1): se recolectan, y su resultado es el que espera el informe. Una prueba que documenta un defecto sigue fallando; una corrección de un falso positivo pasa, o falla por la razón que el informe dice.
- Ningún caso tiene a la vez Observación QA y `posible_falso_positivo`.

### 5.6. Al final

1. Lo que quedó marcado A.6 en todos los informes, al informe rezagado (sección 8).
2. El cierre (sección 9).
3. La lista de la sección 10.

---

## 6. Destinos

### 6.1. A.1: Observación QA

- Qué entra: cada D-n y R-n, y los defectos que la sección 6 señala.
- Dónde: campos 6 y 7 del caso, con el formato de qa-5, 5.3. Los cuatro guiones salen de **Qué pasa**, **Causa**, **Corrección** e **Impacto** del D-n o R-n; la prioridad, de su título.
- Observaciones heredadas: si el informe dice que el defecto ya no está, quita los campos 6 y 7; si cambió, actualízalos.

### 6.2. A.2: corrección por código, sin tocar el proyecto

- Qué entra: correcciones de las pruebas, de `src/conftest.py`, de `src/utiles_pruebas.py` o de `pytest.ini`, y casos nuevos para escenarios que ningún caso cubre.
- Pruebas: el guion y su comentario cambian con el mismo texto (qa-2, 5.4). Un caso nuevo se escribe con las reglas de qa-1, secciones 7 y 8: sus cuatro fases en el `.md`, su línea en el índice del criterio con el número siguiente y su función en el `.py`, en el lugar que le toca por su criterio.
- `src/conftest.py` y las ayudas de `src/utiles_pruebas.py` que corren en Ejecución cambian lo que se mide en todas las historias: cada cambio va en el mensaje final. En `src/utiles_pruebas.py`, los modelos se importan dentro de cada función, nunca al principio del archivo (qa-1, 8.5).
- No se vuelve a medir dentro del ciclo: la corrección se mide en el ciclo siguiente. Por eso no se agrega un ajuste para lo que A.2 corrige.
- El código del proyecto nunca se toca: si la solución está ahí, es A.1 o A.5. El código de la herramienta tampoco: si la solución está ahí, es B.

### 6.3. A.3: posible falso positivo

- Dónde: etiqueta `posible_falso_positivo` en el campo 8 y Nota con el prefijo `Posible falso positivo:` (qa-5, 5.4).
- Sin Etiqueta ni Observación QA: no es información para los desarrolladores.
- Nunca en un caso con A.1 (la duda va solo en su Nota) y nunca con un ajuste en el mismo caso.

### 6.4. A.4: falso positivo confirmado o costo explicado

- Con N ≥ 20: la etiqueta `<metrica>:sum_N` o `<metrica>:res_N` en el campo 8, escrita a mano, y la Nota `Ajuste de salud:` (qa-5, 5.4) con las cifras del informe.
- Con N < 20 o costo necesario (V): solo la Nota `Costo explicado:`.
- Notas heredadas: se reescriben o se quitan como dice el informe. Una Nota `Ajuste de salud:` sin su etiqueta no se deja.

### 6.5. `sin_implementacion`

La etiqueta `sin_implementacion` en el campo 8. La Nota del caso ya empieza con `Pendiente de implementación`; si no, se agrega.

### 6.6. El campo 8

El campo 8 va después de los campos 6 y 7, si existen, y antes de la línea en blanco que precede a `#### Notas:`:

```markdown
8. **Etiquetas:**
    - sin_db
    - consultas_lectura:sum_60
```

Una etiqueta por guion, con cuatro espacios de sangría. Si ya existe (con `sin_db` u `omitido`), se agregan líneas debajo; no se crea otro.

Las etiquetas heredadas del ciclo anterior ya están escritas. Con cada una se hace lo que dice «Qué hacer» del caso: **Sigue**, no se toca; **Cambia**, se reemplaza la línea y se actualizan las cifras de su Nota; **Se quita**, se borra la línea y su Nota. Si el campo 8 queda vacío, se borra también su encabezado. Una etiqueta heredada sin veredicto en el informe se deja y se dice en el mensaje final.

### 6.7. A.5: decisión del equipo

- Dónde: un ADR nuevo en `docs/adr/adr-us-XX-<slug>.md` si toca una historia, o en `docs/adr/adr-general.md` si toca dos o más. Si se trata de ajustar casos porque cambió el sistema y no su criterio, va en `docs/adr/adr-pruebas.md`, toque las historias que toque. Si ya hay un ADR sobre lo mismo, no se abre otro: se le agregan la evidencia, los casos afectados y las opciones nuevas, y una entrada en su Historial. Vale también si ya está decidido y el hallazgo obliga a discutirlo otra vez (`adr-general.md`, «Cuándo se abre un ADR y cuándo se continúa»).
- Formato: el de `adr-general.md`, «Formato de un ADR», igual en todos los archivos. Fila en la tabla índice; tabla con Estado (**Propuesto**), Tipo, Propone (QA), Criterios y Casos afectados; **Contexto.**, **Opciones.**, **Propuesta.**, **Decisión.** Pendiente. e **Historial.**
- El ADR tiene que entenderse solo: el informe de conclusiones se borra al terminar. Cita la auditoría como «auditoría de US-XX en `<hash7>`» y copia la evidencia que necesita.
- No cambias la decisión ni das por decidido un ADR: eso lo hace el equipo (qa-5, 4.3). Si un hallazgo reabre una parte de un ADR decidido, el estado pasa a **Aceptado en parte** y la Decisión separa lo decidido de lo pendiente.
- Si un caso depende del ADR, su Nota lo dice: `Depende de ADR-XX-NN.`

### 6.8. B: mejoras de la herramienta

- Dónde: `../qa-metricas/docs/pendientes-calculo-de-salud.md`. Si el punto ya está, se le agrega la evidencia nueva (historia, commit, cifras). Si es nuevo, un `### P-n. <Título>` en «Pendiente» con **Qué pasa.**, **Evidencia.**, **Por qué sigue pendiente.** y **Ajuste propuesto.**
- Nunca se aplica en el código de la herramienta: eso es trabajo entre ciclos (qa-5, 4.4).

### 6.9. A.6: transversal sin destino

- Qué entra: lo que, después de A.1 a A.5 y B, sigue en los informes: hallazgos que afectan a varias historias y no caben en el archivo de una sola, o cuya solución está fuera de lo que este pipeline puede tocar, y que no necesitan una decisión del equipo (eso es A.5 en `adr-general.md`).
- Se deja en el informe, con el destino A.6 escrito, hasta el final; entonces va al rezagado (sección 8), una sola vez aunque esté en varios informes.

### 6.10. Recomendaciones

Cada fila de la sección 8 de un informe se ejecuta a través de su destino y se borra cuando está hecha.

---

## 7. Reglas del consumo

- La Observación QA es solo para los desarrolladores. Todo lo referente a falsos positivos va a las Notas, que lee y resuelve el QA que no desarrolla.
- La prioridad es solo de A.1. Un caso que solo tiene un falso positivo no lleva los campos 6 y 7.
- Un caso con un hallazgo real no lleva `posible_falso_positivo`.
- Un test con `posible_falso_positivo` no tiene una métrica corregida: solo se corrigen con `sum`/`res` las métricas cuya penalización o beneficio se conoce con certeza.
- No se editan los CSV ni los informes de la herramienta. De un informe de conclusiones solo se borra lo consumido: no se reescribe.
- Las fases 1 a 4 de un caso solo cambian en una corrección A.2, siempre junto con el `.py`.

---

## 8. Informe rezagado

Si al final queda algún punto A.6, se escribe en un informe rezagado. Si no queda ninguno, no se crea nada.

- **Si existe un rezagado vigente** (`docs/tests/informe_rezagado_*.md`), los puntos nuevos se agregan a ese archivo, con su número siguiente.
- **Si no**, se crea `docs/tests/informe_rezagado_NN.md`, con `NN` el siguiente al mayor que haya existido, aunque ya se haya borrado. Un número no se reutiliza:

  ```sh
  git log --all --diff-filter=A --name-only --format= -- 'docs/tests/informe_rezagado_*.md' | sort -u
  ls docs/tests/informe_rezagado_*.md 2>/dev/null
  ```

Conserva solo lo que no se pudo aplicar ni mover: sin resumen, sin método, sin salud. Forma:

- Título: `# Informe rezagado NN`, y debajo una línea: `Lo que quedó sin aplicar ni mover al consumir el ciclo QA el AAAA-MM-DD (mediciones en <hash7>).`
- Un `### NN-n. <Título>` por punto, con: **Origen.** (historias y código en su informe, por ejemplo «US-01 C-4, US-02 C-3»), **Qué pasa.**, **Evidencia.** (commits y cifras: el informe de origen se borra), **Por qué no se pudo aplicar ni mover.** y **Qué lo destrabaría.**
- Sin los patrones de qa-2, 5.5: las dos búsquedas sobre el archivo dan 0.

---

## 9. Cierre

1. Comprueba que todos los informes de conclusiones están consumidos (sección 4) y que los puntos A.6 están en el rezagado.
2. Borra con `rm` los informes de conclusiones (`docs/tests/informe_us-XX_<hash7>_conclusiones.md`) y los informes de la herramienta (`docs/tests/informe_us-XX_<hash7>.md`).
3. **No** borres los CSV ni los `.md` de las historias: los CSV los reemplaza la medición siguiente (qa-2, 3.1).
4. Comprueba que persisten los `.md` de las historias, los CSV, la plantilla, los documentos qa-1 a qa-5, el rezagado, los ADR y los pendientes de la herramienta.
5. Busca referencias a los informes borrados (`grep -rn "informe_us-" docs ../qa-metricas/docs`): ninguna debe quedar, salvo en la plantilla, que es contenido histórico.

---

## 10. Lista de comprobación

Comprueba cada punto con un comando o un conteo, no de memoria:

- [ ] Todos los informes de conclusiones estaban consumidos antes de borrarlos: sus secciones 4 a 8 solo tenían el título o puntos A.6.
- [ ] Cada A.1 tiene Etiqueta QA y Observación QA con sus cuatro guiones; ningún caso sin hallazgo real tiene los campos 6 y 7.
- [ ] Cada `posible_falso_positivo`, ajuste o costo explicado tiene su Nota con el prefijo de qa-5, 5.4, y cada Nota `Ajuste de salud:` tiene su etiqueta.
- [ ] Cada etiqueta heredada quedó como dice su informe: sigue, cambiada o quitada.
- [ ] Ningún caso tiene a la vez Observación QA y `posible_falso_positivo`, ni `posible_falso_positivo` con un ajuste.
- [ ] Cada A.5 está en su ADR, con su fila en la tabla índice; lo que tocaba dos o más historias está en `adr-general.md`, y los casos ajustados porque cambió el sistema, en `adr-pruebas.md`, una sola vez.
- [ ] Cada B está en los pendientes de la herramienta, una sola vez; el código de `../qa-metricas` no cambió.
- [ ] El script de qa-2, 5.4 da 0 problemas en cada historia y ningún `.md` perdió casos.
- [ ] Las pruebas corregidas o nuevas se comprobaron en una copia (5.5).
- [ ] Si quedaron puntos A.6, están en el rezagado, una sola vez cada uno, y las búsquedas de qa-2, 5.5 sobre ese archivo y sobre cada ADR tocado dan 0.
- [ ] Los informes de la herramienta y los de conclusiones están borrados; los CSV y los `.md` de las historias, no.
- [ ] Integridad verificada; copia del proyecto borrada.

---

## 11. Mensaje final

Sé breve:

- qué se movió a cada destino, por historia: cuántas Observaciones QA (con su prioridad), Notas, etiquetas, correcciones A.2, ADR nuevos o ampliados y pendientes de la herramienta;
- qué se sintetizó: los hallazgos repetidos entre historias y a dónde fueron;
- los cambios en `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini`, porque cambian la medición de todas las historias;
- qué quedó en el rezagado y por qué, o «sin rezagado»;
- qué se borró;
- el resultado de la comprobación de integridad;
- los commits sugeridos (qa-5, 7.1): `test(<modulo>): corregir <caso> de us-XX` por cada corrección A.2 de pruebas, `test(pruebas): corregir <ayuda o métrica>` si se tocó `conftest.py`, `utiles_pruebas.py` o `pytest.ini`, `docs(pruebas): consumir las conclusiones de us-XX` por historia y `docs(pruebas): cerrar el ciclo QA en <hash7>`.
