"""
qa_memoria.py - Plugin de pytest del runner QA: saca de la medición de memoria el
crecimiento de la tabla de cadenas internadas de CPython.

CPython guarda en una tabla única del proceso todas las cadenas internadas:
nombres de atributos, de módulos, de variables, claves de diccionarios de clase...
Cuando se llena, reserva de una vez otra del doble. Con Django, el proyecto y los
tests cargados, el proceso tiene cerca de 43.690 cadenas, que es justo donde la
tabla pasa a 131.072 posiciones y ocupa 1.877 KB. Si la cadena que la llena
aparece durante la Ejecución de un test, tracemalloc le atribuye esos 1.877 KB, en
el pico y en la memoria final, aunque no sean suyos. Cuál test los paga depende de
cuántas cadenas agregó cada commit: por eso el pico aparecía a la vez en tests que
no tienen nada en común y desaparecía unos commits después.

Este plugin interna cadenas de relleno al terminar la colección, hasta que la tabla
crece. Después quedan más de 40.000 lugares libres, muchos más de los que usan las
fixtures y un test, así que no vuelve a crecer mientras se mide. Con SERVIDOR_FORK=1
lo hace una vez el proceso padre y los hijos heredan la tabla ya crecida.

Corre en todas las repeticiones, no solo en la que mide memoria, para que todas
ejecuten lo mismo. En un intérprete donde la tabla no crezca así, no cambia nada.

Las dos cachés de `re` tienen el mismo problema en pequeño: al llenarse, cada una reserva
otra tabla de 18 KB, y las paga el test que compila la expresión de más. Se dejan con lugar
de sobra, sin quitar ninguna expresión.
"""
import re
import sys
import tracemalloc

import pytest

TOPE = 400_000            # cadenas de relleno como máximo
SALTO_MINIMO = 400_000    # bytes: ninguna cadena suelta ocupa tanto; la tabla nueva, sí


def crecer_tabla_de_cadenas():
    """Interna cadenas hasta que la tabla crece. Devuelve (cadenas, bytes de la
    tabla nueva), o (cadenas, 0) si no creció."""
    if tracemalloc.is_tracing():
        return 0, 0
    relleno = [None] * TOPE  # reservada antes de medir, para no confundirla con la tabla
    tracemalloc.start()
    try:
        antes = tracemalloc.get_traced_memory()[0]
        for i in range(TOPE):
            relleno[i] = sys.intern(f"qa_memoria_{i}")
            ahora = tracemalloc.get_traced_memory()[0]
            if ahora - antes > SALTO_MINIMO:
                return i + 1, ahora - antes
            antes = ahora
        return TOPE, 0
    finally:
        tracemalloc.stop()


def holgura_en_cache_de_re():
    """Agranda las cachés de `re` metiendo y sacando claves de relleno: un diccionario no se
    encoge al borrar, y al crecer se dimensiona para el triple de lo que tiene."""
    for nombre in ("_cache", "_cache2"):
        cache = getattr(re, nombre, None)
        if type(cache) is not dict:
            continue
        claves, tamano = [], sys.getsizeof(cache)
        for i in range(8192):
            claves.append(("qa_memoria", i))
            cache[claves[-1]] = None
            if len(claves) > 1024 and sys.getsizeof(cache) > tamano:
                break
            if len(claves) <= 1024:
                tamano = sys.getsizeof(cache)
        for clave in claves:
            del cache[clave]


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    if not session.config.option.collectonly:
        crecer_tabla_de_cadenas()
        holgura_en_cache_de_re()
