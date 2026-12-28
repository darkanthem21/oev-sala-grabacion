"""US-18 núcleo: la pantalla del dashboard y lo que calcula (AC1 a AC7)."""

from datetime import date, time, timedelta

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from agenda.models import Bloque, Dia
from personas.models import Area, Rol, Usuario
from solicitudes.models import Solicitud, SolicitudBloque
from uso import indicadores
from uso.models import Checkout

pytestmark = pytest.mark.django_db

V = Solicitud.EstadoValidacion
C = Solicitud.EstadoConfirmacion
PANEL = reverse("panel_indicadores")

HOY = timezone.localdate()
LUNES = HOY - timedelta(days=HOY.weekday() + 14)
DOMINGO = LUNES + timedelta(days=6)


@pytest.fixture
def bloque():
    """Un solo bloque ofrecido: el lunes de 9 a 10."""
    Bloque.objects.all().delete()
    return Bloque.objects.create(dia=Dia.LUNES, inicio=time(9), termino=time(10), vigente_desde=LUNES - timedelta(days=60))


@pytest.fixture
def informatica():
    return Area.objects.create(nombre="Informática", activa=True)


@pytest.fixture
def civil():
    return Area.objects.create(nombre="Civil", activa=True)


def _usuario(correo, rol):
    usuario = Usuario.objects.create_user(email=correo, password="x", is_staff=rol == Rol.ADMINISTRADOR)
    usuario.groups.add(Group.objects.get(name=rol))
    return usuario


def _solicitud(area, bloque, fecha=LUNES, **estado):
    persona = Usuario.objects.create_user(email=f"{area.nombre.lower()}{Solicitud.objects.count()}@uach.cl", password="x")
    solicitud = Solicitud.objects.create(solicitante=persona, area=area, fecha=fecha, motivo="Grabación", **estado)
    ticket = SolicitudBloque.objects.create(solicitud=solicitud, bloque=bloque)
    return solicitud, ticket


@pytest.fixture
def escenario(bloque, informatica, civil):
    """Informática gana el bloque, lo confirma y lo usa; Civil pidió lo mismo y
    quedó rechazada por conflicto."""
    perdedora, _ = _solicitud(civil, bloque, estado_validacion=V.RECHAZADA)
    ganadora, ticket = _solicitud(informatica, bloque, estado_validacion=V.ACEPTADA, estado_confirmacion=C.CONFIRMADA)
    Solicitud.objects.filter(pk=perdedora.pk).update(asignada_a=ganadora)
    Checkout.objects.create(ticket=ticket, formulario={}, revision=1, respuestas={}, asistio=True)
    return ganadora


# --- AC7: solo el administrador ---


@pytest.mark.parametrize("rol", [Rol.SOLICITANTE, Rol.VALIDADOR, Rol.APOYO])
def test_otros_roles_no_entran(client, rol):
    client.force_login(_usuario("otro@uach.cl", rol))
    respuesta = client.get(PANEL)
    assert respuesta.status_code in (302, 403)
    assert "indicadores" not in respuesta.templates[0].name if respuesta.templates else True


def test_sin_sesion_redirige(client):
    assert client.get(PANEL).status_code == 302


def test_el_administrador_ve_la_pantalla_completa(client):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    respuesta = client.get(PANEL)
    assert respuesta.status_code == 200
    assert "uso/indicadores/panel.html" in [t.name for t in respuesta.templates]
    assert respuesta["Vary"].count("HX-Request") == 1


def test_htmx_recibe_solo_el_contenido(client):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    respuesta = client.get(PANEL, headers={"HX-Request": "true"})
    nombres = [t.name for t in respuesta.templates]
    assert "uso/indicadores/_contenido.html" in nombres
    assert "uso/indicadores/panel.html" not in nombres


# --- Período (AC5, AC6) ---


def test_sin_filtro_muestra_el_mes_en_curso(client):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    respuesta = client.get(PANEL)
    datos = respuesta.context["datos"]
    assert (datos["desde"], datos["hasta"]) == indicadores.periodo_por_defecto()
    assert f'value="{datos["desde"].isoformat()}"' in respuesta.content.decode()
    assert datos["desde"].day == 1 and (datos["hasta"] + timedelta(days=1)).day == 1


def test_un_rango_invertido_muestra_el_error_y_cae_al_mes_en_curso(client):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    respuesta = client.get(PANEL, {"desde": "2026-03-10", "hasta": "2026-03-01"})
    assert respuesta.status_code == 200
    assert "Tiene que ser igual o posterior a Desde." in respuesta.content.decode()
    assert respuesta.context["datos"]["desde"] == indicadores.periodo_por_defecto()[0]


def test_la_cabecera_dice_periodo_y_ultimo_check_out(client, escenario):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    respuesta = client.get(PANEL, {"desde": LUNES.isoformat(), "hasta": DOMINGO.isoformat()})
    html = respuesta.content.decode()
    assert "Calculado a las" in html
    assert "Último check-out el" in html
    assert "Cobertura del check-out 100 % (n = 1)" in html


def test_los_atajos_son_tres_meses_que_terminan_hoy():
    hoy = date(2026, 3, 15)
    assert indicadores.atajos(hoy) == [
        ("Mes en curso", date(2026, 3, 1), date(2026, 3, 31)),
        ("Mes anterior", date(2026, 2, 1), date(2026, 2, 28)),
        ("Últimos 3 meses", date(2026, 1, 1), date(2026, 3, 31)),
    ]


# --- Cálculos ---


def test_ocupacion_asignada_confirmada_y_usada(escenario):
    o = indicadores.calcular(LUNES, DOMINGO)["ocupacion"]
    assert o["ofrecidas"] == 1
    assert [(e["clave"], e["horas"], e["tasa"]["porcentaje"]) for e in o["etapas"]] == [
        ("asignada", 1, 100), ("confirmada", 1, 100), ("usada", 1, 100),
    ]
    assert all(e["tasa"]["atenuada"] for e in o["etapas"])  # 1 h ofrecida: n bajo el mínimo


def test_con_area_el_numerador_es_del_area_y_la_oferta_es_toda(escenario, civil):
    o = indicadores.calcular(LUNES, DOMINGO, area=civil)["ocupacion"]
    assert o["ofrecidas"] == 1
    assert [e["horas"] for e in o["etapas"]] == [0, 0, 0]


def test_distribucion_en_grupos_excluyentes(escenario):
    d = indicadores.calcular(LUNES, DOMINGO)["distribucion"]
    por_grupo = {g["clave"]: g["cantidad"] for g in d["grupos"]}
    assert d["total"] == 2
    assert por_grupo == {"aprobadas": 1, "rechazadas": 1, "canceladas": 0, "inasistencias": 0, "sin-resolver": 0}
    assert list(por_grupo) == list(indicadores.GRUPOS)
    assert sum(por_grupo.values()) == d["total"]


def test_presion_dos_pedidas_sobre_una_ofrecida(escenario):
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]
    celda = next(c for f in p["filas"] if f["hora"] == "09:00" for c in f["celdas"] if c["dia"] == "lunes")
    assert (celda["valor"], celda["clase"], celda["destacada"]) == (2, "alta-3", True)
    assert p["mayores"][0]["hora"] == "09:00"
    assert p["menores"] == []  # la única celda con oferta ya está entre las mayores


def test_una_celda_sin_oferta_no_tiene_presion(escenario):
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]
    martes = next(c for f in p["filas"] if f["hora"] == "09:00" for c in f["celdas"] if c["dia"] == "martes")
    assert martes == {"dia": "martes", "sin_oferta": True, "pedidas": 0}
    assert p["dias"][:5] == ["lunes", "martes", "miércoles", "jueves", "viernes"]
    assert [f["hora"] for f in p["filas"]][0] == "08:00"


@pytest.mark.parametrize("valor, clase", [(0, "baja-3"), (0.5, "baja-2"), (0.9, "media"), (1, "media"), (1.1, "alta-1"), (5, "alta-3")])
def test_clases_de_presion(valor, clase):
    assert indicadores._clase(valor) == clase


def test_ranking_por_horas_aprobadas_ignora_el_filtro(escenario, civil):
    filas = indicadores.calcular(LUNES, DOMINGO, area=civil)["ranking"]
    assert [(f["nombre"], f["solicitadas"], f["aprobadas"], f["usadas"]) for f in filas] == [
        ("Informática", 1, 1, 1), ("Civil", 1, 0, 0),
    ]
    assert filas[1]["tasa"]["porcentaje"] == 0
    assert filas[0]["ancho_solicitadas"] == "100.00%"


def test_sin_datos_la_pantalla_lo_dice(client, bloque):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    html = client.get(PANEL, {"desde": LUNES.isoformat(), "hasta": DOMINGO.isoformat()}).content.decode()
    assert html.count("Sin solicitudes en el período.") == 2
    assert "Sin reservas confirmadas terminadas" in html


def test_la_pantalla_no_hace_consultas_por_solicitud(client, escenario, bloque, informatica, django_assert_max_num_queries):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    for _ in range(10):
        _solicitud(informatica, bloque, fecha=LUNES - timedelta(days=7), estado_validacion=V.PENDIENTE)
    with django_assert_max_num_queries(20):
        client.get(PANEL, {"desde": (LUNES - timedelta(days=7)).isoformat(), "hasta": DOMINGO.isoformat()})
