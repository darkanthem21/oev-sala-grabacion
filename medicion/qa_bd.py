"""
qa_bd.py - Plugin de pytest del runner QA: BD de prueba desde una plantilla por commit.

Crear la BD de prueba y aplicar todas las migraciones en cada proceso pytest es
caro y no forma parte de lo que se mide. Con este plugin:

  QA_BD_MODO=plantilla  crea la BD QA_BD_PLANTILLA con todas las migraciones y
                        no ejecuta nada más (se usa con --collect-only).
  QA_BD_MODO=clonar     antes de la sesión clona QA_BD_PLANTILLA en una BD nueva
                        y limpia (CREATE DATABASE ... TEMPLATE) y pytest-django la
                        usa como BD de prueba sin volver a crearla.

Cada proceso recibe una copia recién clonada, igual a una recién migrada: no se
reutiliza una BD en la que otro test haya dejado tuplas muertas, secuencias
avanzadas o estadísticas distintas.

Con QA_BD_MODO=clonar, si la plantilla no existe o el motor no es PostgreSQL,
el plugin no hace nada y pytest-django crea la BD como siempre.

Con QA_FORK=1 (qa_fork.py) el clon no se hace en pytest_configure sino en cada
hijo, justo antes de su test (clonar_diferido): el padre no usa la BD.

Uso como script (sin pytest), con las variables DB_HOST, POSTGRES_USER y
POSTGRES_PASSWORD del aislador:
  python3 qa_bd.py borrar <nombre_bd> [<nombre_bd> ...]
"""
import os
import sys

import pytest

CLON = "test_qa_ejecucion"


def _modo():
    return os.environ.get("QA_BD_MODO", "").strip()


def _conexion_admin(datos):
    import psycopg

    return psycopg.connect(
        host=datos.get("HOST") or None,
        port=datos.get("PORT") or None,
        user=datos.get("USER") or None,
        password=datos.get("PASSWORD") or None,
        dbname="postgres",
        autocommit=True,
    )


def _ident(nombre):
    return '"' + nombre.replace('"', '""') + '"'


def _bd_default():
    from django.db import connections

    conexion = connections["default"]
    if conexion.vendor != "postgresql":
        return None
    return conexion


@pytest.hookimpl(trylast=True)
def pytest_configure(config):
    modo = _modo()
    plantilla = os.environ.get("QA_BD_PLANTILLA", "").strip()
    if modo not in ("plantilla", "clonar") or not plantilla:
        return
    try:
        import django.apps

        if not django.apps.apps.ready:
            return
    except ImportError:
        return
    conexion = _bd_default()
    if conexion is None:
        return

    if modo == "plantilla":
        from pytest_django.plugin import blocking_manager_key

        conexion.settings_dict.setdefault("TEST", {})["NAME"] = plantilla
        with config.stash[blocking_manager_key].unblock():
            try:
                conexion.creation.create_test_db(
                    verbosity=0, autoclobber=True, keepdb=False, serialize=False
                )
            except Exception as exc:  # una migración rota en un commit antiguo
                # Sin plantilla, cada proceso crea su BD como siempre y registra el error
                print(f"qa_bd: no se pudo crear la plantilla {plantilla}: {exc!r}", file=sys.stderr)
                conexion.close()
                with _conexion_admin(conexion.settings_dict) as admin:
                    admin.execute(f"DROP DATABASE IF EXISTS {_ident(plantilla)} WITH (FORCE)")
                return
            conexion.close()
        return

    # clonar
    with _conexion_admin(conexion.settings_dict) as admin:
        existe = admin.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (plantilla,)
        ).fetchone()
        if not existe:
            print(f"qa_bd: no existe la plantilla {plantilla}; se crea la BD como siempre.",
                  file=sys.stderr)
            return
        if os.environ.get("QA_FORK", "").strip() == "1":
            # Servidor de fork (qa_fork.py): el padre no ejecuta tests; cada hijo
            # clona su propia copia justo antes de su test (clonar_diferido).
            config._qa_bd_plantilla = plantilla
        else:
            _clonar(admin, plantilla)
    conexion.settings_dict.setdefault("TEST", {})["NAME"] = CLON
    # pytest-django usa la BD existente (keepdb): migrate no tiene nada que aplicar
    config.option.reuse_db = True
    config.option.create_db = False
    config._qa_bd_clonada = True


def _clonar(admin, plantilla):
    admin.execute(f"DROP DATABASE IF EXISTS {_ident(CLON)} WITH (FORCE)")
    admin.execute(f"CREATE DATABASE {_ident(CLON)} TEMPLATE {_ident(plantilla)}")


def clonar_diferido(config):
    """Lo llama qa_fork.py en cada hijo: una copia recién clonada de la plantilla,
    igual a la que recibe un proceso pytest nuevo en pytest_configure."""
    plantilla = getattr(config, "_qa_bd_plantilla", None)
    if not plantilla:
        return
    conexion = _bd_default()
    if conexion is None:
        return
    with _conexion_admin(conexion.settings_dict) as admin:
        _clonar(admin, plantilla)


@pytest.fixture(scope="session", autouse=True)
def _qa_bd_calentar(request):
    """
    Una BD recién migrada en el mismo proceso deja el catálogo de PostgreSQL y las
    páginas de cada tabla ya cargados en esa conexión. Con la BD clonada se leen
    aquí, antes de cualquier test, para que la primera consulta medida a una tabla
    no pague esa carga.
    """
    if not getattr(request.config, "_qa_bd_clonada", False):
        yield
        return
    request.getfixturevalue("django_db_setup")
    blocker = request.getfixturevalue("django_db_blocker")
    from django.db import connections

    conexion = connections["default"]
    with blocker.unblock():
        with conexion.cursor() as cursor:
            # qa_motor.py ya leyó las tablas: una sola sentencia carga lo mismo
            sql = getattr(request.config, "_qa_bd_calentar_sql", None)
            if sql:
                cursor.execute(sql)
            for tabla in conexion.introspection.table_names(cursor) if sql is None else ():
                cursor.execute(f"SELECT count(*) FROM {conexion.ops.quote_name(tabla)}")
    yield


def _borrar(nombres):
    import psycopg

    with psycopg.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD"),
        dbname="postgres",
        autocommit=True,
    ) as admin:
        for nombre in nombres:
            admin.execute(f"DROP DATABASE IF EXISTS {_ident(nombre)} WITH (FORCE)")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "borrar":
        _borrar(sys.argv[2:])
    else:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
