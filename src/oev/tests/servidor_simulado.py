"""Ayudas de las pruebas de carga y de concurrencia: el servidor del cliente, en local.

No es un archivo de pruebas. Está en una carpeta `tests` porque la herramienta QA
copia esas carpetas completas en cada commit que mide.

Imita el «Servidor propio» de docs/despliegue.md: una CPU y gunicorn con un worker
de cuatro hilos, que abre una conexión a PostgreSQL por petición. Las peticiones
llegan todas juntas y las que no caben en los cuatro hilos esperan su turno, así que
los segundos de cada una incluyen esa espera, como los vería quien usa el sitio.

Lo que no imita: Caddy, la red, el WordPress que comparte la máquina, el tope de
memoria del contenedor ni la velocidad de esa CPU. PostgreSQL corre fuera de la CPU
de las pruebas. El resultado sirve para comparar versiones y encontrar errores bajo
carga; no dice cuántos usuarios aguanta el servidor.

Una prueba de estas importa las dos fixtures, aunque solo nombre `servidor`:

    from oev.tests.servidor_simulado import base_restaurada, servidor  # noqa: F401
"""
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait

import pytest
from django.db import connection

HILOS = 4            # `--threads 4` con un solo worker, en docker-compose.yml
ESPERA_MAXIMA = 120  # segundos; solo evita que una prueba quede colgada


class Atencion:
    """Lo que recibió quien hizo una petición, y cuánto esperó desde que la envió."""

    def __init__(self):
        self.respuesta = None
        self.error = None
        self.segundos = float("inf")
        self.consultas = []

    @property
    def estado(self):
        """El código HTTP, o None si la petición no terminó o lanzó una excepción."""
        return getattr(self.respuesta, "status_code", None)

    def __repr__(self):
        return f"<{self.estado} en {self.segundos:.2f} s{f', {self.error!r}' if self.error else ''}>"


class ServidorSimulado:
    """Atiende peticiones hechas con clientes de prueba como lo haría el servidor."""

    def cliente(self, usuario=None):
        """Cliente HTTP, con sesión si recibe un usuario. Un error interno se ve como `500`,
        igual que en producción, y no como una excepción en la prueba."""
        from utiles_pruebas import cliente

        client = cliente(usuario)
        client.raise_request_exception = False
        return client

    def atender(self, peticiones):
        """Recibe todas las peticiones juntas y las atiende de a cuatro.

        Cada petición es una función sin argumentos que usa su propio cliente y devuelve
        la respuesta. Devuelve una `Atencion` por petición, en el mismo orden.
        """
        return self._atender(peticiones, barrera=None)

    def a_la_vez(self, *peticiones):
        """Hace partir de dos a cuatro peticiones en el mismo instante, cada una en su hilo."""
        assert 2 <= len(peticiones) <= HILOS, "Solo caben de dos a cuatro peticiones en el mismo instante"
        return self._atender(peticiones, barrera=threading.Barrier(len(peticiones)))

    def _atender(self, peticiones, barrera):
        peticiones = list(peticiones)
        atenciones = [Atencion() for _ in peticiones]
        cpus = os.sched_getaffinity(0) if hasattr(os, "sched_getaffinity") else None
        grupo = ThreadPoolExecutor(max_workers=HILOS)
        try:
            if cpus:
                # Los hilos heredan la CPU de quien los crea: todos comparten una sola.
                os.sched_setaffinity(0, {min(cpus)})
            llegada = time.perf_counter()
            tareas = [grupo.submit(self._una, peticion, atencion, llegada, barrera)
                      for peticion, atencion in zip(peticiones, atenciones)]
            pendientes = wait(tareas, timeout=ESPERA_MAXIMA).not_done
        finally:
            grupo.shutdown(wait=False, cancel_futures=True)
            if cpus:
                os.sched_setaffinity(0, cpus)
        assert not pendientes, f"{len(pendientes)} peticiones no terminaron en {ESPERA_MAXIMA} s"
        # Cada hilo usa su propia conexión y conftest.py solo mira la de la prueba: sin
        # esto, el CSV diría que no hubo consultas.
        for atencion in atenciones:
            connection.queries_log.extend(atencion.consultas)
        return atenciones

    @staticmethod
    def _una(peticion, atencion, llegada, barrera):
        # `connection` es distinta en cada hilo.
        connection.force_debug_cursor = True
        connection.queries_log.clear()
        try:
            if barrera is not None:
                barrera.wait(timeout=10)
            atencion.respuesta = peticion()
        except Exception as error:  # noqa: BLE001 - se informa en la Atencion
            atencion.error = error
        finally:
            atencion.segundos = time.perf_counter() - llegada
            atencion.consultas = list(connection.queries_log)
            # Sin CONN_MAX_AGE, el servidor cierra la conexión al terminar cada petición.
            connection.close()


_datos_iniciales = None


def guardar_datos_iniciales(pruebas):
    """Copia los datos que cargan las migraciones (roles, bloques de la jornada).

    Solo hace falta si se ejecuta más de una prueba con transacciones reales: cada una
    vacía la base al terminar. La herramienta QA ejecuta una por proceso y no los copia.
    """
    global _datos_iniciales
    from django.contrib.auth.models import Group

    con_transacciones = [p for p in pruebas if (marca := p.get_closest_marker("django_db"))
                         and marca.kwargs.get("transaction")]
    if _datos_iniciales is None and len(con_transacciones) > 1 and Group.objects.exists():
        _datos_iniciales = connection.creation.serialize_db_to_string()


def restaurar_datos_iniciales():
    """Repone los datos iniciales. Si los roles siguen ahí, la base no se vació y no hay
    nada que reponer."""
    from django.contrib.auth.models import Group
    from django.core.management import call_command

    if not _datos_iniciales or Group.objects.exists():
        return
    # Primero se quita lo que el vaciado anterior volvió a crear (tipos de contenido y
    # permisos): tiene otros identificadores y chocaría con los datos iniciales. Las
    # secuencias siguen donde iban, para que lo nuevo no repita un identificador repuesto.
    call_command("flush", verbosity=0, interactive=False, reset_sequences=False, inhibit_post_migrate=True)
    connection.creation.deserialize_db_from_string(_datos_iniciales)


@pytest.fixture(scope="module")
def base_restaurada(request, django_db_setup, django_db_blocker):
    """Guarda los datos iniciales antes de la primera prueba con transacciones reales del
    archivo y los repone al terminarlo. Es de módulo porque el vaciado ocurre después de
    cerrar las fixtures de cada prueba. Una prueba con transacciones reales que no use
    `servidor` (US-02 AC5-007) la pide con `usefixtures`."""
    with django_db_blocker.unblock():
        guardar_datos_iniciales(request.session.items)
    yield
    with django_db_blocker.unblock():
        restaurar_datos_iniciales()


@pytest.fixture
def servidor(base_restaurada, transactional_db):
    """El servidor simulado, sobre una base con transacciones reales y sus datos iniciales."""
    if connection.vendor == "sqlite":
        pytest.skip("Requiere PostgreSQL: con SQLite en memoria los hilos no comparten la base.")
    restaurar_datos_iniciales()
    return ServidorSimulado()


@pytest.fixture
def clave_de_produccion(settings):
    """Calcula las contraseñas como en producción. `conftest.py` usa MD5 para que las
    pruebas midan el código propio; aquí el costo del cálculo es parte de la carga."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]
