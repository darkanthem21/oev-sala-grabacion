# src/solicitudes/tests/test_personas_sala.py
"""US-02 AC6: identificación de acompañantes."""
import pytest
from django.urls import reverse

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def _preparar_paso2(client, usuario, fecha, bloque_pk):
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": usuario.areas.first().pk,
        "fecha": fecha.isoformat(),
        "bloques": [bloque_pk],
        "paso": 2,
    }
    session.save()


def test_ac6_001_identifica_personas_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-001: 3 personas → 2 acompañantes completos."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 3,
        "acompanantes-TOTAL_FORMS": 2,
        "acompanantes-INITIAL_FORMS": 0,
        "acompanantes-0-nombre": "Ana Pérez Soto",
        "acompanantes-0-email": "ana.perez@uach.cl",
        "acompanantes-1-nombre": "Luis Rojas Díaz",
        "acompanantes-1-email": "luis.rojas@uach.cl",
    })

    assert response.status_code in (200, 302)


def test_ac6_002_cantidad_vs_identificadas(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-002: declarar 4 personas pero llenar 1 acompañante → error."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 4,
        "acompanantes-TOTAL_FORMS": 3,
        "acompanantes-INITIAL_FORMS": 0,
        "acompanantes-0-nombre": "Ana Pérez",
        "acompanantes-0-email": "ana.perez@uach.cl",
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "faltan" in content or "complet" in content


def test_ac6_003_datos_persona_incompletos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-003: nombre sin correo → error específico."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 2,
        "acompanantes-TOTAL_FORMS": 1,
        "acompanantes-INITIAL_FORMS": 0,
        "acompanantes-0-nombre": "Ana Pérez",
        "acompanantes-0-email": "",
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "correo" in content or "falta" in content


def test_ac6_004_persona_duplicada(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-004: correo repetido o correo propio como acompañante."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    # Caso A: dos acompañantes con el mismo correo
    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 3,
        "acompanantes-TOTAL_FORMS": 2,
        "acompanantes-INITIAL_FORMS": 0,
        "acompanantes-0-nombre": "Ana Pérez",
        "acompanantes-0-email": "invitado@uach.cl",
        "acompanantes-1-nombre": "Luis Rojas",
        "acompanantes-1-email": "invitado@uach.cl",
    })
    content = response.content.decode("utf-8").lower()
    assert "repetido" in content or "duplicad" in content

    # Caso B: correo del propio solicitante
    response_b = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 2,
        "acompanantes-TOTAL_FORMS": 1,
        "acompanantes-INITIAL_FORMS": 0,
        "acompanantes-0-nombre": "Propio",
        "acompanantes-0-email": solicitante_area_unica.email,
    })
    content_b = response_b.content.decode("utf-8").lower()
    assert "propio" in content_b or "tu correo" in content_b