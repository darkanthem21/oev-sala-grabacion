import pytest
from datetime import date
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from django.core.exceptions import ValidationError

from agenda.models import Bloque, Bloqueo, Dia, Motivo, primera_fecha_pedible
from personas.models import Area, Rol
from solicitudes.models import Solicitud, SolicitudBloque
from solicitudes.services import guardar_solicitud_completa, motivo_horario_invalido

Usuario = get_user_model()

# --- Fixtures ---

@pytest.fixture
def base_setup(client, db):
    area = Area.objects.create(nombre="Informática", activa=True)
    usuario = Usuario.objects.create_user(
        email="docente@uach.cl",
        first_name="María",
        last_name="Docente",
        password="testpassword123",
    )
    usuario.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    usuario.areas.add(area)
    client.force_login(usuario)

    bloque = Bloque.objects.filter(dia=Dia.JUEVES, activo=True).first()
    fecha_minima = primera_fecha_pedible()
    fecha_prueba = fecha_minima + date.resolution * ((Dia.JUEVES - fecha_minima.weekday()) % 7)
    
    return {
        "area": area,
        "usuario": usuario,
        "bloque": bloque,
        "fecha_prueba": fecha_prueba
    }

@pytest.fixture
def setup_wizard(base_setup):
    return base_setup

@pytest.fixture
def setup_disponibilidad(base_setup):
    return base_setup

@pytest.fixture
def setup_solicitud_enviada(base_setup):
    base_setup["fecha"] = base_setup["fecha_prueba"]
    return base_setup

# --- Tests: SolicitarWizard ---

@pytest.mark.us02
def test_ac1_001_omision_seleccion_area(client, setup_wizard):
    '''
    Caso de Prueba [AC1-001]: Omisión de selección de área para usuarios con área única
    '''
    url = reverse("solicitar")
    response = client.get(url)
    assert response.status_code == 200
    assert "Paso 1: Selecciona fecha y horario" in response.content.decode()
    assert "Cambiar área" not in response.content.decode()
    assert client.session.get("solicitud_reserva", {}).get("area_id") == setup_wizard["area"].id

@pytest.mark.us02
def test_ac4_001_seleccion_obligatoria_area(client, setup_wizard):
    '''
    Caso de Prueba [AC4-001]: Selección obligatoria de área para usuarios con múltiples áreas
    '''
    area2 = Area.objects.create(nombre="Medicina", activa=True)
    setup_wizard["usuario"].areas.add(area2)

    # Intento de acceso directo, debe redirigir a selección
    url = reverse("solicitar")
    response = client.get(url)
    assert response.status_code == 302
    assert reverse("solicitar_area") in response["Location"]

    # Pantalla de selección y POST válido
    url_area = reverse("solicitar_area")
    response_area = client.get(url_area)
    assert "Informática" in response_area.content.decode()
    assert "Medicina" in response_area.content.decode()

    response_post = client.post(url_area, {"area": str(area2.id)})
    assert response_post.status_code == 302
    assert reverse("solicitar") in response_post["Location"]
    assert client.session.get("solicitud_reserva", {}).get("area_id") == area2.id

@pytest.mark.us02
def test_ac3_001_flujo_principal_solicitud(client, setup_wizard):
    '''
    Caso de Prueba [AC3-001]: Flujo principal de solicitud exitosa (Ruta Feliz)
    '''
    url = reverse("solicitar")
    
    # Paso 1: Seleccionar Horario
    response_p1 = client.post(url, {
        "paso": "horario",
        "fecha": setup_wizard["fecha_prueba"].isoformat(),
        "bloques": [str(setup_wizard["bloque"].id)],
    })
    assert response_p1.status_code == 302
    assert "paso=2" in response_p1["Location"]

    # Paso 2: Datos de la actividad
    response_p2 = client.post(f"{url}?paso=2", {
        "paso": "datos",
        "motivo": "Grabación cápsula docente",
        "observaciones": "Requiere proyector",
        "personas": 2,
        "form-TOTAL_FORMS": "4",
        "form-INITIAL_FORMS": "0",
        "form-MIN_NUM_FORMS": "0",
        "form-MAX_NUM_FORMS": "4",
        "form-0-nombre": "Juan Acompañante",
        "form-0-correo": "juan@uach.cl",
        "form-1-nombre": "",
        "form-1-correo": "",
        "form-2-nombre": "",
        "form-2-correo": "",
        "form-3-nombre": "",
        "form-3-correo": "",
    })
    assert response_p2.status_code == 302
    assert "paso=3" in response_p2["Location"]

    # Paso 3: Confirmación y aceptación de T&C
    response_p3 = client.post(f"{url}?paso=3", {
        "paso": "confirmacion",
        "acepta_terminos": "on",
    })
    
    solicitud = Solicitud.objects.get(solicitante=setup_wizard["usuario"])
    assert response_p3.status_code == 302
    assert reverse("solicitud_enviada", args=[solicitud.id]) in response_p3["Location"]
    assert solicitud.motivo == "Grabación cápsula docente"
    assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
    assert solicitud.acompanantes.count() == 1

@pytest.mark.us02
def test_ac6_001_validacion_cantidad_duplicidad_acompanantes(client, setup_wizard):
    '''
    Caso de Prueba [AC6-001]: Validación de cantidad y duplicidad de acompañantes
    '''
    # Pre-cargar paso 1 en la sesión
    session = client.session
    session["solicitud_reserva"] = {
        "area_id": setup_wizard["area"].id,
        "area_nombre": "Informática",
        "fecha": setup_wizard["fecha_prueba"].isoformat(),
        "bloques_ids": [setup_wizard["bloque"].id],
        "bloques_texto": f"{setup_wizard['bloque'].inicio:%H:%M} – {setup_wizard['bloque'].termino:%H:%M}"
    }
    session.save()

    url = f"{reverse('solicitar')}?paso=2"

    # Caso A: Declaradas 2 personas pero se llenan 3
    response_a = client.post(url, {
        "paso": "datos",
        "motivo": "Grabación",
        "personas": 2,
        "form-TOTAL_FORMS": "4",
        "form-INITIAL_FORMS": "0",
        "form-MAX_NUM_FORMS": "4",
        "form-0-nombre": "Acomp 1", "form-0-correo": "a1@uach.cl",
        "form-1-nombre": "Acomp 2", "form-1-correo": "a2@uach.cl",
        "form-2-nombre": "", "form-2-correo": "",
        "form-3-nombre": "", "form-3-correo": "",
    })
    assert "faltan los datos de 1 acompañante(s); tienes 2 completo(s)" in response_a.content.decode()

    # Caso B: Correo duplicado
    response_b = client.post(url, {
        "paso": "datos",
        "motivo": "Grabación",
        "personas": 3,
        "form-TOTAL_FORMS": "4",
        "form-INITIAL_FORMS": "0",
        "form-MAX_NUM_FORMS": "4",
        "form-0-nombre": "Acomp 1", "form-0-correo": "dup@uach.cl",
        "form-1-nombre": "Acomp 2", "form-1-correo": "dup@uach.cl",
        "form-2-nombre": "", "form-2-correo": "",
        "form-3-nombre": "", "form-3-correo": "",
    })
    assert "Hay un correo repetido entre los acompañantes" in response_b.content.decode()

    # Caso C: Correo del propio solicitante
    response_c = client.post(url, {
        "paso": "datos",
        "motivo": "Grabación",
        "personas": 2,
        "form-TOTAL_FORMS": "4",
        "form-INITIAL_FORMS": "0",
        "form-MAX_NUM_FORMS": "4",
        "form-0-nombre": "Acomp 1", "form-0-correo": "docente@uach.cl",
        "form-1-nombre": "", "form-1-correo": "",
        "form-2-nombre": "", "form-2-correo": "",
        "form-3-nombre": "", "form-3-correo": "",
    })
    assert "Tu propio correo ya está incluido" in response_c.content.decode()

@pytest.mark.us02
def test_ac10_001_obligatoriedad_terminos_condiciones(client, setup_wizard):
    '''
    Caso de Prueba [AC10-001]: Obligatoriedad de aceptación de Términos y Condiciones
    '''
    session = client.session
    session["solicitud_reserva"] = {
        "area_id": setup_wizard["area"].id,
        "fecha": setup_wizard["fecha_prueba"].isoformat(),
        "bloques_ids": [setup_wizard["bloque"].id],
        "motivo": "Prueba términos",
        "personas": 1,
        "acompanantes": []
    }
    session.save()

    url = f"{reverse('solicitar')}?paso=3"
    response = client.post(url, {
        "paso": "confirmacion"
        # Omitimos explícitamente "acepta_terminos"
    })

    assert response.status_code == 200
    assert "Tienes que aceptar los términos y condiciones" in response.content.decode()
    assert Solicitud.objects.count() == 0

@pytest.mark.us02
def test_ac8_001_solicitud_rango_fechas(client, setup_wizard):
    '''
    Caso de Prueba [AC8-001]: Solicitud de bloque en un rango de fechas (Bloques Recurrentes)
    '''
    url = reverse("solicitar")
    response_p1 = client.post(url, {
        "paso": "horario",
        "fecha": "2026-10-10 to 2026-10-15",
        "bloques": [str(setup_wizard["bloque"].id)],
    })
    assert response_p1.status_code == 200
    assert "Por favor, selecciona un d" in response_p1.content.decode()

def test_techo_en_solicitar(client, setup_wizard):
    url = reverse("solicitar")
    response = client.get(url)
    assert 'class="techo"' in response.content.decode()
    assert 'Cerrar sesión' in response.content.decode()

def test_techo_en_sin_area(client, db):
    usuario_sin_area = Usuario.objects.create_user(
        email="sinarea@uach.cl", password="testpassword123"
    )
    usuario_sin_area.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    client.force_login(usuario_sin_area)
    
    response = client.get(reverse("solicitar"))
    assert 'class="techo"' in response.content.decode()

# --- Tests: DisponibilidadEfectiva ---

@pytest.mark.us02
def test_wizard_paso1_rechaza_bloque_con_solicitud_aceptada(client, setup_disponibilidad):
    otro_usuario = Usuario.objects.create_user(email="otro_disp@uach.cl", password="123")
    otro_usuario.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    sol_aceptada = Solicitud.objects.create(
        solicitante=otro_usuario,
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Reserva aceptada previa",
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
    )
    SolicitudBloque.objects.create(solicitud=sol_aceptada, bloque=setup_disponibilidad["bloque"])

    url = reverse("solicitar")
    response = client.post(url, {
        "paso": "horario",
        "fecha": setup_disponibilidad["fecha_prueba"].isoformat(),
        "bloques": [str(setup_disponibilidad["bloque"].id)],
    })
    assert response.status_code == 200
    assert "Uno o más de los bloques seleccionados ya no están disponibles" in response.content.decode()

@pytest.mark.us02
def test_modelo_solicitud_bloque_rechaza_bloque_con_solicitud_aceptada(setup_disponibilidad):
    sol_aceptada = Solicitud.objects.create(
        solicitante=setup_disponibilidad["usuario"],
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Reserva aceptada previa",
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA,
    )
    SolicitudBloque.objects.create(solicitud=sol_aceptada, bloque=setup_disponibilidad["bloque"])

    otra_solicitud = Solicitud.objects.create(
        solicitante=setup_disponibilidad["usuario"],
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Segunda solicitud",
    )
    with pytest.raises(ValidationError) as ctx:
        SolicitudBloque.objects.create(
            solicitud=otra_solicitud,
            bloque=setup_disponibilidad["bloque"],
        )
    assert "ya se encuentra reservado" in str(ctx.value).lower()

@pytest.mark.us02
def test_modelo_solicitud_bloque_rechaza_bloque_con_solicitud_propia_pendiente(setup_disponibilidad):
    sol_pendiente = Solicitud.objects.create(
        solicitante=setup_disponibilidad["usuario"],
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Primera solicitud pendiente",
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    SolicitudBloque.objects.create(solicitud=sol_pendiente, bloque=setup_disponibilidad["bloque"])

    otra_solicitud = Solicitud.objects.create(
        solicitante=setup_disponibilidad["usuario"],
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Segunda solicitud duplicada",
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    with pytest.raises(ValidationError) as ctx:
        SolicitudBloque.objects.create(
            solicitud=otra_solicitud,
            bloque=setup_disponibilidad["bloque"],
        )
    assert "ya tienes una solicitud pendiente" in str(ctx.value).lower()

@pytest.mark.us02
def test_modelo_solicitud_bloque_permite_solicitud_pendiente_de_distinto_usuario(setup_disponibilidad):
    sol_pendiente = Solicitud.objects.create(
        solicitante=setup_disponibilidad["usuario"],
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Primera solicitud pendiente",
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    SolicitudBloque.objects.create(solicitud=sol_pendiente, bloque=setup_disponibilidad["bloque"])

    otro_usuario = Usuario.objects.create_user(email="competidor@uach.cl", password="123")
    otro_usuario.groups.add(Group.objects.get(name=Rol.SOLICITANTE))
    otra_solicitud = Solicitud.objects.create(
        solicitante=otro_usuario,
        area=setup_disponibilidad["area"],
        fecha=setup_disponibilidad["fecha_prueba"],
        motivo="Solicitud de otro docente",
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    sb = SolicitudBloque.objects.create(
        solicitud=otra_solicitud,
        bloque=setup_disponibilidad["bloque"],
    )
    assert sb.pk is not None

# --- Tests: SolicitudEnviada ---

def _helper_solicitud(setup, usuario, **estados):
    return Solicitud.objects.create(
        solicitante=usuario, 
        area=setup["area"], 
        fecha=setup["fecha"], 
        motivo="Grabar", 
        **estados
    )

@pytest.mark.us02
def test_no_muestra_solicitudes_ajenas(client, setup_solicitud_enviada):
    otro = Usuario.objects.create_user(email="otro@uach.cl", password="x")
    ajena = _helper_solicitud(setup_solicitud_enviada, otro)
    response = client.get(reverse("solicitud_enviada", args=[ajena.id]))
    assert response.status_code == 404

@pytest.mark.us02
def test_requiere_ingreso_de_solicitante(client, setup_solicitud_enviada):
    propia = _helper_solicitud(setup_solicitud_enviada, setup_solicitud_enviada["usuario"])
    client.logout()
    response = client.get(reverse("solicitud_enviada", args=[propia.id]))
    assert reverse("login_solicitante") in response["Location"]

@pytest.mark.us02
def test_muestra_el_estado_actual(client, setup_solicitud_enviada):
    en_revision = _helper_solicitud(setup_solicitud_enviada, setup_solicitud_enviada["usuario"])
    assert "se encuentra en revisión" in client.get(reverse("solicitud_enviada", args=[en_revision.id])).content.decode()
    
    aceptada = _helper_solicitud(setup_solicitud_enviada, setup_solicitud_enviada["usuario"], estado_validacion=Solicitud.EstadoValidacion.ACEPTADA)
    response = client.get(reverse("solicitud_enviada", args=[aceptada.id]))
    assert "está aceptada" in response.content.decode()
    assert "se encuentra en revisión" not in response.content.decode()
