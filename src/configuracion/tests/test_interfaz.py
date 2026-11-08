import pytest
from django.urls import reverse
from personas.models import Usuario

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def admin_user():
    return Usuario.objects.create_user(email="admin.interfaz@uach.cl", password="123", is_staff=True)

def test_ac1_001_verificacion_visual_panel(client, admin_user):
    client.force_login(admin_user)
    
    # Verificar pestaña de bloques
    url_bloques = reverse('panel_bloques')
    response_bloques = client.get(url_bloques)
    assert response_bloques.status_code == 200
    content_bloques = response_bloques.content.decode('utf-8').lower()
    
    assert 'hora' in content_bloques or 'inicio' in content_bloques
    assert 't' in content_bloques and 'rmino' in content_bloques
    
    # Verificar pestaña de reglas
    url_reglas = reverse('panel_reglas')
    response_reglas = client.get(url_reglas)
    assert response_reglas.status_code == 200
    content_reglas = response_reglas.content.decode('utf-8').lower()
    
    assert 'desfase m' in content_reglas
    assert 'confirmaci' in content_reglas
    assert 'guardar cambios' in content_reglas