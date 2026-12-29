#!/usr/bin/env bash
# aislar.sh - Ejecuta un comando con núcleos y PostgreSQL reservados para medir.
#
#   sudo bash features/runner/aislar.sh --instalar   # una vez, y tras cada cambio a este archivo
#   sudo /usr/local/sbin/oev-aislar --restaurar      # si una corrida quedó a medias
#
# pytest_history_oev.sh usa la copia instalada por su cuenta, sin pedir clave.
#
# Mientras dura, tus programas usan el resto de los núcleos. Al salir se restaura.
# Variables: QA_TURBO=1 no desactiva el turbo | QA_PG=postgres:17 imagen de la BD
set -euo pipefail

(( EUID == 0 )) && [[ -n "${SUDO_USER:-}" ]] || { echo "Ejecuta con sudo desde tu usuario." >&2; exit 1; }
[[ $# -gt 0 ]] || { echo "Uso: sudo bash $0 --instalar | --restaurar | <comando...>" >&2; exit 1; }
[[ "$(stat -fc %T /sys/fs/cgroup)" == cgroup2fs ]] || { echo "Requiere cgroup v2." >&2; exit 1; }
command -v docker >/dev/null || { echo "Requiere Docker Engine." >&2; exit 1; }

# La copia instalada es de root, para que la regla sin clave no apunte a un
# archivo que cualquier programa tuyo pueda modificar.
if [[ "$1" == "--instalar" ]]; then
  DESTINO=/usr/local/sbin/oev-aislar
  install -o root -g root -m 0755 "$0" "$DESTINO"
  regla="$(mktemp)"
  printf '%s ALL=(root) NOPASSWD: %s\n' "$SUDO_USER" "$DESTINO" > "$regla"
  visudo -cf "$regla" >/dev/null || { rm -f "$regla"; echo "Regla sudoers inválida." >&2; exit 1; }
  install -o root -g root -m 0440 "$regla" /etc/sudoers.d/oev-aislar
  rm -f "$regla"
  echo ">> Instalado en $DESTINO. Ya puedes ejecutar los tests desde la herramienta."
  exit 0
fi

SYS=/sys/devices/system/cpu
TODAS="$(cat "$SYS/present")"
SLICES=(init.scope system.slice user.slice machine.slice)
DB=oev-qa-db
PG="${QA_PG:-postgres:17}"
TURBO="" SIN_TURBO="" CON_TURBO="" TURBO_ANTES=""
if [[ -e $SYS/intel_pstate/no_turbo ]]; then
  TURBO=$SYS/intel_pstate/no_turbo SIN_TURBO=1 CON_TURBO=0
elif [[ -e $SYS/cpufreq/boost ]]; then
  TURBO=$SYS/cpufreq/boost SIN_TURBO=0 CON_TURBO=1
fi
declare -A GOBERNADOR=()

liberar() {
  set +e
  docker rm -f "$DB" >/dev/null 2>&1
  local s f
  for s in "${SLICES[@]}"; do systemctl set-property --runtime "$s" AllowedCPUs="$TODAS"; done
  for f in "${!GOBERNADOR[@]}"; do echo "${GOBERNADOR[$f]}" > "$f"; done
  [[ -n "$TURBO_ANTES" ]] && echo "$TURBO_ANTES" > "$TURBO"
}

if [[ "$1" == "--restaurar" ]]; then
  [[ -n "$TURBO" ]] && TURBO_ANTES="$CON_TURBO"
  liberar
  echo ">> Núcleos y turbo restaurados."
  exit 0
fi

exec 9>/run/oev-qa.lock
flock -n 9 || { echo "Ya hay una medición aislada en curso." >&2; exit 1; }

# Con 8 o más núcleos físicos, tres para pytest (un test a la vez en cada uno) y otro para
# PostgreSQL; con menos, uno y uno. Son los de mayor frecuencia (en Intel híbrido, núcleos P)
# y nunca el de la CPU 0. Más tests a la vez no ganan tiempo: el límite pasa a ser PostgreSQL.
read -r CPU_PY CPU_DB RESTO < <(python3 -I - <<'PY'
base = "/sys/devices/system/cpu"
def leer(ruta, defecto=""):
    try:
        with open(ruta) as f:
            return f.read().strip()
    except OSError:
        return defecto
def lista(texto):
    salida = []
    for parte in texto.split(","):
        a, _, b = parte.partition("-")
        salida += range(int(a), int(b or a) + 1)
    return salida
activas = lista(leer(f"{base}/online"))
nucleos = {}
for n in activas:
    hilos = tuple(lista(leer(f"{base}/cpu{n}/topology/thread_siblings_list", str(n))))
    freq = int(leer(f"{base}/cpu{n}/cpufreq/cpuinfo_max_freq", "0"))
    nucleos[hilos] = max(freq, nucleos.get(hilos, 0))
if len(nucleos) >= 4:
    carriles = 3 if len(nucleos) >= 8 else 1
    qa = sorted((h for h in nucleos if 0 not in h), key=lambda h: (nucleos[h], h), reverse=True)[:carriles + 1]
    ocupadas = {c for h in qa for c in h}
    print(",".join(str(h[0]) for h in qa[:-1]), qa[-1][0], ",".join(str(c) for c in activas if c not in ocupadas))
PY
) || { echo "Se necesitan al menos 4 núcleos físicos." >&2; exit 1; }

docker image inspect "$PG" >/dev/null 2>&1 || docker pull "$PG"

trap liberar EXIT
trap 'exit 130' INT TERM

# qa.slice recibe un solo hilo por núcleo; el hilo hermano queda vacío.
systemctl set-property --runtime qa.slice AllowedCPUs="$CPU_PY,$CPU_DB"
for s in "${SLICES[@]}"; do systemctl set-property --runtime "$s" AllowedCPUs="$RESTO"; done

if [[ -n "$TURBO" && "${QA_TURBO:-0}" != 1 ]]; then
  TURBO_ANTES="$(cat "$TURBO")"
  echo "$SIN_TURBO" > "$TURBO" || { echo "!! No se pudo desactivar el turbo." >&2; TURBO_ANTES=""; }
fi
for n in ${CPU_PY//,/ } "$CPU_DB"; do
  f="$SYS/cpu$n/cpufreq/scaling_governor"
  [[ -e "$f" ]] || continue
  GOBERNADOR["$f"]="$(cat "$f")"
  echo performance > "$f" || echo "!! No se pudo fijar el gobernador de la CPU $n." >&2
done

# BD desechable en RAM y sin trabajo de fondo
docker rm -f "$DB" >/dev/null 2>&1 || true
docker run -d --name "$DB" --cgroup-parent=qa.slice --cpuset-cpus="$CPU_DB" \
  --tmpfs /var/lib/postgresql/data \
  -e POSTGRES_DB=oev -e POSTGRES_USER=oev -e POSTGRES_PASSWORD=oev \
  "$PG" -c fsync=off -c synchronous_commit=off -c full_page_writes=off -c autovacuum=off >/dev/null
lista=0
for _ in {1..60}; do
  docker exec "$DB" pg_isready -q -h 127.0.0.1 -U oev && { lista=1; break; }
  sleep 0.5
done
(( lista == 1 )) || { echo "PostgreSQL no arrancó:" >&2; docker logs --tail 20 "$DB" >&2; exit 1; }
IP="$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$DB")"

echo ">> Aislado: pytest en CPU $CPU_PY, PostgreSQL en CPU $CPU_DB ($IP), tu escritorio en $RESTO"
CASA="$(getent passwd "$SUDO_USER" | cut -d: -f6)"
systemd-run --scope --quiet --collect --slice=qa.slice -- \
  setpriv --reuid="$SUDO_UID" --regid="$SUDO_GID" --init-groups -- \
  env HOME="$CASA" USER="$SUDO_USER" LOGNAME="$SUDO_USER" QA_AISLADO=1 QA_CPUS="$CPU_PY" \
      DB_HOST="$IP" POSTGRES_DB=oev POSTGRES_USER=oev POSTGRES_PASSWORD=oev \
  taskset -c "$CPU_PY" "$@"
