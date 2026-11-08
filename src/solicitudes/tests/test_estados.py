# src/solicitudes/tests/test_estados.py
"""US-02 AC5: registro con estado pendiente, listado y anti-duplicado."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud, SolicitudBloque

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def test_ac5_001_estado_pendiente(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-001: la solicitud creada queda PENDIENTE y NO_HABILITADA."""
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloques["B1"].pk],
        "paso": 3,
    }
    session.save()

    client.force_login(solicitante_area_unica)
    client.post(reverse("solicitar"), {
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "acepta_terminos": "on",
    })

    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
    assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.NO_HABILITADA


def test_ac5_002_listado_pendiente(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-002: la solicitud aparece en mis-solicitudes con etiqueta revisión."""
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_area_unica,
        area=solicitante_area_unica.areas.first(),
        fecha=fecha_futura,
        motivo="Prueba",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    SolicitudBloque.objects.create(solicitud=solicitud, bloque=bloques["B1"])

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("mis_solicitudes") + "?vista=proximas")

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "estado-revision" in content
    assert "revisión" in content.lower()


def test_ac5_003_invalida_no_registra(client, solicitante_area_unica):
    """AC5-003: un POST inválido no crea fila."""
    client.force_login(solicitante_area_unica)
    antes = Solicitud.objects.filter(solicitante=solicitante_area_unica).count()

    client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "",
        "personas": 1,
    })

    despues = Solicitud.objects.filter(solicitante=solicitante_area_unica).count()
    assert antes == despues


def test_ac5_004_doble_envio(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-004: doble POST en el Paso 3 crea una sola solicitud."""
    session = client.session
    session["solicitud_wizard"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloques["B1"].pk],
        "paso": 3,
    }
    session.save()

    client.force_login(solicitante_area_unica)
    payload = {
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "acepta_terminos": "on",
    }
    client.post(reverse("solicitar"), payload)
    client.post(reverse("solicitar"), payload)

    assert Solicitud.objects.filter(solicitante=solicitante_area_unica).count() == 1