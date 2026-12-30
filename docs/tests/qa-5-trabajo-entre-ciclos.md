# Pipeline QA 5: trabajo entre ciclos y vuelta a la medición

> **Qué es este archivo.** Documentación para personas: desarrolladores, QA y equipo. Describe el ciclo QA completo, el trabajo que deja cada ciclo y cómo se vuelve a medir. También es la referencia de los formatos que leen los desarrolladores y el QA (sección 5), del flujo de ramas y commits (sección 7) y de los nombres de archivo (sección 3). Los prompts de los pipelines 1, 3 y 4 lo leen como referencia: no contiene instrucciones para una IA.
>
> **Formato.** Vive en `docs/tests/`, donde la herramienta QA busca los `.md` de las historias. Por eso no contiene ninguno de los patrones con que la herramienta los reconoce (qa-2, 5.5).

| Pipeline 5 | |
| --- | --- |
| Lo hacen | Desarrolladores, QA (el que no desarrolla) y equipo, cada uno en lo suyo |
| Entrada | Observaciones QA, Notas, ADR, informe rezagado y pendientes de la herramienta que dejó el pipeline 4 |
| Salida | Código corregido, falsos positivos resueltos, ADR decididos y aplicados, herramienta mejorada |
| Viene de | Pipeline 4 |
| Sigue | Pipeline 2, cuando el proyecto merece una nueva medición |

---

## Contenido

1. El ciclo QA
2. Para quién se escribe cada cosa
3. Archivos, nombres y qué sobrevive entre ciclos
4. El trabajo entre ciclos
5. Etiqueta QA, Observación QA y Notas
6. Cuándo volver a medir
7. Ramas y commits
8. Lista de control entre ciclos

---

## 1. El ciclo QA

### 1.1. Los cinco pipelines

| N.º | Pipeline | Lo hace | Entrada | Salida | Documento |
| --- | --- | --- | --- | --- | --- |
| 1 | Escribir los casos de prueba | Una sesión de IA nueva por historia | Historia y criterios del backlog | `docs/tests/us-XX-<slug>.md` y `src/<modulo>/tests/test_<tema>.py` | `docs/tests/qa-1-escribir-casos-de-prueba.md` (prompt) |
| 2 | Medir y generar el informe | Una persona, en la herramienta QA | El `.md` y el `.py` de cada historia | `docs/tests/1-us-XX.csv` y `docs/tests/informe_us-XX_<hash7>.md` | `docs/tests/qa-2-medir-y-generar-el-informe.md` (documento) |
| 3 | Escribir el informe de conclusiones | Una sesión de IA nueva por historia; varias en paralelo | El `.md`, el `.py`, el CSV y el informe de la herramienta | `docs/tests/informe_us-XX_<hash7>_conclusiones.md` | `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (prompt) |
| 4 | Consumir los informes de conclusiones | Una sesión de IA nueva para todos los informes | Todos los informes de conclusiones del ciclo | Observaciones QA, Notas, etiquetas, pruebas corregidas, ADR, pendientes de la herramienta y, si queda algo, un informe rezagado. Los informes del ciclo, borrados | `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md` (prompt) |
| 5 | Trabajo entre ciclos | Desarrolladores, QA y equipo | Lo que dejó el pipeline 4 | Código, casos, ADR y herramienta al día | Este documento |

### 1.2. El bucle de 2 a 5

El pipeline 1 se hace una vez por historia: cuando la historia es nueva. Después, el ciclo es un bucle:

```text
1 ──► 2 ──► 3 ──► 4 ──► 5
      ▲                 │
      └─────────────────┘
```

- El pipeline 5 termina en trabajo para todos: los desarrolladores corrigen defectos, el QA resuelve falsos positivos y el equipo decide los ADR.
- Ese trabajo cambia lo que mide el pipeline 2 en la vuelta siguiente: otro CSV, otro informe, otras conclusiones y otro trabajo.
- Cada vuelta parte de lo que concluyó la anterior: las etiquetas y los ajustes se quedan en el `.md` de cada historia (qa-2, 2.2), y el pipeline 3 comprueba con la medición nueva si siguen, cambian o se quitan (qa-3, 10.4).

### 1.3. Prompts y documentos

Los pipelines 1, 3 y 4 se hacen con IA. Su archivo **es el prompt**: la sesión lo lee entero y lo sigue. Los pipelines 2 y 5 los hacen personas y su archivo es documentación.

Cada sesión de IA empieza sin contexto, en la raíz del repositorio, con un único mensaje:

| Pipeline | Mensaje con que se lanza |
| --- | --- |
| 1 | `Historia a escribir: US-XX. Sigue docs/tests/qa-1-escribir-casos-de-prueba.md.` y, debajo, la historia y sus criterios tal como están en el backlog |
| 3 | `Historia a analizar: US-XX. Sigue docs/tests/qa-3-escribir-el-informe-de-conclusiones.md.` |
| 4 | `Consume los informes de conclusiones del ciclo. Sigue docs/tests/qa-4-consumir-los-informes-de-conclusiones.md.` |

Los tres prompts tienen la misma forma: una tabla con las características de la sesión (sección 1), la misma contextualización (sección 2) y las mismas reglas comunes (sección 3). Después viene lo propio de cada pipeline.

Ninguna sesión de IA hace commits: los hace la persona que la lanzó, con los mensajes de 7.1.

---

## 2. Para quién se escribe cada cosa

| Dónde | Para quién | Qué contiene |
| --- | --- | --- |
| Etiqueta QA y Observación QA (campos 6 y 7 del caso) | Desarrolladores | Solo hallazgos reales del código: defectos y costos evitables, con su prioridad (sección 5) |
| Notas del caso | QA | Falsos positivos, posibles falsos positivos, ajustes de salud y su motivo, costos explicados. Las escribe y las resuelve el QA que no desarrolla |
| Etiquetas del campo 8 | La herramienta | `sin_db`, `sin_implementacion`, `posible_falso_positivo`, `omitido` y ajustes de salud (qa-2, 5.3) |
| ADR (`docs/adr/`) | Equipo | Lo que necesita una decisión |
| Pendientes de la herramienta (`../qa-metricas/docs/pendientes-calculo-de-salud.md`) | Quien mantiene `qa-metricas` | Mejoras del cálculo de salud y de la medición |
| Informe rezagado | QA | Lo transversal que al terminar el consumo todavía no tiene destino |
| Informes del ciclo (de la herramienta y de conclusiones) | Pipelines 3 y 4 | Material de trabajo: el pipeline 4 los borra al terminar |

---

## 3. Archivos, nombres y qué sobrevive entre ciclos

Todo lo de QA vive en `docs/tests/` o en `docs/adr/`.

| Archivo | Ruta y nombre | Lo escribe | Se versiona | Vida |
| --- | --- | --- | --- | --- |
| Documento de la historia | `docs/tests/us-XX-<slug>.md` (ej. `us-02-solicitud-de-reserva.md`) | Pipeline 1; la herramienta agrega `sin_db`; el pipeline 4 escribe los campos 6 a 8 y las Notas, y quita las etiquetas que ya no corresponden | Sí | Persiste |
| Pruebas | `src/<modulo>/tests/test_<tema>.py` (ej. `src/solicitudes/tests/test_solicitud_reserva.py`) | Pipeline 1; el pipeline 4 las corrige (A.2) | Sí | Persiste |
| Ayudas compartidas | `src/utiles_pruebas.py` (no es un archivo de pruebas; el runner lo copia en cada commit, qa-2, 1.2) | Pipeline 4 (A.2) o el QA entre ciclos | Sí | Persiste |
| Instrumentación y métricas | `src/conftest.py` (fixture `fases`, exportación CSV) | Pipeline 4 (A.2) o el QA entre ciclos. Cambia lo que se mide en todas las historias | Sí | Persiste |
| Marcador de la historia | `pytest.ini`, sección `markers` (ej. `us02: Pruebas de la Historia de Usuario US-02 (...)`) | Pipeline 1 | Sí | Persiste |
| Índice de historias | `docs/casos-de-prueba.md`, tabla «Historias de Usuario y Suites» | Pipeline 1 | Sí | Persiste |
| Resultados de la medición | `docs/tests/1-us-XX.csv` | Solo `conftest.py` y la herramienta. A mano, solo para quitar enteras las filas de una corrida manual (qa-2, 3.4) | No (`*.csv` está en `.gitignore`) | Hasta la medición siguiente, que lo reemplaza entero |
| Informe de la herramienta | `docs/tests/informe_us-XX_<hash7>.md` | Herramienta QA (descarga Markdown) | Sí, durante el ciclo | Lo borra el pipeline 4 al terminar |
| Informe de conclusiones | `docs/tests/informe_us-XX_<hash7>_conclusiones.md` | Pipeline 3; el pipeline 4 lo vacía | Sí, durante el ciclo | Lo borra el pipeline 4 al terminar |
| Plantilla de conclusiones | `docs/tests/plantilla_informe_conclusiones.md` | Nadie: es un ejemplo fijo | Sí | Persiste |
| Informe rezagado | `docs/tests/informe_rezagado_NN.md` | Pipeline 4, si queda algo sin destino | Sí | Persiste hasta quedar vacío (4.5) |
| Decisiones | `docs/adr/adr-us-XX-<slug>.md`, `docs/adr/adr-general.md` y `docs/adr/adr-pruebas.md` | El pipeline 4 propone; el equipo decide | Sí | Persisten |
| Pendientes de la herramienta | `../qa-metricas/docs/pendientes-calculo-de-salud.md` (repositorio hermano) | Pipeline 4 | Sí, en `qa-metricas` | Persiste |

Reglas de nombre:

- `XX` son siempre dos dígitos (`us-03`, no `us-3`). El marcador de pytest no lleva guion: `us03`.
- `<slug>` es el título de la historia en minúsculas, sin tildes, con guiones (`us-15-checkout-de-constancia`).
- `<hash7>` son los 7 primeros caracteres del último commit de `main` medido: el campo «Último commit» del informe de la herramienta.
- `NN` del informe rezagado son dos dígitos correlativos: el siguiente al mayor que haya existido, aunque ya se haya borrado. Un número no se reutiliza.
- Un único `.md` de historia por historia en `docs/tests/`. Si hay dos que la herramienta reconozca como de la misma historia, se queda con el que documenta más casos.

---

## 4. El trabajo entre ciclos

### 4.1. Desarrolladores: las Observaciones QA

- Corrigen lo que piden las Observaciones QA, de mayor a menor prioridad (5.1). Cada observación dice qué pasa, la causa, la corrección propuesta y su impacto (5.3).
- No editan los campos 6 y 7: el ciclo siguiente confirma la corrección y el pipeline 4 los quita.
- No cambian el oráculo de una prueba para que pase: el oráculo es el criterio. Si creen que el criterio está mal, lo llevan al equipo como ADR (4.3).
- Si la corrección necesita literales nuevos en un caso (mensajes que el criterio no fija), los escriben en el `.md` y en el `.py` en el mismo pull request, con el mismo texto en el guion y en su comentario (qa-2, 5.4). QA los revisa en ese pull request (ADR-G-14).
- Las pruebas que documentan defectos sin corregir quedan activas y fallan hasta que se corrija el código. No se comentan. CI salta solo las que llevan `@pytest.mark.vigilar_en_produccion`, que están en la tabla de ADR-G-38. Quien corrige uno de esos defectos quita, en el mismo pull request, la etiqueta, la Nota y la fila.

### 4.2. QA (el que no desarrolla): las Notas

- **Posibles falsos positivos.** Inspecciona cada caso con una Nota `Posible falso positivo:` y hace la comprobación que la Nota pide. Según lo que encuentre:
  - es un defecto real: lo convierte en Etiqueta y Observación QA (5.3);
  - es un falso positivo que se corrige en la prueba: corrige el `.md` y el `.py` con el mismo texto (qa-2, 5.4);
  - es un falso positivo de salud confirmado: reescribe la Nota como `Ajuste de salud:` o `Costo explicado:` (5.4), con el N calculado;
  - no era nada: borra la Nota.

  Al resolverlo, quita también la etiqueta `posible_falso_positivo`: pasa al ciclo siguiente y, si se deja, saca el test de la salud.
- **Ajustes de salud y costos explicados.** Revisa que cada Nota siga siendo cierta con el código actual. Las etiquetas `sum`/`res` se dejan: el pipeline 3 comprueba su N con la medición nueva. Si una Nota ya no es cierta, quítala con su etiqueta.
- **Casos que se implementan.** Quien quita el `pytest.skip("Pendiente de implementación")` de un caso quita también su etiqueta `sin_implementacion`.
- **Casos que dependen de un ADR.** Cuando el ADR se aplica (4.3), ajusta el caso y borra la Nota `Depende de ADR-XX-NN.`
- **Documentación.** Resuelve los conflictos entre criterios, casos y Notas que surgieron en el ciclo.

Para cambiar o agregar un caso valen las reglas de redacción del pipeline 1 (qa-1, etapas 3 y 4) y de formato de la herramienta (qa-2, sección 5), aunque el cambio lo haga una persona.

### 4.3. Equipo: los ADR

El QA lleva cada ADR por sus estados (`docs/adr/adr-general.md`, «Cómo cerrar un ADR»):

1. **Propuesto**: lo abre el pipeline 4 (destino A.5).
2. **Aceptado**: el equipo escribe la **Decisión**, con la fecha y quién decidió.
3. **Aplicado**: el criterio queda ajustado en el backlog y en el `.md` de la historia, y los casos en el `.md` y en el `.py` con el mismo texto. Lo que toque al código del proyecto lo hacen los desarrolladores.
4. **Reemplazado**: si otro ADR lo sustituye.

Si una decisión se vuelve a discutir o cambia, no se abre otro ADR: se continúa el mismo, y su **Historial** dice qué valía antes, qué vale ahora y por qué. Mientras una parte siga sin decidir, el estado es **Aceptado en parte**.

El estado **Implementado** es del código que se adelantó a la decisión: falta que el equipo acepte la propuesta o elija otra.

Los casos tocados se miden en el ciclo siguiente.

### 4.4. Quien mantiene la herramienta: los pendientes

- Trabaja los puntos `P-n` de `../qa-metricas/docs/pendientes-calculo-de-salud.md`. El pipeline 4 los escribe, pero nunca los aplica.
- Lo que se aplica pasa a la tabla «Aplicado» y a la metodología de la herramienta (`config.json`, `METODOLOGIA`) y su README.
- Los cambios se commitean en el repositorio `qa-metricas`.

### 4.5. QA: el informe rezagado

- Revisa cada punto del informe rezagado vigente. Si ahora tiene destino (un ADR, una Observación QA, un pendiente), lo lleva allí y lo borra del rezagado.
- Un rezagado que queda vacío se borra. Su número no se reutiliza.

---

## 5. Etiqueta QA, Observación QA y Notas

La Etiqueta QA y la Observación QA son para el **desarrollador**: hablan solo de hallazgos reales del código bajo prueba y de cómo corregirlos. Las Notas son para QA: ahí van los falsos positivos, los posibles falsos positivos, los ajustes de salud y los costos explicados.

Se pueden escribir desde la herramienta (botón «Observación QA» del espacio de trabajo del test) o a mano, respetando el formato.

### 5.1. Prioridades

Una sola etiqueta por caso, escrita exactamente así:

| Etiqueta | Cuándo | Ejemplos reales |
| --- | --- | --- |
| `Crítica` | El defecto anula un control de seguridad, expone datos o permite perderlos o corromperlos | US-01 AC5-009: el bloqueo por intentos fallidos se evade con espacios en el correo |
| `Alta` | Un criterio no se cumple en su flujo principal, falta una funcionalidad que el criterio exige, o hay una exposición de seguridad acotada | US-01 AC2-004: el formulario sin `method` deja la contraseña en la URL. US-02 AC3-001: no existe el campo de requerimientos |
| `Media` | Defecto real en un flujo secundario, un borde o una entrada manipulada, sin riesgo de seguridad ni de datos; o funcionalidad faltante que depende de otra | US-01 AC1-003: `/login/?next=` pierde el destino. US-02 AC7-004: `month=13` produce un 500 |
| `Baja` | Costo real y atribuible a la historia, pero pequeño (consultas redundantes, recálculos), o defecto de usabilidad sin riesgo | US-02: el paso 3 revisa el mismo horario cuatro veces |

Si hay duda entre dos niveles, se elige el que justifica el impacto descrito en la observación, no el que sugiere la salud numérica.

### 5.2. Cuándo hay Etiqueta y Observación QA

**Solo donde hay un hallazgo real.** Los casos sin hallazgos no llevan los campos 6 y 7. Cuentan como hallazgo real:

- un defecto real: el test falla por el oráculo, o pasa pero se comprobó un problema por otra vía;
- un costo real y evitable, medido y atribuible al código de esa historia.

**No** van a la Observación QA: bajas de salud explicadas por otras historias o por costos necesarios, artefactos de la herramienta, posibles falsos positivos, funcionalidad no implementada (`sin_implementacion`), preferencias de estilo, refactorizaciones sin efecto medible, mejoras hipotéticas.

Un caso con Observación QA no lleva `posible_falso_positivo`: lo sacaría de la salud y escondería el defecto. Si además hay una duda, va solo en su Nota.

### 5.3. Formato de la Observación QA

Un guion por apartado, en este orden:

```markdown
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `73fdaab` hasta hoy: <qué pasa, observable por el usuario o en la respuesta>.
    - Causa: <archivo y función o línea en `main`, y por qué ocurre>.
    - Corrección: <cambio concreto y mínimo; si hay un precedente en el mismo código, citarlo>.
    - Impacto: <a quién afecta y qué no cambia con la corrección>.
```

Para un costo de rendimiento (`Baja`), el primer guion da las cifras exactas del test (consultas antes y después, commit) y la corrección dice cuánto se espera ahorrar.

Reglas de formato:

- Los campos 6 y 7 van después del 4 (o del 5 si existe) y antes del 8 o de `#### Notas:`.
- Cada línea es un guion con cuatro espacios de sangría. Sin líneas en blanco, sin `---` y sin encabezados dentro.
- Las fases 1 a 4 no se tocan al escribir observaciones. Si la prueba está mal, se corrige la prueba (`.md` y `.py`), no se explica en la observación.

### 5.4. Notas

Cada nota es un párrafo que empieza con `> `; entre dos párrafos va una línea con `>` sola. El contexto del autor va primero; el QA agrega sus párrafos después y no borra el contexto salvo que esté desactualizado. Los párrafos del QA empiezan con uno de estos prefijos:

- **`Posible falso positivo:`** El resultado o la salud no se pudo descartar como falso positivo. Va con la etiqueta `posible_falso_positivo`, que saca el test de la salud.

  ```markdown
  > Posible falso positivo: <qué resultado o qué métrica, y qué no se pudo descartar>. Para resolverlo: <la comprobación que falta>. Auditoría de US-XX en `<hash7>`.
  ```

- **`Ajuste de salud:`** Un falso positivo de salud confirmado: se sabe qué commit lo distorsionó y cuánto. Va con las etiquetas `<metrica>:sum_N` o `res_N`.

  ```markdown
  > Ajuste de salud: <por qué el test mide eso>. De <causa> (`<hash7>`) y de <causa> (`<hash7>`) vienen `<metrica>` +<cifra>, `<metrica>` +<cifra>, que no son de US-XX. Las etiquetas `<metrica>:sum_N`, `<metrica>:sum_N` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
  ```

- **`Costo explicado:`** Una baja de salud explicada que no se descuenta.

  ```markdown
  > Costo explicado: <qué métrica sube, cuánto y desde qué commit>, por <causa>. <Por qué no lleva ajuste: es un costo que exige el criterio, o la parte ajena es menor que el 20 %>.
  ```

- **`Depende de ADR-XX-NN.`** Va con una frase sobre qué cambia en el caso según la decisión.
- **`Pendiente de implementación`**: lo escribe el pipeline 1 en los casos cuya funcionalidad no existe.
- **`Vigilar en producción (ADR-G-38):`** El caso documenta un defecto que CI omite. Se quita al corregir el defecto.

La diferencia entre un falso positivo y un posible falso positivo: en el falso positivo se sabe con certeza que la métrica se distorsionó y en qué commit, y por eso se corrige con `sum`/`res` o en la prueba. En el posible falso positivo no se sabe cuándo se distorsionó, o si se distorsionó, y por eso no se corrige: solo se marca para inspeccionarlo.

---

## 6. Cuándo volver a medir

Se vuelve al pipeline 2 cuando el proyecto tiene cambios que merecen una medición nueva: correcciones de las Observaciones QA, ADR aplicados, pruebas corregidas por el pipeline 4 o entre ciclos, commits nuevos en `main`. No hace falta que todo el trabajo del pipeline 5 esté terminado: lo que quede se vuelve a ver en el ciclo siguiente.

Antes de volver: la lista de 8 y la de qa-2, sección 6.

---

## 7. Ramas y commits

Todos trabajan en una rama local, con commits locales **sin hacer push** hasta el momento de integrar. Los conflictos se resuelven en local, antes de abrir el pull request, nunca al hacer merge en GitHub.

### 7.1. Durante el trabajo

- Una rama por tarea, sacada de `main` (`feat/us-XX-...`, `fix/...`, `docs/...`; para pruebas, por ejemplo `fix/casos-prueba`).
- Commits en Conventional Commits, en español, con el módulo como *scope* (ver `CONTRIBUTING.md`). Para el ciclo QA:

  | Pipeline | Commit |
  | --- | --- |
  | 1 | `test(<modulo>): implementar y documentar casos de us-XX` |
  | 2 | `docs(pruebas): agregar informes de la herramienta en <hash7>` |
  | 3 | `docs(pruebas): agregar las conclusiones de us-XX en <hash7>` |
  | 4 | `test(<modulo>): corregir <caso> de us-XX` (cada corrección A.2 de pruebas), `test(pruebas): corregir <ayuda o métrica>` (A.2 en `conftest.py`, `utiles_pruebas.py` o `pytest.ini`), `docs(pruebas): consumir las conclusiones de us-XX` (Observaciones QA, Notas, etiquetas y ADR) y `docs(pruebas): cerrar el ciclo QA en <hash7>` (borrado de informes y rezagado) |
  | 5 | Los commits propios de cada corrección (`fix(<modulo>): …`, `docs(adr): …`) |

- Las sesiones de IA no hacen commits: los hace la persona que las lanzó, con estos mensajes.
- Los cambios en `../qa-metricas` se commitean en ese repositorio.
- Los CSV no se commitean (están en `.gitignore`).

### 7.2. Antes de integrar o de medir: rebase sobre `main`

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
pytest -m usXX --skip-vigilar-en-produccion   # como en CI; respaldar antes docs/tests/1-us-XX.csv (qa-2, 3.2)

# 4. Publicar y abrir el pull request
git push -u origin <rama-local>          # si la rama ya estaba publicada: --force-with-lease
```

- Las pruebas que documentan defectos reales todavía sin corregir se integran activas y con `@pytest.mark.vigilar_en_produccion`: el CI las salta para no frenar la publicación, y en local y en la medición siguen fallando hasta que se corrija el código (ADR-G-38).
- Conflictos en un `.md` de historia: conservar el formato de ambos lados y volver a pasar el script de qa-2, 5.4. Conflictos en un CSV local: no se resuelven a mano; se regenera con la herramienta.
- Si el rebase trae commits nuevos de `main` en medio de un ciclo, no se vuelve a medir: esos commits entran en el ciclo siguiente.

---

## 8. Lista de control entre ciclos

- [ ] Los desarrolladores revisaron las Observaciones QA de prioridad `Crítica` y `Alta`.
- [ ] Cada Nota `Posible falso positivo:` tiene un resultado: convertida, corregida o borrada (4.2).
- [ ] Cada ADR **Aceptado** está **Aplicado** o tiene responsable.
- [ ] Los puntos del informe rezagado que ya tienen destino están movidos (4.5).
- [ ] Todo lo que se quiere medir está commiteado en la rama local.
