# src/solicitudes/tests/test_interfaz.py
"""US-02 AC3-001: render visual del Paso 2."""
import pytest
from django.urls import reverse

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def test_ac3_001_render_campos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-001: el Paso 2 expone motivo, observaciones y personas."""
    client.force_login(solicitante_area_unica)

    session = client.session
    session["solicitud_wizard"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloques["B1"].pk],
    }
    session.save()

    response = client.get(reverse("solicitar") + "?paso=2")
    assert response.status_code == 200
    content = response.content.decode("utf-8")

    assert "motivo" in content
    assert "observaciones" in content
    assert "personas" in content
    assert "required" in content or "obligatorio" in content or "*" in content