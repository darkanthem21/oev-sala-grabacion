# src/solicitudes/tests/test_seguridad.py
"""US-02 defensas en servidor contra peticiones manipuladas."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud
from .conftest import crear_bloque_para

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def test_ac3_008_bloque_no_habilitado(client, solicitante_area_unica, fecha_futura):
    """AC3-008: inyección de bloque bloqueado en el POST del Paso 1."""
    client.force_login(solicitante_area_unica)
    bloque_ajeno = crear_bloque_para(fecha_futura, 10, 11)

    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloque_ajeno.pk],
    })

    assert response.status_code == 200
    wizard = client.session.get("solicitud_wizard", {})
    assert bloque_ajeno.pk not in (wizard.get("bloques") or [])


def test_ac4_005_area_ajena(client, solicitante_area_unica, area_musica):
    """AC4-005: inyectar área a la que no pertenece."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar_area"), {"area": area_musica.pk})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "inválid" in content or "invalid" in content or "opción" in content
    assert client.session.get("solicitud_wizard", {}).get("area_id") != area_musica.pk


def test_ac4_006_exclusividad_bloque(client, solicitante_multiarea, fecha_futura):
    """AC4-006: bloque exclusivo de otra área del usuario."""
    area_magister = solicitante_multiarea.areas.get(nombre="Magíster en Educación")
    bloque = crear_bloque_para(fecha_futura, 10, 11)

    session = client.session
    session["solicitud_wizard"] = {
        "area_id": area_magister.pk,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    }
    session.save()

    client.force_login(solicitante_multiarea)
    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": 1,
    })
    assert response.status_code in (200, 302)
    assert Solicitud.objects.count() == 0


def test_ac9_005_fecha_no_disponible_servidor(client, solicitante_area_unica):
    """AC9-005: POST con fecha de fin de semana es rechazado."""
    from datetime import date, timedelta
    sabado = date.today() + timedelta(days=(5 - date.today().weekday()) % 7 or 7)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha": sabado.isoformat(),
        "bloques": [1],
    })

    assert response.status_code == 200
    wizard = client.session.get("solicitud_wizard", {})
    assert wizard.get("fecha") != sabado.isoformat()


def test_ac10_005_bypass_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-005: POST del Paso 3 sin `acepta_terminos`."""
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloques["B1"].pk],
        "motivo": "X",
        "personas": 1,
        "paso": 3,
    }
    session.save()

    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {"paso": 3})
    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert Solicitud.objects.count() == 0