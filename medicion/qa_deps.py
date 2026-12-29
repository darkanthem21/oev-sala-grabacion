"""
qa_deps.py - Plugin de pytest del runner QA: registra de qué depende cada test.

Con QA_DEPS_SALIDA=<archivo>, por cada test que termina sin errores agrega al
archivo una línea JSON:

  {"nodeid": ..., "archivos": [...], "plantillas": [...], "tablas_ok": true|false}

  archivos    archivos .py del proyecto (rutas relativas a la raíz del repo) con
              código que se ejecutó durante el test, incluidas sus fixtures de
              sesión, más los archivos que definen los modelos de las tablas que
              tocaron sus consultas SQL.
  plantillas  plantillas renderizadas (rutas relativas a la raíz del repo).
  tablas_ok   false si no se pudieron leer las consultas: entonces el test se
              considera dependiente de todos los modelos.

El runner usa estas dependencias para decidir qué tests no se ven afectados por
los archivos que cambió un commit (qa_cambios.py). Solo debe activarse en una
repetición que no mide memoria: sys.monitoring y el registro de consultas
cuestan unos microsegundos por función nueva y por consulta.

Sin QA_DEPS_SALIDA (o en Python < 3.12, sin sys.monitoring) no hace nada y el
runner trata a todos los tests como afectados.
"""
import json
import os
import re
import sys

import pytest

_IDENT = re.compile(r'"([^"]+)"')
_CO_OPTIMIZED = 0x1


def _salida():
    return os.environ.get("QA_DEPS_SALIDA", "").strip()


class _Captura:
    def __init__(self, raiz, raiz_real):
        self.raiz = raiz_real + os.sep
        # Prefijos con los que puede aparecer un archivo del repo (con y sin enlaces)
        self.prefijos = tuple({raiz + os.sep, raiz_real + os.sep})
        self.archivos = set()
        self.plantillas = set()
        self.sql = []
        self.tool = None
        self.wrapper_ctx = None
        self.tablas_ok = True
        self.error = False

    # --- código ejecutado -----------------------------------------------------
    def _al_empezar(self, code, offset):
        # Solo funciones: el cuerpo de un módulo o de una clase corre al importarse
        # (casi siempre al colectar o al precalentar), y lo que deja en el módulo
        # lo cubre el cierre de importaciones de qa_cambios.py
        nombre = code.co_filename
        if code.co_flags & _CO_OPTIMIZED and nombre.startswith(self.prefijos):
            self.archivos.add(nombre)
        return sys.monitoring.DISABLE

    def iniciar(self):
        mon = getattr(sys, "monitoring", None)
        if mon is None:
            self.error = True
            return
        for tool in (5, 4, 3):
            if mon.get_tool(tool) is None:
                self.tool = tool
                break
        if self.tool is None:
            self.error = True
            return
        mon.use_tool_id(self.tool, "qa_deps")
        mon.register_callback(self.tool, mon.events.PY_START, self._al_empezar)
        mon.set_events(self.tool, mon.events.PY_START)
        try:
            from django.test.signals import template_rendered

            template_rendered.connect(self._al_renderizar, dispatch_uid="qa_deps")
        except Exception:
            self.error = True
        try:
            from django.db import connection

            self.wrapper_ctx = connection.execute_wrapper(self._al_consultar)
            self.wrapper_ctx.__enter__()
        except Exception:
            self.tablas_ok = False

    def detener(self):
        mon = getattr(sys, "monitoring", None)
        if mon is not None and self.tool is not None:
            mon.set_events(self.tool, 0)
            mon.register_callback(self.tool, mon.events.PY_START, None)
            mon.free_tool_id(self.tool)
        try:
            from django.test.signals import template_rendered

            template_rendered.disconnect(dispatch_uid="qa_deps")
        except Exception:
            pass
        if self.wrapper_ctx is not None:
            try:
                self.wrapper_ctx.__exit__(None, None, None)
            except Exception:
                # Otra conexión (otro hilo) o ya cerrada: el wrapper muere con ella
                pass

    # --- plantillas y consultas -----------------------------------------------
    def _al_renderizar(self, sender, template=None, **kwargs):
        origen = getattr(template, "origin", None)
        nombre = getattr(origen, "name", None)
        # Las plantillas de Django o de librerías (fuera del repo) no cambian entre commits
        if isinstance(nombre, str) and nombre.startswith(self.prefijos):
            self.plantillas.add(nombre)

    def _al_consultar(self, execute, sql, params, many, context):
        self.sql.append(sql)
        return execute(sql, params, many, context)

    # --- resultado ------------------------------------------------------------
    def _archivos_de_tablas(self):
        try:
            from django.apps import apps
        except Exception:
            self.tablas_ok = False
            return set()
        tablas = {}
        for modelo in apps.get_models(include_auto_created=True):
            mod = sys.modules.get(modelo.__module__)
            ruta = getattr(mod, "__file__", None)
            if ruta:
                tablas.setdefault(modelo._meta.db_table, set()).add(os.path.realpath(ruta))
        usados = set()
        for sql in self.sql:
            if not isinstance(sql, str):
                self.tablas_ok = False
                continue
            for ident in _IDENT.findall(sql):
                usados.update(tablas.get(ident, ()))
        return {r for r in usados if r.startswith(self.raiz)}

    def resultado(self, nodeid):
        quitar = len(self.raiz)
        archivos = {os.path.realpath(a) for a in self.archivos} | self._archivos_de_tablas()
        return {
            "nodeid": nodeid,
            "archivos": sorted(a[quitar:] for a in archivos if a.startswith(self.raiz)),
            "plantillas": sorted(os.path.realpath(p)[quitar:] for p in self.plantillas
                                 if os.path.realpath(p).startswith(self.raiz)),
            "tablas_ok": self.tablas_ok,
        }


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    salida = _salida()
    if not salida:
        yield
        return
    raiz = os.path.abspath(str(item.config.rootpath))
    captura = _Captura(raiz, os.path.realpath(raiz))
    captura.iniciar()
    fallo = []
    item._qa_deps_fallo = fallo
    try:
        yield
    finally:
        captura.detener()
    if captura.error or fallo:
        return
    linea = json.dumps(captura.resultado(item.nodeid), ensure_ascii=False) + "\n"
    fd = os.open(salida, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, linea.encode("utf-8"))
    finally:
        os.close(fd)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    fallo = getattr(item, "_qa_deps_fallo", None)
    if fallo is None:
        return
    rep = resultado.get_result()
    # Un test que falla o da error puede no haber recorrido su camino normal:
    # sin dependencias registradas, el runner lo trata como afectado.
    if rep.failed:
        fallo.append(call.when)
