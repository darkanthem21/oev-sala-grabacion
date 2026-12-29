"""
qa_fork.py - Plugin de pytest del runner QA: un proceso por test sin pagar el arranque.

Con QA_FORK=1, pytest arranca una sola vez por commit y repetición: importa
Django, configura los plugins y colecciona los tests pedidos. Después, en vez de
ejecutarlos en orden, hace os.fork() por cada test. El hijo ejecuta ese único
test como lo haría un proceso pytest recién lanzado con ese nodeid, escribe sus
métricas (pytest_sessionfinish de conftest.py) y termina. El padre espera al
hijo y sigue con el siguiente.

Lo que el hijo recibe del padre es lo mismo que un proceso nuevo tiene después
de colectar y antes del primer test: el padre no ejecuta ningún test, no abre la
BD y no corre fixtures. Las fixtures de sesión (BD de prueba, calentamiento de
URLs y plantillas) corren en cada hijo, como en un proceso nuevo.

Para que el hijo no pague dentro de lo medido el copy-on-write de la memoria
heredada, al nacer fuerza la copia de todas sus páginas privadas escribibles
(MADV_POPULATE_WRITE). Así su memoria queda propia, igual que en un proceso que
la creó él mismo.

Variables:
  QA_FORK=1           activa el plugin (sin ella pytest se comporta como siempre).
  QA_FORK_TIMEOUT=N   segundos máximos por test (0 = sin límite); el hijo que se
                      pasa recibe SIGTERM, como con `timeout`, y no deja fila.
"""
import ctypes
import gc
import os
import random
import select
import signal
import sys

import pytest

MADV_POPULATE_WRITE = 23  # Linux >= 5.14
_ESPECIALES = ("[vsyscall]", "[vvar]", "[vvar_vclock]", "[vdso]")


def _activo(config):
    return os.environ.get("QA_FORK", "").strip() == "1" and not config.option.collectonly


def _privatizar_memoria():
    """Copia ya todas las páginas privadas escribibles heredadas del padre."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        libc.madvise.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
        with open("/proc/self/maps") as maps:
            regiones = maps.read().splitlines()
    except OSError:
        return False
    for linea in regiones:
        partes = linea.split()
        if len(partes) < 2:
            continue
        perms = partes[1]
        nombre = partes[5] if len(partes) > 5 else ""
        if perms[1] != "w" or perms[3] != "p" or nombre in _ESPECIALES:
            continue
        ini, fin = (int(x, 16) for x in partes[0].split("-"))
        libc.madvise(ini, fin - ini, MADV_POPULATE_WRITE)
    return True


def _hijo(session, item, fallos_previos):
    """Ejecuta un único test como un proceso pytest con ese nodeid. No vuelve."""
    estado = 1
    try:
        _privatizar_memoria()
        # Un proceso nuevo siembra random desde el sistema; heredar el estado del
        # padre haría que todos los hijos sacaran la misma secuencia.
        random.seed()
        config = session.config
        reporter = config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            # El resumen del hijo cuenta solo su test (sin errores de colección
            # ni deseleccionados del padre) y su duración desde que nació.
            reporter.stats.clear()
            reporter._session_start = type(reporter._session_start)()
        bd = config.pluginmanager.get_plugin("qa_bd")
        if bd is not None and hasattr(bd, "clonar_diferido"):
            bd.clonar_diferido(config)
        item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
        estado = 1 if session.testsfailed > fallos_previos else 0
        session.exitstatus = estado
        config.hook.pytest_sessionfinish(session=session, exitstatus=estado)
        config._ensure_unconfigure()
    except BaseException as exc:  # noqa: BLE001 - el hijo nunca vuelve al bucle del padre
        try:
            print(f"qa_fork: el proceso de {item.nodeid} terminó con {exc!r}", file=sys.stderr)
        except Exception:
            pass
        estado = 2 if estado == 0 else estado
    finally:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(estado)


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    config = session.config
    if not _activo(config):
        return None
    if session.testsfailed and not config.option.continue_on_collection_errors:
        raise session.Interrupted(
            f"{session.testsfailed} error{'s' if session.testsfailed != 1 else ''} during collection"
        )

    limite = float(os.environ.get("QA_FORK_TIMEOUT", "0") or 0)
    # El padre nunca abre la BD, pero por si un plugin lo hizo: cada hijo abre la suya
    try:
        from django.db import connections

        connections.close_all()
    except Exception:
        pass

    fallos_previos = session.testsfailed
    fallidos = 0
    for item in session.items:
        sys.stdout.flush()
        sys.stderr.flush()
        gc.collect()
        pid = os.fork()
        if pid == 0:
            _hijo(session, item, fallos_previos)
        try:
            codigo, vencido = _esperar_hijo(pid, limite)
        except BaseException:
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except OSError:
                pass
            raise
        if vencido:
            print(f"\nqa_fork: {item.nodeid} superó QA_FORK_TIMEOUT={limite:g}s y se terminó.", flush=True)
        if codigo != 0:
            fallidos += 1

    session.testsfailed += fallidos
    # El resumen ya lo escribió cada hijo; el padre no agrega uno con 0 tests
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    if reporter is not None:
        config.pluginmanager.unregister(reporter)
    return True


def _esperar_hijo(pid, limite):
    """Espera al hijo. Con límite, al vencer le envía SIGTERM (y SIGKILL si no
    termina en 10 s). Devuelve (código de salida, venció)."""
    if limite <= 0:
        _, estado = os.waitpid(pid, 0)
        return os.waitstatus_to_exitcode(estado), False
    fd = os.pidfd_open(pid)
    try:
        listo, _, _ = select.select([fd], [], [], limite)
        vencido = not listo
        if vencido:
            os.kill(pid, signal.SIGTERM)
            listo, _, _ = select.select([fd], [], [], 10)
            if not listo:
                os.kill(pid, signal.SIGKILL)
        _, estado = os.waitpid(pid, 0)
        return os.waitstatus_to_exitcode(estado), vencido
    finally:
        os.close(fd)
