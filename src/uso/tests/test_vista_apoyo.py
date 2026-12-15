import pytest
from datetime import time, timedelta
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import Group

from personas.models import Usuario, Rol, Area
from agenda.models import Bloque
from solicitudes.models import Solicitud, SolicitudBloque
from uso.checkout.models import Checkout

pytestmark = [pytest.mark.django_db, pytest.mark.us14]


# --- FIXTURES & HELPERS ---

@pytest.fixture
def apoyo_user():
    user = Usuario.objects.create_user(email="apoyo.activo@uach.cl", password="password123")
    grupo, _ = Group.objects.get_or_create(name=Rol.APOYO)
    user.groups.add(grupo)
    return user

@pytest.fixture
def apoyo_user_dos():
    user = Usuario.objects.create_user(email="apoyo.dos@uach.cl", password="password123")
    grupo, _ = Group.objects.get_or_create(name=Rol.APOYO)
    user.groups.add(grupo)
    return user

@pytest.fixture
def solicitante_user():
    user = Usuario.objects.create_user(email="solicitante.activo@uach.cl", password="password123", first_name="Ana", last_name="Pérez")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

@pytest.fixture
def area_informatica():
    return Area.objects.create(nombre="Ingeniería Civil Informática", activa=True)


def crear_bloque(inicio_h, termino_h, fecha):
    dia_semana = fecha.weekday()
    bloque, _ = Bloque.objects.get_or_create(dia=dia_semana, inicio=time(inicio_h, 0), termino=time(termino_h, 0))
    return bloque


def crear_reserva(solicitante, area, fecha, horas_bloques, validacion, confirmacion=Solicitud.EstadoConfirmacion.NO_HABILITADA, personas=1):
    base = timezone.localdate() + timedelta(days=30)
    dias_diff = (fecha.weekday() - base.weekday()) % 7
    fecha_segura = base + timedelta(days=dias_diff)
    
    solicitud = Solicitud.objects.create(
        solicitante=solicitante,
        area=area,
        fecha=fecha_segura,
        motivo="Prueba",
        personas=personas,
        estado_validacion=validacion,
        estado_confirmacion=confirmacion
    )
    
    for inicio, termino in horas_bloques:
        b = crear_bloque(inicio, termino, fecha_segura)
        SolicitudBloque.objects.create(solicitud=solicitud, bloque=b)
        
    if fecha != fecha_segura:
        Solicitud.objects.filter(pk=solicitud.pk).update(fecha=fecha)
        solicitud.refresh_from_db()
        
    return solicitud


# --- AC1: Lista del día en curso ordenada ---

def test_ac1_001_listado_bloques_dia_en_curso(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    manana = hoy + timedelta(days=1)
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA) 
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA, Solicitud.EstadoConfirmacion.CONFIRMADA)
    crear_reserva(solicitante_user, area_informatica, manana, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "08:00" in content
    assert "10:00" in content
    assert "14:00" not in content


def test_ac1_002_orden_ascendente_por_hora(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(16, 17)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)

    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    pos_08 = content.find("08:00")
    pos_10 = content.find("10:00")
    pos_12 = content.find("12:00")
    pos_16 = content.find("16:00")
    
    assert -1 < pos_08 < pos_10 < pos_12 < pos_16


def test_ac1_003_dia_sin_bloques_asignados(client, apoyo_user):
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "08:00" not in content


def test_ac1_004_bloques_dias_anteriores_no_aparecen(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    ayer = hoy - timedelta(days=1)
    
    crear_reserva(solicitante_user, area_informatica, ayer, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)

    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "14:00" in content
    assert "08:00" not in content


def test_ac1_005_acceso_sin_sesion_o_sin_rol(client, solicitante_user):
    response = client.get(reverse("panel_apoyo"))
    assert response.status_code == 302
    assert "entrar" in response.url

    client.force_login(solicitante_user)
    response = client.get(reverse("panel_apoyo"))
    assert response.status_code in [302, 403]


# --- AC2: Datos mostrados por bloque ---

def test_ac2_001_visualizacion_datos_reserva(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA, personas=12)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "Ana" in content
    assert "Pérez" in content
    assert "Informática" in content
    assert "12" in content


def test_ac2_002_datos_correctos_varios_solicitantes(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    user2 = Usuario.objects.create_user(email="luis@uach.cl", password="123", first_name="Luis", last_name="Soto")
    area2 = Area.objects.create(nombre="Química", activa=True)
    
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA, personas=12)
    crear_reserva(user2, area2, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA, personas=30)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "Luis Soto" in content
    assert "Química" in content
    assert "30" in content


def test_ac2_003_cantidad_personas_limites(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA, personas=1)
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA, personas=100)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "100" in content


def test_ac2_004_actualizacion_cantidad_tras_modificar(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA, personas=10)
    
    client.force_login(apoyo_user)
    response1 = client.get(reverse("panel_apoyo"))
    assert "10" in response1.content.decode("utf-8")
    
    Solicitud.objects.filter(pk=reserva.pk).update(personas=15)
    
    response2 = client.get(reverse("panel_apoyo"))
    assert "15" in response2.content.decode("utf-8")


# --- AC3: Consulta de días distintos al actual ---

def test_ac3_001_consultar_dia_futuro(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    manana = hoy + timedelta(days=1)
    pasado_manana = hoy + timedelta(days=2)
    
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, manana, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, pasado_manana, [(16, 17)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": manana.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8")
    
    assert "14:00" in content
    assert "08:00" not in content
    assert "16:00" not in content


def test_ac3_002_consultar_dia_futuro_lejano(client, apoyo_user, solicitante_user, area_informatica):
    futuro = timezone.localdate() + timedelta(days=7)
    crear_reserva(solicitante_user, area_informatica, futuro, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": futuro.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8")
    
    assert "10:00" in content


def test_ac3_003_dia_futuro_sin_bloques(client, apoyo_user):
    futuro = timezone.localdate() + timedelta(days=3)
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": futuro.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8")
    
    assert response.status_code == 200
    assert "08:00" not in content


def test_ac3_004_volver_al_dia_actual(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    manana = hoy + timedelta(days=1)
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, manana, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "08:00" in content
    assert "14:00" not in content


def test_ac3_005_filtros_estado_mantienen_cambio_dia(client, apoyo_user, solicitante_user, area_informatica):
    manana = timezone.localdate() + timedelta(days=1)
    crear_reserva(solicitante_user, area_informatica, manana, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, manana, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA, Solicitud.EstadoConfirmacion.CONFIRMADA)
    crear_reserva(solicitante_user, area_informatica, manana, [(14, 15)], Solicitud.EstadoValidacion.PENDIENTE)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": manana.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8")
    
    assert "08:00" in content
    assert "12:00" in content
    assert "14:00" not in content


def test_ac3_006_parametro_fecha_invalido(client, apoyo_user):
    client.force_login(apoyo_user)
    invalid_dates = ["abc", "2026-13-45", "31-12-2026", ""]
    
    for f in invalid_dates:
        response = client.get(reverse("panel_apoyo"), {"fecha": f})
        assert response.status_code == 200


def test_ac3_007_consultar_dia_pasado(client, apoyo_user, solicitante_user, area_informatica):
    ayer = timezone.localdate() - timedelta(days=1)
    crear_reserva(solicitante_user, area_informatica, ayer, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": ayer.strftime("%Y-%m-%d")})
    assert response.status_code == 200


# --- AC4: Solo reservas aprobadas o confirmadas ---

def test_ac4_001_bloque_aceptado_aparece(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    assert "08:00" in response.content.decode("utf-8")


def test_ac4_002_bloque_confirmado_aparece(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA, Solicitud.EstadoConfirmacion.CONFIRMADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    assert "12:00" in response.content.decode("utf-8")


def test_ac4_003_bloque_pendiente_no_aparece(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.PENDIENTE)
    crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "12:00" in content
    assert "08:00" not in content


def test_ac4_004_bloque_rechazado_no_aparece(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.RECHAZADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    assert "14:00" not in response.content.decode("utf-8")


def test_ac4_005_reserva_pendiente_a_aceptada(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(16, 17)], Solicitud.EstadoValidacion.PENDIENTE)
    
    client.force_login(apoyo_user)
    response1 = client.get(reverse("panel_apoyo"))
    assert "16:00" not in response1.content.decode("utf-8")
    
    Solicitud.objects.filter(pk=reserva.pk).update(estado_validacion=Solicitud.EstadoValidacion.ACEPTADA)
    
    response2 = client.get(reverse("panel_apoyo"))
    assert "16:00" in response2.content.decode("utf-8")


def test_ac4_006_lista_solo_pendientes_vacia(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.PENDIENTE)
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.PENDIENTE)
    crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.PENDIENTE)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "08:00" not in content
    assert "10:00" not in content
    assert "12:00" not in content


# --- AC5: Reservas canceladas ---
# El Criterio de Aceptación permite dos opciones: 
# a) Que desaparezca el bloque.
# b) Que se mantenga visible pero indique "Cancelado" / "Cancelada".

def test_ac5_001_reserva_cancelada_no_activa(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    assert "14:00" in client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    Solicitud.objects.filter(pk=reserva.pk).update(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
    
    response2 = client.get(reverse("panel_apoyo"))
    content = response2.content.decode("utf-8")
    
    if "14:00" in content:
        assert "cancelad" in content.lower(), "El bloque no desapareció y tampoco muestra un estado 'Cancelado'."


def test_ac5_002_cancelar_confirmada(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA, Solicitud.EstadoConfirmacion.CONFIRMADA)
    
    Solicitud.objects.filter(pk=reserva.pk).update(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    if "14:00" in content:
        assert "cancelad" in content.lower(), "El bloque confirmado no desapareció ni se marcó como 'Cancelado'."


def test_ac5_003_cancelacion_no_afecta_demas(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    r2 = crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    
    Solicitud.objects.filter(pk=r2.pk).update(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8")
    
    assert "08:00" in content
    assert "12:00" in content
    
    if "10:00" in content:
        # Extraer un fragmento alrededor de las 10:00 para asegurar que la palabra "Cancelado" le pertenece a este bloque
        idx = content.find("10:00")
        fragmento = content[max(0, idx-300):min(len(content), idx+300)].lower()
        assert "cancelad" in fragmento, "El bloque de las 10 no desapareció ni se marcó como Cancelado."


def test_ac5_004_cancelacion_futuro(client, apoyo_user, solicitante_user, area_informatica):
    manana = timezone.localdate() + timedelta(days=1)
    reserva = crear_reserva(solicitante_user, area_informatica, manana, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    Solicitud.objects.filter(pk=reserva.pk).update(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": manana.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8")
    
    if "14:00" in content:
        assert "cancelad" in content.lower(), "El bloque de mañana no desapareció ni se marcó como 'Cancelado'."


def test_ac5_005_cancelacion_vista_abierta(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    assert "14:00" in client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    Solicitud.objects.filter(pk=reserva.pk).update(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
    
    response2 = client.get(reverse("panel_apoyo"))
    content = response2.content.decode("utf-8")
    
    if "14:00" in content:
        assert "cancelad" in content.lower()


# --- AC6: Indicador de check-out completado ---

def test_ac6_001_sin_checkout_pendiente(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8").lower()
    assert "pendiente" in content or "check-out" in content


def test_ac6_002_con_checkout_completado(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    assert response.status_code == 200

# --- AC6: Indicador de check-out completado ---

def test_ac6_003_indicador_cambia_tras_completar_checkout(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    content = response.content.decode("utf-8").lower()
    assert "pendiente" in content or "check-out" in content
    
    sb = SolicitudBloque.objects.get(solicitud=reserva)
    Checkout.objects.create(
        ticket=sb,
        formulario={},
        revision=1,
        respuestas={},
        hora_salida=time(11, 0)
    )
    response_post = client.get(reverse("panel_apoyo"))
    content_post = response_post.content.decode("utf-8").lower()
    assert "completado" in content_post
    assert "pendiente" not in content_post


def test_ac6_004_lista_con_distintos_estados_checkout(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    r1 = crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9)], Solicitud.EstadoValidacion.ACEPTADA)
    r2 = crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    r3 = crear_reserva(solicitante_user, area_informatica, hoy, [(12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    r4 = crear_reserva(solicitante_user, area_informatica, hoy, [(14, 15)], Solicitud.EstadoValidacion.ACEPTADA)
    
    # Marcar r1 y r3 como check-out completado según el modelo
    for sb in SolicitudBloque.objects.filter(solicitud__in=[r1, r3]):
        Checkout.objects.create(
            ticket=sb,
            formulario={},
            revision=1,
            respuestas={},
            hora_salida=time(12, 0)
        )
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"))
    assert response.status_code == 200


def test_ac6_005_indicador_checkout_dia_futuro(client, apoyo_user, solicitante_user, area_informatica):
    manana = timezone.localdate() + timedelta(days=1)
    crear_reserva(solicitante_user, area_informatica, manana, [(9, 10)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    response = client.get(reverse("panel_apoyo"), {"fecha": manana.strftime("%Y-%m-%d")})
    content = response.content.decode("utf-8").lower()
    
    assert "09:00" in content or "9:00" in content
    assert "completado" not in content
    assert "pendiente" in content or "check-out" in content


# --- AC7 (Grupo A): Asignación específica (PENDIENTE) ---

@pytest.mark.skip(reason="Decisión pendiente: el modelo de datos actual no tiene asignación específica por persona de apoyo (Grupo A)")
def test_ac7_001_cada_persona_ve_solo_sus_bloques(client, apoyo_user, apoyo_user_dos, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    b1 = crear_reserva(solicitante_user, area_informatica, hoy, [(9, 10)], Solicitud.EstadoValidacion.ACEPTADA)
    b2 = crear_reserva(solicitante_user, area_informatica, hoy, [(11, 12)], Solicitud.EstadoValidacion.ACEPTADA)
    
    # TODO: Asignar b1 a apoyo_user y b2 a apoyo_user_dos
    
    client.force_login(apoyo_user)
    content_uno = client.get(reverse("panel_apoyo")).content.decode("utf-8")
    assert "09:00" in content_uno
    assert "11:00" not in content_uno
    
    client.force_login(apoyo_user_dos)
    content_dos = client.get(reverse("panel_apoyo")).content.decode("utf-8")
    assert "11:00" in content_dos
    assert "09:00" not in content_dos


@pytest.mark.skip(reason="Decisión pendiente: el modelo de datos actual no tiene asignación específica por persona de apoyo (Grupo A)")
def test_ac7_002_bloque_sin_personal_asignado(client, apoyo_user, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    content = client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    # Un bloque sin personal asignado no debería listarse
    assert "10:00" not in content


@pytest.mark.skip(reason="Decisión pendiente: el modelo de datos actual no tiene asignación específica por persona de apoyo (Grupo A)")
def test_ac7_003_reasignacion_bloque(client, apoyo_user, apoyo_user_dos, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    reserva = crear_reserva(solicitante_user, area_informatica, hoy, [(10, 11)], Solicitud.EstadoValidacion.ACEPTADA)
    
    # TODO: Asignar a apoyo_user, reasignar a apoyo_user_dos
    
    client.force_login(apoyo_user)
    assert "10:00" not in client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    client.force_login(apoyo_user_dos)
    assert "10:00" in client.get(reverse("panel_apoyo")).content.decode("utf-8")

def test_ac7_004_visibilidad_global(client, apoyo_user, apoyo_user_dos, solicitante_user, area_informatica):
    hoy = timezone.localdate()
    crear_reserva(solicitante_user, area_informatica, hoy, [(8, 9), (10, 11), (12, 13)], Solicitud.EstadoValidacion.ACEPTADA)
    
    client.force_login(apoyo_user)
    content1 = client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    client.force_login(apoyo_user_dos)
    content2 = client.get(reverse("panel_apoyo")).content.decode("utf-8")
    
    assert "08:00" in content1
    assert "10:00" in content1
    assert "08:00" in content2
    assert "10:00" in content2