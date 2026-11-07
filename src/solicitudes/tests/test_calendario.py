import pytest
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse

from agenda.models import Bloque, Dia, primera_fecha_pedible, Bloqueo
from personas.models import Area, Rol
from solicitudes.models import Solicitud, SolicitudBloque
from solicitudes.services import obtener_bloques_dia_para_usuario
from solicitudes.wizard import SolicitudWizard

@pytest.fixture
def setup_calendario(client, db):
    bloque_disponible = Bloque.objects.filter(dia=Dia.JUEVES, activo=True).first()
    user = get_user_model().objects.create_user(email="s1@uv.cl", password="123")
    user.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    client.force_login(user)

    fecha_minima = primera_fecha_pedible()
    fecha_prueba = fecha_minima + date.resolution * ((Dia.JUEVES - fecha_minima.weekday()) % 7)
    
    return {
        "bloque_disponible": bloque_disponible,
        "user": user,
        "fecha_prueba": fecha_prueba
    }

@pytest.mark.us02
def test_ac7_001_renderizado_calendario_mensual(client, setup_calendario):
    '''
    Caso de Prueba [AC7-001]: Renderizado del calendario mensual (Lunes a Viernes)
    '''
    url = reverse("calendario")
    response = client.get(f"{url}?year={setup_calendario['fecha_prueba'].year}&month={setup_calendario['fecha_prueba'].month}")
    assert response.status_code == 200
    assert "solicitudes/calendario.html" in [t.name for t in response.templates]
    
    # Validar despliegue de semana hábil
    for dia in ["LUN", "MAR", "MIE", "JUE", "VIE"]:
        assert f">{dia}</th>" in response.content.decode()
        
    # Comprobar la ausencia de Fines de Semana habilitados en la matriz
    assert '<td class="sat available' not in response.content.decode()
    assert '<td class="sun available' not in response.content.decode()

@pytest.mark.us02
def test_ac9_001_interaccion_dias_disponibles(client, setup_calendario):
    '''
    Caso de Prueba [AC9-001]: Interacción exclusiva con días disponibles
    '''
    # Válida un día con bloques listos para marcar (Fecha 1)
    url_bloques = reverse("bloques_dia")
    response = client.get(f"{url_bloques}?fecha={setup_calendario['fecha_prueba'].isoformat()}")
    assert "Disponible" in response.content.decode()
    assert f'value="{setup_calendario["bloque_disponible"].id}"' in response.content.decode()
    
    # Crea e inyecta un bloqueo para una fecha futura (Fecha 2)
    fecha_bloqueada = setup_calendario['fecha_prueba'] + timedelta(days=1)
    Bloqueo.objects.create(desde=fecha_bloqueada, hasta=fecha_bloqueada, motivo="evento")
    
    # Comprueba que el componente de bloques retorna vacío para esa fecha inhabilitada
    response_bloqueado = client.get(f"{url_bloques}?fecha={fecha_bloqueada.isoformat()}")
    assert "No hay bloques disponibles para esta fecha" in response_bloqueado.content.decode()

@pytest.mark.us02
def test_bloque_con_solicitud_aceptada_no_esta_disponible_en_bloques_dia(client, setup_calendario):
    area = Area.objects.create(nombre="Área Test", activa=True)
    solicitud_aceptada = Solicitud.objects.create(
        solicitante=setup_calendario["user"],
        area=area,
        fecha=setup_calendario["fecha_prueba"],
        motivo="Motivo test",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
    )
    SolicitudBloque.objects.create(
        solicitud=solicitud_aceptada,
        bloque=setup_calendario["bloque_disponible"],
    )

    url = reverse("bloques_dia")
    response = client.get(f"{url}?fecha={setup_calendario['fecha_prueba'].isoformat()}")
    assert response.status_code == 200
    assert f'value="{setup_calendario["bloque_disponible"].id}"' not in response.content.decode()
