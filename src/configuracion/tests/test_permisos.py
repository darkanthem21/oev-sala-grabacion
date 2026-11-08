# src/configuracion/tests/test_permisos.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import Group
from personas.models import Usuario, Rol

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def solicitante_user():
    user = Usuario.objects.create_user(email="solicitante.permisos@uach.cl", password="123")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

def test_ac1_007_acceso_restringido_administradores(client, solicitante_user):
    url = reverse('panel_reglas')
    
    # Sin sesión
    response_anon = client.get(url)
    assert response_anon.status_code == 302
    assert '/entrar/' in response_anon.url or 'login' in response_anon.url
    
    # Con sesión de solicitante (no admin)
    client.force_login(solicitante_user)
    response_solicitante = client.get(url)
    assert response_solicitante.status_code == 302
    assert 'login' in response_solicitante.url

    # Petición POST directa
    response_post = client.post(url, {'semanas_desfase': 2})
    assert response_post.status_code == 302
    assert 'login' in response_post.url