import re
import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from personas.models import Area, Rol

Usuario = get_user_model()

@pytest.fixture
def solicitante_user():
    usuario = Usuario.objects.create_user(email="docente@uach.cl", password="x")
    usuario.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    usuario.areas.add(Area.objects.create(nombre="Informática", activa=True))
    return usuario

def _pestana_activa(response):
    """El texto de la pestaña marcada con aria-current."""
    html = response.content.decode()
    # Buscar el inicio y fin del bloque de navegación
    start_index = html.find('class="pestanas"')
    if start_index == -1:
        return None
    nav_end = html.find("</nav>", start_index)
    nav = html[start_index:nav_end]
    activas = re.findall(r'aria-current="page">([^<]+)</a>', nav)
    assert len(activas) == 1, f"Expected 1 active tab, found {len(activas)}: {activas}"
    return activas[0]

@pytest.mark.us02
def test_configuracion_trae_solo_su_techo(client):
    admin = Usuario.objects.create_user(email="admin@uach.cl", password="x", is_staff=True)
    client.force_login(admin)
    response = client.get(reverse("panel_bloques"))
    assert response.status_code == 200
    assert "barra-superior" not in response.content.decode()
    assert response.content.decode().count('class="techo"') == 1

@pytest.mark.us02
def test_calendario_publico_no_trae_barra_aunque_haya_sesion(client):
    usuario = Usuario.objects.create_user(email="docente@uach.cl", password="x")
    client.force_login(usuario)
    response = client.get(reverse("calendario"))
    assert "barra-superior" not in response.content.decode()

@pytest.mark.us02
def test_solicitante_usa_techo_con_pestanas(client, solicitante_user):
    client.force_login(solicitante_user)
    response = client.get(reverse("mis_solicitudes"))
    assert response.content.decode().count('class="techo"') == 1
    assert f'href="{reverse("solicitar")}"' in response.content.decode()
    assert "barra-superior" not in response.content.decode()

@pytest.mark.us02
def test_pestana_activa_segun_la_pantalla(client, solicitante_user):
    client.force_login(solicitante_user)
    casos = [
        (reverse("solicitar"), "Solicitar reserva"),
        (reverse("mis_solicitudes"), "Mis solicitudes"),
        (f'{reverse("mis_solicitudes")}?vista=anteriores', "Mis solicitudes"),
    ]
    for url, activa in casos:
        response = client.get(url)
        assert _pestana_activa(response) == activa

@pytest.mark.us02
def test_seleccion_de_area_cuenta_como_solicitar(client, solicitante_user):
    solicitante_user.areas.add(Area.objects.create(nombre="Medicina", activa=True))
    client.force_login(solicitante_user)
    response = client.get(reverse("solicitar_area"))
    assert _pestana_activa(response) == "Solicitar reserva"
