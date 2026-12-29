"""
qa_motor.py - Plugin de pytest del runner QA: todas las repeticiones de un commit en un solo pytest.

Con QA_MOTOR=<plan.json>, pytest arranca UNA vez por commit: importa Django, colecciona, crea
la BD plantilla y deja hecha la preparación que antes repetía cada test (comprobar migraciones,
compilar plantillas, cargar URLs y middlewares). Después crea un proceso hijo con fork() por
cada test y repetición, igual que qa_fork.py: cada test sigue teniendo su proceso y una BD
recién clonada, y nada de lo que se adelanta estaba dentro de lo medido.

Repeticiones. `ejecuciones` es el máximo, y cada test usa las que necesita:
  - la 1.ª mide la memoria (tracemalloc) y las demás, el tiempo;
  - un test que pasa se repite hasta que sus dos mejores tiempos coinciden (TOLERANCIA);
  - uno que pasa y no depende de lo que cambió el commit corre 2 veces, y el script le
    agrega la fila copiada del commit anterior;
  - uno que no pasa se repite una vez para confirmarlo, o ninguna si en el commit anterior
    ya terminaba igual: sus métricas no entran en la salud;
  - uno saltado corre una vez;
  - uno que alguna vez dio resultados distintos en un mismo commit las usa todas.

Carriles. Con QA_CPUS=a,b,c (lo pone aislar.sh) corre un test por CPU a la vez, cada uno con su
BD. Los conteos y la memoria no dependen de eso, y el tiempo es de CPU del propio proceso.

Los .csv los escribe conftest.py una sola vez, al terminar la sesión: cada hijo entrega su
fila al padre, que las deja en `resultados_pruebas` por repetición y en el orden de los tests.

Plan (JSON): ejecuciones, modo (normal | sin_cambios | por_test), plantilla, timeout, deps,
deps_previo, cambios, previos, inestables, resultados, reducidos, progreso [hechas, total]. El
avance sale por el descriptor 3, y el resumen que lee el script, en la línea «qa_motor: total».

Uso como script:
  python3 qa_motor.py previos DIR_CSV SHA_PREVIO SALIDA.json    resultados del commit anterior
  python3 qa_motor.py inestables DIR_CSV SALIDA.json            tests con resultados mezclados
"""
import csv
import gc
import json
import os
import random
import re
import select
import signal
import sys
import time
from collections import Counter, deque

try:
    import pytest
except ImportError:      # como script no hace falta
    pytest = None

REPS_MINIMAS = 2
# métrica: (diferencia absoluta en s, relativa) entre los dos mejores tiempos para dar el mínimo
# por bueno. Las absolutas son la quinta parte del PISO de ruido de config.json. Sobre 8.564
# mediciones reales de 5 ejecuciones, parar así cambia el mínimo en 1,2 ms o menos en el 95 % de
# los casos y nunca más que el piso, con 3,2 ejecuciones de media.
TOLERANCIA = {
    "duracion_ejecucion": (0.002, 0.05),
    "duracion_verificacion": (0.002, 0.05),
    "tiempo_db_total_s": (0.004, 0.05),
    "consulta_mas_lenta_s": (0.001, 0.05),
}
CLON = "test_qa_ejecucion"
PASO = 5   # cada cuántos puntos porcentuales del commit se informa el avance
_NUMEROS = re.compile(r"0x[0-9a-f]+|\d+|/\S+/src/", re.I)

_reportes = []   # reportes del test, solo en el hijo
_sin_coleccion = []   # módulos que no se pudieron importar


def firma(resultado, mensaje):
    """Resultado y mensaje sin lo que cambia de una corrida a otra (números, rutas temporales)."""
    return [resultado, _NUMEROS.sub("#", mensaje or "")[:200]]


# ------------------------------ preparación (padre) ------------------------------
def _plan():
    ruta = os.environ.get("QA_MOTOR", "").strip()
    if not ruta:
        return None
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _json(ruta, defecto):
    if not ruta or not os.path.isfile(ruta):
        return defecto
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _conftests(config, atributo):
    return [p for p in config.pluginmanager.get_plugins() if getattr(p, "__file__", "") and
            str(p.__file__).endswith("conftest.py") and hasattr(p, atributo)]


def _preparar_bd(config, plantilla):
    """Crea la BD plantilla del commit. Devuelve la conexión de Django, o None si cada test debe
    crear su BD como siempre (otro motor, o una migración rota en un commit antiguo)."""
    import qa_bd

    try:
        conexion = qa_bd._bd_default()
    except Exception:
        return None
    if conexion is None or not plantilla:
        return None
    from pytest_django.plugin import blocking_manager_key

    pruebas = conexion.settings_dict.setdefault("TEST", {})
    pruebas["NAME"] = plantilla
    crear = conexion.creation.create_test_db
    with config.stash[blocking_manager_key].unblock():
        try:
            crear(verbosity=0, autoclobber=True, keepdb=False, serialize=False)
            # Abrir una BD ya migrada deja en memoria (tipos de contenido, permisos) lo mismo
            # que dejaba en cada test pytest-django
            conexion.close()
            crear(verbosity=0, autoclobber=True, keepdb=True, serialize=False)
            with conexion.cursor() as cursor:
                tablas = conexion.introspection.table_names(cursor)
            config._qa_bd_calentar_sql = "SELECT " + ", ".join(
                f"(SELECT count(*) FROM {conexion.ops.quote_name(t)})" for t in tablas) if tablas else ""
        except Exception as exc:
            print(f"qa_motor: no se pudo crear la plantilla {plantilla}: {exc!r}", file=sys.stderr)
            conexion.close()
            with qa_bd._conexion_admin(conexion.settings_dict) as admin:
                admin.execute(f"DROP DATABASE IF EXISTS {qa_bd._ident(plantilla)} WITH (FORCE)")
            pruebas["NAME"] = CLON
            return None
        conexion.close()
    return conexion


def _precalentar(session):
    """Corre una vez, antes de los fork, el calentamiento de conftest.py, y lo da por hecho para
    los tests, que heredan las cachés. Si algo falla, cada test lo hace como siempre."""
    from django.test.utils import setup_test_environment, teardown_test_environment

    for plugin in _conftests(session.config, "preparar_entorno_pruebas"):
        fixture = plugin.preparar_entorno_pruebas
        try:
            funcion = (fixture._get_wrapped_function() if hasattr(fixture, "_get_wrapped_function")
                       else fixture.__pytest_wrapped__.obj)
            # El motor de plantillas se crea con el DEBUG vigente: debe ser el de las pruebas
            setup_test_environment(debug=False)
        except Exception as exc:
            print(f"qa_motor: sin precalentar ({exc!r})", file=sys.stderr)
            return
        try:
            funcion(*[None] * funcion.__code__.co_argcount)
            info = getattr(session.items[0], "_fixtureinfo", None)
            for definicion in getattr(info, "name2fixturedefs", {}).get("preparar_entorno_pruebas", ()):
                if definicion.scope == "session" and definicion.func is funcion:
                    definicion.cached_result = (None, None, None)
        except Exception as exc:
            print(f"qa_motor: precalentamiento incompleto ({exc!r})", file=sys.stderr)
        finally:
            teardown_test_environment()


# ------------------------------------ hijo ------------------------------------
def _hijo(session, item, rep, carril, cpu, conexion, plan, salida, fallos_previos):
    """Ejecuta un único test en su propio proceso. No vuelve."""
    estado = 2
    try:
        if cpu is not None:
            os.sched_setaffinity(0, {cpu})
        import qa_fork

        con_memoria = rep == 1
        # Mientras PostgreSQL clona la BD en su CPU, este proceso hace propias sus páginas
        clon = None
        if conexion is not None:
            import threading

            nombre, fallo = f"{CLON}_{carril}", []
            clon = threading.Thread(target=_clonar, args=(conexion.settings_dict, plan["plantilla"], nombre, fallo))
            clon.start()
        if not con_memoria:
            qa_fork._privatizar_memoria()
        random.seed()
        config = session.config
        for plugin in _conftests(config, "MEDIR_MEMORIA"):
            plugin.MEDIR_MEMORIA = con_memoria
        os.environ["QA_MEMORIA"] = "1" if con_memoria else "0"
        os.environ["QA_DEPS_SALIDA"] = plan["deps"] if rep == 2 and plan.get("deps") else ""
        fabrica = getattr(config, "_tmp_path_factory", None)
        if fabrica is not None and fabrica._basetemp is None and fabrica._given_basetemp is None:
            fabrica._given_basetemp = plan["_tmp"] / f"c{carril}"
        reporter = config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            reporter.stats.clear()
            reporter._session_start = type(reporter._session_start)()
        if conexion is not None:
            clon.join()
            if fallo:
                raise fallo[0]
            _usar_clon(config, conexion, nombre)
        else:
            _bd_propia(f"{CLON}_{carril}")

        config.hook.pytest_runtest_protocol(item=item, nextitem=None)
        estado = 1 if session.testsfailed > fallos_previos else 0
        with os.fdopen(salida, "w", encoding="utf-8") as f:
            json.dump(_resumen(config, item), f)
    except BaseException as exc:  # noqa: BLE001 - el hijo nunca vuelve al bucle del padre
        try:
            print(f"qa_motor: el proceso de {item.nodeid} terminó con {exc!r}", file=sys.stderr)
        except Exception:
            pass
        estado = estado or 2
    finally:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(estado)


def _clonar(datos, plantilla, nombre, fallo):
    import qa_bd

    try:
        with qa_bd._conexion_admin(datos) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {qa_bd._ident(nombre)} WITH (FORCE)")
            # Copiar los archivos cuesta un tercio menos que pasar la copia por el WAL (lo usual), y con
            # varios carriles la CPU de PostgreSQL es el límite. Existe desde PostgreSQL 15
            copia = " STRATEGY FILE_COPY" if admin.info.server_version >= 150000 else ""
            admin.execute(f"CREATE DATABASE {qa_bd._ident(nombre)} TEMPLATE {qa_bd._ident(plantilla)}{copia}")
    except Exception as exc:
        fallo.append(exc)


def _usar_clon(config, conexion, nombre):
    from django.conf import settings

    def conectar(*_args, **_kwargs):
        conexion.close()
        settings.DATABASES[conexion.alias]["NAME"] = nombre
        conexion.settings_dict["NAME"] = nombre
        conexion.ensure_connection()
        return nombre

    # El clon es idéntico a la plantilla, ya comprobada: migrate no tendría nada que aplicar
    conexion.creation.create_test_db = conectar
    conexion.settings_dict["TEST"]["NAME"] = nombre
    config.option.reuse_db = True
    config.option.create_db = False
    config._qa_bd_clonada = True


def _bd_propia(nombre):
    try:
        import qa_bd

        conexion = qa_bd._bd_default()
        if conexion is not None:
            conexion.settings_dict.setdefault("TEST", {})["NAME"] = nombre
    except Exception:
        pass


def pytest_collectreport(report):
    if report.failed:
        _sin_coleccion.append(report.nodeid)


def pytest_runtest_logreport(report):
    _reportes.append(report)


def _resumen(config, item):
    for plugin in _conftests(config, "resultados_pruebas"):
        fila = plugin.resultados_pruebas.get(item.nodeid)
        if fila:
            return {"firma": firma(fila["resultado_final"], fila["mensaje_error"]), "fila": fila,
                    "tiempos": {m: float(fila.get(m) or 0) for m in TOLERANCIA}}
    if any(r.failed for r in _reportes):
        resultado = "FAILED"
    else:
        resultado = "SKIPPED" if any(r.skipped for r in _reportes) else "PASSED"
    return {"firma": [resultado, ""], "fila": None, "tiempos": None}


# ------------------------------- repeticiones -------------------------------
class _Politica:
    """Decide, al terminar cada repetición de un test, si necesita otra."""

    def __init__(self, plan):
        self.maximo = max(1, int(plan["ejecuciones"]))
        self.modo = plan.get("modo", "normal")
        self.previos = _json(plan.get("previos"), {})
        self.inestables = set(_json(plan.get("inestables"), []))
        self.historial, self.reducidos = {}, []
        self.cambios = self.deps_previo = None
        self.deps_ruta, self.deps, self.deps_pos = plan.get("deps"), {}, 0
        if self.modo == "por_test":
            import qa_cambios

            self.cambios = qa_cambios.leer_cambios(plan["cambios"])
            self.deps_previo = qa_cambios._deps(plan.get("deps_previo"))

    def _no_afectado(self, nodeid):
        if self.modo == "sin_cambios":
            return True
        if self.modo != "por_test":
            return False
        import qa_cambios

        if self.deps_ruta and os.path.isfile(self.deps_ruta):
            with open(self.deps_ruta, "rb") as f:
                f.seek(self.deps_pos)
                nuevo = f.read()
            corte = nuevo.rfind(b"\n") + 1
            self.deps_pos += corte
            for linea in nuevo[:corte].splitlines():
                d = json.loads(linea)
                self.deps[d["nodeid"]] = d
        return not qa_cambios.es_afectado(self.cambios, self.deps.get(nodeid), self.deps_previo.get(nodeid))

    def otra(self, nodeid, resumen):
        h = self.historial.setdefault(nodeid, [])
        h.append(resumen)
        n = len(h)
        if n >= self.maximo:
            return False
        if resumen is None:                      # murió sin dejar resultado: como uno que no pasa
            return n < REPS_MINIMAS
        firmas = {tuple(r["firma"]) for r in h if r}
        if nodeid in self.inestables or len(firmas) > 1:
            return True
        resultado = resumen["firma"][0]
        previo = self.previos.get(nodeid)
        if resultado == "SKIPPED":
            return False
        if resultado != "PASSED":
            return n < REPS_MINIMAS and resumen["firma"] != previo
        if n < REPS_MINIMAS:
            return True
        if n == REPS_MINIMAS and previo and previo[0] == "PASSED" and self._no_afectado(nodeid):
            self.reducidos.append(nodeid)
            return False
        return not self._asentado(h[1:])

    @staticmethod
    def _asentado(medidas):
        """¿Coinciden los dos mejores tiempos de cada métrica? (sin contar la repetición de memoria)"""
        if len(medidas) < 2 or any(m["tiempos"] is None for m in medidas):
            return False
        for metrica, (absoluta, relativa) in TOLERANCIA.items():
            a, b = sorted(m["tiempos"][metrica] for m in medidas)[:2]
            if b - a > max(absoluta, relativa * a) + 1e-9:
                return False
        return True


# ------------------------------------ bucle ------------------------------------
def _bucle(session):
    plan = _plan()
    config = session.config
    if plan is None or config.option.collectonly or not session.items:
        return None
    import shutil
    import tempfile
    from pathlib import Path

    # Como en el resumen de pytest, que aquí no sale: de estas líneas toma el script el mensaje
    for nodeid in _sin_coleccion:
        print(f"\nERROR {nodeid}", end="")
    print(flush=True)
    t0 = time.monotonic()
    plan["_tmp"] = Path(tempfile.mkdtemp(prefix="qa_motor_", dir=os.path.dirname(os.environ["QA_MOTOR"])))
    conexion = _preparar_bd(config, plan.get("plantilla"))
    _precalentar(session)
    try:
        from django.db import connections

        connections.close_all()
    except Exception:
        pass
    try:
        import qa_memoria

        qa_memoria.holgura_en_cache_de_re()   # la preparación compiló expresiones nuevas
    except ImportError:
        pass
    # Lo ya cargado queda fuera del recolector: los gc.collect() de cada medición solo
    # recorren lo que creó el test
    gc.collect()
    gc.freeze()

    cpus = [int(c) for c in os.environ.get("QA_CPUS", "").split(",") if c.strip()] or [None]
    limite = float(plan.get("timeout") or 0)
    politica = _Politica(plan)
    cola = deque((item, 1) for item in session.items)
    libres = deque(enumerate(cpus))
    activos = {}   # pidfd -> (pid, item, rep, carril, salida, vence)
    previos_f, fallidos, hechas, terminados, dicho = session.testsfailed, set(), 0, 0, 0
    orden = {item.nodeid: i for i, item in enumerate(session.items)}
    vencidos = set()
    filas, finales = {}, Counter()   # (rep, orden del test) -> fila del .csv; resultado -> tests
    base, total = plan.get("progreso") or [0, 0]
    print(f"qa_motor: preparado en {time.monotonic() - t0:.1f}s; {len(session.items)} tests, {len(cpus)} carril(es)", flush=True)
    try:
        while cola or activos:
            while cola and libres:
                item, rep = cola.popleft()
                carril, cpu = libres.popleft()
                sys.stdout.flush()
                sys.stderr.flush()
                # Un archivo en memoria y no una tubería: el padre lo lee cuando el hijo terminó
                salida = os.memfd_create("qa_motor")
                pid = os.fork()
                if pid == 0:
                    _hijo(session, item, rep, carril, cpu, conexion, plan, salida, previos_f)
                activos[os.pidfd_open(pid)] = (pid, item, rep, (carril, cpu), salida,
                                               time.monotonic() + limite if limite > 0 else None)
            vencen = [a[5] for a in activos.values() if a[5] is not None]
            espera = max(0.0, min(vencen) - time.monotonic()) if vencen else None
            listos = select.select(list(activos), [], [], espera)[0]
            if not listos:
                ahora = time.monotonic()
                for fd, (pid, item, rep, lugar, salida, vence) in list(activos.items()):
                    if vence is not None and vence <= ahora:
                        vencidos.add(item.nodeid)
                        os.kill(pid, signal.SIGKILL)
                        activos[fd] = (pid, item, rep, lugar, salida, None)
                continue
            for fd in listos:
                pid, item, rep, lugar, salida, _ = activos.pop(fd)
                os.close(fd)
                _, estado = os.waitpid(pid, 0)
                libres.append(lugar)
                hechas += 1
                resumen = _leer(salida)
                if resumen and resumen["fila"]:
                    filas[rep, orden[item.nodeid]] = resumen.pop("fila")
                if os.waitstatus_to_exitcode(estado) != 0:
                    fallidos.add(item.nodeid)
                if politica.otra(item.nodeid, resumen):
                    cola.append((item, rep + 1))
                else:
                    terminados += 1
                    finales[resumen["firma"][0] if resumen else "ERROR"] += 1
                    if resumen is None:   # sin fila: la agrega el script, con este mensaje
                        motivo = (f"superó el límite de {limite:g} s" if item.nodeid in vencidos else
                                  f"su proceso terminó con código {os.waitstatus_to_exitcode(estado)}")
                        print(f"\nERROR {item.nodeid} - {motivo}", flush=True)
                    elif resumen["firma"][0] == "FAILED":
                        mensaje = filas.get((rep, orden[item.nodeid]), {}).get("mensaje_error", "")
                        print(f"\nFAILED {item.nodeid} - {mensaje[:300]}", flush=True)
                pct = 100 * terminados // len(session.items) // PASO * PASO
                if total and dicho != pct < 100:   # el 100 lo informa el script al guardar el commit
                    dicho = pct
                    _progreso(base + pct, total)
    finally:
        for fd, (pid, *_resto) in activos.items():
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except OSError:
                pass
        shutil.rmtree(plan["_tmp"], ignore_errors=True)
        _borrar_bd(conexion, plan, len(cpus))

    session.testsfailed += len(fallidos)
    for plugin in _conftests(config, "resultados_pruebas")[:1]:
        plugin.resultados_pruebas.clear()
        plugin.resultados_pruebas.update((k, filas[k]) for k in sorted(filas))
    _guardar(plan.get("resultados"), {n: h[-1]["firma"] for n, h in politica.historial.items() if h[-1]})
    if plan.get("reducidos"):
        with open(plan["reducidos"], "w", encoding="utf-8") as f:
            f.writelines(n + "\n" for n in politica.reducidos)
    print("\nqa_motor: total " + " ".join(f"{r}={finales[r]}" for r in ("PASSED", "FAILED", "ERROR", "SKIPPED"))
          + f" ejecuciones={hechas}")
    print(f"qa_motor: {hechas} ejecuciones de {len(session.items)} tests en {time.monotonic() - t0:.1f}s; "
          f"{len(politica.reducidos)} no dependen de lo cambiado", flush=True)
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    if reporter is not None:
        config.pluginmanager.unregister(reporter)
    return True


if pytest is not None:
    @pytest.hookimpl(tryfirst=True)
    def pytest_runtestloop(session):
        return _bucle(session)


def _leer(salida):
    """Lo que dejó el hijo, o None si murió antes de terminar."""
    with os.fdopen(salida, "rb") as f:
        f.seek(0)
        datos = f.read()
    try:
        return json.loads(datos) if datos else None
    except ValueError:
        return None


def _borrar_bd(conexion, plan, carriles):
    if conexion is None:
        return
    import qa_bd

    try:
        with qa_bd._conexion_admin(conexion.settings_dict) as admin:
            for nombre in [plan["plantilla"], *(f"{CLON}_{n}" for n in range(carriles))]:
                admin.execute(f"DROP DATABASE IF EXISTS {qa_bd._ident(nombre)} WITH (FORCE)")
    except Exception as exc:
        print(f"qa_motor: no se pudieron borrar las BD de prueba: {exc!r}", file=sys.stderr)


def _progreso(hechas, total):
    try:
        os.write(3, f">> Progreso: {hechas}/{total}\n".encode())
    except OSError:
        pass


def _guardar(ruta, datos):
    if ruta:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False)


# ---------------------------------- script ----------------------------------
def _filas(directorio):
    csv.field_size_limit(10**9)
    for raiz, _, archivos in os.walk(directorio):
        for a in archivos:
            if a.endswith(".csv"):
                with open(os.path.join(raiz, a), encoding="utf-8-sig", newline="") as f:
                    yield from csv.DictReader(f)


def previos(directorio, sha, salida):
    """Último resultado de cada test en un commit; PASSED si pasó alguna vez."""
    res, sha = {}, sha.lower()
    for r in _filas(directorio):
        v = (r.get("git_version") or "").strip().lower()
        if len(v) >= 6 and (sha.startswith(v) or v.startswith(sha)):
            n = r["ruta_completa"]
            if res.get(n, [""])[0] != "PASSED":
                res[n] = firma(r["resultado_final"].strip().upper(), r["mensaje_error"])
    _guardar(salida, res)


def inestables(directorio, salida):
    vistos = {}
    for r in _filas(directorio):
        vistos.setdefault((r["ruta_completa"], r["git_version"]), set()).add(r["resultado_final"].strip().upper())
    _guardar(salida, sorted({n for (n, _), s in vistos.items() if len(s) > 1}))


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "previos":
        previos(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "inestables":
        inestables(*sys.argv[2:])
    else:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
