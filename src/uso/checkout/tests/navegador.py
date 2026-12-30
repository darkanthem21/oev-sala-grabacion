"""Ayuda de las pruebas del respaldo del check-out (US-15 AC8 y US-16 AC8): un navegador mínimo.

No es un archivo de pruebas. Está en una carpeta `tests` porque la herramienta QA copia
esas carpetas completas en cada commit que mide.

Las páginas las sirve Django con el cliente de pruebas, y `navegador.js` ejecuta en Node
los scripts de `uso` que cada página carga, los del commit que se mide (ADR-G-13). Imita
lo que el navegador recuerda entre dos páginas: `sessionStorage`, que se pierde al cerrar
la pestaña, y `localStorage`, que queda en el equipo. No imita IndexedDB ni un service
worker: si el respaldo los usa, hay que agregarlos aquí.

Hace falta `node` en el PATH. No usa ningún paquete.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from django.contrib.staticfiles import finders

from utiles_pruebas import dom

PROGRAMA = Path(__file__).with_name("navegador.js")
FORMULARIO = "checkout-form"


def _arbol(nodo):
    return [nodo.tag, nodo.attrs, [h if isinstance(h, str) else _arbol(h) for h in nodo.hijos]]


def _scripts(raiz):
    """Los scripts propios de `uso` que carga la página, con el código del commit que se mide."""
    rutas = [s.attrs["src"].split("static/", 1)[1] for s in raiz.buscar("script") if "static/uso/" in s.attrs.get("src", "")]
    return [{"ruta": r, "codigo": Path(finders.find(r)).read_text(encoding="utf-8")} for r in rutas]


class Navegador:
    """Una pestaña con la sesión de `client`. Cada método recibe la página ya pedida a Django."""

    def __init__(self, client):
        self.client = client
        self.guardado = {"pestana": {}, "equipo": {}}
        self._respuesta, self._acciones, self._estado = None, [], None

    def _ejecutar(self):
        node = shutil.which("node")
        if node is None:
            pytest.fail("Hace falta Node (`node` en el PATH) para ejecutar los scripts de la página.")
        raiz = dom(self._respuesta)
        entrada = {"pagina": _arbol(raiz), "scripts": _scripts(raiz), "guardado": self._al_abrir, "acciones": self._acciones}
        proceso = subprocess.run([node, str(PROGRAMA)], input=json.dumps(entrada), capture_output=True, text=True, timeout=60)
        assert proceso.returncode == 0, f"El script de la página falló:\n{proceso.stderr[-1500:]}"
        self._estado = json.loads(proceso.stdout)
        self.guardado = self._estado["guardado"]

    def abrir(self, respuesta):
        """Muestra una página. Lo escrito antes en otra solo sigue si quedó guardado."""
        self._respuesta, self._acciones, self._al_abrir = respuesta, [], self.guardado
        self._ejecutar()

    def hacer(self, *acciones):
        """Acciones de la persona en la página abierta: `("escribir", campo, valor)`, `("cortar",)`,
        `("volver",)` (la conexión) o `("enviar", id del formulario)`."""
        self._acciones += acciones
        self._ejecutar()

    def cerrar_pestana(self):
        """Cierra la pestaña: queda solo lo guardado en el equipo."""
        self.guardado = {"pestana": {}, "equipo": self.guardado["equipo"]}

    def campos(self, formulario=FORMULARIO):
        """Lo que enviaría el formulario, sin las fotografías: `{campo: valor}`."""
        return self._estado["formularios"].get(formulario, {})

    def se_ve(self, campo):
        """Si el campo está a la vista y se puede usar."""
        return campo in self._estado["visibles"]

    def recuerda(self, texto):
        """Si algo de lo guardado en el navegador contiene ese texto."""
        return any(texto in valor for lugar in self.guardado.values() for valor in _textos(lugar))

    def enviar(self, direccion, fotos, formulario=FORMULARIO):
        """Envía el formulario con las fotografías recién elegidas y muestra la página a la que lleva."""
        self.hacer(("enviar", formulario))
        respuesta = self.client.post(direccion, {**self.campos(formulario), **fotos}, follow=True)
        self.abrir(respuesta)
        return respuesta


def _textos(lugar):
    """Los valores guardados, también con sus escapes de JSON resueltos."""
    for valor in lugar.values():
        yield valor
        try:
            yield json.dumps(json.loads(valor), ensure_ascii=False)
        except ValueError:
            pass
