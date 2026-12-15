# src/solicitudes/tests/test_rechazo.py
import pytest
from django.urls import reverse
from solicitudes.models import Solicitud, SolicitudBloque

pytestmark = [pytest.mark.django_db, pytest.mark.us07]

def test_ac4_001_rechazo_exitoso_con_motivo(client, validador_user, solicitante_user, area_informatica, fecha_futura, bloques):
    sol_A = Solicitud.objects.create(solicitante=solicitante_user, area=area_informatica, fecha=fecha_futura, estado_validacion=Solicitud.EstadoValidacion.PENDIENTE)
    SolicitudBloque.objects.create(solicitud=sol_A, bloque=bloques["B3"])

    client.force_login(validador_user)
    response = client.post(reverse('resolver_solicitud'), {
        "accion": "rechazar",
        "solicitud": sol_A.id,
        "motivo": "La sala está ocupada por otra actividad en ese bloque."
    })
    
    assert response.status_code == 200
    
    sol_A.refresh_from_db()
    assert sol_A.estado_validacion == Solicitud.EstadoValidacion.RECHAZADA
    assert sol_A.motivo_resolucion == "La sala está ocupada por otra actividad en ese bloque."

def test_ac4_002_intento_rechazo_sin_motivo(client, validador_user, solicitante_user, area_informatica, fecha_futura, bloques):
    sol_A = Solicitud.objects.create(solicitante=solicitante_user, area=area_informatica, fecha=fecha_futura, estado_validacion=Solicitud.EstadoValidacion.PENDIENTE)
    SolicitudBloque.objects.create(solicitud=sol_A, bloque=bloques["B3"])

    client.force_login(validador_user)
    response = client.post(reverse('resolver_solicitud'), {
        "accion": "rechazar",
        "solicitud": sol_A.id,
        "motivo": ""
    })
    
    assert response.status_code == 400
    sol_A.refresh_from_db()
    assert sol_A.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE

def test_ac4_003_intento_rechazo_motivo_espacios(client, validador_user, solicitante_user, area_informatica, fecha_futura, bloques):
    sol_A = Solicitud.objects.create(solicitante=solicitante_user, area=area_informatica, fecha=fecha_futura, estado_validacion=Solicitud.EstadoValidacion.PENDIENTE)
    SolicitudBloque.objects.create(solicitud=sol_A, bloque=bloques["B3"])

    client.force_login(validador_user)
    response = client.post(reverse('resolver_solicitud'), {
        "accion": "rechazar",
        "solicitud": sol_A.id,
        "motivo": "     "
    })
    
    assert response.status_code == 400
    sol_A.refresh_from_db()
    assert sol_A.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE

def test_ac4_004_intento_rechazo_peticion_directa_sin_motivo(client, validador_user, solicitante_user, area_informatica, fecha_futura, bloques):
    sol_A = Solicitud.objects.create(solicitante=solicitante_user, area=area_informatica, fecha=fecha_futura, estado_validacion=Solicitud.EstadoValidacion.PENDIENTE)
    SolicitudBloque.objects.create(solicitud=sol_A, bloque=bloques["B3"])

    client.force_login(validador_user)
    response = client.post(reverse('resolver_solicitud'), {
        "accion": "rechazar",
        "solicitud": sol_A.id
        # Omite "motivo"
    })
    
    assert response.status_code == 400
    sol_A.refresh_from_db()
    assert sol_A.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE