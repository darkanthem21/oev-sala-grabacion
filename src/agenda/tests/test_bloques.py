# src/agenda/tests/test_bloques.py
import pytest
from django.utils import timezone
from datetime import timedelta
from personas.models import Usuario, Rol, Area
from django.contrib.auth.models import Group
from agenda.models import Bloque, Dia
from solicitudes.models import Solicitud, SolicitudBloque
from django.urls import reverse

pytestmark = [pytest.mark.django_db, pytest.mark.us04]

@pytest.fixture
def admin_user():
    return Usuario.objects.create_user(email="admin.agenda.bloques@uach.cl", password="123", is_staff=True)

@pytest.fixture
def solicitante_user():
    user = Usuario.objects.create_user(email="soli.agenda.bloques@uach.cl", password="123")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

def test_ac3_004_modificacion_bloque_con_solicitudes_asociadas(client, admin_user, solicitante_user):
    # Crear bloque original
    bloque = Bloque.objects.create(dia=Dia.JUEVES, inicio="09:00:00", termino="10:30:00", activo=True)
    
    # Crear solicitud con el bloque
    area = Area.objects.create(nombre="Testing Mod", activa=True)
    fecha_res = timezone.localdate() + timedelta(days=10)
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_user, area=area, fecha=fecha_res,
        motivo="Prueba modificacion bloque", estado_validacion=Solicitud.EstadoValidacion.PENDIENTE
    )
    SolicitudBloque.objects.create(solicitud=solicitud, bloque=bloque)
    
    # Administrador edita el bloque
    client.force_login(admin_user)
    url_editar = f"{reverse('editar_bloque')}?id={bloque.id}"
    post_data_edit = {'dia': Dia.JUEVES, 'inicio': '09:30', 'termino': '11:00', 'activo': True}
    response = client.post(url_editar, post_data_edit)
    assert response.status_code == 302
    
    # Verificar que la solicitud sigue intacta y el bloque se actualizó
    solicitud.refresh_from_db()
    bloque.refresh_from_db()
    
    assert solicitud.solicitudes_bloques.count() == 1
    assert bloque.inicio.strftime('%H:%M') == '09:30'
    assert bloque.termino.strftime('%H:%M') == '11:00'
    assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE