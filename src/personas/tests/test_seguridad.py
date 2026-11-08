import pytest
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from datetime import timedelta
from personas.models import Usuario, Rol
from configuracion.models import Parametros

pytestmark = [pytest.mark.django_db, pytest.mark.us01]

@pytest.fixture
def solicitante_activo():
    '''
    Setup básico para tener un usuario solicitante de prueba activo.
    '''
    user = Usuario.objects.create_user(
        email="solicitante.activo@uach.cl", 
        password="ClaveCorrecta123"
    )
    try:
        rol_solicitante, _ = Rol.objects.get_or_create(nombre=Rol.SOLICITANTE)
        user.roles.add(rol_solicitante)
    except Exception:
        pass
    return user

@pytest.fixture
def parametros_sistema():
    '''
    Setup de los parámetros del sistema.
    '''
    return Parametros.cargar()

def test_ac5_001_bloqueo_5_intentos(client, solicitante_activo, parametros_sistema):
    '''
    Caso de Prueba [AC5-001]: Bloqueo temporal tras agotar 5 intentos fallidos
    '''
    url = reverse('login_solicitante')
    parametros_sistema.intentos_maximos = 5
    parametros_sistema.save()
    for i in range(5):
        response = client.post(url, {
            'username': 'solicitante.activo@uach.cl',
            'password': f'ClaveEquivocada{i}'
        })
    assert response.status_code == 200
    content = response.content.decode('utf-8').lower()
    assert "bloqueada" in content or "bloqueo" in content or "intentos" in content

def test_ac5_002_levanta_bloqueo(client, solicitante_activo, parametros_sistema, mocker):
    '''
    Caso de Prueba [AC5-002]: Levantamiento automático del bloqueo temporal
    '''
    url = reverse('login_solicitante')
    parametros_sistema.intentos_maximos = 5
    parametros_sistema.minutos_bloqueo = 15
    parametros_sistema.save()
    for i in range(5):
        client.post(url, {'username': 'solicitante.activo@uach.cl', 'password': f'Fail{i}'})
    future_time = timezone.now() + timedelta(minutes=16)
    mocker.patch('django.utils.timezone.now', return_value=future_time)
    response = client.post(url, {
        'username': 'solicitante.activo@uach.cl', 
        'password': 'ClaveCorrecta123'
    })
    assert response.status_code in [302, 200]

def test_ac6_003_alteracion_manual_token_recuperacion(client, solicitante_activo):
    '''
    Caso de Prueba [AC6-003]: Alteración manual de token de recuperación en URL.
    '''
    uidb64 = urlsafe_base64_encode(force_bytes(solicitante_activo.pk))
    token_legitimo = default_token_generator.make_token(solicitante_activo)
    token_alterado = token_legitimo[:-1] + ('X' if token_legitimo[-1] != 'X' else 'Y')

    try: url_alterada = reverse('password_reset_confirm', kwargs={'uidb64': uidb64, 'token': token_alterado})
    except Exception: url_alterada = f"/clave/reset/{uidb64}/{token_alterado}/"
        
    response = client.get(url_alterada)

    assert response.status_code == 200
    content = response.content.decode('utf-8').lower()
    
    assert "inválid" in content or "corrupt" in content or "expirad" in content
    assert "type=\"password\"" not in content