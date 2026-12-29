#!/usr/bin/env bash
# =============================================================================
# pytest_history_oev.sh  -  Historial de rendimiento de pytest por versión git
#
# Ejecuta pytest sobre commits de la rama y actualiza los CSV generados por tu
# conftest.py (en docs/tests/) de forma granular por (commit, test), manteniendo
# siempre el orden cronológico de la rama sin importar en qué orden o momento
# actualices los commits o tests.
#
# Opciones:
#   --us <historia[,...]>  : filtra por marker (-m <historia>) y ayuda a ubicar el CSV.
#                            Con varias (us01,us02) las mide juntas, con un solo
#                            arranque de pytest por commit, y actualiza el CSV de cada
#                            una. No se combina con --test, --py ni --csv.
#   --test <sel[,sel...]>  : ejecuta solo el/los test(s) indicado(s) (nombre,
#     (alias --tests)        Clase::metodo, archivo.py::test, archivo.py o patrón -k).
#                            Puede repetirse o recibir lista separada por coma.
#                            Actualiza solo esos (commit, test) sin tocar el resto.
#   --commit <ref[,ref..]> : ejecuta solo el/los commit(s) o rangos git (ej. A^..B,
#     (alias --commits)      HEAD~5..HEAD). Puede repetirse o separarse por coma.
#   --reemplazar           : fuerza la re-ejecución del alcance elegido:
#                            - sin --test ni --commit: rehace el CSV completo.
#                            - con --test (sin --commit): re-ejecuta esos tests en
#                              toda la rama reemplazando solo sus filas.
#                            - con --commit (sin --test): reemplaza todas las filas
#                              previas de esos commits (limpia tests obsoletos).
#   --csv <archivo.csv>    : indica manualmente el CSV objetivo en docs/tests/.
#   --listar               : solo muestra qué rutas fijas se conservarán.
#   -- <args>              : argumentos extra para pytest.
#
# Comportamiento por defecto (sin --commit ni --reemplazar):
#   Detecta y ejecuta únicamente los commits de la rama que faltan en el CSV
#   (para los tests indicados en --test, o commits sin registrar si no hay --test),
#   insertándolos en orden cronológico.
#
# Ejemplos:
#   ./pytest_history_oev.sh --us us01                                        # rellena commits faltantes
#   ./pytest_history_oev.sh --us us01 --reemplazar                           # rehace 'us01' desde commit 1
#   ./pytest_history_oev.sh --us us01,us02,us03 --reemplazar                 # rehace tres historias juntas
#   ./pytest_history_oev.sh --us us01 --commit a1b2 --test test_a            # 1 test en 1 commit
#   ./pytest_history_oev.sh --us us01 --commit a1b2,c3d4 --test test_a       # 1 test en varios commits
#   ./pytest_history_oev.sh --us us01 --commit a1b2^..e5f6 --test test_a     # 1 test en un rango
#   ./pytest_history_oev.sh --us us01 --test test_a                          # 1 test donde falte en la rama
#   ./pytest_history_oev.sh --us us01 --test test_a --reemplazar             # 1 test en toda la rama
#   ./pytest_history_oev.sh --us us01 --commit a1b2 --test test_a,test_b     # varios tests en 1 commit
#   ./pytest_history_oev.sh --us us01 --commit a1b2,c3d4 --test test_a,test_b
# =============================================================================
set -uo pipefail

# Igual para toda corrida, la lance server.py o una terminal
export PYTHONUNBUFFERED=1

# ============================ AISLAMIENTO ====================================
# Toda ejecución que mide pasa por aislar.sh: el script se relanza a través de
# la copia instalada (sudo bash features/runner/aislar.sh --instalar).
if [[ -z "${QA_AISLADO:-}" ]]; then
  aislar=1
  for a in "$@"; do
    case "$a" in
      --) break ;;
      -h|--help|--listar) aislar=0 ;;
    esac
  done
  if (( aislar )); then
    AISLADOR=/usr/local/sbin/oev-aislar
    DIR_RUNNER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    (( EUID != 0 )) || { echo "ERROR: ejecútalo sin sudo; el script pide el aislamiento por su cuenta." >&2; exit 1; }
    if ! cmp -s "$DIR_RUNNER/aislar.sh" "$AISLADOR"; then
      echo "ERROR: el aislador no está instalado o está desactualizado. No se ejecutó ningún test." >&2
      echo "Ejecuta una vez en una terminal:" >&2
      printf '  sudo bash %q --instalar\n' "$DIR_RUNNER/aislar.sh" >&2
      exit 1
    fi
    # sudo limpia el entorno: se pasan explícitamente las variables que usa la corrida
    pasar=()
    for v in PATH VIRTUAL_ENV LANG LC_ALL LC_NUMERIC TMPDIR PYTHONUNBUFFERED DB_ENGINE \
             REPO RAMA FUENTE VENV EJECUCIONES TIMEOUT SOLO_TEST_ESTRICTO SOLO_PRIMER_PADRE \
             SALIDA WORKTREE_BASE INSTALAR_CSV DIRECTORIO_SRC BLOQUE \
             TEST_POR_PROCESO BD_PLANTILLA REDUCIR_SIN_CAMBIOS \
             SERVIDOR_FORK REDUCIR_POR_TEST PYC_COMPARTIDO MOTOR; do
      [[ -n "${!v+x}" ]] && pasar+=("$v=${!v}")
    done
    exec sudo -n "$AISLADOR" env "${pasar[@]}" bash "$DIR_RUNNER/$(basename "${BASH_SOURCE[0]}")" "$@"
  fi
fi

# ============================ CONFIGURACIÓN ==================================
REPO="${REPO:-}"                           # Obligatorio: ruta al repo git (--repo o REPO)
RAMA="${RAMA:-main}"
EJECUCIONES="${EJECUCIONES:-5}"            # veces que se ejecuta pytest por versión
VENV="${VENV:-}"                           # ej: "$REPO/venv" (vacío = python3 del sistema)
SALIDA="${SALIDA:-$HOME/pytest_history_oev_$(date +%Y%m%d_%H%M%S)}"
WORKTREE_BASE="${WORKTREE_BASE:-}"         # vacío = /dev/shm si hay espacio, si no /tmp
TIMEOUT="${TIMEOUT:-0}"                    # segundos máx. por ejecución (0 = sin límite)
SOLO_PRIMER_PADRE="${SOLO_PRIMER_PADRE:-1}" # 1 = línea principal; 0 = todos los commits

# 1 = cada test corre en su propio proceso pytest: lo que mide un test no depende
# de qué otros tests se pidieron en el mismo comando ni de su orden (el primero
# de una sesión paga la carga perezosa de plantillas, vistas, etc.). 0 = una sola
# sesión por commit y repetición (más rápido, pero sensible a la selección).
TEST_POR_PROCESO="${TEST_POR_PROCESO:-1}"

# Con TEST_POR_PROCESO=1: 1 = pytest arranca una vez por commit y repetición
# (importa Django y colecciona) y ejecuta cada test en un proceso hijo creado con
# fork() (qa_fork.py). El hijo parte del estado de un proceso recién colectado,
# como un pytest lanzado con ese nodeid, sin pagar el arranque. 0 = un proceso
# pytest completo por test.
SERVIDOR_FORK="${SERVIDOR_FORK:-1}"

# 1 = la BD de prueba se migra una vez por commit en una plantilla y cada proceso
# pytest recibe una copia recién clonada (qa_bd.py), en vez de crearla y migrarla
# en cada proceso. La copia es idéntica a una BD recién migrada; la creación nunca
# formó parte de lo medido. 0 = cada proceso crea su BD como antes.
BD_PLANTILLA="${BD_PLANTILLA:-1}"

# 1 = un commit cuyo código no cambia respecto del commit anterior de la rama
# (solo cambian docs/, *.md, el directorio de los CSV o los archivos fijos) se
# ejecuta la mitad de las veces (EJECUCIONES/2, mínimo 1) y recibe además una fila
# copiada del commit anterior: mínimo de sus tiempos y mediana del resto de sus
# métricas, marcada en mensaje_error. 0 = todos los commits con EJECUCIONES.
REDUCIR_SIN_CAMBIOS="${REDUCIR_SIN_CAMBIOS:-1}"
# Qué archivos no cuentan como cambio de código (docs, *.md, Docker, CI, estáticos,
# requirements: el entorno virtual es el mismo en todos los commits) lo decide
# qa_cambios.py, igual que la reducción por test.

# 1 = en un commit que cambia solo código o plantillas que se pueden seguir por
# test (no migraciones, settings, urls, apps.py, señales, archivos borrados...),
# los tests que no ejecutaron ese código (ni código que lo importa), no tocaron
# tablas de sus modelos y no renderizaron esas plantillas, ni en este commit ni en
# el anterior, se tratan como en REDUCIR_SIN_CAMBIOS: corren EJECUCIONES/2 veces y
# reciben una fila copiada del commit anterior. Las dependencias de cada test las
# registra qa_deps.py en la 2.ª repetición (sin memoria). Requiere TEST_POR_PROCESO=1
# y EJECUCIONES >= 4.
REDUCIR_POR_TEST="${REDUCIR_POR_TEST:-1}"

# 1 = los procesos de pytest guardan y reutilizan el bytecode (.pyc) en un
# directorio propio de la corrida (PYTHONPYCACHEPREFIX), en vez de recompilar cada
# módulo en cada proceso. Al cambiar de commit se borran los .pyc de los archivos
# que cambiaron. El arranque no forma parte de lo medido. 0 = sin .pyc.
PYC_COMPARTIDO="${PYC_COMPARTIDO:-1}"

# 1 = motor rápido (qa_motor.py): un solo pytest por commit hace todas las repeticiones
# de todas las historias pedidas, con un proceso por test y repetición y un test a la vez
# por cada CPU que reservó aislar.sh (QA_CPUS). EJECUCIONES es el máximo: un test deja de
# repetirse cuando sus dos mejores tiempos coinciden, y uno que falla se confirma una vez.
# Requiere TEST_POR_PROCESO, SERVIDOR_FORK y BD_PLANTILLA. 0 = un pytest por repetición,
# con las EJECUCIONES completas.
MOTOR="${MOTOR:-1}"

# De dónde se toman los archivos fijos (tests, conftest, pytest.ini...):
#   worktree = tu carpeta tal como está ahora (incluye cambios sin commitear)
#   rama     = el último commit de $RAMA
FUENTE="${FUENTE:-worktree}"

# Al terminar, dejar los CSV actualizados en la carpeta origen (el original queda
# respaldado en $SALIDA/respaldo_original). 1 = sí, 0 = no
INSTALAR_CSV="${INSTALAR_CSV:-1}"

# Rutas FIJAS: se restauran desde la copia en cada versión.
# Además se detectan automáticamente: tests.py, test_*.py, *_tests.py,
# conftest.py y carpetas "tests" (según tu python_files).
# src/utiles_pruebas.py: ayudas compartidas que importan los tests (`from utiles_pruebas
# import ...`). No es un archivo de tests, así que el descubrimiento no lo toma, y no
# existe en los commits de la rama medida: sin copiarlo, la colección falla en todos.
ARCHIVOS_FIJOS=("pytest.ini" "src/utiles_pruebas.py")

# Directorio base de los tests para buscar los CSV dinámicos
DIRECTORIO_SRC="${DIRECTORIO_SRC:-docs/tests}"

PYTEST_BASE=(python3 -m pytest)
# -p no:randomly: si pytest-randomly está instalado, baraja el orden en cada sesión
PYTEST_ARGS=(-q --tb=no -p no:cacheprovider -p no:randomly --continue-on-collection-errors)
DIR_RUNNER_QA="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# =============================================================================

LISTAR=0
REEMPLAZAR=0
HISTORIA=""
CSV_OBJETIVO=""
PY_OBJETIVO=""
COMMITS_OBJETIVO_RAW=()
TESTS_OBJETIVO_RAW=()
EXTRA=()
MODO_ESTRICTO=0
SOLO_TEST_ESTRICTO="${SOLO_TEST_ESTRICTO:-}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --listar) LISTAR=1; shift ;;
    --reemplazar) REEMPLAZAR=1; shift ;;
    --estricto) MODO_ESTRICTO=1; shift ;;
    --us) [[ $# -ge 2 ]] || { echo "Falta el valor para --us" >&2; exit 1; }; HISTORIA="$2"; shift 2 ;;
    --commit|--commits) [[ $# -ge 2 ]] || { echo "Falta el valor para $1" >&2; exit 1; }; COMMITS_OBJETIVO_RAW+=("$2"); shift 2 ;;
    --test|--tests) [[ $# -ge 2 ]] || { echo "Falta el valor para $1" >&2; exit 1; }; TESTS_OBJETIVO_RAW+=("$2"); shift 2 ;;
    --csv) [[ $# -ge 2 ]] || { echo "Falta el valor para --csv" >&2; exit 1; }; CSV_OBJETIVO="$2"; shift 2 ;;
    --py) [[ $# -ge 2 ]] || { echo "Falta el valor para --py" >&2; exit 1; }; PY_OBJETIVO="$2"; shift 2 ;;
    --ejecuciones) [[ $# -ge 2 ]] || { echo "Falta el valor para --ejecuciones" >&2; exit 1; }; EJECUCIONES="$2"; shift 2 ;;
    --rama) [[ $# -ge 2 ]] || { echo "Falta el valor para --rama" >&2; exit 1; }; RAMA="$2"; shift 2 ;;
    --repo) [[ $# -ge 2 ]] || { echo "Falta el valor para --repo" >&2; exit 1; }; REPO="$2"; shift 2 ;;
    --fuente) [[ $# -ge 2 ]] || { echo "Falta el valor para --fuente" >&2; exit 1; }; FUENTE="$2"; shift 2 ;;
    --venv) [[ $# -ge 2 ]] || { echo "Falta el valor para --venv" >&2; exit 1; }; VENV="$2"; shift 2 ;;
    --timeout) [[ $# -ge 2 ]] || { echo "Falta el valor para --timeout" >&2; exit 1; }; TIMEOUT="$2"; shift 2 ;;
    --) shift; EXTRA=("$@"); break ;;
    -h|--help) sed -n '2,/^set -uo pipefail/{/^set -uo pipefail/d; p}' "$0"; exit 0 ;;
    *) echo "Argumento desconocido: $1" >&2; exit 1 ;;
  esac
done

[[ "$FUENTE" == "worktree" || "$FUENTE" == "rama" ]] || { echo "FUENTE debe ser 'worktree' o 'rama'" >&2; exit 1; }
[[ "$TIMEOUT" =~ ^[0-9]+$ ]] || { echo "TIMEOUT debe ser entero >= 0" >&2; exit 1; }
[[ "$TEST_POR_PROCESO" == 0 || "$TEST_POR_PROCESO" == 1 ]] || { echo "TEST_POR_PROCESO debe ser 0 o 1" >&2; exit 1; }
[[ "$BD_PLANTILLA" == 0 || "$BD_PLANTILLA" == 1 ]] || { echo "BD_PLANTILLA debe ser 0 o 1" >&2; exit 1; }
[[ "$REDUCIR_SIN_CAMBIOS" == 0 || "$REDUCIR_SIN_CAMBIOS" == 1 ]] || { echo "REDUCIR_SIN_CAMBIOS debe ser 0 o 1" >&2; exit 1; }
for v in SERVIDOR_FORK REDUCIR_POR_TEST PYC_COMPARTIDO MOTOR; do
  [[ "${!v}" == 0 || "${!v}" == 1 ]] || { echo "$v debe ser 0 o 1" >&2; exit 1; }
done
(( TEST_POR_PROCESO == 1 )) || { SERVIDOR_FORK=0; REDUCIR_POR_TEST=0; }
(( SERVIDOR_FORK == 1 && BD_PLANTILLA == 1 )) || MOTOR=0
# Sin el motor corre un pytest a la vez: siempre en la misma CPU
(( MOTOR == 1 )) || [[ -z "${QA_CPUS:-}" ]] || taskset -cp "${QA_CPUS%%,*}" $$ >/dev/null
# Los plugins del runner (qa_bd, qa_fork, qa_deps) solo actúan si reciben sus variables
export PYTHONPATH="$DIR_RUNNER_QA${PYTHONPATH:+:$PYTHONPATH}"
# qa_memoria actúa siempre: hace crecer la tabla de cadenas de CPython antes del
# primer test, para que su crecimiento (1,88 MB) no caiga en la Ejecución de ninguno
PYTEST_ARGS+=(-p qa_memoria)
(( BD_PLANTILLA == 1 )) && PYTEST_ARGS+=(-p qa_bd)
# Cargado en todas las repeticiones (no solo en la que registra) para que todas
# ejecuten exactamente lo mismo
(( REDUCIR_POR_TEST == 1 )) && PYTEST_ARGS+=(-p qa_deps)
(( MOTOR == 1 )) && PYTEST_ARGS+=(-p qa_motor)

if [[ -n "$SOLO_TEST_ESTRICTO" ]]; then
  MODO_ESTRICTO=1
  if (( ${#TESTS_OBJETIVO_RAW[@]} == 0 )); then
    TESTS_OBJETIVO_RAW+=("$SOLO_TEST_ESTRICTO")
  fi
fi

if (( MODO_ESTRICTO == 1 && ${#TESTS_OBJETIVO_RAW[@]} == 0 )); then
  echo "ERROR: --estricto requiere indicar al menos un test con --test." >&2
  exit 1
fi

# Agrega el marcador de historia de usuario a los argumentos de pytest si fue proporcionado
HISTORIAS=()
if [[ -n "$HISTORIA" ]]; then
  IFS=', ' read -ra HISTORIAS <<< "$HISTORIA"
  if (( ${#HISTORIAS[@]} > 1 )) && { (( ${#TESTS_OBJETIVO_RAW[@]} > 0 )) || [[ -n "$PY_OBJETIVO$CSV_OBJETIVO" ]]; }; then
    echo "ERROR: con varias historias en --us no se admiten --test, --py ni --csv." >&2
    exit 1
  fi
  marcadores="$(printf ' or %s' "${HISTORIAS[@]}")"
  EXTRA+=("-m" "${marcadores# or }")
fi

command -v git >/dev/null || { echo "git no está instalado." >&2; exit 1; }
[[ "$EJECUCIONES" =~ ^[1-9][0-9]*$ ]] || { echo "EJECUCIONES debe ser entero >= 1" >&2; exit 1; }
if [[ -z "$REPO" ]]; then
  echo "ERROR: Debes indicar la ruta del proyecto mediante --repo <ruta> o la variable REPO." >&2
  exit 1
fi

cd "$REPO" 2>/dev/null || { echo "No existe: $REPO" >&2; exit 1; }
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "No es un repo git: $REPO" >&2; exit 1; }
cd "$(git rev-parse --show-toplevel)" || exit 1
REPO="$PWD"
git rev-parse --verify -q "$RAMA^{commit}" >/dev/null || { echo "La rama '$RAMA' no existe." >&2; exit 1; }

CSV_OBJETIVO="${CSV_OBJETIVO//\\//}"
while [[ "$CSV_OBJETIVO" == ./* ]]; do CSV_OBJETIVO="${CSV_OBJETIVO#./}"; done
CSV_OBJETIVO="${CSV_OBJETIVO#/}"

PY_OBJETIVO="${PY_OBJETIVO//\\//}"
while [[ "$PY_OBJETIVO" == ./* ]]; do PY_OBJETIVO="${PY_OBJETIVO#./}"; done
PY_OBJETIVO="${PY_OBJETIVO#/}"

CSV_DEST_DIR=""
CSV_BASE_NAME=""
CSV_DEST_REL=""
if [[ -n "$CSV_OBJETIVO" ]]; then
  if [[ "$CSV_OBJETIVO" == */* ]]; then
    CSV_DEST_DIR="${CSV_OBJETIVO%/*}"
    CSV_BASE_NAME="${CSV_OBJETIVO##*/}"
    CSV_DEST_REL="$CSV_OBJETIVO"
  elif [[ -f "$CSV_OBJETIVO" && ! -f "$DIRECTORIO_SRC/$CSV_OBJETIVO" ]]; then
    CSV_DEST_DIR="."
    CSV_BASE_NAME="$CSV_OBJETIVO"
    CSV_DEST_REL="$CSV_OBJETIVO"
  else
    CSV_DEST_DIR="$DIRECTORIO_SRC"
    CSV_BASE_NAME="$CSV_OBJETIVO"
    CSV_DEST_REL="$DIRECTORIO_SRC/$CSV_OBJETIVO"
  fi
fi

case "$SALIDA/" in
  "$REPO"/*) echo "ERROR: SALIDA no puede estar dentro del repo." >&2; exit 1 ;;
esac

# --------------------------------- Funciones ---------------------------------
copiar_a() {  # copiar_a BASE_ORIGEN BASE_DESTINO RUTA_RELATIVA
  ( cd "$1" && cp -a --parents "$3" "$2/" )
}

FIJOS_TODOS=()
descubrir() {
  FIJOS_TODOS=()
  local -A visto=()
  local p
  for p in "${ARCHIVOS_FIJOS[@]}"; do visto["$p"]=1; FIJOS_TODOS+=("$p"); done
  if [[ -n "$PY_OBJETIVO" && -z "${visto[$PY_OBJETIVO]:-}" ]]; then
    visto["$PY_OBJETIVO"]=1
    FIJOS_TODOS+=("$PY_OBJETIVO")
  fi
  while IFS= read -r -d '' p; do
    p="${p#./}"
    [[ -n "${visto[$p]:-}" ]] && continue
    visto["$p"]=1; FIJOS_TODOS+=("$p")
  done < <(
    find . \( -name .git -o -name venv -o -name .venv -o -name env -o -name node_modules \
              -o -name __pycache__ -o -name site-packages -o -name staticfiles \) -prune -o \
         \( -type d -name tests -print0 -prune \) -o \
         \( -type f \( -name 'tests.py' -o -name 'test_*.py' -o -name '*_tests.py' \
                       -o -name 'conftest.py' \) -print0 \)
  )
}

FIJOS_OK=()
tomar_snapshot() {  # tomar_snapshot [DIR_BASE]
  local src_dir="${1:-$PWD}"
  local prev_pwd="$PWD"
  cd "$src_dir" || return 1
  descubrir
  FIJOS_OK=()
  local p
  for p in "${FIJOS_TODOS[@]}"; do
    if [[ -e "$p" ]]; then
      copiar_a "$PWD" "$SNAP" "$p"
      FIJOS_OK+=("$p")
    else
      echo "!! Aviso: no existe '$p' en la fuente '$FUENTE', se omite." >&2
    fi
  done
  cd "$prev_pwd" || return 1
}

restaurar_fijos() {
  (( ${#FIJOS_OK[@]} == 0 )) && return 0
  rm -rf -- "${FIJOS_OK[@]}"
  ( cd "$SNAP" && cp -a --parents "${FIJOS_OK[@]}" "$WORKTREE/" )
}

IGNORED_KEPT=()
copiar_ignorados_config() {
  IGNORED_KEPT=()
  local p size
  while IFS= read -r -d '' p; do
    case "$p" in
      .venv/*|venv/*|env/*|node_modules/*|__pycache__/*|*/__pycache__/*|.pytest_cache/*|.mypy_cache/*|.tox/*|.ruff_cache/*|staticfiles/*|*/site-packages/*|dist/*|build/*|.git/*|.idea/*|.vscode/*|htmlcov/*)
        continue ;;
      *.pyc|*.pyo|*.csv|*.log|*.sqlite3|*.sqlite|*.db)
        continue ;;
    esac
    [[ -n "${VENV_REL:-}" && ( "$p" == "$VENV_REL" || "$p" == "$VENV_REL/"* ) ]] && continue
    [[ -f "$REPO/$p" ]] || continue
    case "${p##*/}" in
      .env|.env.*|local_settings.py|settings_local.py|*.ini|*.cfg|*.toml|*.yaml|*.yml|*.json|*.pem|*.key)
        size="$(wc -c < "$REPO/$p" 2>/dev/null || echo 9999999)"
        (( size <= 2097152 )) || continue
        if [[ ! -e "$WORKTREE/$p" ]]; then
          copiar_a "$REPO" "$WORKTREE" "$p"
          IGNORED_KEPT+=("$p")
        fi
        ;;
    esac
  done < <(git -C "$REPO" ls-files --others --ignored --exclude-standard -z 2>/dev/null)
}

crear_worktree() {  # crear_worktree REF_INICIAL
  local init_ref="$1"
  local wt_base=""
  if [[ -n "$WORKTREE_BASE" ]]; then
    mkdir -p "$WORKTREE_BASE" || { echo "ERROR: no se pudo crear WORKTREE_BASE='$WORKTREE_BASE'." >&2; exit 1; }
    wt_base="$WORKTREE_BASE"
  elif [[ -d /dev/shm && -w /dev/shm ]]; then
    local avail_mb need_mb
    avail_mb="$(df -Pm /dev/shm 2>/dev/null | awk 'NR==2 {print $4}')"
    need_mb="$(git -C "$REPO" ls-tree -r -l "$init_ref" 2>/dev/null | awk '{s+=$4} END {print int(s/1048576)+128}')"
    if [[ "$avail_mb" =~ ^[0-9]+$ && "$need_mb" =~ ^[0-9]+$ ]] && (( avail_mb >= need_mb )); then
      wt_base="/dev/shm"
    fi
  fi
  [[ -z "$wt_base" ]] && wt_base="${TMPDIR:-/tmp}"

  WORKTREE_ROOT="$(mktemp -d "${wt_base%/}/pytest_history_oev_wt.XXXXXX")" || {
    echo "ERROR: no se pudo crear directorio temporal en $wt_base." >&2
    exit 1
  }
  WORKTREE="$WORKTREE_ROOT/repo"
  STARTED=1

  if ! git -C "$REPO" worktree add -q --detach "$WORKTREE" "$init_ref"; then
    rm -rf -- "$WORKTREE_ROOT"
    WORKTREE_ROOT=""
    WORKTREE=""
    if [[ "$wt_base" == "/dev/shm" ]]; then
      wt_base="${TMPDIR:-/tmp}"
      WORKTREE_ROOT="$(mktemp -d "${wt_base%/}/pytest_history_oev_wt.XXXXXX")" || exit 1
      WORKTREE="$WORKTREE_ROOT/repo"
      git -C "$REPO" worktree add -q --detach "$WORKTREE" "$init_ref" || {
        echo "ERROR: no se pudo crear git worktree temporal para '$init_ref'." >&2
        exit 1
      }
    else
      echo "ERROR: no se pudo crear git worktree temporal para '$init_ref'." >&2
      exit 1
    fi
  fi

  CURRENT_WT_SHA="$(git -C "$WORKTREE" rev-parse HEAD)"
  copiar_ignorados_config
  echo ">> Worktree temporal creado en: $WORKTREE"
}

limpiar_arbol() {
  git reset --hard -q
  local -a clean_args=(-fdq)
  local p
  for p in "${IGNORED_KEPT[@]}"; do
    clean_args+=(-e "/$p")
  done
  git clean "${clean_args[@]}"
}

buscar_csv_en_dir() {  # buscar_csv_en_dir DIRECTORIO HISTORIA
  python3 - "$1" "$2" <<'PY'
import os, re, sys

directorio, historia = sys.argv[1], sys.argv[2].strip()
if not os.path.isdir(directorio):
    sys.exit(0)

archivos = sorted(f for f in os.listdir(directorio) if f.lower().endswith(".csv"))
if not archivos:
    sys.exit(0)

hist_low = historia.lower()

exactos = [os.path.join(directorio, f) for f in archivos if os.path.splitext(f)[0].lower() == hist_low]
if exactos:
    print("\n".join(exactos))
    sys.exit(0)

m = re.match(r'^([a-z]+)[-_]?0*(\d+)$', hist_low)
if m:
    pref, num = m.group(1), str(int(m.group(2)))
    patron = re.compile(rf'(^|[^a-z]){re.escape(pref)}[-_]?0*{num}([^a-z0-9]|$)', re.IGNORECASE)
else:
    partes = [re.escape(p) for p in re.split(r'[-_]+', hist_low) if p]
    if not partes:
        sys.exit(0)
    patron = re.compile(rf'(^|[^a-z0-9]){"[-_]?".join(partes)}([^a-z0-9]|$)', re.IGNORECASE)

coincidencias = [
    os.path.join(directorio, f)
    for f in archivos
    if patron.search(os.path.splitext(f)[0])
]
if coincidencias:
    print("\n".join(coincidencias))
PY
}

resolver_selectores_tests() {  # resolver_selectores_tests SNAP_DIR PLAN_JSON HISTORIA PY_OBJETIVO [RAW_SELECTORS...]
  python3 - "$@" <<'PY'
import ast, json, os, re, sys

snap_dir = sys.argv[1]
plan_path = sys.argv[2]
historia = sys.argv[3].strip().lower()
py_objetivo = sys.argv[4].strip().replace("\\", "/")
while py_objetivo.startswith("./"):
    py_objetivo = py_objetivo[2:]
py_objetivo = py_objetivo.lstrip("/")
raw_args = sys.argv[5:]

selectores = []
for raw in raw_args:
    for part in raw.split(","):
        part = part.strip()
        if part and part not in selectores:
            selectores.append(part)

if not selectores and not py_objetivo:
    with open(plan_path, "w", encoding="utf-8") as f:
        json.dump({"pytest_targets": [], "k_expr": "", "selector_groups": [], "notices": []}, f)
    sys.exit(0)

skip_dirs = {".git", "venv", ".venv", "env", "node_modules", "__pycache__", "site-packages", "staticfiles"}

def extraer_markers(decorators):
    marks = set()
    for dec in decorators:
        node = dec.func if isinstance(dec, ast.Call) else dec
        partes = []
        cur = node
        while isinstance(cur, ast.Attribute):
            partes.append(cur.attr)
            cur = cur.value
        if isinstance(cur, ast.Name):
            partes.append(cur.id)
        partes.reverse()
        if len(partes) >= 2 and partes[-2] == "mark":
            marks.add(partes[-1].lower())
    return marks

def extraer_pytestmark_modulo(tree):
    marks = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "pytestmark":
                    vals = stmt.value.elts if isinstance(stmt.value, (ast.List, ast.Tuple)) else [stmt.value]
                    marks |= extraer_markers(vals)
    return marks

# Indexar archivos .py en $SNAP
py_files = {}  # rel_path -> {"funcs": [...], "classes": {cls: {"marks": set, "methods": [...]}}}
for root, dirs, files in os.walk(snap_dir):
    dirs[:] = [d for d in sorted(dirs) if d not in skip_dirs]
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        full = os.path.join(root, fn)
        rel = os.path.relpath(full, snap_dir).replace(os.sep, "/")
        try:
            with open(full, "r", encoding="utf-8-sig", errors="replace") as f:
                tree = ast.parse(f.read(), filename=rel)
        except Exception:
            continue
        mod_marks = extraer_pytestmark_modulo(tree)
        info = {"funcs": [], "classes": {}}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                info["funcs"].append({
                    "name": node.name,
                    "nodeid": f"{rel}::{node.name}",
                    "marks": mod_marks | extraer_markers(node.decorator_list),
                })
            elif isinstance(node, ast.ClassDef):
                c_marks = mod_marks | extraer_markers(node.decorator_list)
                methods = []
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        methods.append({
                            "name": sub.name,
                            "nodeid": f"{rel}::{node.name}::{sub.name}",
                            "marks": c_marks | extraer_markers(sub.decorator_list),
                        })
                info["classes"][node.name] = {"marks": c_marks, "methods": methods}
        py_files[rel] = info

def expandir_archivo_para_gaps(rel, grupos):
    info = py_files.get(rel)
    if not info:
        grupos.append({"mode": "any", "candidates": [rel], "is_k_pattern": False})
        return
    todos = []
    for fn in info["funcs"]:
        if fn["name"].startswith("test_"):
            todos.append(fn)
    for cname, cinfo in info["classes"].items():
        for m in cinfo["methods"]:
            if m["name"].startswith("test_"):
                todos.append(m)
    if not todos:
        grupos.append({"mode": "any", "candidates": [rel], "is_k_pattern": False})
        return
    if historia:
        filtrados = [t for t in todos if historia in t["marks"]]
        if filtrados:
            for t in filtrados:
                grupos.append({"mode": "any", "candidates": [t["nodeid"]], "is_k_pattern": False})
        else:
            grupos.append({"mode": "any", "candidates": [t["nodeid"] for t in todos], "is_k_pattern": False})
    else:
        for t in todos:
            grupos.append({"mode": "any", "candidates": [t["nodeid"]], "is_k_pattern": False})

def expandir_clase_para_gaps(rel, cname, grupos):
    cinfo = py_files.get(rel, {}).get("classes", {}).get(cname)
    if not cinfo:
        grupos.append({"mode": "any", "candidates": [f"{rel}::{cname}"], "is_k_pattern": False})
        return
    metodos = [m for m in cinfo["methods"] if m["name"].startswith("test_")]
    if not metodos:
        grupos.append({"mode": "any", "candidates": [f"{rel}::{cname}"], "is_k_pattern": False})
        return
    if historia:
        filtrados = [m for m in metodos if historia in m["marks"]]
        if filtrados:
            for m in filtrados:
                grupos.append({"mode": "any", "candidates": [m["nodeid"]], "is_k_pattern": False})
        else:
            grupos.append({"mode": "any", "candidates": [m["nodeid"] for m in metodos], "is_k_pattern": False})
    else:
        for m in metodos:
            grupos.append({"mode": "any", "candidates": [m["nodeid"]], "is_k_pattern": False})

pytest_targets = []
k_patterns = []
selector_groups = []
notices = []

def agregar_target(t):
    if t not in pytest_targets:
        pytest_targets.append(t)

if py_objetivo:
    if py_objetivo in py_files:
        py_files = {py_objetivo: py_files[py_objetivo]}
    if not selectores:
        agregar_target(py_objetivo)
        expandir_archivo_para_gaps(py_objetivo, selector_groups)
        with open(plan_path, "w", encoding="utf-8") as f:
            json.dump({
                "pytest_targets": pytest_targets,
                "k_expr": "",
                "selector_groups": selector_groups,
                "notices": notices,
            }, f)
        sys.exit(0)

ident_re = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')

for sel in selectores:
    m_param = re.match(r'^([^\[]+)(\[.*\])$', sel)
    base, param = (m_param.group(1).strip(), m_param.group(2)) if m_param else (sel, "")
    base_norm = base[2:] if base.startswith("./") else base

    # 1) Nodeid con ruta de archivo explícita o ruta directa en $SNAP
    if "::" in base_norm:
        file_part, item_part = base_norm.split("::", 1)
        if os.path.isfile(os.path.join(snap_dir, file_part)):
            target = f"{file_part}::{item_part}{param}"
            agregar_target(target)
            if not param and "::" not in item_part and item_part in py_files.get(file_part, {}).get("classes", {}):
                expandir_clase_para_gaps(file_part, item_part, selector_groups)
            else:
                selector_groups.append({"mode": "any", "candidates": [target], "is_k_pattern": False})
            continue

        # 2) basename.py::item o Clase::metodo
        encontrados = []
        if file_part.endswith(".py"):
            for rel, info in py_files.items():
                if os.path.basename(rel) == file_part:
                    encontrados.append((rel, item_part))
        else:
            # Clase::metodo
            for rel, info in py_files.items():
                if file_part in info["classes"]:
                    for m in info["classes"][file_part]["methods"]:
                        if m["name"] == item_part:
                            encontrados.append((rel, f"{file_part}::{item_part}"))

        if encontrados:
            cands = []
            for rel, item in encontrados:
                t = f"{rel}::{item}{param}"
                agregar_target(t)
                cands.append(t)
            selector_groups.append({"mode": "any", "candidates": cands, "is_k_pattern": False})
            continue

        # Si parece un nodeid explícito aunque no esté en $SNAP, pasarlo tal cual a pytest
        if "/" in file_part or file_part.endswith(".py"):
            target = f"{base_norm}{param}"
            agregar_target(target)
            selector_groups.append({"mode": "any", "candidates": [target], "is_k_pattern": False})
            notices.append(f"Selector '{sel}' no encontrado en el snapshot actual; se pasará directamente a pytest.")
            continue

    # 3) Ruta de archivo o directorio existente en $SNAP
    full_base = os.path.join(snap_dir, base_norm)
    if not param and os.path.exists(full_base):
        agregar_target(base_norm)
        if os.path.isfile(full_base) and base_norm.endswith(".py"):
            expandir_archivo_para_gaps(base_norm, selector_groups)
        elif os.path.isdir(full_base):
            pref = base_norm.rstrip("/") + "/"
            rels = [r for r in sorted(py_files) if r.startswith(pref)]
            for r in rels:
                expandir_archivo_para_gaps(r, selector_groups)
        continue

    # 4) Nombre de archivo .py por basename
    if not param and base_norm.endswith(".py") and "/" not in base_norm:
        matches = [r for r in sorted(py_files) if os.path.basename(r) == base_norm]
        if matches:
            for r in matches:
                agregar_target(r)
                expandir_archivo_para_gaps(r, selector_groups)
            continue

    # 5) Identificador simple: función, método o clase en los tests de $SNAP
    if ident_re.match(base_norm):
        cands_func = []
        cands_cls = []
        for rel, info in py_files.items():
            for fn in info["funcs"]:
                if fn["name"] == base_norm:
                    cands_func.append(f"{fn['nodeid']}{param}")
            for cname, cinfo in info["classes"].items():
                if not param and cname == base_norm:
                    cands_cls.append((rel, cname))
                for m in cinfo["methods"]:
                    if m["name"] == base_norm:
                        cands_func.append(f"{m['nodeid']}{param}")
        if cands_func:
            for c in cands_func:
                agregar_target(c)
            selector_groups.append({"mode": "any", "candidates": cands_func, "is_k_pattern": False})
            continue
        if cands_cls:
            for rel, cname in cands_cls:
                agregar_target(f"{rel}::{cname}")
                expandir_clase_para_gaps(rel, cname, selector_groups)
            continue
        if py_objetivo and os.path.isfile(os.path.join(snap_dir, py_objetivo)):
            target = f"{py_objetivo}::{base_norm}{param}"
            agregar_target(target)
            selector_groups.append({"mode": "any", "candidates": [target], "is_k_pattern": False})
            continue

    # 6) Respaldo: expresión/patrón para pytest -k
    k_patterns.append(sel)
    selector_groups.append({"mode": "any", "candidates": [sel], "is_k_pattern": True})
    notices.append(f"Selector '{sel}' no coincide con un nodo exacto en el snapshot; se aplicará mediante '-k'.")

# Si se mezclaron nodeids exactos con patrones -k, unificamos en -k para no excluir los patrones
if pytest_targets and k_patterns:
    extra_k = []
    for t in pytest_targets:
        if "::" in t:
            extra_k.append(t.split("::", 1)[1].replace("::", " and "))
        else:
            extra_k.append(os.path.splitext(os.path.basename(t))[0])
    todos_k = extra_k + k_patterns
    k_expr = " or ".join(f"({x})" for x in todos_k) if len(todos_k) > 1 else todos_k[0]
    pytest_targets = []
    notices.append("Se combinaron selectores exactos y patrones libres; se unificaron en '-k'.")
elif k_patterns:
    k_expr = " or ".join(f"({x})" for x in k_patterns) if len(k_patterns) > 1 else k_patterns[0]
else:
    k_expr = ""

with open(plan_path, "w", encoding="utf-8") as f:
    json.dump({
        "pytest_targets": pytest_targets,
        "k_expr": k_expr,
        "selector_groups": selector_groups,
        "notices": notices,
    }, f)
PY
}

obtener_commits_faltantes() {  # obtener_commits_faltantes RAMA_FILE PLAN_JSON CSV1 [CSV2...]
  python3 - "$@" <<'PY'
import csv, json, os, re, sys

rama_commits_path = sys.argv[1]
plan_path = sys.argv[2]
csv_paths = [p for p in sys.argv[3:] if os.path.isfile(p)]

ESQUEMA_CONFTEST = (
    "fecha_ejecucion", "modulo_archivo", "nombre_caso_prueba",
    "resultado_final", "mensaje_error",
    "duracion_ejecucion", "duracion_verificacion",
    "consultas_db", "consultas_lectura", "consultas_escritura",
    "tiempo_db_total_s", "tiempo_db_promedio_s", "consulta_mas_lenta_s",
    "consultas_duplicadas", "memoria_peak_mb", "memoria_final_mb",
    "marcadores", "ruta_completa", "git_version",
)
IDX_COMMIT = ESQUEMA_CONFTEST.index("git_version")
IDX_TEST = ESQUEMA_CONFTEST.index("nombre_caso_prueba")
IDX_RUTA = ESQUEMA_CONFTEST.index("ruta_completa")
ESQUEMAS_VALIDOS = (ESQUEMA_CONFTEST, ESQUEMA_CONFTEST + ("qa_observacion",))
IDX_FASES = tuple(
    ESQUEMA_CONFTEST.index(c)
    for c in ("duracion_ejecucion", "duracion_verificacion")
)

with open(rama_commits_path, "r", encoding="utf-8") as f:
    rama_commits = [line.strip().lower() for line in f if line.strip()]
hex_re = re.compile(r"^[0-9a-fA-F]{6,40}$")

with open(plan_path, "r", encoding="utf-8") as f:
    plan = json.load(f)
selector_groups = plan.get("selector_groups", [])

if not csv_paths:
    print("OK")
    for c in rama_commits:
        print(c)
    sys.exit(0)

cache_rama = {}
def idx_en_rama(val):
    v = val.strip().lower()
    if v in cache_rama:
        return cache_rama[v]
    if not hex_re.match(v):
        cache_rama[v] = None
        return None
    matches = [i for i, c in enumerate(rama_commits) if c.startswith(v) or v.startswith(c)]
    res = None
    if len(matches) == 1:
        res = matches[0]
    elif matches:
        res = next((i for i in matches if rama_commits[i] == v), matches[-1])
    cache_rama[v] = res
    return res

def leer_filas(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        filas = [r for r in csv.reader(f, delimiter=",") if any(c.strip() for c in r)]
    if len(filas) < 2:
        return (filas[0] if filas else None), []
    return filas[0], filas[1:]

por_csv = []
union_commits_tests = {}

for path in csv_paths:
    header, datos = leer_filas(path)
    if not header or not datos:
        por_csv.append((path, "EMPTY", set()))
        continue
    if tuple(h.strip() for h in header) not in ESQUEMAS_VALIDOS:
        por_csv.append((path, "SCHEMA_MISMATCH", set()))
        continue

    vistos = set()
    sin_match_en_rama = 0
    filas_incompletas = 0
    for fila in datos:
        if len(fila) != len(header) or any(not fila[idx].strip() for idx in IDX_FASES):
            filas_incompletas += 1
            continue
        v = fila[IDX_COMMIT].strip()
        r_idx = idx_en_rama(v) if hex_re.match(v) else None
        if r_idx is None:
            if hex_re.match(v):
                sin_match_en_rama += 1
            continue
        vistos.add(r_idx)
        bucket = union_commits_tests.setdefault(r_idx, set())
        pv = fila[IDX_TEST].strip()
        if pv:
            bucket.add(pv)
        rv = fila[IDX_RUTA].strip()
        if rv:
            bucket.add(rv)

    if not vistos and filas_incompletas > 0:
        por_csv.append((path, "OK", set()))
    elif not vistos and sin_match_en_rama > 0:
        por_csv.append((path, "NO_MATCH", set()))
    elif not vistos:
        por_csv.append((path, "NO_HASH", set()))
    else:
        por_csv.append((path, "OK", vistos))

def norm_path(s):
    s = s.strip().replace("\\", "/")
    return s[2:] if s.startswith("./") else s

def sin_param(s):
    idx = s.find("[")
    return s[:idx] if idx != -1 else s

def coincide_candidato(cand, seen_val, is_k_pattern):
    c = norm_path(cand).lower()
    sv = norm_path(seen_val).lower()
    if is_k_pattern:
        if re.search(r'(^|\s)(and|or|not)(\s|$)', c) or "(" in c or ")" in c:
            return False
        return c in sv

    tiene_param = "[" in c
    sv_cmp = sv if tiene_param else sin_param(sv)
    c_cmp = c
    if sv_cmp == c_cmp:
        return True

    variantes = {c_cmp}
    if "::" in c_cmp:
        partes = c_cmp.split("::")
        file_p, resto = partes[0], partes[1:]
        base_f = os.path.basename(file_p)
        variantes.add("::".join([base_f] + resto))
        variantes.add("::".join(resto))
        variantes.add(resto[-1])
        if len(resto) >= 2:
            variantes.add("::".join(resto[-2:]))
    return sv_cmp in variantes

if selector_groups:
    incompat = next((p for p, st, _ in por_csv if st == "SCHEMA_MISMATCH"), None)
    if incompat:
        print(f"ERROR SCHEMA_MISMATCH {os.path.basename(incompat)}")
        sys.exit(0)
    print("OK")
    for i, sha in enumerate(rama_commits):
        seen_set = union_commits_tests.get(i, set())
        if not seen_set:
            print(sha)
            continue
        completo = True
        for grp in selector_groups:
            cands = grp.get("candidates", [])
            is_k = grp.get("is_k_pattern", False)
            if not any(coincide_candidato(cand, sv, is_k) for cand in cands for sv in seen_set):
                completo = False
                break
        if not completo:
            print(sha)
    sys.exit(0)

if len(por_csv) > 1:
    estados = [st for _, st, _ in por_csv]
    conjuntos = [s for _, st, s in por_csv if st == "OK"]
    hay_error = any(st in ("NO_MATCH", "NO_HASH") for st in estados)
    hay_vacio = any(st in ("EMPTY", "SCHEMA_MISMATCH") for st in estados)
    diferentes = len(conjuntos) > 1 and any(s != conjuntos[0] for s in conjuntos[1:])
    if hay_error or diferentes or (conjuntos and hay_vacio):
        print("CONFLICT")
        for path, st, s in por_csv:
            bn = os.path.basename(path)
            if st == "OK":
                print(f"  - {bn}: {len(s)}/{len(rama_commits)} commits registrados")
            elif st == "EMPTY":
                print(f"  - {bn}: vacío")
            elif st == "SCHEMA_MISMATCH":
                print(f"  - {bn}: esquema incompatible con conftest.py")
            else:
                print(f"  - {bn}: sin commits válidos en la rama ({st})")
        sys.exit(0)
    cubiertos = conjuntos[0] if conjuntos else set()
else:
    path, st, cubiertos = por_csv[0]
    if st in ("NO_MATCH", "NO_HASH"):
        print(f"ERROR {st} {os.path.basename(path)}")
        sys.exit(0)

print("OK")
for i, sha in enumerate(rama_commits):
    if i not in cubiertos:
        print(sha)
PY
}

reemplazar_commit_en_csv() {  # reemplazar_commit_en_csv RAMA_FILE ORIG_CSV NEW_CSV TARGET_SHA WIPE_COMMIT FILTRO_TESTS STRICT_TESTS OBS_SOURCE
  python3 - "$1" "$2" "$3" "$4" "$5" "${6:-0}" "${7:-}" "${8:-}" <<'PY'
import csv, os, re, sys, tempfile

rama_commits_path = sys.argv[1]
orig_path = sys.argv[2]
new_path = sys.argv[3]
target_sha = sys.argv[4].strip().lower()
wipe_commit = sys.argv[5] == "1"
filtro_tests_activo = sys.argv[6] == "1"
strict_tests_raw = sys.argv[7].strip()
obs_source = sys.argv[8].strip() if len(sys.argv) > 8 else ""

ESQUEMA_CONFTEST = (
    "fecha_ejecucion", "modulo_archivo", "nombre_caso_prueba",
    "resultado_final", "mensaje_error",
    "duracion_ejecucion", "duracion_verificacion",
    "consultas_db", "consultas_lectura", "consultas_escritura",
    "tiempo_db_total_s", "tiempo_db_promedio_s", "consulta_mas_lenta_s",
    "consultas_duplicadas", "memoria_peak_mb", "memoria_final_mb",
    "marcadores", "ruta_completa", "git_version",
)
IDX_COMMIT = ESQUEMA_CONFTEST.index("git_version")
IDX_TEST = ESQUEMA_CONFTEST.index("nombre_caso_prueba")
IDX_RUTA = ESQUEMA_CONFTEST.index("ruta_completa")
COL_QA = "qa_observacion"
ESQUEMA_QA = ESQUEMA_CONFTEST + (COL_QA,)
ESQUEMAS_VALIDOS = (ESQUEMA_CONFTEST, ESQUEMA_QA)
IDX_QA = len(ESQUEMA_CONFTEST)

with open(rama_commits_path, "r", encoding="utf-8") as f:
    rama_commits = [line.strip().lower() for line in f if line.strip()]

allowed_strict = [p.strip() for p in strict_tests_raw.split(",") if p.strip()]
strict_mode = bool(allowed_strict)

if filtro_tests_activo or strict_mode:
    wipe_commit = False

hex_re = re.compile(r"^[0-9a-fA-F]{6,40}$")

def leer_csv(path):
    if not os.path.isfile(path):
        return None, []
    with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        filas = [r for r in csv.reader(f, delimiter=",") if any(c.strip() for c in r)]
    if not filas:
        return None, []
    return filas[0], filas[1:]

def escribir_atomico(path, rows):
    dir_orig = os.path.dirname(path) or "."
    os.makedirs(dir_orig, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".merge_csv_", dir=dir_orig)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n", quoting=csv.QUOTE_ALL)
            writer.writerow(ESQUEMA_QA)
            writer.writerows(rows)
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise

def norm_sel_name(s):
    s = s.strip().replace("\\", "/")
    if "::" in s:
        s = s.split("::")[-1]
    return s.lower()

def coincide_estricto(val):
    v = (val or "").strip().lower()
    if not v:
        return False
    v_short = v.split("::")[-1] if "::" in v else v
    for raw in allowed_strict:
        target = norm_sel_name(raw)
        if not target:
            continue
        if v == target or v_short == target:
            return True
        if "[" not in target and (v.startswith(target + "[") or v_short.startswith(target + "[")):
            return True
    return False

new_header, new_rows = leer_csv(new_path)
if not new_header or not new_rows:
    print("EMPTY_NEW 0 0 0")
    sys.exit(0)
if tuple(h.strip() for h in new_header) not in ESQUEMAS_VALIDOS:
    print("ERROR_SCHEMA 0 0 0")
    sys.exit(0)

def normalizar_filas(filas):
    return [
        list(r) + [""] * (len(ESQUEMA_QA) - len(r)) if len(r) < len(ESQUEMA_QA) else list(r)
        for r in filas
    ]

new_rows = normalizar_filas(new_rows)

if strict_mode:
    new_rows = [r for r in new_rows if coincide_estricto(r[IDX_TEST])]
    if not new_rows:
        print("EMPTY_NEW 0 0 0")
        sys.exit(0)

orig_header, orig_rows = leer_csv(orig_path)
if orig_header is not None and tuple(h.strip() for h in orig_header) not in ESQUEMAS_VALIDOS:
    if filtro_tests_activo or strict_mode:
        print("ERROR_ORIG_SCHEMA 0 0 0")
        sys.exit(0)
    orig_header, orig_rows = None, []
orig_rows = normalizar_filas(orig_rows)

# Observaciones QA por test: primero las del respaldo original, luego las del CSV vigente (prevalece)
obs_por_clave, obs_por_nombre = {}, {}
fuentes_obs = []
if obs_source and os.path.abspath(obs_source) != os.path.abspath(orig_path):
    bak_header, bak_rows = leer_csv(obs_source)
    if bak_header and tuple(h.strip() for h in bak_header) in ESQUEMAS_VALIDOS:
        fuentes_obs.append(normalizar_filas(bak_rows))
fuentes_obs.append(orig_rows)
for filas in fuentes_obs:
    for r in filas:
        obs = r[IDX_QA].strip()
        if not obs:
            continue
        nombre = r[IDX_TEST].strip().lower()
        obs_por_clave[(r[IDX_RUTA].strip().lower(), nombre)] = obs
        obs_por_nombre[nombre] = obs

for r in new_rows:
    if r[IDX_QA].strip():
        continue
    nombre = r[IDX_TEST].strip().lower()
    obs = obs_por_clave.get((r[IDX_RUTA].strip().lower(), nombre)) or obs_por_nombre.get(nombre, "")
    if obs:
        r[IDX_QA] = obs

if not orig_header or not orig_rows:
    escribir_atomico(orig_path, new_rows)
    print(f"CREATED 0 {len(new_rows)} 0")
    sys.exit(0)

cache_rama = {}
def idx_en_rama(val):
    v = val.strip().lower()
    if v in cache_rama:
        return cache_rama[v]
    if not hex_re.match(v):
        cache_rama[v] = None
        return None
    matches = [i for i, c in enumerate(rama_commits) if c.startswith(v) or v.startswith(c)]
    res = None
    if len(matches) == 1:
        res = matches[0]
    elif matches:
        res = next((i for i in matches if rama_commits[i] == v), matches[-1])
    cache_rama[v] = res
    return res

def coincide_target(val):
    if not val:
        return False
    v = val.strip().lower()
    return bool(hex_re.match(v)) and (target_sha.startswith(v) or v.startswith(target_sha))

def extraer_hash_fila(fila):
    if IDX_COMMIT >= len(fila):
        return None
    v = fila[IDX_COMMIT].strip().lower()
    return v if hex_re.match(v) else None

def extraer_test_primario(fila):
    return fila[IDX_TEST].strip() if IDX_TEST < len(fila) else ""

def extraer_test_key(fila):
    ruta = fila[IDX_RUTA].strip().lower() if IDX_RUTA < len(fila) else ""
    nombre = fila[IDX_TEST].strip().lower() if IDX_TEST < len(fila) else ""
    return (ruta, nombre)

commit_indices = [i for i, fila in enumerate(orig_rows) if coincide_target(extraer_hash_fila(fila))]

removed_count = 0
num_tests = 0
new_by_key = {}

def posicion_cronologica(rows_sin_target, fallback_pos):
    rama_idx_target = next((i for i, c in enumerate(rama_commits) if c == target_sha), None)
    if rama_idx_target is None:
        return fallback_pos
    for i, fila in enumerate(rows_sin_target):
        h = extraer_hash_fila(fila)
        r_idx = idx_en_rama(h) if h is not None else None
        if r_idx is not None and r_idx > rama_idx_target:
            return i
    return len(rows_sin_target)

if wipe_commit:
    set_obj = set(commit_indices)
    sin_objetivo = [r for i, r in enumerate(orig_rows) if i not in set_obj]
    removed_count = len(commit_indices)
    pos = posicion_cronologica(sin_objetivo, commit_indices[0] if commit_indices else len(sin_objetivo))
    estado = "REPLACED_COMMIT" if commit_indices else "INSERTED"
    resultado = sin_objetivo[:pos] + new_rows + sin_objetivo[pos:]
else:
    new_keys_order = []
    for r in new_rows:
        k = extraer_test_key(r)
        if k not in new_by_key:
            new_keys_order.append(k)
            new_by_key[k] = []
        new_by_key[k].append(r)
    num_tests = len(new_keys_order)

    if not commit_indices:
        estado = "INSERTED"
        pos = posicion_cronologica(orig_rows, len(orig_rows))
        resultado = orig_rows[:pos] + new_rows + orig_rows[pos:]
    else:
        indices_to_remove = [i for i in commit_indices if extraer_test_key(orig_rows[i]) in new_by_key]
        if len(indices_to_remove) == len(commit_indices):
            removed_count = len(indices_to_remove)
            set_rem = set(indices_to_remove)
            sin_obj = [r for i, r in enumerate(orig_rows) if i not in set_rem]
            pos = posicion_cronologica(sin_obj, commit_indices[0])
            resultado = sin_obj[:pos] + new_rows + sin_obj[pos:]
            estado = "REPLACED"
        else:
            current = list(orig_rows)
            for k in new_keys_order:
                cur_commit_idxs = [i for i, r in enumerate(current) if coincide_target(extraer_hash_fila(r))]
                cur_key_idxs = [i for i in cur_commit_idxs if extraer_test_key(current[i]) == k]
                if cur_key_idxs:
                    removed_count += len(cur_key_idxs)
                    ins_pos = cur_key_idxs[0]
                    rem_set = set(cur_key_idxs)
                    current = [r for i, r in enumerate(current) if i not in rem_set]
                    current = current[:ins_pos] + new_by_key[k] + current[ins_pos:]
                else:
                    ins_pos = cur_commit_idxs[-1] + 1
                    current = current[:ins_pos] + new_by_key[k] + current[ins_pos:]
            resultado = current
            estado = "MERGED"

if strict_mode:
    orig_otros = [r for r in orig_rows if not coincide_estricto(extraer_test_primario(r))]
    res_otros = [r for r in resultado if not coincide_estricto(extraer_test_primario(r))]
    if orig_otros != res_otros:
        print("INVARIANT_VIOLATION 0 0 0")
        sys.exit(0)
elif filtro_tests_activo:
    orig_otros = [r for r in orig_rows if extraer_test_key(r) not in new_by_key]
    res_otros = [r for r in resultado if extraer_test_key(r) not in new_by_key]
    if orig_otros != res_otros:
        print("INVARIANT_VIOLATION 0 0 0")
        sys.exit(0)

escribir_atomico(orig_path, resultado)
print(f"{estado} {removed_count} {len(new_rows)} {num_tests}")
PY
}
generar_csv_error_si_falta() {  # generar_csv_error_si_falta FULL_SHA SHORT_SHA FECHA_ISO LAST_LOG LAST_RC
  local c_full="$1"
  local c_short="$2"
  local fecha_iso="$3"
  local last_log="$4"
  local last_rc="$5"
  local strict_tests_arg=""
  local has_run_dp=0
  local arg
  # Filas por test: con el motor basta una, porque repetir el mismo error no agrega nada
  local filas="${REPS_COMMIT[$c_full]:-$EJECUCIONES}"
  (( MOTOR == 1 )) && filas=1

  for arg in "${EXTRA[@]}"; do
    [[ "$arg" == "--run-decision-pendiente" ]] && has_run_dp=1
  done

  if (( MODO_ESTRICTO == 1 )); then
    if [[ -n "$SOLO_TEST_ESTRICTO" ]]; then
      strict_tests_arg="$SOLO_TEST_ESTRICTO"
    else
      local IFS=,
      strict_tests_arg="${TESTS_OBJETIVO_RAW[*]}"
    fi
  fi

  python3 - "$SNAP" "$PLAN_JSON" "$DIRECTORIO_SRC" "$CSV_DEST_REL" "$CSV_DETECTADO" "$HISTORIA" \
    "$filas" "$c_full" "$c_short" "$fecha_iso" "$last_log" "$last_rc" \
    "$has_run_dp" "$strict_tests_arg" "$PY_OBJETIVO" "$SOLO_SIN_HISTORIA" <<'PY'
import ast, csv, json, os, re, sys

(
    snap_dir, plan_path, dir_src, csv_dest_rel, csv_detectado, historia,
    ejecuciones_s, c_full, c_short, fecha_iso, last_log, last_rc_s,
    has_run_dp_s, strict_raw, py_objetivo, solo_sin_historia
) = sys.argv[1:17]

ejecuciones = max(1, int(ejecuciones_s))
last_rc = int(last_rc_s)
has_run_dp = has_run_dp_s == "1"
historias = {h for h in re.split(r"[,\s]+", historia.strip().lower()) if h}
historia_low = historia.strip().lower() if len(historias) == 1 else ""
py_objetivo = py_objetivo.strip().replace("\\", "/").lstrip("/")
while py_objetivo.startswith("./"):
    py_objetivo = py_objetivo[2:]
strict_targets = [p.strip().lower().split("::")[-1] for p in strict_raw.split(",") if p.strip()]

# Archivo que usa conftest.py para unos marcadores
def csv_de(marcas):
    m = re.search(r"us(\d+)", ",".join(marcas), re.IGNORECASE)
    return os.path.join(dir_src, f"1-us-{int(m.group(1)):02d}.csv" if m else "otros.csv")

# Resolver ruta del CSV destino (priorizando siempre la ruta explícita de project-route);
# None = el de cada test según sus marcadores
if csv_dest_rel:
    csv_path = csv_dest_rel
elif csv_detectado:
    csv_path = os.path.join(dir_src, os.path.basename(csv_detectado))
elif historia_low:
    csv_path = csv_de([historia_low])
else:
    csv_path = None

campos = [
    "fecha_ejecucion", "modulo_archivo", "nombre_caso_prueba",
    "resultado_final", "mensaje_error",
    "duracion_ejecucion", "duracion_verificacion",
    "consultas_db", "consultas_lectura", "consultas_escritura",
    "tiempo_db_total_s", "tiempo_db_promedio_s", "consulta_mas_lenta_s",
    "consultas_duplicadas", "memoria_peak_mb", "memoria_final_mb",
    "marcadores", "ruta_completa", "git_version",
]

# Ver qué tests ya generaron filas en este commit: {(archivo, nombre)}
existentes = set()
filas_previas = {}
for ruta in [csv_path] if csv_path else [os.path.join(dir_src, a) for a in sorted(os.listdir(dir_src)) if a.endswith(".csv")]:
    if not os.path.isfile(ruta):
        continue
    with open(ruta, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        filas_previas[ruta] = list(csv.DictReader(f))
    for r in filas_previas[ruta]:
        nm = (r.get("nombre_caso_prueba") or "").strip().lower()
        if nm:
            existentes.add((ruta, nm))

if last_rc == 0 and existentes:
    sys.exit(0)

# Descubrir tests en $SNAP por AST
skip_dirs = {".git", "venv", ".venv", "env", "node_modules", "__pycache__", "site-packages", "staticfiles"}

def extraer_markers(decorators):
    marks = []
    for dec in decorators:
        node = dec.func if isinstance(dec, ast.Call) else dec
        partes = []
        cur = node
        while isinstance(cur, ast.Attribute):
            partes.append(cur.attr)
            cur = cur.value
        if isinstance(cur, ast.Name):
            partes.append(cur.id)
        partes.reverse()
        if len(partes) >= 2 and partes[-2] == "mark":
            mk = partes[-1]
            if mk not in marks:
                marks.append(mk)
    return marks

def extraer_pytestmark_modulo(tree):
    marks = []
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "pytestmark":
                    vals = stmt.value.elts if isinstance(stmt.value, (ast.List, ast.Tuple)) else [stmt.value]
                    for mk in extraer_markers(vals):
                        if mk not in marks:
                            marks.append(mk)
    return marks

todos_tests = []
for root, dirs, files in os.walk(snap_dir):
    dirs[:] = [d for d in sorted(dirs) if d not in skip_dirs]
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        full = os.path.join(root, fn)
        rel = os.path.relpath(full, snap_dir).replace(os.sep, "/")
        if py_objetivo and rel != py_objetivo:
            continue
        try:
            with open(full, "r", encoding="utf-8-sig", errors="replace") as f:
                tree = ast.parse(f.read(), filename=rel)
        except Exception:
            continue
        mod_marks = extraer_pytestmark_modulo(tree)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                marks = list(dict.fromkeys(mod_marks + extraer_markers(node.decorator_list)))
                todos_tests.append({
                    "name": node.name,
                    "modulo": os.path.basename(rel),
                    "nodeid": f"{rel}::{node.name}",
                    "marks": marks,
                    "marks_low": {m.lower() for m in marks},
                })
            elif isinstance(node, ast.ClassDef):
                c_marks = list(dict.fromkeys(mod_marks + extraer_markers(node.decorator_list)))
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.name.startswith("test_"):
                        marks = list(dict.fromkeys(c_marks + extraer_markers(sub.decorator_list)))
                        todos_tests.append({
                            "name": sub.name,
                            "modulo": os.path.basename(rel),
                            "nodeid": f"{rel}::{node.name}::{sub.name}",
                            "marks": marks,
                            "marks_low": {m.lower() for m in marks},
                        })

with open(plan_path, "r", encoding="utf-8") as f:
    plan = json.load(f)
groups = plan.get("selector_groups", [])

def match_groups(t):
    if historias and not historias & t["marks_low"]:
        return False
    if solo_sin_historia == "1" and any(re.fullmatch(r"us\d+", m) for m in t["marks_low"]):
        return False
    if not groups:
        return True
    for grp in groups:
        is_k = grp.get("is_k_pattern", False)
        for cand in grp.get("candidates", []):
            c = cand.strip().replace("\\", "/").lower()
            if c.startswith("./"):
                c = c[2:]
            if is_k:
                if c in t["name"].lower() or c in t["nodeid"].lower():
                    return True
            else:
                c_short = c.split("::")[-1].split("[")[0]
                if t["nodeid"].lower() == c or t["name"].lower() == c_short:
                    return True
    return False

esperados = [t for t in todos_tests if match_groups(t)]
if strict_targets:
    esperados = [t for t in esperados if t["name"].lower() in strict_targets]

for t in esperados:
    t["csv"] = csv_path or csv_de(t["marks"])
faltantes = [t for t in esperados if (t["csv"], t["name"].lower()) not in existentes]
if not faltantes:
    sys.exit(0)

# Extraer mensaje de error conciso del log de pytest
err_msg = f"PytestError: salida con código {last_rc} (sin colección/ejecución)"
err_de = {}   # módulo o test -> su propio error
if last_log and os.path.isfile(last_log):
    with open(last_log, "r", encoding="utf-8", errors="replace") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    exc_re = re.compile(
        r"^(?:[\w.]+Error|ImportError|ModuleNotFoundError|SyntaxError|IndentationError|ImproperlyConfigured)\s*:"
    )
    exc_hits = [ln for ln in lines if exc_re.match(ln)]
    if exc_hits:
        err_msg = exc_hits[-1]
    else:
        err_hits = [ln for ln in lines if ln.startswith("ERROR ") and "found no collectors" not in ln]
        if err_hits:
            err_msg = err_hits[-1]
        elif lines:
            err_msg = lines[-1]
        for ln in err_hits:
            err_de[ln.split()[1]] = ln
def mensaje(t):
    msg = err_de.get(t["nodeid"]) or err_de.get(t["nodeid"].split("::")[0], err_msg)
    return re.sub(r"\s+", " ", msg)[:240]

fecha_str = fecha_iso[:19].replace("T", " ")

nuevas = {}
for t in faltantes:
    es_dp = ("decision_pendiente" in t["marks_low"]) and (not has_run_dp)
    resultado = "SKIPPED" if es_dp else "ERROR"
    msg = "" if es_dp else mensaje(t)
    for _ in range(ejecuciones):
        nuevas.setdefault(t["csv"], []).append({
            "fecha_ejecucion": fecha_str,
            "modulo_archivo": t["modulo"],
            "nombre_caso_prueba": t["name"],
            "resultado_final": resultado,
            "mensaje_error": msg,
            "duracion_ejecucion": 0.0,
            "duracion_verificacion": 0.0,
            "consultas_db": 0,
            "consultas_lectura": 0,
            "consultas_escritura": 0,
            "tiempo_db_total_s": 0.0,
            "tiempo_db_promedio_s": 0.0,
            "consulta_mas_lenta_s": 0.0,
            "consultas_duplicadas": 0,
            "memoria_peak_mb": 0.0,
            "memoria_final_mb": 0.0,
            "marcadores": ", ".join(t["marks"]),
            "ruta_completa": t["nodeid"],
            "git_version": c_full,
        })

for ruta, filas in nuevas.items():
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, quoting=csv.QUOTE_ALL)
        w.writeheader()
        for r in filas_previas.get(ruta, ()):
            w.writerow({k: r.get(k, "") for k in campos})
        w.writerows(filas)

print(f">> [{c_short}] Registrado fallo previo a ejecución para {len(faltantes)} test(s): {mensaje(faltantes[-1])}")
PY
}

fusionar_commit_en_acumulados() {  # fusionar_commit_en_acumulados FULL_SHA SHORT_SHA WIPE_COMMIT
  local c_full="$1"
  local c_short="$2"
  local wipe_commit="$3"
  local -a generados=()
  local -a a_fusionar=()
  local -A destino=()   # CSV generado -> CSV de su historia (con varias historias)
  local f base_csv orig_csv res est prev_n new_n n_tests
  local strict_tests_arg=""

  if (( MODO_ESTRICTO == 1 )); then
    if [[ -n "$SOLO_TEST_ESTRICTO" ]]; then
      strict_tests_arg="$SOLO_TEST_ESTRICTO"
    else
      local IFS=,
      strict_tests_arg="${TESTS_OBJETIVO_RAW[*]}"
    fi
  fi

  shopt -s nullglob
  generados=("$DIRECTORIO_SRC/"*.csv)
  if [[ -n "$CSV_DEST_DIR" && "$CSV_DEST_DIR" != "$DIRECTORIO_SRC" ]]; then
    if [[ "$CSV_DEST_DIR" == "." ]]; then
      [[ -f "$CSV_DEST_REL" ]] && generados=("$CSV_DEST_REL" "${generados[@]}")
    else
      generados=("$CSV_DEST_DIR/"*.csv "${generados[@]}")
    fi
  fi
  shopt -u nullglob

  if (( ${#generados[@]} == 0 )); then
    echo "!! Aviso [$c_short]: pytest no generó ningún CSV; se conservan los datos previos." >&2
    return 0
  fi

  local rel_dest=""
  if [[ -n "$CSV_DEST_REL" ]]; then
    rel_dest="$CSV_DEST_REL"
    if [[ -f "$CSV_DEST_REL" ]]; then
      a_fusionar=("$CSV_DEST_REL")
    elif [[ -f "$DIRECTORIO_SRC/$CSV_BASE_NAME" ]]; then
      a_fusionar=("$DIRECTORIO_SRC/$CSV_BASE_NAME")
    elif (( ${#generados[@]} == 1 )); then
      a_fusionar=("${generados[0]}")
    else
      local -a por_hist=()
      [[ -n "$HISTORIA" ]] && mapfile -t por_hist < <(buscar_csv_en_dir "$DIRECTORIO_SRC" "$HISTORIA")
      if (( ${#por_hist[@]} == 1 )); then
        a_fusionar=("${por_hist[0]}")
      else
        echo "!! Aviso [$c_short]: pytest no generó '$CSV_DEST_REL' (generados: ${generados[*]##*/}). No se modificó el CSV original." >&2
        return 0
      fi
    fi
  elif [[ -n "$CSV_DETECTADO" ]]; then
    base_csv="$(basename "$CSV_DETECTADO")"
    rel_dest="$DIRECTORIO_SRC/$base_csv"
    if [[ -f "$DIRECTORIO_SRC/$base_csv" ]]; then
      a_fusionar=("$DIRECTORIO_SRC/$base_csv")
    else
      echo "!! Aviso [$c_short]: pytest no generó '$DIRECTORIO_SRC/$base_csv' (generados: ${generados[*]##*/}). No se modificó el CSV original." >&2
      return 0
    fi
  elif (( ${#HISTORIAS[@]} > 1 )); then
    # Un CSV por historia; el de una historia no pedida no se toca
    local h
    for h in "${HISTORIAS[@]}"; do
      f="$(buscar_csv_en_dir "$DIRECTORIO_SRC" "$h")"
      [[ -f "$f" ]] || { echo "!! Aviso [$c_short]: pytest no generó un CSV para '$h'; se conservan sus datos previos." >&2; continue; }
      a_fusionar+=("$f")
      destino["$f"]="$DIRECTORIO_SRC/${CSV_HISTORIA[$h]}"
    done
  elif [[ -n "$HISTORIA" ]]; then
    mapfile -t a_fusionar < <(buscar_csv_en_dir "$DIRECTORIO_SRC" "$HISTORIA")
    if (( ${#a_fusionar[@]} == 0 && ${#generados[@]} == 1 )); then
      a_fusionar=("${generados[0]}")
    elif (( ${#a_fusionar[@]} == 0 )); then
      echo "!! Aviso [$c_short]: se generaron múltiples CSV (${generados[*]##*/}) y ninguno coincide con '$HISTORIA'. Usa --csv." >&2
      return 0
    elif (( ${#a_fusionar[@]} > 1 )); then
      echo "!! Aviso [$c_short]: múltiples CSV generados coinciden con '$HISTORIA' (${a_fusionar[*]##*/}). Usa --csv." >&2
      return 0
    fi
    CSV_DETECTADO="$ACUM/$DIRECTORIO_SRC/$(basename "${a_fusionar[0]}")"
  else
    a_fusionar=("${generados[@]}")
  fi

  for f in "${a_fusionar[@]}"; do
    base_csv="$(basename "$f")"
    local target_rel="${rel_dest:-${destino[$f]:-$DIRECTORIO_SRC/$base_csv}}"
    orig_csv="$ACUM/$target_rel"
    mkdir -p "$(dirname "$orig_csv")" "$(dirname "$SALIDA/acumulados/$target_rel")"
    res="$(reemplazar_commit_en_csv "$RAMA_COMMITS_FILE" "$orig_csv" "$f" "$c_full" "$wipe_commit" "$FILTRO_TESTS_ACTIVO" "$strict_tests_arg" "$SALIDA/respaldo_original/$target_rel")"
    IFS=' ' read -r est prev_n new_n n_tests <<< "$res"   # --estricto deja IFS=, en la función
    case "$est" in
      MERGED)
        cp -a "$orig_csv" "$SALIDA/acumulados/$target_rel"
        CSV_MODIFICADOS["$target_rel"]=1
        ACTUALIZADOS_CSV=$((ACTUALIZADOS_CSV + 1))
        echo ">> [$c_short] $target_rel actualizado ($n_tests test(s)): reemplazadas $prev_n filas previas, escritas $new_n filas nuevas (demás tests del commit conservados)."
        ;;
      REPLACED)
        cp -a "$orig_csv" "$SALIDA/acumulados/$target_rel"
        CSV_MODIFICADOS["$target_rel"]=1
        ACTUALIZADOS_CSV=$((ACTUALIZADOS_CSV + 1))
        echo ">> [$c_short] $target_rel actualizado ($n_tests test(s)): reemplazadas $prev_n filas previas por $new_n filas nuevas."
        ;;
      REPLACED_COMMIT)
        cp -a "$orig_csv" "$SALIDA/acumulados/$target_rel"
        CSV_MODIFICADOS["$target_rel"]=1
        ACTUALIZADOS_CSV=$((ACTUALIZADOS_CSV + 1))
        echo ">> [$c_short] $target_rel actualizado (commit completo): reemplazadas $prev_n filas previas por $new_n filas nuevas."
        ;;
      INSERTED)
        cp -a "$orig_csv" "$SALIDA/acumulados/$target_rel"
        CSV_MODIFICADOS["$target_rel"]=1
        ACTUALIZADOS_CSV=$((ACTUALIZADOS_CSV + 1))
        echo ">> [$c_short] $target_rel actualizado: commit insertado en orden cronológico ($new_n filas nuevas)."
        ;;
      CREATED)
        cp -a "$orig_csv" "$SALIDA/acumulados/$target_rel"
        CSV_MODIFICADOS["$target_rel"]=1
        ACTUALIZADOS_CSV=$((ACTUALIZADOS_CSV + 1))
        echo ">> [$c_short] $target_rel creado con $new_n filas nuevas."
        ;;
      EMPTY_NEW)
        echo "!! Aviso [$c_short]: $target_rel no produjo filas nuevas; se conservan los resultados previos." >&2
        ;;
      ERROR_SCHEMA)
        echo "!! ERROR [$c_short]: el CSV generado no cumple el esquema exacto de 19 columnas de conftest.py; se abortó la escritura." >&2
        ;;
      ERROR_ORIG_SCHEMA)
        echo "!! ERROR [$c_short]: $target_rel tiene un esquema obsoleto incompatible con conftest.py; ejecuta con --reemplazar sin filtro --test para regenerarlo." >&2
        ;;
      INVARIANT_VIOLATION)
        echo "!! ERROR CRÍTICO [$c_short]: la fusión habría modificado filas de otros tests en $target_rel; escritura cancelada." >&2
        ;;
    esac
  done
}

# --------------------------------- --listar ----------------------------------
if (( LISTAR == 1 )); then
  descubrir
  echo "Rutas FIJAS que se restaurarán en cada versión (fuente: árbol actual):"
  for p in "${FIJOS_TODOS[@]}"; do
    [[ -e "$p" ]] && echo "  [ok] $p" || echo "  [NO EXISTE] $p"
  done
  echo "Rutas ACUMULATIVAS dinámicas: se preservarán todos los .csv en $DIRECTORIO_SRC/"
  exit 0
fi

# --------------------------------- Entorno -----------------------------------
VENV_REL=""
if [[ -z "$VENV" ]]; then
  for cand in "$REPO/.venv" "$REPO/venv"; do
    if [[ -f "$cand/bin/activate" ]]; then
      VENV="$cand"
      break
    fi
  done
elif [[ "$VENV" != /* && -f "$REPO/$VENV/bin/activate" ]]; then
  VENV="$REPO/$VENV"
fi

if [[ -n "$VENV" ]]; then
  VENV="${VENV%/}"
  [[ -f "$VENV/bin/activate" ]] || { echo "No existe $VENV/bin/activate" >&2; exit 1; }
  case "$VENV/" in
    "$REPO"/*) VENV_REL="${VENV#"$REPO"/}" ;;
  esac
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  hash -r
  echo ">> Entorno virtual activado: $VENV"
fi
export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED=0   # mismo orden de sets y hashes en todas las repeticiones
# awk suma y escribe los tiempos con punto decimal (LC_ALL taparía a LC_NUMERIC)
[[ -n "${LC_ALL:-}" ]] && { export LANG="$LC_ALL"; unset LC_ALL; }
export LC_NUMERIC=C
"${PYTEST_BASE[@]}" --version >/dev/null 2>&1 || {
  echo "pytest no está disponible con '${PYTEST_BASE[*]}'. Instálalo (pytest, pytest-django) o define VENV." >&2
  exit 1
}

mkdir -p "$SALIDA/logs"
CSV="$SALIDA/resultados.csv"
SNAP="$(mktemp -d)"
ACUM="$(mktemp -d)"
PARCIAL="$(mktemp -d)"   # CSV de cada commit entre una repetición y la siguiente
PLAN_JSON="$SNAP/.test_plan.json"

WORKTREE_ROOT=""
WORKTREE=""
CURRENT_WT_SHA=""
STARTED=0; EJECUTADOS=0
ACTUALIZADOS_CSV=0
REEMPLAZO_TOTAL=0
CORRIDA_COMPLETA=0
INTERRUMPIDO=0
CHECKOUTS_FALLIDOS=0
declare -A CSV_MODIFICADOS=()

cleanup() {
  # Blindar la limpieza frente a un segundo SIGINT/SIGTERM
  trap '' INT TERM
  cd "$REPO" 2>/dev/null || true

  if [[ -n "${WORKTREE:-}" ]]; then
    echo
    echo ">> Limpiando worktree temporal..."
    git -C "$REPO" worktree remove --force "$WORKTREE" >/dev/null 2>&1 || true
  fi
  if [[ -n "${WORKTREE_ROOT:-}" && -d "$WORKTREE_ROOT" ]]; then
    rm -rf -- "$WORKTREE_ROOT"
  fi

  if (( STARTED == 1 )); then
    git -C "$REPO" worktree prune >/dev/null 2>&1 || true

    local instalar_desde_acum=0
    if (( INSTALAR_CSV == 1 && ACTUALIZADOS_CSV > 0 )); then
      if (( REEMPLAZO_TOTAL == 0 )) || (( CORRIDA_COMPLETA == 1 && INTERRUMPIDO == 0 && CHECKOUTS_FALLIDOS == 0 )); then
        instalar_desde_acum=1
      fi
    fi

    local rel_csv csv_file
    if (( instalar_desde_acum == 1 )); then
      for rel_csv in "${!CSV_MODIFICADOS[@]}"; do
        csv_file="$ACUM/$rel_csv"
        if [[ -f "$csv_file" ]]; then
          mkdir -p "$(dirname "$REPO/$rel_csv")" && cp -a "$csv_file" "$REPO/$rel_csv" \
            && echo ">> CSV actualizado instalado en $rel_csv (original respaldado en $SALIDA/respaldo_original)"
        fi
      done
    else
      if (( REEMPLAZO_TOTAL == 1 && ACTUALIZADOS_CSV > 0 )); then
        echo "!! Aviso: el reemplazo total no se completó (interrumpido=$INTERRUMPIDO, commits_omitidos=$CHECKOUTS_FALLIDOS); se conservó intacto el CSV original." >&2
        echo "!! Los resultados parciales quedaron guardados en: $SALIDA/acumulados/" >&2
      else
        echo ">> No se modificó ningún CSV."
      fi
    fi
  fi
  rm -rf "$SNAP" "$ACUM" "$PARCIAL"
}
trap cleanup EXIT
trap 'INTERRUMPIDO=1; exit 130' INT TERM

# ------------------------------- Preparación ---------------------------------
# 1) Lo acumulativo SIEMPRE se toma de tu árbol actual sin modificar el repo
mkdir -p "$ACUM/$DIRECTORIO_SRC"
cp -a "$DIRECTORIO_SRC/"*.csv "$ACUM/$DIRECTORIO_SRC/" 2>/dev/null || true
if [[ -n "$CSV_DEST_REL" && -f "$CSV_DEST_REL" ]]; then
  mkdir -p "$(dirname "$ACUM/$CSV_DEST_REL")"
  cp -a "$CSV_DEST_REL" "$ACUM/$CSV_DEST_REL"
fi

# 2) Rutas fijas desde el árbol actual o desde el worktree temporal de $RAMA
if [[ "$FUENTE" == "worktree" ]]; then
  tomar_snapshot "$REPO"
else
  crear_worktree "$RAMA"
  tomar_snapshot "$WORKTREE"
fi

# 4) Respaldo de los originales
mkdir -p "$SALIDA/respaldo_original"
cp -a "$SNAP/." "$SALIDA/respaldo_original/" 2>/dev/null
cp -a "$ACUM/." "$SALIDA/respaldo_original/" 2>/dev/null

# otros.csv solo recibe los tests sin historia (conftest.py): si no se pidió nada más, se
# dejan fuera los que tienen una, en vez de medir el proyecto entero para descartarlos
SOLO_SIN_HISTORIA=0
if [[ "$CSV_BASE_NAME" == otros.csv && -z "$HISTORIA$PY_OBJETIVO" ]] && (( ${#TESTS_OBJETIVO_RAW[@]} == 0 )); then
  SOLO_SIN_HISTORIA=1
  marcadores="$(grep -rhoE --include='*.py' 'mark\.us[0-9]+' "$SNAP" | sort -u | sed 's/^mark\./ and not /' | tr -d '\n')"
  [[ -n "$marcadores" ]] && EXTRA+=("-m" "${marcadores# and }")
fi

# 5) Resolver selectores --test/--py sobre el snapshot y construir comando pytest
if (( ${#TESTS_OBJETIVO_RAW[@]} > 0 )); then
  resolver_selectores_tests "$SNAP" "$PLAN_JSON" "$HISTORIA" "$PY_OBJETIVO" "${TESTS_OBJETIVO_RAW[@]}" \
    || { echo "ERROR: no se pudo resolver el plan de tests." >&2; exit 1; }
else
  resolver_selectores_tests "$SNAP" "$PLAN_JSON" "$HISTORIA" "$PY_OBJETIVO" \
    || { echo "ERROR: no se pudo resolver el plan de tests." >&2; exit 1; }
fi

mapfile -d '' -t PYTEST_TARGETS < <(python3 -c 'import json,sys; [sys.stdout.write(x+"\0") for x in json.load(open(sys.argv[1]))["pytest_targets"]]' "$PLAN_JSON")
K_FROM_TESTS="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["k_expr"])' "$PLAN_JSON")"
mapfile -t TEST_NOTICES < <(python3 -c 'import json,sys; [print(x) for x in json.load(open(sys.argv[1]))["notices"]]' "$PLAN_JSON")
for aviso in "${TEST_NOTICES[@]}"; do
  [[ -n "$aviso" ]] && echo ">> Aviso: $aviso"
done

# Combinar -k de --test con un posible -k pasado tras '--' sin que uno pise al otro
EXTRA_CLEAN=()
USER_K=""
idx_e=0
while (( idx_e < ${#EXTRA[@]} )); do
  arg="${EXTRA[$idx_e]}"
  if [[ "$arg" == "-k" && $((idx_e + 1)) -lt ${#EXTRA[@]} ]]; then
    USER_K="${EXTRA[$((idx_e + 1))]}"
    idx_e=$((idx_e + 2))
  elif [[ "$arg" == -k=* ]]; then
    USER_K="${arg#-k=}"
    idx_e=$((idx_e + 1))
  else
    EXTRA_CLEAN+=("$arg")
    idx_e=$((idx_e + 1))
  fi
done

FINAL_K=""
if [[ -n "$K_FROM_TESTS" && -n "$USER_K" ]]; then
  FINAL_K="($K_FROM_TESTS) and ($USER_K)"
elif [[ -n "$K_FROM_TESTS" ]]; then
  FINAL_K="$K_FROM_TESTS"
elif [[ -n "$USER_K" ]]; then
  FINAL_K="$USER_K"
fi

FILTRO_TESTS_ACTIVO=0
if (( ${#TESTS_OBJETIVO_RAW[@]} > 0 )) || [[ -n "$FINAL_K" ]]; then
  FILTRO_TESTS_ACTIVO=1
fi

CMD_PYTEST=("${PYTEST_BASE[@]}" "${PYTEST_ARGS[@]}")
(( ${#EXTRA_CLEAN[@]} > 0 )) && CMD_PYTEST+=("${EXTRA_CLEAN[@]}")
[[ -n "$FINAL_K" ]] && CMD_PYTEST+=("-k" "$FINAL_K")
CMD_BASE=()
(( TIMEOUT > 0 )) && CMD_BASE+=(timeout "$TIMEOUT")
CMD_BASE+=("${CMD_PYTEST[@]}")
CMD=("${CMD_BASE[@]}")
(( ${#PYTEST_TARGETS[@]} > 0 )) && CMD+=("${PYTEST_TARGETS[@]}")

# Tests concretos (nodeids) que el comando selecciona en un commit, uno por línea.
# Se calcula una vez por commit con --collect-only, sobre los archivos fijos ya
# restaurados; si la colección falla queda vacío y se usa la sesión única.
# Con BD_PLANTILLA=1, la misma colección crea la plantilla de BD del commit.
UNIDADES_DIR="$PARCIAL/.unidades"
listar_unidades() {  # listar_unidades FULL_SHA
  local destino="$UNIDADES_DIR/$1"
  [[ -f "$destino" ]] && return 0
  mkdir -p "$UNIDADES_DIR"
  QA_BD_MODO="$( (( BD_PLANTILLA == 1 )) && echo plantilla )" QA_BD_PLANTILLA="$(plantilla_bd "$1")" \
    "${CMD[@]}" --collect-only 2>"$UNIDADES_DIR/$1.err" \
    | awk 'NF == 0 { exit } /^[^[:space:]]+\.py::/ { print }' > "$destino"
  grep -h '^qa_bd:' "$UNIDADES_DIR/$1.err" >&2
}

plantilla_bd() {  # plantilla_bd FULL_SHA -> nombre de la BD plantilla del commit
  echo "test_qa_tpl_${1:0:12}"
}

borrar_plantilla_bd() {  # borrar_plantilla_bd FULL_SHA
  (( BD_PLANTILLA == 1 )) || return 0
  python3 "$DIR_RUNNER_QA/qa_bd.py" borrar "$(plantilla_bd "$1")" >/dev/null 2>&1 || true
}

# Agrega a los CSV del commit (en $DIRECTORIO_SRC del worktree) una fila por test
# copiada del commit anterior: mínimo de cada métrica de tiempo y mediana de las
# demás sobre sus repeticiones PASSED, como las agrega la herramienta QA. Solo para
# tests que pasaron al menos una vez en este commit. Con SOLO_NODEIDS=<archivo>,
# solo para los tests (nodeids, uno por línea) de ese archivo.
agregar_muestra_previa() {  # [SOLO_NODEIDS=archivo] agregar_muestra_previa FULL_SHA_PREVIO CSV...
  python3 - "$ACUM" "${SOLO_NODEIDS:-}" "$@" <<'PY'
import csv, os, re, statistics, sys

acum, solo, previo = sys.argv[1], sys.argv[2], sys.argv[3].strip().lower()
destinos = list(dict.fromkeys(os.path.realpath(p) for p in sys.argv[4:] if os.path.isfile(p)))
permitidos = None
if solo:
    with open(solo, encoding="utf-8") as f:
        permitidos = {l.strip().lower() for l in f if l.strip()}
TEXTO = {"fecha_ejecucion", "modulo_archivo", "nombre_caso_prueba", "resultado_final",
         "mensaje_error", "marcadores", "ruta_completa", "git_version", "qa_observacion"}
es_tiempo = lambda c: re.search(r"^(?:duracion|tiempo)_|_s$", c, re.I) is not None

def leer(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

clave = lambda r: (r.get("ruta_completa", "").strip().lower(), r.get("nombre_caso_prueba", "").strip().lower())

fuentes = set()
for raiz, _, archivos in os.walk(acum):
    fuentes.update(os.path.realpath(os.path.join(raiz, a)) for a in archivos if a.endswith(".csv"))
previas = {}
for path in sorted(fuentes):
    for r in leer(path):
        v = r.get("git_version", "").strip().lower()
        if len(v) >= 6 and (previo.startswith(v) or v.startswith(previo)) \
                and r.get("resultado_final", "").strip().upper() == "PASSED":
            previas.setdefault(clave(r), []).append(r)

def numero(v):
    try:
        return float(v)
    except ValueError:
        return None

def texto(x):
    return ("%.6f" % x).rstrip("0").rstrip(".")

copiadas = sin_previa = 0
for path in destinos:
    with open(path, encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        campos, filas = lector.fieldnames, list(lector)
    nuevas = []
    for k in dict.fromkeys(clave(r) for r in filas):
        if permitidos is not None and k[0] not in permitidos:
            continue
        propias = [r for r in filas if clave(r) == k]
        if not any(r.get("resultado_final", "").strip().upper() == "PASSED" for r in propias):
            continue
        reps = previas.get(k)
        if not reps:
            sin_previa += 1
            continue
        fila = dict(propias[0])
        for c in campos:
            if c in TEXTO:
                continue
            medidas = [(numero(r.get(c, "")), r.get(c, "").strip()) for r in reps]
            medidas = [(x, t) for x, t in medidas if t and x is not None]
            if not medidas:
                fila[c] = ""
            elif es_tiempo(c):
                fila[c] = min(medidas)[1]
            else:
                xs = sorted(x for x, _ in medidas)
                fila[c] = texto(statistics.median(xs))
        fila["resultado_final"] = "PASSED"
        motivo = "el código del que depende no cambió" if permitidos is not None else "código sin cambios"
        fila["mensaje_error"] = (f"Muestra copiada de {previo[:7]}: {motivo} "
                                 "(mínimo de tiempos y mediana del resto)")
        fila["fecha_ejecucion"] = min(r.get("fecha_ejecucion", "") for r in propias)
        nuevas.append(fila)
    if nuevas:
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=campos, quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(nuevas + filas)
        copiadas += len(nuevas)
print(copiadas, sin_previa)
PY
}

# 6) Obtener historial de la rama y resolver CSV(s) + commits a ejecutar
REVARGS=(--reverse)
(( SOLO_PRIMER_PADRE == 1 )) && REVARGS+=(--first-parent)
mapfile -t RAMA_COMMITS < <(git rev-list "${REVARGS[@]}" "$RAMA")
TOTAL_RAMA=${#RAMA_COMMITS[@]}
RAMA_COMMITS_FILE="$SNAP/.rama_commits.txt"
printf '%s\n' "${RAMA_COMMITS[@]}" > "$RAMA_COMMITS_FILE"

CSV_DETECTADO=""
CSVS_OBJETIVO=()
declare -A CSV_HISTORIA=()   # con varias historias: nombre del CSV de cada una
if [[ -n "$CSV_DEST_REL" ]]; then
  CSV_DETECTADO="$ACUM/$CSV_DEST_REL"
  [[ -f "$CSV_DETECTADO" ]] && CSVS_OBJETIVO+=("$CSV_DETECTADO")
elif (( ${#HISTORIAS[@]} > 1 )); then
  for h in "${HISTORIAS[@]}"; do
    f_csv="$(buscar_csv_en_dir "$ACUM/$DIRECTORIO_SRC" "$h")"
    if [[ "$f_csv" == *$'\n'* ]]; then
      echo "ERROR: se encontraron múltiples CSV que coinciden con '$h':" >&2
      printf '%s\n' "$f_csv" >&2
      exit 1
    elif [[ -n "$f_csv" ]]; then
      CSVS_OBJETIVO+=("$f_csv")
      CSV_HISTORIA["$h"]="${f_csv##*/}"
    elif [[ "$h" =~ ^[Uu][Ss]0*([0-9]+)$ ]]; then
      CSV_HISTORIA["$h"]="$(printf '1-us-%02d.csv' "${BASH_REMATCH[1]}")"   # el nombre que usa conftest.py
    else
      echo "ERROR: '$h' no tiene un CSV en $DIRECTORIO_SRC; mídela sola y con --csv." >&2
      exit 1
    fi
  done
elif [[ -n "$HISTORIA" ]]; then
  mapfile -t CSVS_OBJETIVO < <(buscar_csv_en_dir "$ACUM/$DIRECTORIO_SRC" "$HISTORIA")
  if (( ${#CSVS_OBJETIVO[@]} > 1 )); then
    echo "ERROR: se encontraron múltiples CSV que coinciden con '$HISTORIA':" >&2
    printf '   %s\n' "${CSVS_OBJETIVO[@]##*/}" >&2
    echo "Indica el archivo exacto con --csv <nombre.csv>." >&2
    exit 1
  elif (( ${#CSVS_OBJETIVO[@]} == 1 )); then
    CSV_DETECTADO="${CSVS_OBJETIVO[0]}"
  fi
else
  shopt -s nullglob
  CSVS_OBJETIVO=("$ACUM/$DIRECTORIO_SRC/"*.csv)
  shopt -u nullglob
  if (( ${#CSVS_OBJETIVO[@]} == 1 )); then
    CSV_DETECTADO="${CSVS_OBJETIVO[0]}"
  fi
fi

# WIPE_COMMIT=1 solo si el usuario pide --reemplazar explícitamente sobre --commit sin filtrar tests
WIPE_COMMIT=0
REEMPLAZO_TOTAL=0
COMMITS=()
RESUMEN_ALCANCE=""

if (( ${#COMMITS_OBJETIVO_RAW[@]} > 0 )); then
  # Selección explícita de commits y/o rangos
  (( REEMPLAZAR == 1 && FILTRO_TESTS_ACTIVO == 0 )) && WIPE_COMMIT=1

  declare -A EN_RAMA=()
  for c in "${RAMA_COMMITS[@]}"; do EN_RAMA["$c"]=1; done

  declare -A VISTO_OBJ=()
  for raw in "${COMMITS_OBJETIVO_RAW[@]}"; do
    IFS=',' read -ra partes <<< "$raw"
    for ref in "${partes[@]}"; do
      ref="${ref#"${ref%%[![:space:]]*}"}"
      ref="${ref%"${ref##*[![:space:]]}"}"
      [[ -z "$ref" ]] && continue
      if [[ "$ref" == *..* ]]; then
        mapfile -t rango_shas < <(git rev-list "${REVARGS[@]}" "$ref" 2>/dev/null) || {
          echo "ERROR: el rango de commits '$ref' no es válido." >&2
          exit 1
        }
        if (( ${#rango_shas[@]} == 0 )); then
          echo "ERROR: el rango de commits '$ref' no devolvió ningún commit (verifica el orden antiguo..nuevo)." >&2
          exit 1
        fi
        for sha in "${rango_shas[@]}"; do
          if [[ -z "${VISTO_OBJ[$sha]:-}" ]]; then
            VISTO_OBJ["$sha"]=1
            COMMITS+=("$sha")
          fi
        done
      else
        sha="$(git rev-parse --verify -q "${ref}^{commit}" || true)"
        if [[ -z "$sha" ]]; then
          echo "ERROR: el commit '$ref' no existe en el repositorio." >&2
          exit 1
        fi
        if [[ -z "${VISTO_OBJ[$sha]:-}" ]]; then
          VISTO_OBJ["$sha"]=1
          COMMITS+=("$sha")
          if [[ -z "${EN_RAMA[$sha]:-}" ]]; then
            echo ">> Aviso: el commit $(git rev-parse --short "$sha") no está en la línea principal de '$RAMA' (se ejecutará igualmente)."
          fi
        fi
      fi
    done
  done

  if (( ${#COMMITS[@]} == 0 )); then
    echo "ERROR: no se especificó ningún commit válido en --commit." >&2
    exit 1
  fi
  RESUMEN_ALCANCE="commits seleccionados"

elif (( REEMPLAZAR == 1 )); then
  COMMITS=("${RAMA_COMMITS[@]}")
  if (( FILTRO_TESTS_ACTIVO == 0 )); then
    # Reconstrucción total desde cero: solo se instalará en docs/tests/ si la corrida termina completa
    REEMPLAZO_TOTAL=1
    if (( ${#CSVS_OBJETIVO[@]} > 0 )); then
      for f_csv in "${CSVS_OBJETIVO[@]}"; do
        rel_del="${f_csv#"$ACUM"/}"
        rm -f "$ACUM/$rel_del" "$SNAP/$rel_del"
      done
    fi
    RESUMEN_ALCANCE="reemplazo total de la rama"
  else
    RESUMEN_ALCANCE="reemplazo de tests seleccionados en toda la rama"
  fi

else
  # Modo incremental: detectar commits faltantes (para los tests elegidos o en general)
  if (( ${#CSVS_OBJETIVO[@]} == 0 || ${#CSVS_OBJETIVO[@]} < ${#HISTORIAS[@]} )); then
    COMMITS=("${RAMA_COMMITS[@]}")
    RESUMEN_ALCANCE="sin CSV previo (rama completa)"
  elif (( ${#HISTORIAS[@]} > 1 )); then
    # Los commits que le falten a cualquiera de las historias
    declare -A FALTA=()
    for f_csv in "${CSVS_OBJETIVO[@]}"; do
      mapfile -t FALTANTES_OUT < <(obtener_commits_faltantes "$RAMA_COMMITS_FILE" "$PLAN_JSON" "$f_csv")
      [[ "${FALTANTES_OUT[0]:-}" == OK ]] || { echo "ERROR: ${f_csv##*/} no se puede actualizar (${FALTANTES_OUT[0]:-ERROR}); regenéralo con --reemplazar." >&2; exit 1; }
      for c in "${FALTANTES_OUT[@]:1}"; do FALTA["$c"]=1; done
    done
    for c in "${RAMA_COMMITS[@]}"; do [[ -n "${FALTA[$c]:-}" ]] && COMMITS+=("$c"); done
    RESUMEN_ALCANCE="incremental (solo faltantes)"
  else
    mapfile -t FALTANTES_OUT < <(
      obtener_commits_faltantes "$RAMA_COMMITS_FILE" "$PLAN_JSON" "${CSVS_OBJETIVO[@]}"
    )
    estado_falt="${FALTANTES_OUT[0]:-ERROR}"
    case "$estado_falt" in
      OK)
        COMMITS=("${FALTANTES_OUT[@]:1}")
        RESUMEN_ALCANCE="incremental (solo faltantes)"
        ;;
      CONFLICT)
        echo "ERROR: hay múltiples CSV en $DIRECTORIO_SRC en distintos estados y no se indicó --us, --csv ni --test:" >&2
        printf '%s\n' "${FALTANTES_OUT[@]:1}" >&2
        echo "Indica --us <historia>, --csv <archivo.csv>, --test <test> o usa --reemplazar." >&2
        exit 1
        ;;
      *)
        echo "ERROR: el CSV no cumple el esquema de conftest.py: 19 columnas + qa_observacion opcional ($estado_falt)." >&2
        echo "Regenéralo desde cero ejecutando con --reemplazar (sin filtro --test)." >&2
        exit 1
        ;;
    esac
  fi
fi

TOTAL=${#COMMITS[@]}

echo ">> Repo: $REPO"
echo ">> Rama: $RAMA | Alcance: $RESUMEN_ALCANCE | Commits a ejecutar: $TOTAL (total rama: $TOTAL_RAMA) | Ejecuciones/commit: $EJECUCIONES"
[[ -n "$HISTORIA" ]] && echo ">> Historia (Marker): $HISTORIA"
[[ -n "$PY_OBJETIVO" ]] && echo ">> Archivo .py objetivo: $PY_OBJETIVO"
if (( ${#PYTEST_TARGETS[@]} > 0 )); then
  echo ">> Tests objetivo: ${PYTEST_TARGETS[*]}"
fi
[[ -n "$FINAL_K" ]] && echo ">> Filtro -k: $FINAL_K"
(( TEST_POR_PROCESO == 1 )) && echo ">> Aislamiento: un proceso pytest por test (TEST_POR_PROCESO=0 para desactivarlo)"
(( BD_PLANTILLA == 1 )) && echo ">> BD de prueba: plantilla migrada una vez por commit y clonada en cada proceso (BD_PLANTILLA=0 para desactivarlo)"
if (( MOTOR == 1 )); then
  echo ">> Motor: un pytest por commit, $(awk -F, '{print NF}' <<< "${QA_CPUS:-0}") test(s) a la vez y hasta $EJECUCIONES ejecuciones por test (MOTOR=0 para desactivarlo)"
fi
(( SERVIDOR_FORK == 1 && MOTOR == 0 )) && echo ">> Servidor de fork: pytest arranca una vez por commit y repetición y cada test corre en un proceso hijo (SERVIDOR_FORK=0 para desactivarlo)"
(( PYC_COMPARTIDO == 1 )) && echo ">> Bytecode (.pyc) compartido entre procesos de la corrida (PYC_COMPARTIDO=0 para desactivarlo)"
if [[ -n "$CSV_DEST_REL" ]]; then
  echo ">> CSV objetivo: $CSV_DEST_REL"
elif [[ -n "$CSV_DETECTADO" ]]; then
  echo ">> CSV objetivo: $DIRECTORIO_SRC/$(basename "$CSV_DETECTADO")"
fi
if (( ${#COMMITS_OBJETIVO_RAW[@]} > 0 )); then
  shorts_sel=()
  for c in "${COMMITS[@]}"; do shorts_sel+=("$(git rev-parse --short "$c")"); done
  echo ">> Commits elegidos: ${shorts_sel[*]}"
fi
echo ">> Rutas fijas: ${#FIJOS_OK[@]}"
echo ">> Resultados en: $SALIDA"
echo

if (( TOTAL == 0 )); then
  echo ">> No hay commits pendientes para el alcance seleccionado. El CSV ya está actualizado."
  exit 0
fi

echo "indice,commit,fecha,autor,asunto,ejecucion,exit_code,passed,failed,errors,skipped,tiempo_pytest_s,tiempo_total_s" > "$CSV"

if [[ -z "$WORKTREE" ]]; then
  crear_worktree "${COMMITS[0]}"
fi
cd "$WORKTREE" || { echo "ERROR: no se pudo acceder al worktree temporal: $WORKTREE" >&2; exit 1; }

# ------------------------------ Bytecode compartido ----------------------------
# Python valida cada .pyc por la fecha y el tamaño del .py. Un checkout puede dejar
# un .py distinto con la misma fecha (mismo segundo) y el mismo tamaño, así que al
# cambiar de commit se borran los .pyc de todos los .py que cambiaron.
# Además, todo .pyc se genera ANTES de ejecutar tests: si un módulo se importara
# por primera vez dentro de la fase medida, escribir su .pyc sumaría ~0,25 MB a
# la memoria que mide tracemalloc. Por eso se precompilan la biblioteca estándar,
# el entorno virtual y el worktree al empezar, y los .py cambiados en cada checkout.
PYC_DIR=""
PYC_SHA=""
PYC_PENDIENTES=()
precompilar_pyc() {  # precompilar_pyc RUTA... (directorios o archivos .py)
  python3 - "$@" <<'PY' >/dev/null 2>&1
import compileall, os, py_compile, sys
modo = py_compile.PycInvalidationMode.TIMESTAMP  # el mismo que usa import
for ruta in sys.argv[1:]:
    if os.path.isdir(ruta):
        compileall.compile_dir(ruta, quiet=2, workers=1, invalidation_mode=modo)
    elif os.path.isfile(ruta):
        compileall.compile_file(ruta, quiet=2, invalidation_mode=modo)
PY
}
if (( PYC_COMPARTIDO == 1 )); then
  PYC_DIR="$WORKTREE_ROOT/pycache"
  mkdir -p "$PYC_DIR"
  unset PYTHONDONTWRITEBYTECODE
  export PYTHONPYCACHEPREFIX="$PYC_DIR"
  PYC_SHA="$CURRENT_WT_SHA"
  t_pyc=$(date +%s)
  mapfile -t rutas_pyc < <(python3 -c 'import os, sys; [print(p) for p in sys.path if p and os.path.isdir(p)]')
  precompilar_pyc "${rutas_pyc[@]}" "$WORKTREE"
  echo ">> Bytecode precompilado en $(( $(date +%s) - t_pyc ))s"
fi
invalidar_pyc() {  # invalidar_pyc FULL_SHA_NUEVO  (antes de restaurar los fijos)
  (( PYC_COMPARTIDO == 1 )) || return 0
  local nuevo="$1" f
  PYC_PENDIENTES=()
  if [[ -n "$PYC_SHA" && "$PYC_SHA" != "$nuevo" ]]; then
    while IFS= read -r -d '' f; do
      [[ "$f" == *.py ]] || continue
      rm -f -- "$PYC_DIR$WORKTREE/${f%.py}".*.pyc
      PYC_PENDIENTES+=("$WORKTREE/$f")
    done < <(git -C "$REPO" diff --no-renames --name-only -z "$PYC_SHA" "$nuevo")
  fi
  PYC_SHA="$nuevo"
}
recompilar_pyc() {  # (después de restaurar los fijos)
  (( PYC_COMPARTIDO == 1 && ${#PYC_PENDIENTES[@]} > 0 )) || return 0
  precompilar_pyc "${PYC_PENDIENTES[@]}"
  PYC_PENDIENTES=()
}

# ------------------------- Commits sin cambios de código -----------------------
# Un commit cuyo código es igual al del commit anterior de la rama se ejecuta
# REPS_REDUCIDAS veces y recibe una fila copiada del anterior (agregar_muestra_previa).
# Se exige que el anterior tenga datos: se ejecuta en esta corrida o ya está en el CSV.
declare -A REPS_COMMIT=() PREVIO_COMMIT=() EN_CORRIDA=() FINALIZADO=()
declare -A ULT_LOG=() ULT_RC=() FECHA_COMMIT=() SHORT_COMMIT=()
# Reducción por test: POR_TEST[c]=1 si el commit decide qué tests reducir al
# terminar su repetición REPS_REDUCIDAS; CAPTURAR[c]=1 si registra dependencias.
declare -A POR_TEST=() CAPTURAR=()
PENDIENTES=()
REPS_REDUCIDAS=$(( EJECUCIONES / 2 ))
(( REPS_REDUCIDAS < 1 )) && REPS_REDUCIDAS=1
(( MOTOR == 1 )) && REPS_REDUCIDAS=2   # REPS_MINIMAS de qa_motor.py
REP_DEPS=2   # repetición que registra dependencias (la 1.ª mide memoria)
(( REDUCIR_POR_TEST == 1 && REPS_REDUCIDAS < REP_DEPS )) && REDUCIR_POR_TEST=0
for c in "${COMMITS[@]}"; do REPS_COMMIT["$c"]=$EJECUCIONES; EN_CORRIDA["$c"]=1; done
declare -A IDX_RAMA=()
for k in "${!RAMA_COMMITS[@]}"; do IDX_RAMA["${RAMA_COMMITS[$k]}"]=$k; done
N_REDUCIDOS=0
N_POR_TEST=0
CAMBIOS_DIR="$PARCIAL/.cambios"
DEPS_DIR="$PARCIAL/.deps"
mkdir -p "$CAMBIOS_DIR" "$DEPS_DIR"
if (( (REDUCIR_SIN_CAMBIOS == 1 || REDUCIR_POR_TEST == 1) && REPS_REDUCIDAS < EJECUCIONES )); then
  declare -A EN_ACUM=()
  while IFS= read -r v; do [[ -n "$v" ]] && EN_ACUM["$v"]=1; done < <(
    python3 - "$ACUM" <<'PY'
import csv, os, sys
vistos = set()
for raiz, _, archivos in os.walk(sys.argv[1]):
    for a in archivos:
        if a.endswith(".csv"):
            with open(os.path.join(raiz, a), encoding="utf-8-sig", newline="") as f:
                vistos.update(r.get("git_version", "").strip().lower() for r in csv.DictReader(f))
print("\n".join(sorted(v for v in vistos if v)))
PY
  )
  # Rutas que el runner restaura en cada commit o que son los propios CSV
  EXCLUIDOS=("$DIRECTORIO_SRC" "${FIJOS_OK[@]}")
  [[ -n "$CSV_DEST_REL" ]] && EXCLUIDOS+=("$CSV_DEST_REL")
  for c in "${COMMITS[@]}"; do
    k="${IDX_RAMA[$c]:-}"
    [[ -n "$k" ]] && (( k > 0 )) || continue
    prev="${RAMA_COMMITS[$((k - 1))]}"
    [[ -n "${EN_CORRIDA[$prev]:-}" || -n "${EN_ACUM[$prev]:-}" ]] || continue
    clase="$(python3 "$DIR_RUNNER_QA/qa_cambios.py" clasificar "$REPO" "$prev" "$c" \
               "$CAMBIOS_DIR/$c.json" "${EXCLUIDOS[@]}" 2>/dev/null)" || clase="GLOBAL error"
    case "$clase" in
      NADA)
        (( REDUCIR_SIN_CAMBIOS == 1 )) || continue
        REPS_COMMIT["$c"]=$REPS_REDUCIDAS
        PREVIO_COMMIT["$c"]="$prev"
        N_REDUCIDOS=$((N_REDUCIDOS + 1))
        ;;
      PARCIAL*)
        (( REDUCIR_POR_TEST == 1 )) || continue
        POR_TEST["$c"]=1
        PREVIO_COMMIT["$c"]="$prev"
        CAPTURAR["$c"]=1
        # El anterior también registra si se ejecuta en esta corrida (y llega a REP_DEPS)
        if [[ -n "${EN_CORRIDA[$prev]:-}" ]]; then CAPTURAR["$prev"]=1; fi
        N_POR_TEST=$((N_POR_TEST + 1))
        ;;
    esac
  done
  for c in "${!CAPTURAR[@]}"; do
    (( REPS_COMMIT[$c] >= REP_DEPS )) || unset 'CAPTURAR[$c]'
  done
fi
if (( N_REDUCIDOS > 0 )); then
  echo ">> Commits sin cambios de código: $N_REDUCIDOS de $TOTAL (se ejecutan $REPS_REDUCIDAS de $EJECUCIONES veces + 1 fila copiada del commit anterior; REDUCIR_SIN_CAMBIOS=0 para desactivarlo)"
fi
if (( N_POR_TEST > 0 )); then
  echo ">> Commits con cambios acotados: $N_POR_TEST de $TOTAL (los tests que no dependen de lo cambiado se ejecutan $REPS_REDUCIDAS de $EJECUCIONES veces + 1 fila copiada; REDUCIR_POR_TEST=0 para desactivarlo)"
fi
(( N_REDUCIDOS + N_POR_TEST > 0 )) && echo

# Deja en $DIRECTORIO_SRC del worktree solo los CSV parciales del commit
preparar_csv_commit() {  # preparar_csv_commit FULL_SHA
  mkdir -p "$DIRECTORIO_SRC"
  rm -f "$DIRECTORIO_SRC/"*.csv
  if [[ -n "$CSV_DEST_DIR" && "$CSV_DEST_DIR" != "$DIRECTORIO_SRC" && "$CSV_DEST_DIR" != "." ]]; then
    mkdir -p "$CSV_DEST_DIR"
    rm -f "$CSV_DEST_DIR/"*.csv
  elif [[ "$CSV_DEST_DIR" == "." && -n "$CSV_DEST_REL" ]]; then
    rm -f "$CSV_DEST_REL"
  fi
  cp -a "$PARCIAL/$1/"*.csv "$DIRECTORIO_SRC/" 2>/dev/null || true
}

# Fusiona en los acumulados lo que pytest dejó en el worktree para el commit
finalizar_commit() {  # finalizar_commit FULL_SHA
  local c="$1"
  # Sin marcador usXX, conftest.py escribe en otros.csv: esas filas son del CSV pedido
  local generados=("$DIRECTORIO_SRC/"*.csv)
  if [[ -n "$CSV_DEST_REL" && ! -f "$CSV_DEST_REL" && ${#generados[@]} -eq 1 && -f "${generados[0]}" ]]; then
    mkdir -p "$(dirname "$CSV_DEST_REL")"
    mv "${generados[0]}" "$CSV_DEST_REL"
  fi
  generar_csv_error_si_falta "$c" "${SHORT_COMMIT[$c]}" "${FECHA_COMMIT[$c]}" "${ULT_LOG[$c]}" "${ULT_RC[$c]}"
  local prev="${PREVIO_COMMIT[$c]:-}" solo=""
  if [[ -n "${POR_TEST[$c]:-}" ]] || (( MOTOR == 1 )); then
    # Solo los tests que la decisión por test o el motor redujeron (puede no haber ninguno)
    solo="$UNIDADES_DIR/$c.reducidos"
    [[ -s "$solo" ]] || prev=""
  fi
  if [[ -n "$prev" ]]; then
    local destinos=("$DIRECTORIO_SRC/"*.csv) copiadas sin_previa
    [[ -n "$CSV_DEST_REL" && -f "$CSV_DEST_REL" ]] && destinos+=("$CSV_DEST_REL")
    read -r copiadas sin_previa < <(SOLO_NODEIDS="$solo" agregar_muestra_previa "$prev" "${destinos[@]}")
    if [[ -n "$solo" ]]; then
      echo ">> [${SHORT_COMMIT[$c]}] tests que no dependen de lo cambiado desde $(git -C "$REPO" rev-parse --short "$prev"): ${copiadas:-0} fila(s) copiada(s) del commit anterior"
    else
      echo ">> [${SHORT_COMMIT[$c]}] código igual a $(git -C "$REPO" rev-parse --short "$prev"): ${copiadas:-0} fila(s) copiada(s) del commit anterior"
    fi
    if (( ${sin_previa:-0} > 0 )); then
      echo "!! Aviso [${SHORT_COMMIT[$c]}]: $sin_previa test(s) sin repeticiones PASSED en el commit anterior; quedan con $REPS_REDUCIDAS muestra(s)." >&2
    fi
  fi
  fusionar_commit_en_acumulados "$c" "${SHORT_COMMIT[$c]}" "$WIPE_COMMIT"
  FINALIZADO["$c"]=1
}

# Cierra los commits reducidos cuyo commit anterior ya está cerrado (o no se
# ejecuta en esta corrida), en orden de la rama para encadenar los que se siguen.
# Con FORZAR=1 cierra todos: si el anterior no tiene datos, no se copia nada.
finalizar_pendientes() {  # finalizar_pendientes FORZAR
  local forzar="$1" c prev avance=1
  local -a resto
  (( ${#PENDIENTES[@]} == 0 )) && return 0
  mapfile -t PENDIENTES < <(for c in "${PENDIENTES[@]}"; do printf '%s %s\n' "${IDX_RAMA[$c]:-999999}" "$c"; done | sort -n | cut -d' ' -f2)
  while (( avance == 1 && ${#PENDIENTES[@]} > 0 )); do
    avance=0
    resto=()
    for c in "${PENDIENTES[@]}"; do
      prev="${PREVIO_COMMIT[$c]}"
      if (( forzar == 0 )) && [[ -n "${EN_CORRIDA[$prev]:-}" && -z "${FINALIZADO[$prev]:-}" ]]; then
        resto+=("$c")
        continue
      fi
      (( WT_DIRTY == 1 )) && limpiar_arbol
      restaurar_fijos
      WT_DIRTY=1
      preparar_csv_commit "$c"
      finalizar_commit "$c"
      avance=1
    done
    PENDIENTES=("${resto[@]}")
  done
}

# Al terminar la repetición REPS_REDUCIDAS de un commit con cambios acotados,
# separa sus tests en afectados (siguen hasta EJECUCIONES) y reducidos (reciben la
# fila copiada del anterior al finalizar). Sin dependencias del commit no reduce.
decidir_por_test() {  # decidir_por_test FULL_SHA
  local c="$1" prev="${PREVIO_COMMIT[$1]}" todas="$UNIDADES_DIR/$1"
  local deps_c="$DEPS_DIR/$c.jsonl" deps_p="$DEPS_DIR/$prev.jsonl"
  local resto="$UNIDADES_DIR/$c.resto" reducidos="$UNIDADES_DIR/$c.reducidos"
  local n_todas n_resto
  if [[ ! -s "$todas" || ! -s "$deps_c" ]]; then
    echo "!! Aviso [${short}]: sin dependencias registradas; no se reduce por test." >&2
    return 0
  fi
  [[ -s "$deps_p" ]] || deps_p=""
  if ! python3 "$DIR_RUNNER_QA/qa_cambios.py" afectados "$CAMBIOS_DIR/$c.json" "$todas" \
        "$deps_c" ${deps_p:+"$deps_p"} > "$resto.tmp"; then
    rm -f "$resto.tmp"
    echo "!! Aviso [${short}]: no se pudo decidir qué tests reducir; se ejecutan todos." >&2
    return 0
  fi
  grep -vxF -f "$resto.tmp" "$todas" > "$reducidos" || true
  mv "$resto.tmp" "$resto"
  n_todas=$(wc -l < "$todas"); n_resto=$(wc -l < "$resto")
  local nota=""
  [[ -n "$deps_p" ]] || nota=" [solo con las dependencias de este commit]"
  echo ">> [${short}] cambios acotados: $((n_todas - n_resto)) de $n_todas test(s) no dependen de lo cambiado (quedan con $REPS_REDUCIDAS ejecuciones + 1 fila copiada)$nota"
  if (( n_resto == 0 )); then
    # Nada más que ejecutar: se finaliza ya
    REPS_COMMIT["$c"]=$REPS_REDUCIDAS
  fi
}

# Deja el worktree en un commit, con los archivos fijos y sin CSV de otros commits
preparar_commit() {  # preparar_commit FULL_SHA
  (( WT_DIRTY == 1 )) && limpiar_arbol
  if [[ "$CURRENT_WT_SHA" != "$1" ]]; then
    git checkout -q --force --detach "$1" || return 1
    CURRENT_WT_SHA="$1"
  fi
  invalidar_pyc "$1"
  restaurar_fijos
  recompilar_pyc
  WT_DIRTY=1
  # Capturamos únicamente las filas generadas en este commit para fusionarlas limpiamente
  preparar_csv_commit "$1"
}

# ----------------------------- Bucle con el motor ----------------------------
# Un pytest por commit (qa_motor.py), en el orden de la rama: cuando un commit necesita
# los resultados del anterior, ya están fusionados. Cada commit vale 100 en el avance.
correr_con_motor() {
  local c k prev n=0 rc t0 wall log plan previos linea hechas
  local short fecha autor asunto passed failed errors skipped
  local dir="$PARCIAL/.motor"
  mkdir -p "$dir" "$UNIDADES_DIR"
  mapfile -t COMMITS < <(for c in "${COMMITS[@]}"; do printf '%s %s\n' "${IDX_RAMA[$c]:-999999}" "$c"; done | sort -s -n -k1,1 | cut -d' ' -f2)
  python3 "$DIR_RUNNER_QA/qa_motor.py" inestables "$SALIDA/respaldo_original" "$dir/inestables.json"
  echo ">> Progreso: 0/$((TOTAL * 100))"
  for c in "${COMMITS[@]}"; do
    n=$((n + 1))
    IFS=$'\x1f' read -r short fecha autor asunto < <(git -C "$REPO" show -s --format='%h%x1f%cI%x1f%an%x1f%s' "$c")
    if ! preparar_commit "$c"; then
      CHECKOUTS_FALLIDOS=$((CHECKOUTS_FALLIDOS + 1))
      echo "[$n/$TOTAL] $short  !! checkout falló, se omite" >&2
      echo ">> Progreso: $((n * 100))/$((TOTAL * 100))"
      continue
    fi

    # Resultados del commit anterior: los de esta corrida o los del CSV
    k="${IDX_RAMA[$c]:-0}" prev="" previos=""
    (( k > 0 )) && prev="${RAMA_COMMITS[$((k - 1))]}"
    if [[ -n "$prev" ]]; then
      previos="$dir/$prev.json"
      if [[ -z "${EN_CORRIDA[$prev]:-}" ]]; then
        python3 "$DIR_RUNNER_QA/qa_motor.py" previos "$ACUM" "$prev" "$previos"
      fi
    fi
    plan="$dir/$c.plan"
    python3 - "$plan" "$EJECUCIONES" "$TIMEOUT" "$(( (n - 1) * 100 ))" "$((TOTAL * 100))" \
      "modo=$( [[ -n "${POR_TEST[$c]:-}" ]] && echo por_test || { [[ -n "${PREVIO_COMMIT[$c]:-}" ]] && echo sin_cambios || echo normal; } )" \
      "plantilla=$(plantilla_bd "$c")" "previos=$previos" "inestables=$dir/inestables.json" \
      "deps=${CAPTURAR[$c]:+$DEPS_DIR/$c.jsonl}" "deps_previo=$DEPS_DIR/$prev.jsonl" "cambios=$CAMBIOS_DIR/$c.json" \
      "resultados=$dir/$c.json" "reducidos=$UNIDADES_DIR/$c.reducidos" <<'PY'
import json, sys
salida, ejecuciones, timeout, base, total = sys.argv[1:6]
plan = dict(a.split("=", 1) for a in sys.argv[6:])
plan.update(ejecuciones=int(ejecuciones), timeout=int(timeout), progreso=[int(base), int(total)])
with open(salida, "w", encoding="utf-8") as f:
    json.dump(plan, f)
PY

    log="$SALIDA/logs/$(printf '%04d' "$n")_${short}.log"
    t0=$(date +%s.%N)
    # El motor informa el avance por el descriptor 3
    QA_MOTOR="$plan" "${CMD_PYTEST[@]}" "${PYTEST_TARGETS[@]}" 3>&1 > "$log" 2>&1
    rc=$?
    wall=$(awk -v a="$t0" -v b="$(date +%s.%N)" 'BEGIN{printf "%.1f", b-a}')
    linea="$(grep -m1 '^qa_motor: total ' "$log")"
    if [[ -z "$linea" ]] && grep -q '^qa_motor: preparado' "$log"; then
      # Se cortó a medias: sus resultados no sirven y no son fallos de los tests
      CHECKOUTS_FALLIDOS=$((CHECKOUTS_FALLIDOS + 1))
      echo "[$n/$TOTAL] $short  !! el motor no terminó (código $rc), se omite el commit; ver $log" >&2
      tail -n 5 "$log" >&2
      echo ">> Progreso: $((n * 100))/$((TOTAL * 100))"
      continue
    fi
    dato() { sed -nE "s/.* $1=([0-9]+).*/\1/p" <<< "$linea"; }
    passed=$(dato PASSED) failed=$(dato FAILED) errors=$(dato ERROR) skipped=$(dato SKIPPED) hechas=$(dato ejecuciones)
    printf '%s,%s,%s,"%s","%s",%s,%s,%s,%s,%s,%s,,%s\n' "$n" "$short" "$fecha" "${autor//\"/\"\"}" "${asunto//\"/\"\"}" \
      "${hechas:-0}" "$rc" "${passed:-0}" "${failed:-0}" "${errors:-0}" "${skipped:-0}" "$wall" >> "$CSV"
    printf '[%s/%s] %s  rc=%s  ok=%s fail=%s err=%s skip=%s  %s ejecuciones en %ss\n' \
      "$n" "$TOTAL" "$short" "$rc" "${passed:-0}" "${failed:-0}" "${errors:-0}" "${skipped:-0}" "${hechas:-0}" "$wall"
    EJECUTADOS=$((EJECUTADOS + 1))
    ULT_LOG["$c"]="$log"; ULT_RC["$c"]="$rc"; FECHA_COMMIT["$c"]="$fecha"; SHORT_COMMIT["$c"]="$short"
    finalizar_commit "$c"
    echo ">> Progreso: $((n * 100))/$((TOTAL * 100))"
  done
}

# ------------------------------ Bucle principal ------------------------------
# Las repeticiones se intercalan entre commits (A B C, C B A, ...): un rato de
# carga en el equipo se reparte entre todos en vez de caer entero en uno solo.
# Cada BLOQUE de commits se intercala entre sí y se guarda al terminar.
BLOQUE="${BLOQUE:-8}"
[[ "$BLOQUE" =~ ^[1-9][0-9]*$ ]] || { echo "BLOQUE debe ser entero >= 1" >&2; exit 1; }

# Avance en pasadas (commit × repetición) para la consola: ">> Progreso: hechas/total".
# El total se recalcula porque la reducción por cambios puede recortar repeticiones.
OMITIDAS=0
informar_progreso() {
  local total=0 c
  for c in "${COMMITS[@]}"; do total=$((total + ${REPS_COMMIT[$c]:-$EJECUCIONES})); done
  echo ">> Progreso: $((EJECUTADOS + OMITIDAS))/$total"
}
WT_DIRTY=0
if (( MOTOR == 1 )); then
correr_con_motor
else
informar_progreso
for ((ini = 0; ini < TOTAL; ini += BLOQUE)); do
fin=$((ini + BLOQUE < TOTAL ? ini + BLOQUE : TOTAL))
for ((i = 1; i <= EJECUCIONES; i++)); do
for ((k = ini; k < fin; k++)); do
  j=$((i % 2 ? k : ini + fin - 1 - k))
  c="${COMMITS[$j]}"
  reps_c="${REPS_COMMIT[$c]}"
  (( i > reps_c )) && continue
  IDX=$((j + 1))
  IFS=$'\x1f' read -r short fecha autor asunto < <(git -C "$REPO" show -s --format='%h%x1f%cI%x1f%an%x1f%s' "$c")
  autor="${autor//\"/\"\"}"
  asunto="${asunto//\"/\"\"}"

  if ! preparar_commit "$c"; then
    CHECKOUTS_FALLIDOS=$((CHECKOUTS_FALLIDOS + 1))
    echo "[$IDX/$TOTAL] $short  !! checkout falló, se omite" >&2
    OMITIDAS=$((OMITIDAS + 1))
    informar_progreso
    continue
  fi

    log="$SALIDA/logs/$(printf '%04d' "$IDX")_${short}_run${i}.log"
    UNIDADES=()
    filtradas=0
    # Siempre: con BD_PLANTILLA=1 la colección también crea la plantilla del commit
    listar_unidades "$c"
    if (( TEST_POR_PROCESO == 1 )); then
      if [[ -n "${POR_TEST[$c]:-}" && -f "$UNIDADES_DIR/$c.resto" ]]; then
        # Después de la decisión por test solo siguen los tests afectados
        mapfile -t UNIDADES < "$UNIDADES_DIR/$c.resto"
        filtradas=1
      else
        mapfile -t UNIDADES < "$UNIDADES_DIR/$c"
      fi
    fi
    bd_modo=""
    (( BD_PLANTILLA == 1 )) && bd_modo="clonar"
    bd_plantilla="$(plantilla_bd "$c")"
    deps_salida=""
    if [[ -n "${CAPTURAR[$c]:-}" ]] && (( i == REP_DEPS )); then
      deps_salida="$DEPS_DIR/$c.jsonl"
      rm -f "$deps_salida"
    fi
    t0=$(date +%s.%N)
    # La memoria se mide solo en la 1.ª repetición; las demás corren sin tracemalloc
    if (( ${#UNIDADES[@]} > 1 || (filtradas == 1 && ${#UNIDADES[@]} > 0) )) && (( SERVIDOR_FORK == 1 )); then
      # Un solo pytest colecciona y crea un hijo por test (qa_fork.py); el límite
      # de tiempo se aplica a cada hijo, como `timeout` a cada proceso
      cmd_fork=()
      (( TIMEOUT > 0 )) && cmd_fork+=(timeout $(( TIMEOUT * (${#UNIDADES[@]} + 1) + 60 )))
      QA_FORK=1 QA_FORK_TIMEOUT="$TIMEOUT" QA_DEPS_SALIDA="$deps_salida" \
        QA_MEMORIA=$((i == 1)) QA_BD_MODO="$bd_modo" QA_BD_PLANTILLA="$bd_plantilla" \
        "${cmd_fork[@]}" "${CMD_PYTEST[@]}" -p qa_fork "${UNIDADES[@]}" > "$log" 2>&1
      rc=$?
    elif (( ${#UNIDADES[@]} > 1 || filtradas == 1 )); then
      : > "$log"
      rc=0
      for unidad in "${UNIDADES[@]}"; do
        QA_DEPS_SALIDA="$deps_salida" \
        QA_MEMORIA=$((i == 1)) QA_BD_MODO="$bd_modo" QA_BD_PLANTILLA="$bd_plantilla" \
          "${CMD_BASE[@]}" "$unidad" >> "$log" 2>&1
        rc_u=$?
        (( rc == 0 )) && rc=$rc_u
      done
    else
      QA_DEPS_SALIDA="$deps_salida" \
      QA_MEMORIA=$((i == 1)) QA_BD_MODO="$bd_modo" QA_BD_PLANTILLA="$bd_plantilla" \
        "${CMD[@]}" > "$log" 2>&1
      rc=$?
    fi
    t1=$(date +%s.%N)
    wall=$(awk -v a="$t0" -v b="$t1" 'BEGIN{printf "%.3f", b-a}')

    # Con un proceso por test hay un resumen por test: se suman
    summary="$(grep -E ' in [0-9.]+s' "$log")"
    num() {
      local v
      v="$(sed 's/^/ /' <<< "$summary" | sed -nE "s/.*[^0-9]([0-9]+) $1([^a-zA-Z]|$).*/\1/p" | awk '{ s += $1 } END { print s + 0 }')"
      echo "${v:-0}"
    }
    passed=$(num passed); failed=$(num failed); errors=$(num 'errors?'); skipped=$(num skipped)
    ptime="$(sed 's/^/ /' <<< "$summary" | sed -nE 's/.* in ([0-9.]+)s([^a-zA-Z0-9]|$).*/\1/p' | awk '{ s += $1 } END { if (NR) printf "%.2f", s }')"

    printf '%s,%s,%s,"%s","%s",%s,%s,%s,%s,%s,%s,%s,%s\n' \
      "$IDX" "$short" "$fecha" "$autor" "$asunto" "$i" "$rc" \
      "$passed" "$failed" "$errors" "$skipped" "${ptime:-}" "$wall" >> "$CSV"

    printf '[%s/%s] %s run %s/%s  rc=%s  ok=%s fail=%s err=%s skip=%s  %ss\n' \
      "$IDX" "$TOTAL" "$short" "$i" "$reps_c" "$rc" "$passed" "$failed" "$errors" "$skipped" "${ptime:-$wall}"

    EJECUTADOS=$((EJECUTADOS + 1))

  mkdir -p "$PARCIAL/$c"
  cp -a "$DIRECTORIO_SRC/"*.csv "$PARCIAL/$c/" 2>/dev/null || true
  if [[ -n "${POR_TEST[$c]:-}" ]] && (( i == REPS_REDUCIDAS )); then
    decidir_por_test "$c"
    reps_c="${REPS_COMMIT[$c]}"
  fi
  informar_progreso
  if (( i == reps_c )); then
    ULT_LOG["$c"]="$log"; ULT_RC["$c"]="$rc"; FECHA_COMMIT["$c"]="$fecha"; SHORT_COMMIT["$c"]="$short"
    borrar_plantilla_bd "$c"
    if [[ -n "${PREVIO_COMMIT[$c]:-}" ]]; then
      # Se cierra cuando el commit anterior tenga todas sus filas
      PENDIENTES+=("$c")
    else
      finalizar_commit "$c"
    fi
  fi
done
done
finalizar_pendientes 0
done
finalizar_pendientes 1
fi

if (( INTERRUMPIDO == 0 )); then
  CORRIDA_COMPLETA=1
fi

echo
echo ">> Terminado. Resumen por commit: $CSV"
if (( ACTUALIZADOS_CSV > 0 )); then
  for rel_csv in "${!CSV_MODIFICADOS[@]}"; do
    csv_file="$ACUM/$rel_csv"
    if [[ -f "$csv_file" ]]; then
      lineas=$(wc -l < "$csv_file")
      filas=$(( lineas > 0 ? lineas - 1 : 0 ))
      echo ">> $rel_csv actualizado: $filas filas totales (copia en $SALIDA/acumulados/$rel_csv)"
    fi
  done
else
  echo "!! No se actualizó ningún CSV (¿conftest.py generó resultados para el filtro indicado?)" >&2
fi
if (( CHECKOUTS_FALLIDOS > 0 )); then
  echo "!! $CHECKOUTS_FALLIDOS commit(s) sin medir; vuelve a pedirlos con --commit." >&2
  exit 3
fi
