import csv
import pytest
import tracemalloc
import subprocess
import re
from datetime import datetime
from pathlib import Path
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

    queries = ctx.captured_queries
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
    Atrapa el resultado de la prueba.
    """
    outcome = yield
    reporte = outcome.get_result()

    nodeid = item.nodeid

    if nodeid not in resultados_pruebas:
        marcadores = [m.name for m in item.iter_markers() if not m.name.startswith('_')]
        # NOTA: la descripción del test ya NO se captura aquí.
        # Ahora vive en el .md de la historia de usuario, en la sección
        # "## Descripciones de Implementación". La herramienta qa-metricas.html
        # la lee de ahí. El CSV ya no contiene 'descripcion_test'.
        resultados_pruebas[nodeid] = {
            'fecha_ejecucion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'modulo_archivo': item.fspath.basename,
            'ruta_completa': nodeid,
            'nombre_caso_prueba': item.name,
            'marcadores': ", ".join(marcadores),
            'resultado_final': 'PASSED',
            'mensaje_error': '',
            'duracion_setup': 0.0,
            'duracion_call': 0.0,
            'duracion_teardown': 0.0,
            'duracion_total': 0.0,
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

    if reporte.when == 'setup':
        registro['duracion_setup'] = round(reporte.duration, 4)
    elif reporte.when == 'call':
        registro['duracion_call'] = round(reporte.duration, 4)
    elif reporte.when == 'teardown':
        registro['duracion_teardown'] = round(reporte.duration, 4)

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

    registro['duracion_total'] = round(
        registro['duracion_setup'] + registro['duracion_call'] + registro['duracion_teardown'], 4
    )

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

    # NOTA: 'descripcion_test' se retiró de las columnas.
    # Cualquier CSV antiguo que aún la contenga la ve descartada al releer.
    campos = [
        'fecha_ejecucion',
        'modulo_archivo',
        'nombre_caso_prueba',
        'resultado_final',
        'mensaje_error',
        'duracion_total',
        'duracion_setup',
        'duracion_call',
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

    # Agrupar resultados por archivo destino
    agrupados = {}
    git_version = get_git_revision_hash()

    for resultado in resultados_pruebas.values():
        resultado['git_version'] = git_version
        archivo = obtener_archivo_csv(resultado['marcadores'])
        if archivo not in agrupados:
            agrupados[archivo] = []
        agrupados[archivo].append(resultado)

    # Escribir los archivos
    for nombre_archivo, resultados in agrupados.items():
        csv_path = directorio_destino / nombre_archivo

        historial = []
        if csv_path.exists():
            with open(csv_path, mode='r', encoding='utf-8') as archivo_csv:
                lector = csv.DictReader(archivo_csv)
                historial = list(lector)
                for fila in historial:
                    if 'git_version' not in fila:
                        fila['git_version'] = ''
                    # Compatibilidad: descartar 'descripcion_test' de CSVs antiguos
                    # (si no se descarta, DictWriter.writerows lanzaría ValueError
                    # por keys fuera de fieldnames)
                    fila.pop('descripcion_test', None)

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