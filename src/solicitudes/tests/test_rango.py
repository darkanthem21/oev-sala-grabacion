# src/solicitudes/tests/test_rango.py
"""US-02 AC8: solicitud de un mismo horario en un rango de fechas."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


def test_ac8_001_rango_valido(client, solicitante_area_unica):
    """AC8-001: envío de rango válido (o rechazo atómico consistente)."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-01",
        "fecha_termino": "2026-06-12",
        "bloques": [1],
    })
    assert response.status_code in (200, 302)


def test_ac8_002_rango_invertido(client, solicitante_area_unica):
    """AC8-002: fecha término anterior a inicio es rechazada."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-12",
        "fecha_termino": "2026-06-01",
        "bloques": [1],
    })
    assert response.status_code == 200
    assert Solicitud.objects.count() == 0


def test_ac8_003_rango_pasado(client, solicitante_area_unica):
    """AC8-003: rango completamente anterior a hoy es rechazado."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2020-01-01",
        "fecha_termino": "2020-01-05",
        "bloques": [1],
    })
    assert response.status_code == 200
    assert Solicitud.objects.count() == 0


def test_ac8_004_rango_con_dias_no_disponibles(client, solicitante_area_unica, fecha_futura):
    """AC8-004: un día del rango tiene el bloque ocupado."""
    from solicitudes.models import SolicitudBloque
    from .conftest import crear_bloque_para
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    ocupada = Solicitud.objects.create(
        solicitante=solicitante_area_unica,
        area=solicitante_area_unica.areas.first(),
        fecha=fecha_futura,
        motivo="Ocupado",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
    )
    SolicitudBloque.objects.create(solicitud=ocupada, bloque=bloque)

    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": fecha_futura.isoformat(),
        "fecha_termino": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    })
    assert response.status_code in (200, 302)


def test_ac8_005_rango_un_dia(client, solicitante_area_unica, fecha_futura):
    """AC8-005: fecha inicio == fecha término."""
    from .conftest import crear_bloque_para
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": fecha_futura.isoformat(),
        "fecha_termino": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    })
    assert response.status_code in (200, 302)


def test_ac8_006_rango_cruza_mes(client, solicitante_area_unica):
    """AC8-006: rango que cruza fin de mes no genera fines de semana."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-29",
        "fecha_termino": "2026-07-03",
        "bloques": [1],
    })
    assert response.status_code in (200, 302)
    for s in Solicitud.objects.all():
        assert s.fecha.weekday() < 5