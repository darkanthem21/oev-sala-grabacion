# src/solicitudes/tests/test_areas.py
"""US-02 AC1 y AC4: identificación y selección de áreas."""
import pytest
from django.urls import reverse

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


# ----------------------------- AC1 ---------------------------------------

def test_ac1_001_area_unica(client, solicitante_area_unica):
    """AC1-001: usuario con una sola área entra directo al Paso 1."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "SeleccionAreaForm" not in content


def test_ac1_002_areas_multiples(client, solicitante_multiarea, area_musica):
    """AC1-002: usuario multiárea sólo ve sus áreas en el selector."""
    client.force_login(solicitante_multiarea)
    response = client.get(reverse("solicitar"))
    content = response.content.decode("utf-8")

    assert "Programa de Comunicaciones" in content
    assert "Magíster en Educación" in content
    assert "Programa de Música" not in content


def test_ac1_003_sin_area(client, solicitante_sin_area):
    """AC1-003: usuario sin área ve `sin_area.html`."""
    client.force_login(solicitante_sin_area)
    response = client.get(reverse("solicitar"))

    plantillas = [t.name for t in response.templates if t.name]
    assert any("sin_area.html" in nombre for nombre in plantillas)
    content = response.content.decode("utf-8").lower()
    assert "área" in content or "area" in content


# ----------------------------- AC4 ---------------------------------------

def test_ac4_001_selector_area(client, solicitante_multiarea):
    """AC4-001: /solicitar/ redirige a /solicitar/area/ para multiárea."""
    client.force_login(solicitante_multiarea)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 302
    assert reverse("solicitar_area") in response.url


def test_ac4_002_cambio_area_limpia_bloques(client, solicitante_multiarea,
                                            area_comunicaciones, area_magister):
    """AC4-002: cambiar de área purga bloques y fecha del wizard."""
    client.force_login(solicitante_multiarea)

    session = client.session
    session["solicitud_wizard"] = {
        "area_id": area_comunicaciones.pk,
        "fecha": "2026-06-15",
        "bloques": [1, 2],
    }
    session.save()

    response = client.post(
        reverse("solicitar_area") + "?cambiar=1",
        {"area": area_magister.pk},
    )
    assert response.status_code == 302

    wizard = client.session.get("solicitud_wizard", {})
    assert wizard.get("area_id") == area_magister.pk
    assert "fecha" not in wizard
    assert not wizard.get("bloques")


def test_ac4_003_cambio_area_limpia_bloques(client, solicitante_multiarea,
                                            area_comunicaciones, area_magister):
    """AC4-003: tras cambiar de área no sobreviven bloques previos."""
    client.force_login(solicitante_multiarea)
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": area_comunicaciones.pk,
        "fecha": "2026-06-15",
        "bloques": [10],
    }
    session.save()

    client.post(reverse("solicitar_area") + "?cambiar=1", {"area": area_magister.pk})

    wizard = client.session.get("solicitud_wizard", {})
    assert wizard.get("area_id") == area_magister.pk
    assert not wizard.get("bloques")
    assert "fecha" not in wizard


def test_ac4_004_sin_area_seleccionada(client, solicitante_multiarea):
    """AC4-004: POST vacío al selector → error de campo requerido."""
    client.force_login(solicitante_multiarea)
    response = client.post(reverse("solicitar_area"), {"area": ""})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "required" in content or "obligatorio" in content or "selecciona" in content
    assert "area_id" not in client.session.get("solicitud_wizard", {})