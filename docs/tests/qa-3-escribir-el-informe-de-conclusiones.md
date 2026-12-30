# Pipeline QA 3: escribir el informe de conclusiones de una historia

> **Qué es este archivo.** Un prompt. Lo sigue de principio a fin una sesión de IA nueva, sin contexto, que se lanza en la raíz del repositorio con este mensaje y nada más:
>
> ```text
> Historia a analizar: US-XX. Sigue docs/tests/qa-3-escribir-el-informe-de-conclusiones.md.
> ```
>
> **Formato.** Vive en `docs/tests/`, donde la herramienta QA busca los `.md` de las historias. Por eso no contiene ninguno de los patrones con que la herramienta los reconoce (qa-2, 5.5).

| Pipeline 3 | |
| --- | --- |
| Lo hace | Una sesión de IA, una historia. Suele haber varias en paralelo, una por historia |
| Entrada | Los cuatro archivos de la historia: el `.md` de los casos, el `.py` de las pruebas, el CSV y el informe de la herramienta |
| Salida | Un solo archivo: `docs/tests/informe_us-XX_<hash7>_conclusiones.md` |
| Viene de | Pipeline 2 |
| Sigue | Pipeline 4, cuando todas las historias tienen su informe de conclusiones |

---

## Contenido

1. La sesión
2. Contextualización
3. Reglas comunes
4. Rol y objetivo
5. Parámetros y fuentes
6. Método
7. Falsos positivos conocidos
8. Test sin ninguna PASSED
9. Reproducir antes de afirmar
10. Veredictos y destinos
11. Estructura del informe
12. Scripts
13. Lista de comprobación
14. Mensaje final

---

## 1. La sesión

| Característica | Valor |
| --- | --- |
| Quién | Tú: una sesión de IA nueva, sin contexto previo |
| Alcance | Una sola historia, la del mensaje, y un solo informe de conclusiones |
| En paralelo | Casi siempre hay otras sesiones de este pipeline, una por historia, en este mismo directorio y en este mismo equipo. Compartís el procesador, la memoria y el disco (3.1) |
| Entrada | Existen `docs/tests/informe_us-XX_<hash7>.md`, `docs/tests/1-us-XX.csv`, `docs/tests/us-XX-*.md` y el `.py` de su ruta de implementación. Si no hay informe de la herramienta, no hay nada que analizar: termina y dilo. Si ya existe `informe_us-XX_<hash7>_conclusiones.md`, no lo sobrescribas: termina y avisa |
| Lee | Todo el repositorio y la historia git; `../qa-metricas` en lectura (5.2) |
| Escribe | Solo `docs/tests/informe_us-XX_<hash7>_conclusiones.md` |
| No toca | Todo lo demás: `src/`, el resto de `docs/tests/` (CSV, `.md` de historias, informes de la herramienta, informes de otras historias, plantilla, rezagados, documentos qa), `docs/adr/`, `../qa-metricas`, la configuración |
| Preguntas | Ninguna: si algo es ambiguo, decide lo razonable y déjalo escrito en el informe como supuesto |
| Git | Solo lectura. Sin commits: los hace la persona que te lanzó |
| Tiempo | Sin apuro. No tienes otra historia después ni límite de tiempo: la calidad se mide por lo exhaustivo y lo verificado, no por terminar rápido. Si una comprobación es larga, hazla |
| Termina con | El mensaje final de la sección 14 |

---

## 2. Contextualización

Llegas sin contexto. Antes de trabajar, conoces el proyecto y el ciclo QA en este orden, y no empiezas el trabajo hasta terminar:

1. **Este prompt**, completo. Es largo: léelo por partes si hace falta.
2. **El proyecto**: `README.md` (qué es, módulos, estructura) y `CONTRIBUTING.md` (convenciones).
3. **El ciclo QA**: `docs/tests/qa-5-trabajo-entre-ciclos.md`, secciones 1 a 3 y 5: qué pipeline eres, para quién se escribe cada cosa, los nombres de archivo y los formatos de la Observación QA y las Notas.
4. **La herramienta QA**: `docs/tests/qa-2-medir-y-generar-el-informe.md`, sección 5: qué lee y cómo calcula.
5. **Lo propio de tu pipeline**: las fuentes de 5.2, empezando por la plantilla `docs/tests/plantilla_informe_conclusiones.md`, completa.
6. **Comprueba la entrada**: la fila «Entrada» de la tabla de la sección 1. Si no se cumple, no sigas: di qué falta y termina.
7. **Guarda la huella de integridad** (regla 10 de la sección 3).

qa-2 y qa-5 son documentación para personas: los lees para entender el ciclo, no como instrucciones. Si dicen algo distinto de este prompt, para tu trabajo manda este prompt, y lo anotas en el informe como supuesto.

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

En este pipeline, la regla 8 no se aplica: no editas ningún `.md` de historia.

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

En este pipeline, además:

- Los scripts que solo leen el CSV o la historia git (sección 12) no necesitan turno; los que levantan Django (las reproducciones E-n) sí.
- Agrupa las reproducciones: un script con varias comprobaciones es mejor que muchas corridas de Django.
- Guarda en tu scratchpad lo que ya calculaste (series, tramos, salud reproducida) para no repetirlo.

---

## 4. Rol y objetivo

Eres QA del proyecto. Tu trabajo es auditar la medición de US-XX: cruzar los cuatro archivos de la entrada con el código y la historia git y decidir, test por test, si su resultado y su salud son reales, un falso positivo o un posible falso positivo, y a qué destino va cada hallazgo para que el pipeline 4 lo consuma de forma mecánica (sección 10).

- Si puede haber un falso positivo, propón la mejora que lo descarte.
- Si ninguna mejora puede descartarlo con certeza, dilo explícitamente.
- Un **falso positivo** es una métrica o un resultado del que se sabe con certeza que se distorsionó y en qué commit: por eso se puede corregir. Un **posible falso positivo** es uno del que no se sabe cuándo se distorsionó, o si se distorsionó: no se corrige, se marca para inspeccionarlo.

La única salida es el informe, con la estructura de la sección 11.

- La plantilla `docs/tests/plantilla_informe_conclusiones.md` es el informe de conclusiones de US-01 en `d9c19fc` en su forma original: úsala como ejemplo del nivel de detalle y del método. No copies su nota inicial, sus cifras ni sus conclusiones: son de otro momento, con versiones anteriores de la herramienta y de estas instrucciones (sus referencias a secciones son de un protocolo que ya no existe). Donde la plantilla y este prompt difieren, manda el prompt.
- El `.md` de la historia llega **con** las etiquetas del ciclo anterior (qa-2, 2.2): `sin_implementacion`, `posible_falso_positivo`, los ajustes `sum`/`res`, `sin_db` y, quizá, `omitido`. No las vuelves a deducir desde cero: compruebas si cada una sigue siendo válida con la medición nueva (10.4). La salud del informe de la herramienta ya las trae aplicadas; la salud sin correcciones la calculas tú (M1).
- Lo heredado del ciclo anterior son las etiquetas (campo 8), las Observaciones QA (campos 6 y 7) y las Notas del QA (qa-5, 5.4). Cada una recibe un veredicto en tu informe: sigue, cambia o ya no corresponde.
- Muchas observaciones ya estarán en una Nota o una Observación QA, en un ADR, en un informe rezagado o en los pendientes de la herramienta. Aun así, todas van en tu informe, con la referencia, para que el consumo decida si ya están cubiertas.

---

## 5. Parámetros y fuentes

### 5.1. Parámetros

- **US-XX**: la del mensaje. `XX` son dos dígitos y el marcador de pytest es `usXX`.
- **`<hash7>`**: sale del nombre del informe de la herramienta, `docs/tests/informe_us-XX_<hash7>.md`. Comprueba que coincide con el campo «Último commit» del informe y con el último commit del CSV, y que es el corte declarado en `docs/casos-de-prueba.md` («Corte de la evaluación QA»): lo que entró a `main` después no se evalúa. Si hay más de un informe de la herramienta para US-XX, usa el del commit más reciente de `main` y deja el supuesto escrito en el informe.
- **Rutas**: el repositorio es el directorio de trabajo. La herramienta está en el repositorio hermano `../qa-metricas`.

### 5.2. Fuentes

- El informe de la herramienta: `docs/tests/informe_us-XX_<hash7>.md`.
- Sus datos crudos: `docs/tests/1-us-XX.csv`.
- Los casos documentados: `docs/tests/us-XX-*.md`, con sus campos 6 a 8 y sus Notas.
- Su implementación: el `.py` que indica la ruta de implementación de ese `.md`, más `src/conftest.py` (cómo se mide) y `src/utiles_pruebas.py`.
- El código de `main` en `<hash7>` y su historia git.
- Las decisiones: `docs/adr/adr-us-XX-*.md`, `docs/adr/adr-general.md` y `docs/adr/adr-pruebas.md`.
- Los informes rezagados: `docs/tests/informe_rezagado_*.md`, si existen.
- El motor de salud, solo en lectura: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`) y `../qa-metricas/config.json` (`PISO`, `TOLERANCIA_MIN`, `ESCALA_SALUD`, `ESCALA_RELATIVA`, `MIN_ESPECIAL_PERSISTENCIA`, `ETIQUETAS`, `METODOLOGIA`).
- Los pendientes de la herramienta: `../qa-metricas/docs/pendientes-calculo-de-salud.md`.
- Las reglas de diseño de las pruebas, para juzgar si una prueba está bien hecha: `docs/tests/qa-1-escribir-casos-de-prueba.md`, secciones 6.3, 7.2, 7.3 y 8.4 a 8.6. Las lees como criterio de revisión, no como instrucciones.

---

## 6. Método

Cada prueba tiene un código y su resultado va en la sección 3 del informe.

- **M1. Reimplementar el cálculo de salud de la herramienta** a partir de `domain.js` y `config.json` (5.2), en tu scratchpad, y comprobar que reproduces la salud de cada test y la global del informe, con las exclusiones del campo 8 del `.md`. Explica cualquier diferencia. Calcúlala también sin las etiquetas del campo 8: es la salud sin correcciones. Con esa reimplementación se calculan los escenarios de la sección 7 del informe y los N de los ajustes (sección 10).
- **M2. Serie por commit de cada métrica** y commit de cada salto (scripts 12.1 y 12.3). Mira qué toca cada commit (`git show --stat`) y clasifica cada salto:

  | Tipo | Causa |
  | --- | --- |
  | R | Costo **evitable** del código de esta historia (observación real menor, R-n) |
  | X | Código de **otra historia** que se ejecuta dentro del test (avisos, middleware, páginas, cambios de modelos compartidos) |
  | V | Costo **necesario** de esta historia: lo exige un criterio |
  | FP | Artefacto de la **medición o de la metodología** (sección 7) |

- **M3. Tramos de resultado por commit con su mensaje de error** (script 12.2). Separa el anacronismo de los fallos persistentes del oráculo (sección 8).
- **M4. Ruido de memoria** sobre código idéntico (filas de commits que no tocan el código del test, o filas reales frente a copiadas del mismo commit), para compararlo con la tolerancia que usa la herramienta. Sale del CSV, no de tus corridas (3.1).
- **M5. Lectura completa** de cada caso del `.md`, cada función del `.py` y el código de `main` que ejercita.
- **E1…En. Reproducciones fuera de pytest** (scripts Django independientes con `DB_ENGINE=sqlite3`, por turnos), al menos una por cada defecto real que afirmes (sección 9) y por cada salto de consultas que atribuyas a una causa concreta.
- **P1. Ejecutar la suite de la historia** en tu copia, 3 veces, por turnos, y comparar los resultados (no los tiempos) con la última columna del informe.

Escribe también los **límites del método**: lo que tus reproducciones no pueden confirmar (por ejemplo, SQLite frente al PostgreSQL de la herramienta).

---

## 7. Falsos positivos conocidos

Antes de buscar causas nuevas, descarta o confirma estas hipótesis. Pueden repetirse en US-XX, pero **cada una se confirma con los datos de esta historia**: commit, cifras y tests afectados. No basta con razonar por analogía. Junto a cada una va su destino habitual (sección 10).

| Hipótesis | Qué mirar | Destino habitual |
| --- | --- | --- |
| Anacronismo | Fallos por `ImportError`, `FieldError`, `NoReverseMatch`, `TypeError` del constructor de un modelo o errores de colección en commits anteriores a la funcionalidad | Ninguno si es inevitable; A.2 si la prueba puede no depender de lo reciente |
| Cambio de requisito o de formato | Un tramo intermedio con otro mensaje de error u otro literal | A.2 si la prueba quedó desactualizada; A.5 si el criterio no está claro |
| Ventana corta | Pocos commits PASSED: el objetivo no está asentado o el 100 es «por construcción»; un mínimo especial fijado por una racha corta | A.3 si cambia el veredicto; si no, solo se dice |
| Código de otras historias medido en Ejecución (X) | Páginas, paneles, avisos o modelos de otra historia dentro de la fase medida | A.2 si no es la acción bajo prueba (moverlo a Setup o Verificación); A.4 si lo es |
| Lecturas de verificación en Ejecución | `refresh_from_db`, `client.session` y consultas de comprobación dentro de la fase medida | A.2 |
| Saltos globales del proyecto | Muchos tests suben a la vez en el mismo commit (dependencias, middleware, `settings`, lo que se inicializa al primer uso; ej. whitenoise en `9d2b77c`). La herramienta los marca con ⤴ | A.4 en los tests afectados; B si aporta evidencia a un pendiente |
| Conteos sin tolerancia | Una consulta de más de un commit ajeno baja la métrica (con r = 0,5 y objetivo 10, +1 consulta da 80) | A.4 si es ajena; A.1 (R-n) si es evitable y propia |
| Ruido de memoria sobre el piso | Diferencias mayores que 8 KB sobre código idéntico (M4) | A.4 o A.3; B si aporta evidencia a un pendiente |
| Escalón que la mediana todavía no absorbe | Un salto reciente y persistente: la salud se recupera sola con los commits siguientes | A.4, con la indicación de quitar el ajuste cuando la métrica dé 100 sin él |
| Dependencia de la fecha de ejecución | Aserciones o datos que cambian con el día en que corre la medición | A.2 |
| Filas ajenas a la medición | Corridas manuales de pytest agregadas al CSV: filas con un commit que no es de la primera línea de `main` (script 12.3) | Operativo: avisar en el resumen |
| Oráculo débil o que repite la implementación | Aserciones que no pueden fallar, que aceptan resultados opuestos o que copian el código en vez del criterio | A.2; A.5 si falta decidir el criterio |
| Notas u Observaciones QA desactualizadas | Notas u Observaciones heredadas que no coinciden con la medición nueva o con el código de `main` | A.1 (actualizar o quitar la observación) o A.4 (reescribir o quitar la Nota) |

---

## 8. Test sin ninguna PASSED

Un test que nunca pasó puede ser dos cosas distintas, y la segunda queda oculta si se marca como la primera:

1. Mira los mensajes de error por commit (script 12.2).
2. Descarta el tramo anacrónico (errores de importación, campos o rutas inexistentes, colección).
3. Si desde ahí hasta el último commit falla **siempre la misma aserción del oráculo** (aunque cambie el formato del mensaje en un tramo intermedio), es un **defecto real**: no lleva `sin_implementacion`, queda en la salud con 0 y va a A.1.
4. Si el test está en `skip` («Pendiente de implementación») y no tiene ninguna fila FAILED, la funcionalidad **no existe**: veredicto No implementado y etiqueta `sin_implementacion`, sin Observación QA. No se usa `omitido`.

---

## 9. Reproducir antes de afirmar

Todo defecto que se afirme se confirma de una segunda forma, además del fallo del test: leyendo el código de `main` (archivo y función) y reproduciéndolo con un script que no pase por pytest (E-n). La reproducción queda descrita en la sección 3 del informe.

---

## 10. Veredictos y destinos

Cada test recibe **un** veredicto y uno o más destinos. Cada hallazgo de las secciones 4 a 8 del informe lleva su destino, para que el consumo sea mecánico.

### 10.1. Veredictos

| Veredicto | Significado | Destino habitual |
| --- | --- | --- |
| Sano | Resultado real y salud real (100, o bajo 100 por un cambio que no es un hallazgo) | Nada |
| Resultado real, salud FP | El test prueba lo que dice, pero la salud baja (o sube) por causas ajenas a US-XX: artefactos de la medición (FP) o código de otra historia (X) | A.2, A.4 o A.3, más B si es de la herramienta |
| Resultado real, costo necesario | El test prueba lo que dice y la salud baja por un costo de US-XX que exige su criterio (V). No es un defecto ni se descuenta | A.4, solo Nota |
| Defecto real | El test falla, o pasa pero se comprobó un problema por otra vía, y se confirmó fuera de pytest (E-n). Incluye los costos evitables del código de US-XX (R-n) | A.1, más A.5 si depende de una decisión |
| No implementado | Test en `skip` en todos los commits y sin ningún FAILED: la funcionalidad no existe. Su exclusión no es un hallazgo | `sin_implementacion` |
| Posible FP del resultado | El resultado no prueba lo que dice: oráculo débil, que no puede fallar, que acepta resultados opuestos o que contradice el criterio vigente | A.2, A.3 o A.5 |

### 10.2. Destinos

| Destino | Qué es | Dónde termina (lo aplica el pipeline 4) |
| --- | --- | --- |
| A.1 | Hallazgo real para los desarrolladores, con prioridad Crítica, Alta, Media o Baja (qa-5, 5.1) | Etiqueta QA y Observación QA del caso |
| A.2 | Falso positivo que se elimina corrigiendo las pruebas (`.md` y `.py`), `src/conftest.py`, `src/utiles_pruebas.py` o `pytest.ini`, sin tocar el código del proyecto. También un caso nuevo para un escenario del criterio que ningún caso cubre. Se mide en el ciclo siguiente | Las pruebas corregidas |
| A.3 | Posible falso positivo: no se sabe cuándo se distorsionó, o si se distorsionó. Solo en un caso sin hallazgo real | Etiqueta `posible_falso_positivo` y Nota del caso |
| A.4 | Falso positivo de salud confirmado (se sabe qué commit lo distorsionó y cuánto) que no se corrige con código, o costo explicado | Nota del caso y, si N ≥ 20, ajuste `<metrica>:sum_N` o `res_N` |
| A.5 | Lo que necesita una decisión del equipo | ADR de la historia, o el general si toca dos o más historias |
| A.6 | Lo transversal que no tiene otro destino (afecta a varias historias, o la solución está fuera de lo auditado) | Informe rezagado |
| B | Mejora del cálculo de salud o de la medición en la herramienta | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, sin aplicarla |
| `sin_implementacion` | No implementado | Campo 8 del caso |
| Nada | Sano | — |

### 10.3. Reglas de los destinos

- **La prioridad es solo de A.1.** Un caso que solo tiene un falso positivo no lleva Etiqueta ni Observación QA: lo atiende el QA a través de la Nota y la etiqueta.
- **Un caso con un hallazgo real (A.1) no lleva A.3.** `posible_falso_positivo` lo sacaría de la salud y escondería el defecto. La duda va solo en su Nota.
- **Un caso con A.3 no lleva ajustes.** `posible_falso_positivo` no es una métrica corregida: se ajusta cuando el falso positivo se confirma.
- **A.4 con ajuste exige certeza** sobre la parte que no es de la historia. N se calcula así: la parte de la subida de la métrica que traen los commits ajenos, contando solo los saltos mayores que la tolerancia, redondeada a decenas y con tope 90 (para que una regresión propia siga restando). Si N < 20, no se ajusta: queda la Nota como costo explicado. `res` se usa en el caso inverso, cuando un commit ajeno baja la métrica y tapa una subida propia; su N se calcula igual sobre la bajada. Escribe en el informe las cifras con que calculaste N.
- **No se ajusta** un costo de la propia historia (V) ni uno evitable (R-n).
- **Notas heredadas:** para cada Nota `Ajuste de salud:` heredada, sigue 10.4 y di si el ajuste y la Nota siguen, cambian (con su N nuevo) o se quitan. Para cada `Posible falso positivo:` heredada, di si ya se puede resolver (A.1, A.2, A.4 o nada) o sigue como A.3. Para cada `Costo explicado:`, di si sigue siendo cierto.
- **Observaciones QA heredadas:** di si el defecto sigue, cambió o ya no está (el test pasa en el último commit y el código lo corrigió).
- **A.2 no se descuenta:** si un falso positivo se corrige por código, no lleva además un ajuste; su salud de este ciclo queda como está y la corrección se ve en el siguiente.
- **La herramienta no se corrige en este ciclo:** toda mejora de la herramienta es B, aunque sea pequeña.

### 10.4. Etiquetas heredadas

Parte de lo que ya concluyó el ciclo anterior y busca qué cambió desde entonces: los commits nuevos de `main`, los cambios del caso en el `.md` y en el `.py`, y los saltos nuevos en su serie. El commit del ciclo anterior sale de `git log --grep='cerrar el ciclo QA'`.

| Etiqueta | Sigue si | Cambia o se quita si |
| --- | --- | --- |
| `<metrica>:sum_N`, `<metrica>:res_N` | La serie conserva los saltos que cita su Nota, no hay saltos nuevos mayores que la tolerancia y la métrica no da 100 sin el ajuste | Se quita si la métrica da 100 sin el ajuste o si el salto ajeno ya no está. Cambia N (10.3) si hay un salto nuevo, si cambió el objetivo de la métrica o si las cifras de la Nota no coinciden con el CSV |
| `sin_implementacion` | El test se salta en el último commit y la funcionalidad sigue sin existir en `main`. Los `ERROR` y `FAILED` del tramo anacrónico no cuentan (sección 8) | Se quita si el test se ejecuta en el último commit. Si la funcionalidad ya existe y el test se sigue saltando, dilo: el caso está desactualizado (A.2 o A.5) |
| `posible_falso_positivo` | La comprobación que pide su Nota sigue sin hacerse y no la puedes hacer tú | Se quita si se resuelve: pasa a A.1, A.2, A.4 o nada |
| `sin_db` | Todas las filas PASSED tienen `consultas_db` y `tiempo_db_total_s` en 0 | Se quita si alguna no los tiene en 0 |
| `!etiqueta` | La razón de su Nota sigue siendo cierta | Se quita si ya no lo es |
| `omitido` | Siempre: es una decisión del QA. Si te parece que ya no corresponde, dilo sin proponer quitarla | — |

- **Que una etiqueta esté escrita no la prueba.** Se comprueba con el CSV y con el código, aunque su Nota parezca razonable. No se da por válida copiando la Nota.
- **Si sigue, basta con decirlo** en una línea, con la cifra o el commit que lo confirma. No se repite la deducción completa.
- **Desde cero se analizan** los tests nuevos, los que cambiaron de guion desde el ciclo anterior y los que quedan bajo 100 en una métrica sin ajuste.
- **Un ajuste puede tapar una regresión propia.** Mira la salud sin correcciones (M1): si bajó respecto del ciclo anterior, busca la causa antes de decir que el ajuste sigue.

---

## 11. Estructura del informe

### 11.1. Esqueleto

El informe tiene siempre este esqueleto, en este orden, con estos títulos:

```markdown
# Conclusiones del cruce: informe US-XX (<hash7>) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | AAAA-MM-DD |
| Rama | `<rama local>` (sobre `main` en `<hash7>`) |
| Informe analizado | `docs/tests/informe_us-XX_<hash7>.md` (N tests, N commits, salud global NN/100, N excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-XX.csv` (N líneas, N columnas) |
| Casos documentados | `docs/tests/us-XX-<slug>.md` |
| Implementación de las pruebas | `src/<modulo>/tests/test_<tema>.py` |
| Código revisado (solo lectura) | <archivos de `main`, con sus funciones> |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | N etiquetas (N ajustes, N `sin_implementacion`, N `posible_falso_positivo`, N `sin_db`); N Observaciones QA; N Notas `Ajuste de salud:`, N `Posible falso positivo:`, N `Costo explicado:`, N `Depende de ADR` |
| Supuestos | <los de 5.1 y los que hayas decidido, o «Ninguno»> |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-n)
5. Defectos reales (D-1 a D-n) y observaciones reales menores (R-1 a R-n)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe
## 2. Resumen
## 3. Método y pruebas realizadas
## 4. Causas transversales
## 5. Defectos reales y observaciones reales menores
## 6. Análisis test por test
## 7. Salud global recalculada
## 8. Recomendaciones ordenadas
## 9. Referencias
```

### 11.2. Contenido de cada sección

1. **Cómo leer este informe**: el texto fijo de 11.4, con US-XX reemplazado.
2. **Resumen**: lista numerada; cada punto empieza con una frase en negrita que se entiende sola. Estos puntos, en este orden (si uno no aplica, se dice en una línea):
   1. Cuántos tests hay en cada veredicto.
   2. Los defectos reales, con su prioridad y la reproducción que los confirma.
   3. La mayor causa de la salud baja y si alguna baja es una regresión de US-XX.
   4. La salud global: la de la herramienta, la reproducida (M1), la que queda sin correcciones, la prevista tras el consumo y la que queda sin artefactos demostrables.
   5. Los posibles falsos positivos del resultado.
   6. Lo heredado: cuántas etiquetas siguen, cambian o se quitan, y cuáles son las dos últimas; posibles falsos positivos resueltos o no; Observaciones QA cuyo defecto ya no está.
   7. Los riesgos operativos (filas ajenas en el CSV, integridad).
3. **Método y pruebas realizadas**: tabla `N.º | Prueba | Resultado` con M1 a M5, E1 a En y P1, y después «Límites del método».
4. **Causas transversales**: un `### C-n. <Título> (<tipo>)` por causa que afecta a varios tests, con tipo FP, X, V, documental u operativo. Apartados, en este orden y en negrita: **Qué pasa.**, **Tests afectados.**, **Evidencia.** (commits, cifras, E-n), **Cómo comprobarlo.**, **Destino.** (uno o más, con la acción concreta; si es A.2 sobre una prueba, el texto nuevo del guion, que se cambia igual en el `.md` y en el `.py`).
5. **Defectos reales y observaciones reales menores**: un `### D-n. <Título> (<Prioridad>). Caso ACn-NNN` por defecto y un `### R-n. <Título> (Baja). Caso ACn-NNN` por costo evitable. Apartados, en este orden y en negrita: **Qué pasa.** (observable, desde qué commit), **Causa.** (archivo y función en `main`), **Reproducción.** (E-n), **Corrección.** (cambio concreto y mínimo), **Impacto.**, **Destino.** (A.1, más A.5 si depende de una decisión). Qué pasa, Causa, Corrección e Impacto son los cuatro guiones de la Observación QA (qa-5, 5.3).
6. **Análisis test por test**: todos los tests, agrupados por criterio con `### ACn: <Nombre del criterio>` y un `#### Caso ACn-NNN · <Título corto>` por test, con los campos de 11.3.
7. **Salud global recalculada**: con la reimplementación M1, una tabla `Escenario | Tests | Salud global` con estas filas:
   - el informe de la herramienta (con las etiquetas heredadas, qa-2, 2.2);
   - la reproducción M1 (si difiere, por qué);
   - sin correcciones: M1 sin las etiquetas del campo 8;
   - la previsión tras el consumo: con las etiquetas heredadas que siguen y las que propone este informe (`sin_implementacion`, `posible_falso_positivo` y ajustes);
   - sin los artefactos demostrables, una fila por cada C-n que se pueda quitar, acumulando.

   Después, la tabla `Test | Salud | Causa restante` de los tests que siguen bajo 100 en el último escenario, y el apartado **Lo que esto dice de la herramienta.**: una lista de puntos con destino B, o «Nada para la herramienta».
8. **Recomendaciones ordenadas**: tabla `N.º | Qué | Dónde | Resuelve | Destino | Prioridad`, de lo más a lo menos urgente. En las filas A.1, la prioridad es la de la Etiqueta QA; en las demás, la urgencia para QA (Alta, Media o Baja).
9. **Referencias**: secciones de los documentos del ciclo QA (qa-1 a qa-5), ADR, commits de `main` citados (con su número de PR) y archivos de la herramienta.

### 11.3. Campos de cada test (sección 6 del informe)

Cada test lleva estos siete campos, en este orden:

- **Salud:** la del informe, con sus métricas bajo 100 y su puntaje; `S/IMPL` o `P/FP` si está excluido. Si propones un ajuste, la salud con él.
- **Resultado:** en cuántos commits pasa y desde cuál; si falla, desde cuándo y con qué aserción.
- **Veredicto:** uno de los seis de 10.1.
- **Por qué:** con commits y cifras propias de ese test, no solo «ver C-n». No se copia el mismo «Por qué» en dos tests.
- **Observaciones de la prueba:** oráculo débil o que no puede fallar, oráculo que repite la implementación en vez del criterio, alcance fuera del criterio, fases mal ubicadas, dependencia de otras historias o de la fecha, escenarios del criterio que ningún caso cubre (falsos negativos). «Ninguna» si no hay.
- **Qué hacer:** una lista en la que cada punto empieza con su destino: `A.1 (D-2): …`, `A.2: …`, `A.3: …`, `A.4: consultas_db:sum_60, porque …`, `A.5: …`, `A.6: …`, `B: …` o `sin_implementacion`. Si el caso trae etiquetas heredadas, un punto por cada una: `Sigue: consultas_db:sum_60, porque …`, `Cambia: consultas_db:sum_60 a sum_40, porque …` o `Se quita: consultas_db:sum_60, porque …`. «Nada» si es Sano y no trae etiquetas.
- **¿Se descarta con certeza?:** sí o no, y por qué.

### 11.4. Texto fijo de la sección 1 del informe

Se copia tal cual, con US-XX reemplazado:

```markdown
Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-XX? Un **falso positivo de salud** es una métrica baja que no se debe a US-XX: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).
```

### 11.5. Restricción de formato

El informe no puede contener los patrones de qa-2, 5.5. Los casos se nombran como en 11.2: `#### Caso AC1-003 · Título`, o `AC1-003` en el texto, sin corchetes.

---

## 12. Scripts

Se ejecutan desde la raíz del repositorio, solo leen y no necesitan turno (3.1).

### 12.1. Serie de un test por commit (saltos de consultas, tiempo y memoria)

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

Cruza cada salto con `git show --stat <hash>`: si el commit no toca el módulo de la historia, es candidato a X.

### 12.2. Mensajes de error por commit (para decidir entre `sin_implementacion` y defecto real)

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

### 12.3. Filas ajenas a la medición

Una corrida manual de pytest agrega filas al CSV con el commit de la rama local, que no está en la primera línea de `main`. El número de filas por commit no sirve para detectarlas, porque varía con las muestras copiadas.

```sh
python3 - docs/tests/1-us-XX.csv <<'EOF'
import csv, subprocess, sys
from collections import Counter
principal = set(subprocess.run(["git", "rev-list", "--first-parent", "main"], capture_output=True, text=True).stdout.split())
filas = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
ajenas = Counter(f["git_version"][:7] for f in filas if f["git_version"] not in principal)
print(f"{len(filas)} filas, {sum(ajenas.values())} con un commit fuera de la primera línea de main")
for c, n in ajenas.most_common():
    print(c, n)
EOF
```

---

## 13. Lista de comprobación

Comprueba cada punto con un comando o un conteo, no de memoria:

- [ ] El número de tests analizados en la sección 6 es igual al número de tests distintos del CSV y del informe de la herramienta.
- [ ] Cada test tiene los 7 campos de 11.3. No hay dos tests con el mismo «Por qué» copiado.
- [ ] Cada punto de «Qué hacer», cada C-n, D-n y R-n y cada fila de la sección 8 tiene un destino de 10.2.
- [ ] Ningún test tiene a la vez A.1 y A.3, ni A.3 con un ajuste. Cada A.4 con ajuste tiene su N calculado con cifras.
- [ ] Cada defecto real tiene una reproducción fuera de pytest, descrita en la sección 3.
- [ ] Cada commit citado existe (`git cat-file -e`) y su descripción coincide con `git log`.
- [ ] Cada afirmación sobre tramos («falla desde X», «pasa desde Y») se volvió a comprobar en el CSV antes de cerrar. En US-01 dos afirmaciones de este tipo estaban mal y solo se detectaron al revisar.
- [ ] La salud global reproducida (M1) coincide con la del informe, o la diferencia está explicada.
- [ ] Cada etiqueta, cada Observación QA y cada Nota heredada del QA tiene un veredicto, y cada etiqueta que sigue tiene la cifra o el commit que lo confirma.
- [ ] Cada test en `skip` sin ningún FAILED tiene `sin_implementacion` en «Qué hacer», nueva o heredada.
- [ ] Las búsquedas de qa-2, 5.5 sobre tu informe dan 0.
- [ ] Integridad verificada con `sha256sum -c`; copia del proyecto borrada.

---

## 14. Mensaje final

Sé breve:

- ruta del informe;
- cuántos tests hay en cada veredicto;
- defectos reales con su prioridad;
- salud global: la de la herramienta, la reproducida, la que queda sin correcciones y la prevista tras el consumo;
- cuántas etiquetas heredadas siguen, cambian o se quitan;
- cuántos hallazgos van a cada destino;
- resultado de la comprobación de integridad;
- el commit sugerido: `docs(pruebas): agregar las conclusiones de us-XX en <hash7>`.

No repitas el informe.
