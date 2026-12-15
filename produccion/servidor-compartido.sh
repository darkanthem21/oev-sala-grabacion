# Protección del servidor propio, que comparte la máquina con el WordPress de la
# profesora (stack wordpress-docker). Lo carga ~/.bashrc de `despliegue` solo en
# sesiones interactivas (bash): desplegar.sh, respaldar.sh y el CI no la ven.
# Reglas en docs/despliegue.md, "Convivencia con el WordPress".
# Para saltarla a propósito: command docker …, command sudo …

_compartido_no() {
  echo "Bloqueado: $1. El servidor se comparte con el WordPress de la profesora (docs/despliegue.md)." >&2
  return 1
}

docker() {
  local orden="$1" a
  local -a resto=("${@:2}")
  case "$orden" in
    container|image|volume|network) orden="$1 $2"; resto=("${@:3}") ;;
  esac
  case " $* " in
    *" prune "*) _compartido_no "'prune' alcanza a todo el servidor"; return ;;
  esac
  case "$orden" in
    ps|logs|inspect|stats|top|port|images|version|info|*" ls"|*" inspect") ;;
    rm|stop|kill|restart|pause|"container rm"|"container stop"|"container kill"|"container restart"|"container pause")
      for a in "${resto[@]}"; do
        case "$a" in -*|oev-*) ;; *) _compartido_no "'$a' no es un contenedor oev-*"; return ;; esac
      done ;;
    rmi|"image rm")
      for a in "${resto[@]}"; do
        case "$a" in -*|ghcr.io/darkanthem21/oev-sala-grabacion*) ;; *) _compartido_no "'$a' no es una imagen de OEV"; return ;; esac
      done ;;
    "volume rm"|"network rm")
      for a in "${resto[@]}"; do
        case "$a" in -*|oev_*) ;; *) _compartido_no "'$a' no es de OEV"; return ;; esac
      done ;;
    *)
      case " $* " in *wordpress*|*mariadb*) _compartido_no "eso es del WordPress de la profesora"; return ;; esac
      if [ "$1" = compose ] && [ "$PWD" != "$HOME/oev" ]; then
        _compartido_no "docker compose solo desde ~/oev"; return
      fi ;;
  esac
  command docker "$@"
}

sudo() {
  case "$1" in
    docker) _compartido_no "docker no necesita sudo, y con sudo se salta esta protección"; return ;;
    reboot|shutdown|poweroff|halt|apt|apt-get|ufw|systemctl|-i|-s|su|bash|sh)
      echo "Esto afecta a todo el servidor, también al WordPress de la profesora." >&2
      local r
      read -r -p "¿Está acordado con ella? Escribe ACORDADO para seguir: " r
      [ "$r" = ACORDADO ] || { echo "Cancelado." >&2; return 1; } ;;
  esac
  command sudo "$@"
}

echo "Servidor compartido con el WordPress de la profesora: solo se toca lo de ~/oev (docs/despliegue.md)."
