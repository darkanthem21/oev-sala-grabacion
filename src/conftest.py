import csv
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


# Política de reemplazo: Cantidad máxima de filas (tests) a conservar en el historial
MAX_RESULTADOS = 1000

# Diccionario para ir consolidando los resultados por cada test a través de sus fases
resultados_pruebas = {}

# ---------------------------------------------------------------------------
# Medición directa de fixtures de función (excluye costos de sesión/módulo)
# ---------------------------------------------------------------------------
_estado_entorno = {
    'item_actual': None,
    'profundidad_setup': 0,
    't0_setup': None,
    'profundidad_teardown': 0,
    't0_teardown': None,
}


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_setup(item):
    """Inicializa el acumulador de tiempo de fixtures de función para la fase setup."""
    item._duracion_function_setup = 0.0
    _estado_entorno['item_actual'] = item
    _estado_entorno['profundidad_setup'] = 0
    _estado_entorno['t0_setup'] = None
    try:
        yield
    finally:
        _estado_entorno['item_actual'] = None


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_teardown(item, nextitem):
    """Inicializa el acumulador de tiempo de fixtures de función para la fase teardown."""
    item._duracion_function_teardown = 0.0
    _estado_entorno['item_actual'] = item
    _estado_entorno['profundidad_teardown'] = 0
    _estado_entorno['t0_teardown'] = None
    try:
        yield
    finally:
        _estado_entorno['item_actual'] = None


@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    """
    Mide setup y teardown únicamente de las fixtures con scope='function'.
    Al medir en positivo, las fixtures de sesión/módulo (como django_db_setup
    y preparar_entorno_pruebas) quedan excluidas incluso si este conftest.py
    vive en un subdirectorio respecto a pytest.ini.
    """
    es_funcion = fixturedef.scope == 'function'
    item = _estado_entorno['item_actual']
    medir_setup = es_funcion and item is not None

    iniciado = [False]

    def _inicio_teardown():
        if _estado_entorno['item_actual'] is None:
            return
        if _estado_entorno['profundidad_teardown'] == 0:
            _estado_entorno['t0_teardown'] = time.perf_counter()
        _estado_entorno['profundidad_teardown'] += 1
        iniciado[0] = True

    def _fin_teardown():
        if not iniciado[0]:
            return
        _estado_entorno['profundidad_teardown'] -= 1
        if _estado_entorno['profundidad_teardown'] == 0:
            item_td = _estado_entorno['item_actual']
            t0_td = _estado_entorno['t0_teardown']
            _estado_entorno['t0_teardown'] = None
            if item_td is not None and t0_td is not None:
                item_td._duracion_function_teardown += time.perf_counter() - t0_td

    if es_funcion:
        # Registrado antes del yield: por orden LIFO corre DESPUÉS del teardown real de la fixture.
        request.addfinalizer(_fin_teardown)

    if medir_setup:
        if _estado_entorno['profundidad_setup'] == 0:
            _estado_entorno['t0_setup'] = time.perf_counter()
        _estado_entorno['profundidad_setup'] += 1

    try:
        yield
    finally:
        if es_funcion:
            # Registrado después del yield: por orden LIFO corre ANTES del teardown real de la fixture.
            request.addfinalizer(_inicio_teardown)

        if medir_setup:
            _estado_entorno['profundidad_setup'] -= 1
            if _estado_entorno['profundidad_setup'] == 0:
                t0_s = _estado_entorno['t0_setup']
                _estado_entorno['t0_setup'] = None
                if t0_s is not None:
                    item._duracion_function_setup += time.perf_counter() - t0_s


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
    test para que cada caso sea autocontenido y editable in situ, conservando
    la separación real de las cuatro fases en el CSV.
    """

    def __init__(self):
        self.duraciones = {
            'setup': 0.0,
            'ejecucion': 0.0,
            'verificacion': 0.0,
            'teardown': 0.0,
        }
        self.consultas_ejecucion = []
        self._profundidad_ejecucion = 0
        self.usado = False

    @contextmanager
    def _medir(self, nombre):
        self.usado = True
        t0 = time.perf_counter()
        try:
            yield
        finally:
            self.duraciones[nombre] += time.perf_counter() - t0

    def setup(self):
        return self._medir('setup')

    @contextmanager
    def ejecucion(self):
        es_externo = self._profundidad_ejecucion == 0
        self._profundidad_ejecucion += 1
        inicio_consultas = len(connection.queries_log) if es_externo else None
        try:
            with self._medir('ejecucion'):
                yield
        finally:
            self._profundidad_ejecucion -= 1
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
    Fixture invisible que envuelve cada test. Inicia el rastreo de memoria
    y captura las consultas SQL efectuadas durante la prueba.
    """
    tracemalloc.start()
    with CaptureQueriesContext(connection) as ctx:
        yield  # Aquí se ejecuta el test real

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracker = getattr(request.node, '_fases_test', None)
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
        'memoria_peak_mb': round(peak / (1024 * 1024), 3),
        'memoria_final_mb': round(current / (1024 * 1024), 3)
    }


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
            'duracion_setup': 0.0,
            'duracion_ejecucion': 0.0,
            'duracion_verificacion': 0.0,
            'duracion_teardown': 0.0,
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
    d_py = item.__dict__.setdefault('_duracion_pytest', {'setup': 0.0, 'call': 0.0, 'teardown': 0.0})
    tracker = getattr(item, '_fases_test', None)

    if reporte.when == 'setup':
        d_py['setup'] = getattr(item, '_duracion_function_setup', 0.0)
        registro['duracion_setup'] = round(d_py['setup'], 4)
    elif reporte.when == 'call':
        d_py['call'] = reporte.duration
        if tracker and tracker.usado:
            extra_setup = tracker.duraciones['setup']
            extra_teardown = tracker.duraciones['teardown']
            registro['duracion_setup'] = round(d_py['setup'] + extra_setup, 4)
            registro['duracion_ejecucion'] = round(tracker.duraciones['ejecucion'], 4)
            registro['duracion_verificacion'] = round(tracker.duraciones['verificacion'], 4)
            registro['duracion_teardown'] = round(d_py['teardown'] + extra_teardown, 4)
        else:
            registro['duracion_ejecucion'] = round(d_py['call'], 4)
            registro['duracion_verificacion'] = 0.0
    elif reporte.when == 'teardown':
        d_py['teardown'] = getattr(item, '_duracion_function_teardown', 0.0)
        extra_teardown = tracker.duraciones['teardown'] if (tracker and tracker.usado) else 0.0
        registro['duracion_teardown'] = round(d_py['teardown'] + extra_teardown, 4)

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
        'duracion_setup',
        'duracion_ejecucion',
        'duracion_verificacion',
        'duracion_teardown',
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
        historial = historial[-MAX_RESULTADOS:]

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