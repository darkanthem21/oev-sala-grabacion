# src/solicitudes/tests/test_terminos.py
"""US-02 AC10: aceptación de términos y condiciones."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def _preparar_paso3(client, usuario, fecha, bloque_pk):
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": usuario.areas.first().pk,
        "fecha": fecha.isoformat(),
        "bloques": [bloque_pk],
        "motivo": "Grabación",
        "personas": 1,
        "paso": 3,
    }
    session.save()


def test_ac10_001_muestra_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-001: el Paso 3 muestra los términos y el checkbox."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.get(reverse("solicitar") + "?paso=3")

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert "acepta_terminos" in content or "acepto" in content


def test_ac10_002_sin_aceptar_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-002: POST sin `acepta_terminos` es rechazado."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {"paso": 3})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert Solicitud.objects.count() == 0


def test_ac10_003_acepta_terminos_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-003: con `acepta_terminos=on` la solicitud se registra."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    assert Solicitud.objects.filter(solicitante=solicitante_area_unica).count() == 1


def test_ac10_004_desmarca_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-004: desmarcar antes de enviar → rechazo."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {"paso": 3})

    assert response.status_code == 200
    assert Solicitud.objects.count() == 0