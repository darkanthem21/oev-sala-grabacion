"""US-07. Quién entra al panel del validador."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
import pytest

from personas.models import Rol

@pytest.fixture
def validador_user():
    user = get_user_model().objects.create_user("validador@prueba.local", "clave-larga-123")
    user.groups.add(Group.objects.get(name=Rol.VALIDADOR))
    return user

@pytest.fixture
def solicitante_user():
    return get_user_model().objects.create_user("comun@prueba.local", "clave-larga-123")

def test_el_validador_lo_ve(client, validador_user):
    client.force_login(validador_user)
    respuesta = client.get(reverse("panel_validador"))
    assert respuesta.status_code == 200
    assert "Datos de prueba" not in respuesta.content.decode()
    assert 'id="datos-panel"' in respuesta.content.decode()

def test_un_solicitante_no_entra(client, solicitante_user):
    client.force_login(solicitante_user)
    respuesta = client.get(reverse("panel_validador"))
    assert respuesta.status_code == 302
    assert reverse("login_validacion") in respuesta["Location"]

def test_sin_sesion_no_entra(client):
    assert client.get(reverse("panel_validador")).status_code == 302
