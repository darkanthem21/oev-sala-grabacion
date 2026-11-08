# src/solicitudes/tests/test_solicitud.py
"""US-02 AC3: envío de la solicitud y validaciones de campos."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def _preparar_wizard(client, usuario, fecha, bloque_ids, paso=2):
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": usuario.areas.first().pk,
        "fecha": fecha.isoformat(),
        "bloques": list(bloque_ids),
        "paso": paso,
    }
    session.save()


def test_ac3_002_solicitud_completa_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-002: happy path completo."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk], paso=3)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "motivo": "Grabación de clase magistral",
        "observaciones": "Micrófono de solapa y fondo neutro",
        "personas": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.motivo == "Grabación de clase magistral"
    assert solicitud.personas == 3


def test_ac3_003_multiples_bloques(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-003: dos bloques del mismo día."""
    _preparar_wizard(
        client, solicitante_area_unica, fecha_futura,
        [bloques["B1"].pk, bloques["B2"].pk], paso=3,
    )
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "motivo": "Grabación doble",
        "observaciones": "",
        "personas": 2,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.solicitudbloque_set.count() == 2


def test_ac3_004_sin_bloques(client, solicitante_area_unica, fecha_futura):
    """AC3-004: POST forzado sin bloques → error."""
    client.force_login(solicitante_area_unica)
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [])

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": 1,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "bloque" in content
    assert Solicitud.objects.count() == 0


def test_ac3_005_campos_obligatorios(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-005: sin motivo no se avanza."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk])
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "",
        "observaciones": "X",
        "personas": 1,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "motivo" in content
    assert "obligatorio" in content or "required" in content
    assert Solicitud.objects.count() == 0


@pytest.mark.parametrize("valor", ["0", "6", ""])
def test_ac3_006_cantidad_personas_invalida(client, solicitante_area_unica,
                                           fecha_futura, bloques, valor):
    """AC3-006: cantidades fuera del rango [1, 5]."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk])
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": valor,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "personas" in content or "cantidad" in content
    assert Solicitud.objects.count() == 0


def test_ac3_007_observaciones_opcionales(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-007: sin observaciones la solicitud se registra."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk], paso=3)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "motivo": "Grabación sin notas",
        "observaciones": "",
        "personas": 1,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.observaciones in ("", None)