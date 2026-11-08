# src/configuracion/tests/test_parametros.py
import pytest
from datetime import time, timedelta
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import Group
from personas.models import Usuario, Rol, Area
from configuracion.models import Parametros
from solicitudes.models import Solicitud, SolicitudBloque
from agenda.models import Bloque, Dia

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def admin_user():
    return Usuario.objects.create_user(email="admin.config@uach.cl", password="123", is_staff=True)

@pytest.fixture
def solicitante_user():
    user = Usuario.objects.create_user(email="solicitante.config@uach.cl", password="123")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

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

def test_ac1_004_configuracion_desfase_minimo(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, semanas_desfase=2)
    response = client.post(reverse('panel_reglas'), post_data)
    assert response.status_code == 302
    assert Parametros.cargar().semanas_desfase == 2

def test_ac1_005_configuracion_confirmacion_previa(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, plazo_confirmacion_dias=3)
    response = client.post(reverse('panel_reglas'), post_data)
    assert response.status_code == 302
    assert Parametros.cargar().plazo_confirmacion_dias == 3

def test_ac1_006_rechazo_valores_invalidos(client, admin_user, parametros_base):
    client.force_login(admin_user)
    # Enviamos valores fuera de rango para validadores Min/Max definidos en el modelo
    post_data = get_post_data(parametros_base, semanas_desfase=-1, plazo_confirmacion_dias=0)
    response = client.post(reverse('panel_reglas'), post_data)
    assert response.status_code == 200 # Renderiza el formulario con errores
    
    parametros_actualizados = Parametros.cargar()
    assert parametros_actualizados.semanas_desfase == parametros_base.semanas_desfase
    assert parametros_actualizados.plazo_confirmacion_dias == parametros_base.plazo_confirmacion_dias

def test_ac2_001_valores_defecto_cargados(client, admin_user):
    client.force_login(admin_user)
    response = client.get(reverse('panel_reglas'))
    assert response.status_code == 200
    
    p = Parametros.cargar()
    
    # Comparamos contra el atributo default del modelo, haciendo la prueba invulnerable a cambios futuros
    assert p.semanas_desfase == Parametros._meta.get_field('semanas_desfase').default
    assert p.plazo_confirmacion_dias == Parametros._meta.get_field('plazo_confirmacion_dias').default
    assert p.tope_mensual == Parametros._meta.get_field('tope_mensual').default
    assert p.max_bloques_solicitud == Parametros._meta.get_field('max_bloques_solicitud').default
    assert p.terminos == Parametros._meta.get_field('terminos').default

def test_ac2_002_parametros_editables_persisten(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, semanas_desfase=3, plazo_confirmacion_dias=5)
    client.post(reverse('panel_reglas'), post_data)
    
    client.logout()
    client.force_login(admin_user)
    p = Parametros.cargar()
    assert p.semanas_desfase == 3
    assert p.plazo_confirmacion_dias == 5

def test_ac2_003_sistema_opera_valores_defecto(client, solicitante_user):
    client.force_login(solicitante_user)
    p = Parametros.cargar()
    assert p.semanas_desfase == Parametros._meta.get_field('semanas_desfase').default
    response = client.get(reverse('calendario'))
    assert response.status_code == 200

def test_ac3_001_cambio_rige_solicitudes_nuevas(client, admin_user, solicitante_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, semanas_desfase=2)
    client.post(reverse('panel_reglas'), post_data)
    
    client.force_login(solicitante_user)
    response = client.get(reverse('calendario'))
    assert response.status_code == 200
    assert response.context['fecha_minima'] >= timezone.localdate() + timedelta(days=7)

def test_ac3_002_solicitud_enviada_no_invalida(client, admin_user, solicitante_user, parametros_base):
    area = Area.objects.create(nombre="Test", activa=True)
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_user, area=area, fecha=timezone.localdate() + timedelta(days=10),
        motivo="Test", estado_validacion=Solicitud.EstadoValidacion.PENDIENTE
    )
    for i in range(3):
        # CORRECCIÓN: Usar datetime.time en lugar de strings al insertar directamente por ORM
        b = Bloque.objects.create(dia=Dia.LUNES, inicio=time(8+i, 0), termino=time(9+i, 0), activo=True)
        SolicitudBloque.objects.create(solicitud=solicitud, bloque=b)
    
    assert solicitud.solicitudes_bloques.count() == 3
    
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, max_bloques_solicitud=1) # Reducido a 1
    client.post(reverse('panel_reglas'), post_data)
    
    solicitud.refresh_from_db()
    assert solicitud.solicitudes_bloques.count() == 3
    assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE

def test_ac3_003_cambio_confirmacion_previa_no_altera(client, admin_user, solicitante_user, parametros_base):
    area = Area.objects.create(nombre="Test", activa=True)
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_user, area=area, fecha=timezone.localdate() + timedelta(days=10),
        motivo="Test", estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA
    )
    
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, plazo_confirmacion_dias=4)
    client.post(reverse('panel_reglas'), post_data)
    
    solicitud.refresh_from_db()
    assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.CONFIRMADA

def test_ac5_001_edicion_terminos_condiciones(client, admin_user, solicitante_user, parametros_base):
    client.force_login(admin_user)
    nuevos_terminos = "Nuevos términos de prueba inyectados en runtime"
    post_data = get_post_data(parametros_base, terminos=nuevos_terminos)
    client.post(reverse('panel_reglas'), post_data)
    
    client.force_login(solicitante_user)
    session = client.session
    area = Area.objects.create(nombre="Test T", activa=True)
    solicitante_user.areas.add(area)
    # El paso 3 vuelve a validar el horario: el bloque tiene que ser del día de la fecha.
    fecha = primera_fecha_pedible()
    bloque = Bloque.objects.filter(dia=fecha.weekday(), activo=True).order_by("inicio").first()
    session["solicitud_reserva"] = {
        "area_id": area.id, "area_nombre": area.nombre, "motivo": "Motivo",
        "fecha": (timezone.localdate() + timedelta(days=14)).strftime("%Y-%m-%d"), "bloques_ids": [1],
    }
    session.save()
    
    response = client.get(f"{reverse('solicitar')}?paso=3")
    assert response.status_code == 200
    assert nuevos_terminos in response.content.decode('utf-8')

def test_ac5_002_persistencia_saltos_linea(client, admin_user, parametros_base):
    client.force_login(admin_user)
    texto = "Párrafo 1\n\nPárrafo 2 con ñ, á, é"
    post_data = get_post_data(parametros_base, terminos=texto)
    client.post(reverse('panel_reglas'), post_data)
    
    p = Parametros.cargar()
    assert "Párrafo 1\n\nPárrafo 2" in p.terminos

def test_ac6_001_restriccion_bloques_solicitud(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, max_bloques_solicitud=2)
    client.post(reverse('panel_reglas'), post_data)
    assert Parametros.cargar().max_bloques_solicitud == 2

def test_ac6_002_restriccion_tope_mensual(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, tope_mensual=1)
    client.post(reverse('panel_reglas'), post_data)
    assert Parametros.cargar().tope_mensual == 1

def test_ac6_003_configuracion_inasistencias_sanciones(client, admin_user, parametros_base):
    client.force_login(admin_user)
    post_data = get_post_data(parametros_base, inasistencias_para_sancion=3, dias_sancion=15)
    client.post(reverse('panel_reglas'), post_data)
    
    p = Parametros.cargar()
    assert p.inasistencias_para_sancion == 3
    assert p.dias_sancion == 15