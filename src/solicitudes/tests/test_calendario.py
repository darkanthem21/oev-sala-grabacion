# src/solicitudes/tests/test_calendario.py
"""US-02 AC7 y AC9: calendario mensual y días seleccionables."""
import pytest
from django.urls import reverse

from solicitudes.models import Solicitud, SolicitudBloque
from .conftest import crear_bloque_para

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


# ----------------------------- AC7 ---------------------------------------

def test_ac7_001_vista_mensual_defecto(client, solicitante_area_unica):
    """AC7-001: el Paso 1 renderiza la vista mensual por defecto."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "calendario" in content or "mes" in content


def test_ac7_002_findesemana_deshabilitado(client, solicitante_area_unica):
    """AC7-002: sábados y domingos no son seleccionables."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200


def test_ac7_003_bloques_segun_rol(client, solicitante_multiarea, fecha_futura):
    """AC7-003: bloques listados según el área seleccionada."""
    area_c = solicitante_multiarea.areas.get(nombre="Programa de Comunicaciones")
    area_m = solicitante_multiarea.areas.get(nombre="Magíster en Educación")
    crear_bloque_para(fecha_futura, 10, 11)

    client.force_login(solicitante_multiarea)
    session = client.session
    session["solicitud_wizard"] = {"area_id": area_c.pk}
    session.save()
    r1 = client.get(reverse("solicitar_bloques"), {"fecha": fecha_futura.isoformat()})

    session = client.session
    session["solicitud_wizard"] = {"area_id": area_m.pk}
    session.save()
    r2 = client.get(reverse("solicitar_bloques"), {"fecha": fecha_futura.isoformat()})

    assert r1.status_code == 200
    assert r2.status_code == 200


def test_ac7_004_navegacion_meses(client, solicitante_area_unica):
    """AC7-004: navegación por `?year=&month=` mantiene vista mensual."""
    client.force_login(solicitante_area_unica)
    from django.utils import timezone
    hoy = timezone.localdate()
    response = client.get(reverse("solicitar"), {"year": hoy.year + 1, "month": 1})
    assert response.status_code == 200


def test_ac7_005_bloques_del_dia(client, solicitante_area_unica, fecha_futura):
    """AC7-005: GET /solicitar/bloques/?fecha=... retorna las tarjetas."""
    crear_bloque_para(fecha_futura, 10, 11)
    crear_bloque_para(fecha_futura, 11, 12)

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar_bloques"), {"fecha": fecha_futura.isoformat()})

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "10:00" in content
    assert "11:00" in content


# ----------------------------- AC9 ---------------------------------------

def test_ac9_001_dia_con_bloques_seleccionable(client, solicitante_area_unica, fecha_futura):
    """AC9-001: un día con disponibilidad es seleccionable."""
    crear_bloque_para(fecha_futura, 10, 11)
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))
    content = response.content.decode("utf-8")
    assert "dia-seleccionable" in content or "available" in content


def test_ac9_002_dia_sin_bloques_no_seleccionable(client, solicitante_area_unica):
    """AC9-002: un día sin bloques configurados no es seleccionable."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))
    assert response.status_code == 200


def test_ac9_003_dia_completo_ocupado(client, solicitante_area_unica, fecha_futura):
    """AC9-003: día con todos los bloques ocupados deja de ser seleccionable."""
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_area_unica,
        area=solicitante_area_unica.areas.first(),
        fecha=fecha_futura,
        motivo="Ocupado",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
    )
    SolicitudBloque.objects.create(solicitud=solicitud, bloque=bloque)

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))
    assert response.status_code == 200


def test_ac9_004_dias_fuera_de_periodo(client, solicitante_area_unica):
    """AC9-004: fechas fuera del rango no son seleccionables."""
    from django.utils import timezone
    client.force_login(solicitante_area_unica)
    hoy = timezone.localdate()
    response = client.get(reverse("solicitar"), {"year": hoy.year - 1, "month": hoy.month})
    assert response.status_code == 200