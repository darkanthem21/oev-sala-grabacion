import csv
import gc
import os
import re
import subprocess
import time
import tracemalloc
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext


def get_git_revision_hash():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], stderr=subprocess.DEVNULL).decode('ascii').strip()
    except Exception:
        return ''


# tracemalloc encarece cada asignación: con él activo los tiempos salen inflados.
# El runner QA lo pide solo en una repetición (QA_MEMORIA=0 en las demás).
MEDIR_MEMORIA = os.environ.get("QA_MEMORIA", "1") == "1"

# Diccionario para ir consolidando los resultados por cada test a través de sus fases
resultados_pruebas = {}


def pytest_configure(config):
    """
    Hasher de contraseñas rápido solo para las pruebas.

    El hasher por defecto de Django 5.2 (PBKDF2, 1.000.000 de iteraciones) tarda
    ~0,46 s por hash y cada creación de usuario o inicio de sesión hace uno: en
    US-01 era el 85 % del tiempo de CPU y casi toda la `duracion_ejecucion` medida,
    tapando cualquier variación del código propio. MD5 deja intacto el flujo de
    autenticación (mismos resultados y mismas consultas) y hace que las métricas
    midan el código de la aplicación y no el costo fijo de la configuración de
    seguridad. Nunca usar fuera de las pruebas.
    """
    from django.conf import settings
    from django.contrib.auth.hashers import get_hashers, get_hashers_by_algorithm

    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    get_hashers.cache_clear()
    get_hashers_by_algorithm.cache_clear()


@pytest.fixture(scope="session", autouse=True)
def preparar_entorno_pruebas(django_db_setup):
    """
    Inicializa el entorno una sola vez por sesión antes del primer test:
    - Ejecuta django_db_setup (creación de BD y migraciones).
    - Precalienta URLs, middlewares y motores de templates de Django para evitar
      que el primer test pague la carga perezosa en Call y en tracemalloc.
    """
    from django.template import engines
    from django.test.client import ClientHandler
    from django.urls import get_resolver

    resolver = get_resolver()
    _ = resolver.url_patterns
    _ = resolver.reverse_dict

    ClientHandler().load_middleware()
    engines.all()

def obtener_archivo_csv(marcadores_str):
    """
    Determina el nombre del archivo CSV basado en los marcadores de historia de usuario.
    Ejemplo: 'us01' -> '1-us-01.csv'
    Si no hay marcadores de usuario válidos, retorna 'otros.csv'.
    """
    if not marcadores_str:
        return 'otros.csv'
    marcadores = [m.strip() for m in marcadores_str.split(',')]
    match = re.search(r'us(\d+)', ','.join(marcadores), re.IGNORECASE)
    if match:
        numero = int(match.group(1))
        return f'1-us-{numero:02d}.csv'
    return 'otros.csv'


class FasesTest:
    """
    Delimita setup, ejecucion, verificacion y teardown dentro del cuerpo de un
    test para que cada caso sea autocontenido y editable in situ, aislando la
    medición de tiempo, consultas SQL y memoria a la fase de ejecución.

    Memoria: con varios bloques de ejecución, el pico es el mayor de los bloques
    y la memoria final es la suma de lo que cada bloque deja retenido.
    """

    def __init__(self):
        self.duraciones = {
            'ejecucion': 0.0,
            'verificacion': 0.0,
        }
        self.consultas_ejecucion = []
        self.memoria_peak = 0
        self.memoria_final = 0
        self._profundidad_ejecucion = 0
        self.usado = False

    @contextmanager
    def _medir(self, nombre):
        self.usado = True
        if nombre not in self.duraciones:
            yield
            return
        gc_activo = gc.isenabled()
        if gc_activo:
            gc.collect()
            gc.disable()
        t0 = time.process_time()
        try:
            yield
        finally:
            self.duraciones[nombre] += time.process_time() - t0
            if gc_activo:
                gc.enable()

    def setup(self):
        return self._medir('setup')

    @contextmanager
    def ejecucion(self):
        es_externo = self._profundidad_ejecucion == 0
        self._profundidad_ejecucion += 1
        inicio_consultas = len(connection.queries_log) if es_externo else None
        rastrear_memoria = es_externo and MEDIR_MEMORIA and not tracemalloc.is_tracing()
        if rastrear_memoria:
            gc.collect()
            tracemalloc.start()
        try:
            with self._medir('ejecucion'):
                yield
        finally:
            self._profundidad_ejecucion -= 1
            if rastrear_memoria:
                gc.collect()
                actual, pico = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                self.memoria_peak = max(self.memoria_peak, pico)
                self.memoria_final += actual
            if es_externo:
                fin_consultas = len(connection.queries_log)
                self.consultas_ejecucion.extend(
                    list(connection.queries_log)[inicio_consultas:fin_consultas]
                )

    def verificacion(self):
        return self._medir('verificacion')

    def teardown(self):
        return self._medir('teardown')


@pytest.fixture
def fases(request):
    tracker = FasesTest()
    request.node._fases_test = tracker
    return tracker


@pytest.fixture(autouse=True)
def recolectar_metricas(request, db):
    """
    Fixture invisible que envuelve cada test y captura sus consultas SQL y su
    memoria. Si el test usa `fases`, ambas salen solo de `fases.ejecucion()`;
    si no, abarcan el test completo.
    """
    usa_fases = 'fases' in request.fixturenames
    medir_test_completo = MEDIR_MEMORIA and not usa_fases
    if medir_test_completo:
        gc.collect()
        tracemalloc.start()
    with CaptureQueriesContext(connection) as ctx:
        yield  # Aquí se ejecuta el test real

    current = peak = 0
    if medir_test_completo:
        gc.collect()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    tracker = getattr(request.node, '_fases_test', None)
    if tracker and tracker.usado:
        current, peak = tracker.memoria_final, tracker.memoria_peak
    queries = tracker.consultas_ejecucion if (tracker and tracker.usado) else ctx.captured_queries
    total_queries = len(queries)

    # Cálculos de rendimiento de DB
    tiempo_db_total = sum(float(q.get('time', 0)) for q in queries)
    consulta_mas_lenta = max((float(q.get('time', 0)) for q in queries), default=0.0)
    tiempo_db_promedio = (tiempo_db_total / total_queries) if total_queries > 0 else 0.0

    # Detección simple de N+1 (consultas SQL exactamente idénticas)
    sql_unicos = set(q.get('sql') for q in queries)
    consultas_duplicadas = total_queries - len(sql_unicos)

    # Conteo por tipo de operación SQL (Lectura vs Escritura)
    consultas_lectura = sum(1 for q in queries if q.get('sql', '').strip().upper().startswith('SELECT'))
    consultas_escritura = sum(1 for q in queries if q.get('sql', '').strip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')))

    # Inyectamos las métricas en el nodo del test
    request.node.metricas_rendimiento = {
        'consultas_db': total_queries,
        'consultas_lectura': consultas_lectura,
        'consultas_escritura': consultas_escritura,
        'tiempo_db_total_s': round(tiempo_db_total, 4),
        'tiempo_db_promedio_s': round(tiempo_db_promedio, 4),
        'consulta_mas_lenta_s': round(consulta_mas_lenta, 4),
        'consultas_duplicadas': consultas_duplicadas,
        'memoria_peak_mb': round(peak / (1024 * 1024), 3) if MEDIR_MEMORIA else '',
        'memoria_final_mb': round(current / (1024 * 1024), 3) if MEDIR_MEMORIA else ''
    }


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    """Aísla el GC y mide tiempo de CPU en tests que no usan la fixture `fases`."""
    if 'fases' in getattr(item, 'fixturenames', ()):
        yield
        return
    gc_activo = gc.isenabled()
    if gc_activo:
        gc.collect()
        gc.disable()
    t0 = time.process_time()
    try:
        yield
    finally:
        item._duracion_cpu_call = time.process_time() - t0
        if gc_activo:
            gc.enable()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Atrapa el resultado de la prueba y consolida tiempos de setup/ejecucion/verificacion/teardown
    (combinando las fixtures de función de pytest con los bloques `fases` del test,
    excluyendo fixtures de sesión/módulo como django_db_setup).
    """
    outcome = yield
    reporte = outcome.get_result()

    nodeid = item.nodeid

    if nodeid not in resultados_pruebas:
        marcadores = [m.name for m in item.iter_markers() if not m.name.startswith('_')]
        resultados_pruebas[nodeid] = {
            'fecha_ejecucion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'modulo_archivo': item.fspath.basename,
            'ruta_completa': nodeid,
            'nombre_caso_prueba': item.name,
            'marcadores': ", ".join(marcadores),
            'resultado_final': 'PASSED',
            'mensaje_error': '',
            'duracion_ejecucion': 0.0,
            'duracion_verificacion': 0.0,
            'consultas_db': 0,
            'consultas_lectura': 0,
            'consultas_escritura': 0,
            'tiempo_db_total_s': 0.0,
            'tiempo_db_promedio_s': 0.0,
            'consulta_mas_lenta_s': 0.0,
            'consultas_duplicadas': 0,
            'memoria_peak_mb': 0.0,
            'memoria_final_mb': 0.0
        }

    registro = resultados_pruebas[nodeid]
    tracker = getattr(item, '_fases_test', None)

    if reporte.when == 'call':
        if tracker and tracker.usado:
            registro['duracion_ejecucion'] = round(tracker.duraciones['ejecucion'], 4)
            registro['duracion_verificacion'] = round(tracker.duraciones['verificacion'], 4)
        else:
            duracion_cpu = getattr(item, '_duracion_cpu_call', reporte.duration)
            registro['duracion_ejecucion'] = round(duracion_cpu, 4)
            registro['duracion_verificacion'] = 0.0
    elif reporte.when == 'teardown':
        metricas = getattr(item, 'metricas_rendimiento', {})
        registro['consultas_db'] = metricas.get('consultas_db', 0)
        registro['consultas_lectura'] = metricas.get('consultas_lectura', 0)
        registro['consultas_escritura'] = metricas.get('consultas_escritura', 0)
        registro['tiempo_db_total_s'] = metricas.get('tiempo_db_total_s', 0.0)
        registro['tiempo_db_promedio_s'] = metricas.get('tiempo_db_promedio_s', 0.0)
        registro['consulta_mas_lenta_s'] = metricas.get('consulta_mas_lenta_s', 0.0)
        registro['consultas_duplicadas'] = metricas.get('consultas_duplicadas', 0)
        registro['memoria_peak_mb'] = metricas.get('memoria_peak_mb', 0.0)
        registro['memoria_final_mb'] = metricas.get('memoria_final_mb', 0.0)

    if reporte.outcome != 'passed':
        if registro['resultado_final'] != 'FAILED':
            registro['resultado_final'] = reporte.outcome.upper()

        if reporte.outcome == 'failed' and call.excinfo:
            error_str = str(call.excinfo.value).split('\n')[0]
            registro['mensaje_error'] = f"{call.excinfo.type.__name__}: {error_str}"


def pytest_sessionfinish(session, exitstatus):
    """
    Genera los archivos CSV separados por historia de usuario.
    """
    if not resultados_pruebas:
        return

    directorio_destino = Path(__file__).parent.parent / "docs" / "tests"
    directorio_destino.mkdir(parents=True, exist_ok=True)

    campos = [
        'fecha_ejecucion',
        'modulo_archivo',
        'nombre_caso_prueba',
        'resultado_final',
        'mensaje_error',
        'duracion_ejecucion',
        'duracion_verificacion',
        'consultas_db',
        'consultas_lectura',
        'consultas_escritura',
        'tiempo_db_total_s',
        'tiempo_db_promedio_s',
        'consulta_mas_lenta_s',
        'consultas_duplicadas',
        'memoria_peak_mb',
        'memoria_final_mb',
        'marcadores',
        'ruta_completa',
        'git_version'
    ]

    agrupados = {}
    git_version = get_git_revision_hash()

    for resultado in resultados_pruebas.values():
        resultado['git_version'] = git_version
        archivo = obtener_archivo_csv(resultado['marcadores'])
        if archivo not in agrupados:
            agrupados[archivo] = []
        agrupados[archivo].append(resultado)

    for nombre_archivo, resultados in agrupados.items():
        csv_path = directorio_destino / nombre_archivo

        historial = []
        if csv_path.exists():
            with open(csv_path, mode='r', encoding='utf-8') as archivo_csv:
                lector = csv.DictReader(archivo_csv)
                if lector.fieldnames == campos:
                    historial = list(lector)
                    
        historial.extend(resultados)

        with open(csv_path, mode='w', newline='', encoding='utf-8') as archivo_csv:
            escritor = csv.DictWriter(
                archivo_csv,
                fieldnames=campos,
                quoting=csv.QUOTE_ALL
            )
            escritor.writeheader()
            escritor.writerows(historial)


# ---------------------------------------------------------------------------
# Soporte para tests "pendientes de decisión"
# ---------------------------------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--run-decision-pendiente",
        action="store_true",
        default=False,
        help=(
            "Ejecuta también los tests marcados con @pytest.mark.decision_pendiente. "
            "Por defecto se saltan."
        ),
    )

def pytest_collection_modifyitems(config, items):
    """
    Auto-skip de los tests marcados @pytest.mark.decision_pendiente,
    salvo que se pase --run-decision-pendiente.
    """
    if config.getoption("--run-decision-pendiente"):
        return
    skip = pytest.mark.skip(reason="Decisión de equipo pendiente (ver marcador decision_pendiente)")
    for item in items:
        if "decision_pendiente" in item.keywords:
            item.add_marker(skip)