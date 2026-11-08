# src/configuracion/tests/test_bloques.py
import pytest
from django.urls import reverse
from personas.models import Usuario
from agenda.models import Bloque, Dia

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def admin_user():
    return Usuario.objects.create_user(email="admin.bloques@uach.cl", password="123", is_staff=True)

def test_ac1_002_creacion_edicion_bloques(client, admin_user):
    client.force_login(admin_user)
    url_crear = reverse('editar_bloque')
    
    # Crear bloque
    post_data = {'dia': Dia.LUNES, 'inicio': '09:00', 'termino': '10:30', 'activo': True}
    response = client.post(url_crear, post_data)
    assert response.status_code == 302
    assert Bloque.objects.filter(dia=Dia.LUNES, inicio='09:00:00', termino='10:30:00').exists()
    
    # Editar bloque
    bloque = Bloque.objects.get(dia=Dia.LUNES, inicio='09:00:00')
    url_editar = f"{reverse('editar_bloque')}?id={bloque.id}"
    post_data_edit = {'dia': Dia.LUNES, 'inicio': '09:00', 'termino': '11:00', 'activo': True}
    response_edit = client.post(url_editar, post_data_edit)
    assert response_edit.status_code == 302
    
    bloque.refresh_from_db()
    assert bloque.termino.strftime('%H:%M') == '11:00'

def test_ac1_003_rechazo_bloques_invalidos(client, admin_user):
    client.force_login(admin_user)
    url_crear = reverse('editar_bloque')
    
    # Término anterior al inicio
    response_invalido1 = client.post(url_crear, {'dia': Dia.MARTES, 'inicio': '12:00', 'termino': '10:00', 'activo': True})
    assert response_invalido1.status_code == 200
    assert not Bloque.objects.filter(dia=Dia.MARTES, inicio='12:00:00').exists()
    
    # Inicio igual a término
    response_invalido2 = client.post(url_crear, {'dia': Dia.MARTES, 'inicio': '12:00', 'termino': '12:00', 'activo': True})
    assert response_invalido2.status_code == 200
    assert not Bloque.objects.filter(dia=Dia.MARTES, inicio='12:00:00').exists()
    
    # Solapamiento
    Bloque.objects.create(dia=Dia.MIERCOLES, inicio='09:00', termino='10:30', activo=True)
    response_solapado = client.post(url_crear, {'dia': Dia.MIERCOLES, 'inicio': '10:00', 'termino': '11:00', 'activo': True})
    assert response_solapado.status_code == 200
    assert not Bloque.objects.filter(dia=Dia.MIERCOLES, inicio='10:00:00').exists()