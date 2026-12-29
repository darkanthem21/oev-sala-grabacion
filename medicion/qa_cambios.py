"""
qa_cambios.py - Qué cambió entre dos commits y a qué tests afecta (runner QA).

  python3 qa_cambios.py clasificar REPO PREVIO COMMIT JSON_SALIDA [EXCLUIDO...]
      Imprime una línea:
        NADA                 ningún archivo que pueda influir en los tests cambió
                             (docs, *.md, CSV, archivos fijos, Docker, CI, estáticos...)
        GLOBAL <motivo>      cambió algo que puede afectar a cualquier test
                             (migraciones, settings, urls, apps.py, archivos borrados...)
        PARCIAL <n>          cambiaron n archivos de código o plantillas cuyo efecto
                             se puede seguir por test; el detalle queda en JSON_SALIDA
      EXCLUIDO: rutas (archivos o directorios) que el runner restaura en cada commit
      o que no son código (los archivos fijos y el directorio de los CSV).

  python3 qa_cambios.py afectados JSON_CAMBIOS UNIDADES DEPS_COMMIT [DEPS_PREVIO]
      Lee las dependencias registradas por qa_deps.py y escribe en stdout los
      nodeids de UNIDADES que pueden verse afectados (deben seguir ejecutándose).
      Un test sin dependencias registradas en DEPS_COMMIT cuenta como afectado.

Un test se considera afectado si, en el commit o en el anterior:
  - ejecutó código de un archivo .py cambiado o de un archivo que lo importa
    (directa o transitivamente: el valor de un módulo puede leerse sin ejecutar
    ninguna de sus funciones),
  - consultó una tabla de un modelo definido en uno de esos archivos, o
  - renderizó una plantilla cambiada.
"""
import ast
import fnmatch
import json
import os
import subprocess
import sys

# Archivos que no influyen en lo que ejecutan ni miden los tests del runner.
# requirements*.txt: el runner usa el mismo entorno virtual en todos los commits.
# static/: con StaticFilesStorage las pruebas solo arman URLs, no leen archivos.
IRRELEVANTES = (
    "docs/*", "*.md", "*.rst", "*.txt.example", "LICENSE*", "AUTHORS*",
    ".github/*", ".gitignore", ".gitattributes", ".dockerignore", ".editorconfig",
    "Dockerfile*", "*/Dockerfile*", "docker-compose*", "*/docker-compose*", "*.sh",
    "Caddyfile", "*/Caddyfile", ".env.ejemplo", ".env.example", "requirements*.txt",
    "*/static/*", "static/*", "*.gitkeep", "manage.py", ".pre-commit-config.yaml",
)
# Siempre globales aunque calcen arriba (configuración que lee pytest o Django)
SIEMPRE_GLOBALES = ("pytest.ini", "pyproject.toml", "setup.cfg", "tox.ini", "conftest.py")
# Archivos .py que Django carga por nombre, o cuyo efecto ocurre al arrancar
# (antes de cualquier test) y no se puede atribuir a un test concreto.
PY_GLOBALES = (
    "*/migrations/*", "apps.py", "signals.py", "admin.py", "urls.py", "settings*.py",
    "wsgi.py", "asgi.py", "checks.py", "*/management/*",
)
MARCAS_SENALES = ("receiver(", ".connect(", "Signal(", "post_save", "pre_save",
                  "post_delete", "pre_delete", "m2m_changed", "request_finished")


def _git(repo, *args, binario=False):
    r = subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
    return r.stdout if binario else r.stdout.decode("utf-8", "surrogateescape")


def _calza(ruta, patrones):
    base = ruta.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatchcase(ruta, p) or fnmatch.fnmatchcase(base, p) for p in patrones)


def _excluida(ruta, excluidos):
    return any(ruta == e or ruta.startswith(e.rstrip("/") + "/") for e in excluidos)


def _es_plantilla(ruta):
    return "/templates/" in "/" + ruta


def _nombre_plantilla(ruta):
    return ("/" + ruta).split("/templates/", 1)[1]


def _archivos(repo, commit):
    return _git(repo, "ls-tree", "-r", "--name-only", "-z", commit).split("\0")[:-1]


def _leer(repo, commit, rutas):
    """Contenido de varias rutas de un commit (git cat-file --batch)."""
    if not rutas:
        return {}
    entrada = "".join(f"{commit}:{r}\n" for r in rutas).encode("utf-8", "surrogateescape")
    salida = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input=entrada,
                            check=True, capture_output=True).stdout
    res, pos = {}, 0
    for r in rutas:
        fin = salida.index(b"\n", pos)
        cabecera = salida[pos:fin].split()
        pos = fin + 1
        if len(cabecera) < 3 or cabecera[1] == b"missing":
            continue
        n = int(cabecera[2])
        res[r] = salida[pos:pos + n]
        pos += n + 1
    return res


def _raices(rutas):
    """Directorios desde los que se importan los módulos (pythonpath de pytest)."""
    return ["src/", ""] if any(r.startswith("src/") for r in rutas) else [""]


def _grafo_importadores(repo, commit):
    """{archivo: {archivos que lo importan directamente}} del código Python del commit."""
    rutas = [r for r in _archivos(repo, commit) if r.endswith(".py")]
    raices = _raices(rutas)
    modulos = {}
    for r in rutas:
        for raiz in raices:
            if r.startswith(raiz):
                rel = r[len(raiz):-3]
                partes = rel.split("/")
                if partes[-1] == "__init__":
                    partes = partes[:-1]
                if partes:
                    modulos.setdefault(".".join(partes), r)
                break

    def paquetes(nombre):
        # Importar a.b.c ejecuta a/__init__.py, a/b/__init__.py y a/b/c.py
        partes = nombre.split(".")
        return [modulos[".".join(partes[:i])] for i in range(1, len(partes) + 1)
                if ".".join(partes[:i]) in modulos]

    importadores = {}
    for ruta, contenido in _leer(repo, commit, rutas).items():
        try:
            arbol = ast.parse(contenido)
        except (SyntaxError, ValueError):
            continue
        propio = next((m for m, r in modulos.items() if r == ruta), None)
        paquete = ""
        if propio is not None:
            paquete = propio if ruta.endswith("__init__.py") else propio.rpartition(".")[0]
        destinos = set()
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    destinos.update(paquetes(alias.name))
            elif isinstance(nodo, ast.ImportFrom):
                base = nodo.module or ""
                if nodo.level:
                    partes = paquete.split(".") if paquete else []
                    subir = nodo.level - 1
                    if subir > len(partes):
                        continue
                    partes = partes[:len(partes) - subir] if subir else partes
                    base = ".".join(p for p in partes + ([base] if base else []) if p)
                if base:
                    destinos.update(paquetes(base))
                for alias in nodo.names:
                    nombre = f"{base}.{alias.name}" if base else alias.name
                    if nombre in modulos:
                        destinos.update(paquetes(nombre))
        for d in destinos:
            if d != ruta:
                importadores.setdefault(d, set()).add(ruta)
    return importadores


def _cierre(importadores, iniciales):
    vistos, pila = set(iniciales), list(iniciales)
    while pila:
        for imp in importadores.get(pila.pop(), ()):
            if imp not in vistos:
                vistos.add(imp)
                pila.append(imp)
    return vistos


def clasificar(repo, previo, commit, salida, excluidos):
    cambios = _git(repo, "diff", "--no-renames", "--name-status", "-z", previo, commit).split("\0")[:-1]
    pares = list(zip(cambios[0::2], cambios[1::2]))
    py, plantillas, motivo = [], [], None
    # El paquete del proyecto (el que tiene settings.py) se carga entero al arrancar
    proyecto = {r.rsplit("/", 1)[0] + "/" for r in _archivos(repo, previo) + _archivos(repo, commit)
                if fnmatch.fnmatchcase(r.rsplit("/", 1)[-1], "settings*.py") and "/" in r}
    for estado, ruta in pares:
        if _excluida(ruta, excluidos):
            continue
        if _calza(ruta, SIEMPRE_GLOBALES):
            motivo = motivo or f"configuración: {ruta}"
            continue
        if _calza(ruta, IRRELEVANTES):
            # pytest-django usa la existencia de manage.py para armar sys.path
            if ruta.rsplit("/", 1)[-1] == "manage.py" and estado[0] != "M":
                motivo = motivo or f"manage.py agregado o borrado: {ruta}"
            continue
        if estado[0] not in "AM":
            motivo = motivo or f"borrado o cambio de tipo: {ruta}"
        elif ruta.endswith(".py"):
            if (_calza(ruta, PY_GLOBALES) or not ruta.startswith("src/") or ruta.count("/") < 2
                    or any(ruta.startswith(d) for d in proyecto)):
                motivo = motivo or f"código global: {ruta}"
            else:
                py.append((estado, ruta))
        elif _es_plantilla(ruta):
            plantillas.append((estado, ruta))
        else:
            motivo = motivo or f"archivo sin seguimiento por test: {ruta}"
    if motivo is None and py:
        diff = _git(repo, "diff", "-U0", previo, commit, "--", *[r for _, r in py])
        if any(m in diff for m in MARCAS_SENALES):
            motivo = "cambio en señales"
        elif any(e == "A" and "/templatetags/" in r for e, r in py):
            motivo = "templatetags nuevos"
    if motivo is None and plantillas:
        nombres = {}
        for r in _archivos(repo, commit):
            if _es_plantilla(r):
                nombres.setdefault(_nombre_plantilla(r), []).append(r)
        for e, r in plantillas:
            if e == "A" and len(nombres.get(_nombre_plantilla(r), ())) > 1:
                motivo = f"plantilla nueva con el nombre de otra: {r}"
                break
    if motivo is not None:
        print(f"GLOBAL {motivo}")
        return
    if not py and not plantillas:
        print("NADA")
        return
    rutas_py = [r for _, r in py]
    afectan = set(rutas_py)
    for c in (previo, commit):
        afectan |= _cierre(_grafo_importadores(repo, c), rutas_py)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"previo": previo, "commit": commit, "py": sorted(rutas_py),
                   "afectan": sorted(afectan), "plantillas": sorted(r for _, r in plantillas)}, f)
    print(f"PARCIAL {len(py) + len(plantillas)}")


def _deps(ruta):
    res = {}
    if not ruta or not os.path.isfile(ruta):
        return res
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            try:
                d = json.loads(linea)
            except ValueError:
                continue
            res[d["nodeid"]] = d
    return res


def leer_cambios(ruta):
    with open(ruta, encoding="utf-8") as f:
        c = json.load(f)
    return {"afectan": set(c["afectan"]), "plantillas": set(c["plantillas"]), "hay_py": bool(c["py"])}


def es_afectado(cambios, dep_commit, dep_previo):
    """¿Puede afectar a un test lo que cambió? `dep_*`: sus dependencias en cada commit, o None."""
    registros = [d for d in (dep_commit, dep_previo) if d is not None]
    # Sin registro, o con un registro vacío (no se reconoció ningún archivo del
    # repo), no hay base para descartar nada
    if dep_commit is None or any(not d.get("archivos") for d in registros):
        return True
    return any((cambios["hay_py"] and not d.get("tablas_ok", False))
               or cambios["afectan"].intersection(d.get("archivos", ()))
               or cambios["plantillas"].intersection(d.get("plantillas", ())) for d in registros)


def afectados(cambios_json, unidades, deps_commit, deps_previo=None):
    cambios = leer_cambios(cambios_json)
    with open(unidades, encoding="utf-8") as f:
        nodeids = [l.strip() for l in f if l.strip()]
    dc, dp = _deps(deps_commit), _deps(deps_previo)
    for n in nodeids:
        if es_afectado(cambios, dc.get(n), dp.get(n)):
            print(n)


def main(argv):
    if len(argv) >= 5 and argv[0] == "clasificar":
        clasificar(argv[1], argv[2], argv[3], argv[4], argv[5:])
    elif len(argv) in (4, 5) and argv[0] == "afectados":
        afectados(*argv[1:])
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
