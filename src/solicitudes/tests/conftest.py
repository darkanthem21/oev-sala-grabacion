# src/solicitudes/tests/conftest.py
import pytest
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import Group
from personas.models import Usuario, Rol, Area
from solicitudes.models import Solicitud, SolicitudBloque
from agenda.models import Bloque, Dia

# ===========================================================================
# US-07: fixtures existentes (NO MODIFICAR)
# ===========================================================================

@pytest.fixture
def validador_user():
    user = Usuario.objects.create_user(email="validador.uno@uach.cl", password="password")
    grupo, _ = Group.objects.get_or_create(name=Rol.VALIDADOR)
    user.groups.add(grupo)
    return user

@pytest.fixture
def validador_dos_user():
    user = Usuario.objects.create_user(email="validador.dos@uach.cl", password="password")
    grupo, _ = Group.objects.get_or_create(name=Rol.VALIDADOR)
    user.groups.add(grupo)
    return user

@pytest.fixture
def solicitante_user():
    user = Usuario.objects.create_user(email="ana.perez@uach.cl", password="password")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

@pytest.fixture
def solicitante_dos_user():
    user = Usuario.objects.create_user(email="luis.soto@uach.cl", password="password")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

@pytest.fixture
def solicitante_tres_user():
    user = Usuario.objects.create_user(email="marta.diaz@uach.cl", password="password")
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    user.groups.add(grupo)
    return user

@pytest.fixture
def area_informatica():
    return Area.objects.create(nombre="Informática", activa=True)

@pytest.fixture
def area_matematicas():
    return Area.objects.create(nombre="Matemáticas", activa=True)

@pytest.fixture
def fecha_futura():
    fecha = timezone.localdate() + timedelta(days=30)
    return fecha - timedelta(days=fecha.weekday())

@pytest.fixture
def bloques():
    return {
        "B1": Bloque.objects.create(dia=Dia.LUNES, inicio="08:10", termino="09:40", activo=True),
        "B2": Bloque.objects.create(dia=Dia.LUNES, inicio="09:50", termino="11:20", activo=True),
        "B3": Bloque.objects.create(dia=Dia.LUNES, inicio="11:30", termino="13:00", activo=True),
        "B4": Bloque.objects.create(dia=Dia.LUNES, inicio="14:30", termino="16:00", activo=True),
        "B5": Bloque.objects.create(dia=Dia.MIERCOLES, inicio="14:30", termino="16:00", activo=True),
    }


# ===========================================================================
# US-02: áreas adicionales para escenarios de multiárea
# ===========================================================================

@pytest.fixture
def area_comunicaciones():
    return Area.objects.create(nombre="Programa de Comunicaciones", activa=True)

@pytest.fixture
def area_magister():
    return Area.objects.create(nombre="Magíster en Educación", activa=True)

@pytest.fixture
def area_musica():
    return Area.objects.create(nombre="Programa de Música", activa=True)


# ===========================================================================
# US-02: solicitantes con áreas asignadas
# ===========================================================================

def _crear_solicitante_con_areas(email, areas=()):
    grupo, _ = Group.objects.get_or_create(name=Rol.SOLICITANTE)
    usuario = Usuario.objects.create_user(email=email, password="ClaveCorrecta123")
    usuario.groups.add(grupo)
    if areas:
        usuario.areas.add(*areas)
    return usuario

@pytest.fixture
def solicitante_area_unica(area_comunicaciones):
    return _crear_solicitante_con_areas("solicitante.activo@uach.cl", [area_comunicaciones])

@pytest.fixture
def solicitante_multiarea(area_comunicaciones, area_magister):
    return _crear_solicitante_con_areas(
        "solicitante.multiarea@uach.cl", [area_comunicaciones, area_magister]
    )

@pytest.fixture
def solicitante_sin_area():
    return _crear_solicitante_con_areas("solicitante.sinarea@uach.cl")


# ===========================================================================
# US-02: utilidades para crear bloques en fechas dinámicas
# ===========================================================================

DIAS_POR_WEEKDAY = {
    0: Dia.LUNES,
    1: Dia.MARTES,
    2: Dia.MIERCOLES,
    3: Dia.JUEVES,
    4: Dia.VIERNES,
}


def crear_bloque_para(fecha, hora_inicio, hora_termino):
    """Crea un Bloque activo en el día de la semana de `fecha`, entre las horas indicadas."""
    return Bloque.objects.create(
        dia=DIAS_POR_WEEKDAY[fecha.weekday()],
        inicio=f"{hora_inicio:02d}:00",
        termino=f"{hora_termino:02d}:00",
        activo=True,
    )