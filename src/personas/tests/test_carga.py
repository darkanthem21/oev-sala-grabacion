"""US-08 AC8: la columna de la planilla se llama «unidades». Las planillas que
ya circulan, con la columna «areas», se siguen leyendo."""

import pytest

from personas import carga

# El fixture de métricas de conftest cuenta consultas, y para eso abre la base.
pytestmark = pytest.mark.django_db


def test_la_plantilla_trae_la_columna_unidades():
    # Empieza con BOM para que Excel en español la abra en columnas.
    assert carga.plantilla().removeprefix("\ufeff").strip() == "correo;nombre;apellido;roles;unidades"


def test_lee_la_columna_unidades():
    filas = carga.leer("correo;nombre;apellido;roles;unidades\r\na@uach.cl;Ana;Soto;solicitante;Informática\r\n".encode())
    assert filas[0]["unidades"] == "Informática"


def test_una_planilla_vieja_con_areas_se_sigue_leyendo():
    filas = carga.leer("correo;nombre;apellido;roles;areas\r\na@uach.cl;Ana;Soto;solicitante;Informática\r\n".encode())
    assert filas[0]["unidades"] == "Informática"
