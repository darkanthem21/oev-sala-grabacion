# Pipeline QA 2: medir con la herramienta y generar su informe

> **Qué es este archivo.** Documentación para personas. Este pipeline lo hace entero una persona con la herramienta QA (`qa-metricas`): una IA no lo ejecuta. La sección 5 es además la referencia de lo que la herramienta lee y calcula; los prompts de los pipelines 1, 3 y 4 la leen como documentación, no como instrucciones.
>
> **Formato.** Vive en `docs/tests/`, donde la herramienta busca los `.md` de las historias. Por eso no contiene ninguno de los patrones con que la herramienta los reconoce (5.5): donde hace falta nombrarlos, se describen con palabras.

| Pipeline 2 | |
| --- | --- |
| Lo hace | Una persona (QA), a mano en la herramienta |
| Entrada | Por historia: el `.md` de los casos (`docs/tests/us-XX-<slug>.md`) y el `.py` de sus pruebas |
| Salida | Por historia: `docs/tests/1-us-XX.csv` (las métricas) y `docs/tests/informe_us-XX_<hash7>.md` (el informe de la herramienta) |
| Viene de | Pipeline 1 (historia nueva) o pipeline 5 (vuelta siguiente del ciclo) |
| Sigue | Pipeline 3, una sesión por historia |

---

## Contenido

1. La herramienta QA
2. Preparar la medición
3. Medir
4. Puntuar y descargar el informe
5. Lo que lee y calcula la herramienta
6. Lista de control

---

## 1. La herramienta QA

### 1.1. Qué es

La herramienta vive en el repositorio hermano `../qa-metricas`. Aplica las pruebas de la rama local a la historia de `main`, commit por commit, y mide el rendimiento del proyecto frente a esas pruebas: resultado, tiempos, consultas a la base de datos y memoria. Los puntos de referencia son los commits de la primera línea de `main`, es decir, los merges de cada pull request.

Con esas mediciones calcula una salud de 0 a 100 por test y por historia (5.6) y genera un informe por historia.

### 1.2. Qué hace la Consola Pytest

La pestaña Consola Pytest ejecuta `features/runner/pytest_history_oev.sh`, que:

- toma las pruebas, `conftest.py` y las ayudas **de la rama local** (el árbol de trabajo, valor `fuente: worktree` de `features/runner/config.json`). Las rutas fijas son `pytest.ini`, `src/utiles_pruebas.py` (variable `ARCHIVOS_FIJOS` del script, porque no es un archivo de pruebas y el descubrimiento no lo toma) y todo lo que el descubrimiento reconoce como prueba (`test_*.py`, `conftest.py`, carpetas `tests`);
- las aplica sobre cada commit de la primera línea de `main` (la rama de `features/runner/config.json`), sin tocar `main` ni la rama local;
- repite cada test hasta 5 veces por commit (control Ejecuciones de la consola, 3.1). Un test que pasa deja de repetirse cuando sus dos mejores tiempos coinciden; los demás casos están en 3.2. Con 8 o más núcleos físicos corre tres tests a la vez, cada uno en su núcleo y con su base de datos;
- escribe las filas en `docs/tests/1-us-XX.csv` en orden cronológico. La memoria se mide solo en la primera repetición (`QA_MEMORIA`).

Así se puede trabajar en una rama propia y medir el código de `main` sin afectar el desarrollo.

### 1.3. Instalación

Una sola vez, y de nuevo cada vez que cambie `aislar.sh`: instalar el aislador con `sudo bash features/runner/aislar.sh --instalar`, desde `../qa-metricas`. Si falta o está desactualizado, el script avisa y no mide. Después, el script se ejecuta **sin** `sudo`.

---

## 2. Preparar la medición

### 2.1. El ciclo anterior está cerrado

En `docs/tests/` no quedan informes de la herramienta ni de conclusiones: el pipeline 4 los borra al terminar. Si quedan, el ciclo anterior no terminó: se termina antes de medir.

### 2.2. Quitar las etiquetas y los ajustes del ciclo anterior

Cada vuelta del ciclo mide desde cero. Las etiquetas y los ajustes que quedaron en los `.md` se dedujeron de la medición anterior, y la herramienta los aplica al puntuar: si se dejan, el informe nuevo sale ya corregido con conclusiones viejas y el pipeline 3 no puede volver a deducirlas.

Antes de medir, en el `.md` de cada historia:

| Qué | Se quita | Por qué |
| --- | --- | --- |
| Campo 5, ajustes de gráficos (objetivo, máximo o mínimo manuales) | Entero | Cambia el objetivo con que se puntúa la métrica |
| `<metrica>:sum_N` y `<metrica>:res_N` | Sí | Ajustes de salud: el pipeline 3 recalcula N con la medición nueva |
| `sin_implementacion` | Sí | El pipeline 3 vuelve a comprobar qué funcionalidad no existe |
| `posible_falso_positivo` | Sí | El pipeline 3 vuelve a juzgar el caso |
| `sin_db` | Sí | La herramienta la vuelve a agregar al cargar, con la medición nueva |
| Cualquier etiqueta negada (`!etiqueta`) | Sí | Es una conclusión del ciclo anterior |
| `omitido` | **No** | Es una decisión del QA, no una conclusión de la medición, y se pone y se quita solo desde la herramienta, que agrega y quita el `@pytest.mark.skip` del código. Se revisa entre ciclos (qa-5) |

Lo demás se deja: las Observaciones QA (campos 6 y 7) y las Notas. El pipeline 3 las lee como lo heredado y dice si siguen siendo ciertas.

Si un campo 8 queda vacío, se quita también su encabezado. Este script, desde la raíz del repositorio, lista lo que hay que quitar; con `--aplicar`, además lo quita:

```sh
python3 - <<'EOF'            # agregar --aplicar después de «-» para escribir los cambios
import re, sys
from pathlib import Path

aplicar = "--aplicar" in sys.argv
QUITAR = re.compile(r"^(!.*|sin_db|sin_implementacion|posible_falso_positivo|[a-z_]+:(sum|res)_\d+)$")
GUION = re.compile(r"^\s+[-*] (.*)$")

total = 0
for ruta in sorted(Path("docs/tests").glob("us-[0-9][0-9]-*.md")):
    lineas = ruta.read_text(encoding="utf-8").split("\n")
    salida, quitadas, quedan_en_8, i = [], 0, [], 0
    while i < len(lineas):
        linea = lineas[i]
        es5 = re.match(r"^5\. \*\*Ajustes de gr", linea)
        es8 = re.match(r"^8\. \*\*Etiquetas:\*\*", linea)
        if not (es5 or es8):
            salida.append(linea)
            i += 1
            continue
        j, conservar = i + 1, []
        while j < len(lineas) and GUION.match(lineas[j]):
            etiqueta = GUION.match(lineas[j]).group(1).strip().strip("`")
            if es8 and not QUITAR.match(etiqueta):
                conservar.append(lineas[j])
                quedan_en_8.append(etiqueta)
            else:
                quitadas += 1
            j += 1
        if conservar:
            salida += [linea] + conservar
        i = j
    total += quitadas
    resto = f"; quedan: {', '.join(sorted(set(quedan_en_8)))}" if quedan_en_8 else ""
    print(f"{ruta.name}: {quitadas} etiqueta(s) o ajuste(s) por quitar{resto}")
    if aplicar and quitadas:
        ruta.write_text("\n".join(salida), encoding="utf-8")
print(f"Total: {total}." + ("" if aplicar else " Nada escrito: repetir con --aplicar para quitarlas."))
EOF
```

Para escribir los cambios, la primera línea queda `python3 - --aplicar <<'EOF'`. Después se revisa el resultado con `git diff docs/tests/` y se commitea (`docs(pruebas): quitar las etiquetas del ciclo anterior`).

### 2.3. La rama está al día

- La rama local está rebasada sobre `main` actualizado (qa-5, 7.2). La herramienta recorre el `main` **local**: si está atrasado, los commits nuevos no se miden y nada lo avisa. Para ponerlo al día sin cambiar de rama: `git fetch origin main:main`.
- Todo lo que se quiere medir está commiteado: el hash de la rama documenta qué pruebas se midieron.
- La interfaz `docker0` está activa: la base de datos del aislador se conecta por ella.

---

## 3. Medir

### 3.1. Valores de la consola

El flujo es fijo: se usan solo los controles de la consola, siempre con estos valores, para que todas las historias y todos los ciclos se midan igual.

| Control de la consola | Valor | Por qué |
| --- | --- | --- |
| Ejecuciones | 5 | Es el máximo de repeticiones por test (3.2). Otro número cambia el ruido de los tiempos; los ciclos dejarían de ser comparables |
| 1 · ¿Qué historias ejecutar? | Todas las historias con casos | Todas se miden contra el mismo último commit de `main` |
| 2 · Commits de la historia | Todos | Mide la primera línea de `main` completa y reemplaza el CSV: cada ciclo parte de métricas nuevas |
| 3 · Tests de la historia | Todos | Con todos los tests, la corrida reemplaza el CSV de la historia |
| Actualizar datos al terminar | Marcado | La herramienta recarga el CSV al terminar |

El script tiene más opciones (rangos de commits, `--listar`, variables de entorno): sirven para depurar el runner fuera de la herramienta y no forman parte del ciclo.

### 3.2. Cuidados

- **Ejecutar `pytest` a mano también escribe en el CSV.** `pytest_sessionfinish` conserva el historial, pero le agrega las filas de esa corrida, que no son de la medición. Antes de una prueba manual, respaldar `docs/tests/1-us-XX.csv` y restaurarlo después, o correr desde una copia del proyecto con `DB_ENGINE=sqlite3`.
- **Qué filas son de la medición.** Por cada test y commit de `main`, la herramienta deja uno de estos grupos:

  | Filas | Cuándo |
  | --- | --- |
  | De 3 a 5 | El test pasa: se repite hasta que sus dos mejores tiempos coinciden |
  | 2 y una copiada (`Muestra copiada de …`) | El test pasa, ya pasaba en el commit anterior y el commit no cambia nada de lo que depende: la herramienta repite menos para ahorrar tiempo |
  | 2 | El test no pasa: se repite una vez para confirmarlo |
  | 1 | El test no pasa, igual que en el commit anterior; se salta; o pytest no llegó a ejecutarlo (`ERROR`) |
  | 5 | El test da resultados o mensajes de error distintos en un mismo commit, o los dio en la medición anterior |

  El número de filas no basta para reconocer una corrida manual. La memoria sí: la herramienta la mide solo en la primera repetición, y `pytest` a mano la mide siempre. Dos filas propias (no copiadas) con memoria en un mismo grupo son de corridas distintas (3.4).

- **El CSV no se edita a mano**: no se corrigen valores ni se borran filas sueltas. Si está mal, se regenera. La única excepción es quitar enteras las filas de una corrida manual (3.4).
- Las filas generadas con otra configuración de `conftest.py` o con otra versión de una ayuda compartida que corre en Ejecución no son comparables con las nuevas. Por eso cada ciclo mide todos los commits desde cero.
- **Un CSV con todas sus filas en `ERROR` y métricas en 0 no es una medición**: son filas que el runner escribe cuando pytest no llegó a ejecutar nada. Revisar el log del commit en `~/pytest_history_oev_*/logs/` (pytest corre con `--tb=no`; el detalle se ve ejecutando la colección a mano). Causas vistas: la base de datos del aislador sin conexión (interfaz `docker0` caída) y un import que no existe en los commits de `main` (por ejemplo, `utiles_pruebas.py` antes de ser ruta fija). No se puntúa: se corrige la causa y se vuelve a medir (3.3).

### 3.3. Repetir una medición fallida

Si la medición de una historia o de unos tests falló por el entorno (3.2), se repite con los mismos valores, seleccionando solo esa historia o solo esos tests (con tests concretos, la consola toca solo sus filas).

No se usa para medir dentro del ciclo una corrección del pipeline 4: esas se miden en el ciclo siguiente.

### 3.4. Quitar las filas de una corrida manual

Una corrida manual guarda sus filas con el commit de la rama, que no está en la primera línea de `main`. Este script, desde la raíz del repositorio y con `main` al día (2.3), las lista; con `--aplicar`, además las quita. Antes de aplicarlo, se copian los CSV fuera del repositorio.

```sh
python3 - <<'EOF'            # agregar --aplicar después de «-» para escribir los cambios
import csv, subprocess, sys
from collections import defaultdict
from pathlib import Path

aplicar = "--aplicar" in sys.argv
main = set(subprocess.check_output(["git", "rev-list", "--first-parent", "main"], text=True).split())

def raro(grupo):  # la medición deja una sola fila con memoria, 5 filas como máximo y nunca un PASSED solo
    con_memoria = sum(float(f["memoria_peak_mb"] or 0) > 0 for f in grupo)
    return con_memoria > 1 or len(grupo) > 5 or [f["resultado_final"] for f in grupo] == ["PASSED"]

for ruta in sorted(Path("docs/tests").glob("*.csv")):
    with open(ruta, encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        columnas, filas = lector.fieldnames, list(lector)
    quedan = [f for f in filas if f["git_version"] in main]
    copiada = lambda f: f["mensaje_error"].startswith("Muestra copiada de ")
    grupos = defaultdict(list)
    for f in quedan:
        if not copiada(f):
            grupos[f["git_version"], f["ruta_completa"]].append(f)
    raros = sum(map(raro, grupos.values()))
    print(f"{ruta.name}: {len(filas) - len(quedan)} fila(s) de una corrida manual; {raros} grupo(s) dudoso(s)")
    if aplicar and len(quedan) < len(filas):
        with open(ruta, "w", encoding="utf-8", newline="") as f:
            escritor = csv.DictWriter(f, fieldnames=columnas, quoting=csv.QUOTE_ALL)
            escritor.writeheader()
            escritor.writerows(quedan)
EOF
```

Los grupos dudosos tienen alguna fila de una corrida manual hecha sobre un commit de `main`. El script no los toca, porque no se sabe cuál de sus filas es la buena: se vuelve a medir ese commit (3.3). No detecta las filas manuales de un test que se saltó o que falló antes de Ejecución, porque no miden memoria.

---

## 4. Puntuar y descargar el informe

### 4.1. Cargar la historia

1. Cargar la historia en la herramienta (ruta del proyecto → historia). La herramienta asocia `.md`, `.csv` y `.py` por el número de historia, las firmas y la ruta de implementación.
2. Al cargar, la herramienta verifica las etiquetas no escritas y agrega `sin_db` en el campo 8 de los casos que correspondan. Revisar ese cambio en el `.md`.
3. Comprobar que el campo 8 no trae nada del ciclo anterior (2.2) salvo `omitido`.

### 4.2. Revisar la trazabilidad

Revisar la trazabilidad (✓ / ? / ✕) de cada caso (5.4). Todo ✕ o ? se corrige antes de descargar el informe, en el `.md` o en el comentario del `.py`: no cambia la medición, porque son comentarios.

### 4.3. Descargar el informe

Descargar el informe en Markdown y guardarlo como `docs/tests/informe_us-XX_<hash7>.md`, con el `<hash7>` del campo «Último commit». Uno por historia.

El informe no se edita: si hace falta cambiar algo, se cambia en la herramienta y se descarga de nuevo.

Al terminar todas las historias, commit `docs(pruebas): agregar informes de la herramienta en <hash7>` y se lanza el pipeline 3, una sesión por historia (qa-5, 1.3).

---

## 5. Lo que lee y calcula la herramienta

La herramienta lee los `.md` y los `.py` con expresiones regulares. Un encabezado mal numerado, un guion sin su comentario en el código o una etiqueta mal escrita hacen que un caso desaparezca del informe, que su salud se calcule mal o que la trazabilidad quede en rojo. Ante la duda, se copia la forma exacta de `us-01-inicio-de-sesion.md` y `us-02-solicitud-de-reserva.md`, que son la referencia. La plantilla completa del documento está en qa-1, 6.1.

### 5.1. Forma del documento de la historia

| Elemento | Forma exacta | Por qué importa |
| --- | --- | --- |
| Título | Una almohadilla, «Documentación de Pruebas:», `US-XX:` y el título de la historia | De ahí saca el número de historia para asociar `.md`, `.csv` y `.py` |
| Ruta de implementación | La palabra Ruta seguida de «Implementación:», en negrita, y la ruta relativa del `.py` entre comillas invertidas | Asocia el `.py`; con `/`, nunca `\` |
| Encabezado de caso | Tres almohadillas y el identificador `ACn-NNN` entre corchetes, sin texto después | Separa los casos; el id se pasa a `acn_nnn` para unirlo con el test |
| Firma | La palabra Firma seguida de «Implementación:», en negrita, y el nombre exacto de la función entre comillas invertidas: `test_acn_nnn_<descripcion>` | Une el caso con su función y con sus filas del CSV |
| Campos | `1.` a `8.` con el texto en negrita exactamente como en la tabla de 5.2 | La herramienta busca cada campo por su texto |
| Guiones de las fases | Cuatro espacios, `- `, texto | Cada guion se busca como comentario en el código (5.4) |
| Separadores | `- ===================` | Agrupan visualmente; no son pasos y no necesitan comentario |
| Notas | `#### Notas:` y en la línea siguiente `> <texto>` (o `>` solo si no hay nota), precedido de una línea en blanco | Es la descripción del caso en el informe |

Lo que **rompe** un caso:

- Una línea `---` o cualquier encabezado de segundo o tercer nivel dentro del bloque de un caso: la herramienta corta el caso ahí y pierde los campos siguientes.
- Cambiar el texto de los encabezados de campo (por ejemplo `3. **Verificación:**`).
- Tabular con tabuladores en vez de espacios, o usar `*` en un caso y `-` en otro dentro del mismo archivo.

### 5.2. Campos de un caso y quién los escribe

| Campo (texto exacto) | Obligatorio | Lo escribe | Contenido |
| --- | --- | --- | --- |
| `1. **Setup (Precondiciones):**` | Sí | Pipeline 1 | Estado previo: clientes HTTP, usuarios, roles, datos, parámetros |
| `2. **Ejecución (Pasos a seguir):**` | Sí | Pipeline 1 | Solo la acción bajo prueba y el parseo de su respuesta |
| `3. **Verificación (Resultado Esperado / Oráculo):**` | Sí | Pipeline 1 | Aserciones observables: código HTTP, HTML, sesión, correos, base de datos |
| `4. **Teardown (Postcondiciones/Limpieza):**` | Sí | Pipeline 1 | Limpieza explícita de todo lo creado o usado |
| `5. **Ajustes de gráficos (Parámetros manuales):**` | No | La herramienta, cuando el QA fija a mano objetivo, máximo, mínimo o umbrales de un gráfico (ej. `- duracion_ejecucion: obj=0.0237, max=0.02931`) | No se escribe a mano. Se quita al empezar cada ciclo (2.2) |
| `6. **Etiqueta QA (Prioridad):**` | Solo con un hallazgo real | Pipeline 4 | Una sola línea: `- Crítica`, `- Alta`, `- Media` o `- Baja` (qa-5, 5.1) |
| `7. **Observación QA (Comentario):**` | Solo con un hallazgo real | Pipeline 4 | Para el desarrollador (qa-5, 5.3) |
| `8. **Etiquetas:**` | No | La herramienta agrega `sin_db`; el pipeline 4 escribe las demás (5.3) | `sin_db`, `sin_implementacion`, `posible_falso_positivo`, `omitido`, `consultas_lectura:sum_90` |
| `#### Notas:` | Sí (puede ir vacío) | Pipeline 1 el contexto; pipeline 4 y QA sus párrafos | Contexto técnico del caso; falsos positivos, ajustes y costos explicados (qa-5, 5.4) |

Orden fijo: 1, 2, 3, 4, (5), (6), (7), (8), línea en blanco, `#### Notas:`. Los campos opcionales que no existen simplemente no aparecen; no se renumeran los demás.

### 5.3. Etiquetas del campo 8

- `sin_db`: la herramienta la agrega si `consultas_db` y `tiempo_db_total_s` valen 0 en todas las repeticiones PASSED. Las métricas de base de datos pasan a «no aplica».
- `sin_implementacion`: la escribe el pipeline 4 en los casos cuya funcionalidad no existe en el proyecto (los que tienen `pytest.skip("Pendiente de implementación")` en Ejecución, sin ninguna fila FAILED). La herramienta nunca la agrega sola. **Saca el test de la salud de la historia y de la global**, pinta su fila de gris en el mapa de calor, muestra `S/IMPL` en lugar del puntaje y el informe lo cuenta en «Excluidos por etiqueta».
- `posible_falso_positivo`: la escribe el pipeline 4 en los casos cuyo resultado o salud no se pudo descartar como falso positivo; el motivo va en la Nota (qa-5, 5.4). **Saca el test de la salud de la historia y de la global**, pinta su fila de amarillo, muestra `P/FP` en lugar del puntaje y el informe lo cuenta en «Excluidos por etiqueta». Si el caso también lleva `sin_implementacion`, manda esa. No se pone en un caso con Observación QA y no es una métrica corregida: solo marca que falta inspeccionar.
- `<metrica>:sum_N` y `<metrica>:res_N` (ajuste de salud, N de 0 a 100): los escribe el pipeline 4 cuando la medición le atribuye al test un costo que no es suyo (`sum`: sube la salud de la métrica un N % de lo que le falta para 100) o lo favorece injustamente (`res`: la baja un N % de lo que tiene). Solo para un falso positivo confirmado. El motivo va en la Nota `Ajuste de salud:`. No se usa para un costo de la propia historia ni para uno evitable: descontarlo ocultaría el defecto.
- `omitido`: la pone el QA desde la herramienta cuando decide sacar el test de la salud global. La herramienta agrega `@pytest.mark.skip` al código y lo quita al quitar o negar la etiqueta. No se usa para casos sin implementar ni para casos que fallan.
- `!etiqueta`: la herramienta no la verifica ni la aplica.
- Un test que falla siempre por un defecto real del código no lleva ninguna etiqueta: entra a la salud con 0 y aparece en el informe.
- `vigilar_en_produccion` no es una etiqueta del campo 8, sino un marcador de pytest (`@pytest.mark.vigilar_en_produccion`) para los defectos conocidos (ADR-G-38). Solo lo salta CI: la medición ejecuta esos tests, que fallan y entran a la salud con 0.
- La herramienta solo verifica las etiquetas que no están escritas. Una etiqueta escrita a mano, afirmada o negada, se respeta.
- Todas, salvo `omitido`, se quitan al empezar cada ciclo (2.2).

### 5.4. Correspondencia entre guion y comentario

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
- Los comentarios adicionales que no son guiones están permitidos, pero no deben repetir el texto de un guion de otra fase.
- Si se cambia un guion, se cambia el comentario en el mismo commit, y viceversa.

Comprobación sin la herramienta: este script revisa que cada guion de las fases 1 a 4 de cada caso esté como comentario en su función y que cada firma tenga su función. Es una aproximación de lo que muestra la herramienta: no revisa la fase ni si hay código debajo. Se ejecuta desde la raíz del repositorio y no escribe en ningún archivo.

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

### 5.5. Patrones que hacen pasar un `.md` por documento de historia

La herramienta analiza los `.md` del proyecto y reconoce un documento de historia por estos patrones. Ningún `.md` que no sea de historia puede contener:

- al inicio de una línea, en mayúsculas o minúsculas: los encabezados de segundo nivel «Historia de Usuario», «Criterios de Aceptación» y «Casos de Prueba», ni el título de primer nivel «Documentación de Pruebas:»;
- encabezados de caso con la forma de tres almohadillas y el identificador entre corchetes (AC1-003 entre `[` y `]`);
- en ningún lugar: la negrita de la firma de implementación ni la de la ruta de implementación (las palabras Firma o Ruta seguidas de «Implementación:» entre dos pares de asteriscos).

Fuera de un documento de historia, los casos se nombran `AC1-003`, sin corchetes.

Para comprobar un archivo (un informe de conclusiones, un rezagado, un ADR o los documentos de este ciclo), las dos búsquedas deben imprimir 0:

```sh
grep -nEi '^##[[:space:]]+(Historia de Usuario|Criterios de Aceptaci.n|Casos de Prueba)|^#[[:space:]]+Documentaci.n de Pruebas:|^###[[:space:]]+\[AC[0-9]+[-_][0-9]+' <archivo>.md | wc -l
grep -nE '\*\*(Firma|Ruta) Implementaci.n:\*\*' <archivo>.md | wc -l
```

El informe de la herramienta tiene un encabezado de segundo nivel «Historia de usuario» que la primera búsqueda encuentra: no importa, porque no tiene casos y la herramienta se queda con el `.md` de la historia (qa-5, 3).

### 5.6. Cómo calcula la salud

Resumen; el detalle está en la metodología de `../qa-metricas/config.json` (`METODOLOGIA`) y en `../qa-metricas/src/domain.js`.

- **Objetivo** de una métrica: la mediana de sus valores en los commits PASSED. Si la métrica bajó de esa referencia y se mantuvo abajo `MIN_ESPECIAL_PERSISTENCIA` commits seguidos (2), el objetivo es ese mínimo (`min_especial`). Las métricas de tiempo no usan mínimo especial. Un objetivo manual del campo 5 reemplaza al calculado.
- **Tolerancia**: 2σ de la propia serie, con σ estimada de la mediana de los saltos entre commits, acotada entre un piso (`TOLERANCIA_MIN`: 8 KB en memoria) y un tope (`PISO`). Los tiempos usan su `PISO` fijo. Los conteos de consultas no tienen tolerancia: son deterministas.
- **Puntaje**: 100 hasta objetivo + tolerancia; 0 en el límite relativo, objetivo + tolerancia + r·máx(|objetivo|, unidad), con r de `ESCALA_RELATIVA` (0,5 por defecto, 0,25 en memoria, 1 en tiempos); lineal entre ambos.
- La subida persistente más grande se marca con ⤴ y su commit, aunque la salud sea 100.
- En conteos y memoria, la fila copiada del commit anterior («Muestra copiada de …») no se mezcla con las medidas propias del commit.
- **Salud del test**: promedio de sus métricas aplicables, con sus ajustes `sum`/`res`. Un test sin ninguna PASSED vale 0.
- **Salud de la historia** (global): promedio de los tests, sin los `sin_implementacion`, los `posible_falso_positivo` ni los `omitido`. Es la única regla: un defecto real sin PASSED entra con 0.
- Las consultas duplicadas (contadas por petición) son una métrica absoluta: no entran en la salud, pero salen en el informe.

Como el pipeline 2 quita las etiquetas antes de medir (2.2), la salud del informe de la herramienta es la salud sin correcciones. La prevista tras el consumo la calcula el pipeline 3.

---

## 6. Lista de control

Antes de medir:

- [ ] El ciclo anterior está cerrado: en `docs/tests/` no hay informes de la herramienta ni de conclusiones.
- [ ] El script de 2.2 da «Total: 0»: no quedan etiquetas ni ajustes del ciclo anterior, salvo `omitido`.
- [ ] El `main` local está al día, la rama está rebasada sobre él y todo lo que se quiere medir está commiteado.
- [ ] El aislador está instalado y `docker0` está activa.
- [ ] La consola tiene Ejecuciones = 5, todas las historias, Todos los commits, Todos los tests y «Actualizar datos al terminar» marcado.

Antes de descargar cada informe:

- [ ] El CSV no tiene todas sus filas en `ERROR` (3.2) ni filas de una corrida manual (3.4).
- [ ] Los cambios de `sin_db` que hizo la herramienta están revisados.
- [ ] La trazabilidad de cada caso está en ✓.
- [ ] El informe está guardado como `informe_us-XX_<hash7>.md` con el hash del campo «Último commit».

Al terminar:

- [ ] Hay un informe de la herramienta y un CSV por cada historia con casos.
- [ ] Commit `docs(pruebas): agregar informes de la herramienta en <hash7>`.
