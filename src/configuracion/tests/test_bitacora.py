# src/configuracion/tests/test_bitacora.py
import pytest
from django.contrib.auth.models import Group
from django.urls import reverse
from personas.models import Rol, Usuario
from configuracion.models import Parametros, CambioParametro
from configuracion.admin import CambioParametroAdmin
from django.contrib.admin.sites import site

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def admin_user():
    return Usuario.objects.create_user(email="admin.bitacora@uach.cl", password="123", is_staff=True)

@pytest.fixture
def parametros_base():
    return Parametros.cargar()

def get_post_data(parametros, **kwargs):
    data = {
        'pedir_dia': parametros.pedir_dia,
        'pedir_hora': parametros.pedir_hora.strftime('%H:%M'),
        'semanas_desfase': parametros.semanas_desfase,
        'plazo_confirmacion_dias': parametros.plazo_confirmacion_dias,
        'tope_mensual': parametros.tope_mensual,
        'max_bloques_solicitud': parametros.max_bloques_solicitud,
        'inasistencias_para_sancion': parametros.inasistencias_para_sancion,
        'dias_sancion': parametros.dias_sancion,
        'intentos_maximos': parametros.intentos_maximos,
        'minutos_bloqueo': parametros.minutos_bloqueo,
        'terminos': parametros.terminos
    }
    data.update(kwargs)
    return data

def test_ac4_001_registro_autor_fecha(client, admin_user, parametros_base):
    client.force_login(admin_user)
    url = reverse('panel_reglas')
    
    post_data = get_post_data(parametros_base, dias_sancion=45)
    response = client.post(url, post_data)
    assert response.status_code == 302
    
    cambios = CambioParametro.objects.all()
    assert cambios.count() > 0
    
    ultimo_cambio = cambios.first()
    assert ultimo_cambio.campo == 'dias_sancion'
    assert ultimo_cambio.antes == str(parametros_base.dias_sancion)
    assert ultimo_cambio.despues == '45'
    assert ultimo_cambio.quien == admin_user
    assert ultimo_cambio.cuando is not None

def test_ac4_002_inmutabilidad_historial(admin_user):
    admin_model = CambioParametroAdmin(CambioParametro, site)
    
    class MockRequest:
        user = admin_user
        
    assert not admin_model.has_change_permission(MockRequest())
    assert not admin_model.has_delete_permission(MockRequest())
    assert not admin_model.has_add_permission(MockRequest())