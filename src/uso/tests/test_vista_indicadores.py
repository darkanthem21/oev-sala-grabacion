"""US-18 núcleo: la pantalla del dashboard y lo que calcula (AC1 a AC7)."""

from datetime import date, time, timedelta

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from agenda.models import Bloque, Bloqueo, Dia, Motivo
from personas.models import Area, Rol, Usuario
from solicitudes.models import Solicitud, SolicitudBloque
from uso import indicadores
from uso.indicadores import demanda, franjas, pantalla, tabla_unidades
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


def test_flujo_del_escenario(escenario):
    f = indicadores.calcular(LUNES, DOMINGO)["flujo"]
    assert f["creadas"] == 2
    assert [(e["entran"], e["avanzan"], e["salen"], e["siguen"]) for e in f["etapas"]] == [
        (2, 1, 1, 0), (1, 1, 0, 0), (1, 1, 0, 0),
    ]
    assert f["usadas"] == 1


def test_las_aprobadas_del_flujo_son_las_aceptadas_de_unidades(escenario, bloque, informatica, civil):
    _solicitud(civil, bloque, fecha=LUNES + timedelta(days=7), estado_validacion=V.ACEPTADA,
               estado_confirmacion=C.CANCELADA)
    _solicitud(informatica, bloque, fecha=LUNES - timedelta(days=7), estado_validacion=V.PENDIENTE)
    datos = indicadores.calcular(LUNES - timedelta(days=7), DOMINGO + timedelta(days=7))
    assert datos["flujo"]["etapas"][0]["avanzan"] == sum(f["aceptadas"] for f in datos["unidades"]["filas"]) == 2


def test_presion_dos_pedidas_sobre_una_ofrecida(escenario):
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]
    celda = next(c for f in p["filas"] if f["hora"] == "09:00" for c in f["celdas"] if c["dia"] == "lunes")
    assert (celda["valor"], celda["clase"], celda["destacada"]) == (2, "alta-3", True)
    assert p["mayores"][0]["hora"] == "09:00"
    assert p["menores"] == []  # la única celda con oferta ya está entre las mayores


def test_una_celda_sin_oferta_no_tiene_presion(escenario):
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]
    martes = next(c for f in p["filas"] if f["hora"] == "09:00" for c in f["celdas"] if c["dia"] == "martes")
    assert martes == {"dia": "martes", "sin_oferta": True}
    assert p["dias"][:5] == ["lunes", "martes", "miércoles", "jueves", "viernes"]
    assert [f["hora"] for f in p["filas"]][0] == "08:00"


@pytest.mark.parametrize("valor, clase", [(0, "baja-3"), (0.5, "baja-2"), (0.9, "media"), (1, "media"), (1.1, "alta-1"), (5, "alta-3")])
def test_clases_de_presion(valor, clase):
    assert demanda._clase(valor) == clase


def test_unidades_por_horas_aprobadas_ignora_el_filtro(escenario, civil):
    filas = indicadores.calcular(LUNES, DOMINGO, area=civil)["unidades"]["filas"]
    assert [(f["nombre"], f["solicitadas"], f["aprobadas"], f["usadas"]) for f in filas] == [
        ("Informática", 1, 1, 1), ("Civil", 1, 0, 0),
    ]
    assert "tasa" not in filas[0]  # la tasa de aprobación está solo en el flujo
    assert filas[0]["ancho_solicitadas"] == "100.00%"


# --- Tabla de Unidades (ADR-18-19) ---


def _fila(nombre, solicitadas, aprobadas, usadas):
    return {"nombre": nombre, "solicitadas": solicitadas, "aprobadas": aprobadas, "usadas": usadas}


FILAS = [
    _fila("Civil", 4, 3, 1),
    _fila("Arte", 6, 1, 2),
    _fila("Bioquímica", 2, 2, 2),
    _fila("Derecho", 1, 0, 0),
]


@pytest.mark.parametrize("orden, esperado", [
    ("-aprobadas", ["Civil", "Bioquímica", "Arte", "Derecho"]),
    ("solicitadas", ["Derecho", "Bioquímica", "Civil", "Arte"]),
    ("-usadas", ["Arte", "Bioquímica", "Civil", "Derecho"]),
    ("nombre", ["Arte", "Bioquímica", "Civil", "Derecho"]),
    ("-nombre", ["Derecho", "Civil", "Bioquímica", "Arte"]),
])
def test_unidades_se_ordenan_por_cualquier_columna(orden, esperado):
    assert [f["nombre"] for f in tabla_unidades._ordenar(FILAS, orden)] == esperado


@pytest.mark.parametrize("orden", [None, "", "area", "-", "--aprobadas", "tasa"])
def test_un_orden_desconocido_cae_al_de_por_defecto(orden):
    assert indicadores.normalizar_orden(orden) == "-aprobadas"


def test_el_encabezado_ordenado_invierte_el_sentido_y_los_demas_parten_de_mayor_a_menor():
    columnas = {c["clave"]: c for c in indicadores.columnas_unidades("-solicitadas")}
    assert (columnas["solicitadas"]["actual"], columnas["solicitadas"]["siguiente"]) == ("descending", "solicitadas")
    assert (columnas["aprobadas"]["actual"], columnas["aprobadas"]["siguiente"]) == (None, "-aprobadas")
    assert columnas["nombre"]["siguiente"] == "nombre"


def test_los_enlaces_de_orden_conservan_los_filtros(client, escenario, civil):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    filtros = {"desde": LUNES.isoformat(), "hasta": DOMINGO.isoformat(), "area": civil.pk}
    respuesta = client.get(PANEL, {**filtros, "orden": "usadas"})
    html = respuesta.content.decode()
    assert respuesta.context["datos"]["unidades"]["orden"] == "usadas"
    consulta = f"desde={LUNES.isoformat()}&amp;hasta={DOMINGO.isoformat()}&amp;area={civil.pk}"
    for orden in ("nombre", "-emitidas", "-solicitadas", "-aprobadas", "-usadas"):
        assert f"?{consulta}&amp;orden={orden}" in html
    assert 'aria-sort="ascending"' in html
    # Aplicar otro filtro o tomar un atajo conserva el orden elegido. Cada
    # atajo lo lleva dos veces: en href y en hx-get.
    assert '<input type="hidden" name="orden" value="usadas">' in html
    assert html.count("&orden=usadas") == 2 * len(indicadores.atajos())


# --- Secciones (ADR-18-14) ---


def test_las_secciones_sin_indicadores_no_se_muestran(client):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    html = client.get(PANEL).content.decode()
    titulos = [s["titulo"] for s in indicadores.secciones()]
    assert titulos == ["Resumen", "Demanda", "Validación de solicitudes", "Compromiso y uso", "Unidades"]
    posiciones = [html.index(f'class="titulo-seccion">{t}<') for t in titulos]
    assert posiciones == sorted(posiciones)


def test_una_seccion_sin_indicadores_no_se_muestra(monkeypatch):
    secciones = [(c, t, [] if c == "asignacion" else i) for c, t, i in indicadores.SECCIONES]
    monkeypatch.setattr(pantalla, "SECCIONES", secciones)
    assert [s["clave"] for s in indicadores.secciones()] == ["resumen", "demanda", "compromiso", "unidades"]


def test_sin_datos_la_pantalla_lo_dice(client, bloque):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    html = client.get(PANEL, {"desde": LUNES.isoformat(), "hasta": DOMINGO.isoformat()}).content.decode()
    # Flujo, serie, anticipación del envío y Unidades.
    assert html.count("Sin solicitudes en el período.") == 4
    assert "Sin reservas confirmadas terminadas" in html
    assert "Sin solicitudes resueltas enviadas en el período." in html
    assert "Sin usos con check-out en el período." in html


def test_la_pantalla_no_hace_consultas_por_solicitud(client, escenario, bloque, informatica, django_assert_max_num_queries):
    client.force_login(_usuario("admin@uach.cl", Rol.ADMINISTRADOR))
    for _ in range(10):
        _solicitud(informatica, bloque, fecha=LUNES - timedelta(days=7), estado_validacion=V.PENDIENTE)
    with django_assert_max_num_queries(20):
        client.get(PANEL, {"desde": (LUNES - timedelta(days=7)).isoformat(), "hasta": DOMINGO.isoformat()})


# --- AC4: horas fuera de la jornada y celdas con poca oferta (ADR-18-04) ---

CINCO_LUNES = [LUNES - timedelta(days=7 * i) for i in range(4, -1, -1)]


def _fila(p, hora):
    return next(f for f in p["filas"] if f["hora"] == hora)


def _celda(p, hora, dia="lunes"):
    return next(c for c in _fila(p, hora)["celdas"] if c["dia"] == dia)


@pytest.fixture
def nocturno(bloque):
    """Un bloque de una sola semana, el último lunes, de 20:00 a 21:30."""
    return Bloque.objects.create(dia=Dia.LUNES, inicio=time(20), termino=time(21, 30), fecha=LUNES,
                                 vigente_desde=LUNES - timedelta(days=60))


def test_un_bloque_nocturno_alarga_la_grilla_y_la_hora_vacia_queda_sin_oferta(nocturno):
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]
    horas = [f["hora"] for f in p["filas"]]
    assert horas[0] == "08:00" and horas[-1] == "21:00"
    assert _celda(p, "19:00").get("sin_oferta")
    assert _celda(p, "20:00")["ofrecidas"] == 1 and _celda(p, "21:00")["ofrecidas"] == 0.5


def test_la_ventana_minima_es_la_de_la_jornada_semanal(bloque, monkeypatch):
    monkeypatch.setattr(franjas, "JORNADA_MINIMA", (7 * 60, 20 * 60))
    horas = [f["hora"] for f in indicadores.calcular(LUNES, DOMINGO)["presion"]["filas"]]
    assert (horas[0], horas[-1]) == ("07:00", "19:00")


def test_en_un_periodo_largo_la_celda_ofrecida_una_vez_es_poca_oferta(nocturno, informatica, civil):
    _solicitud(informatica, nocturno)
    _solicitud(civil, nocturno)
    p = indicadores.calcular(CINCO_LUNES[0], DOMINGO)["presion"]

    noche = _celda(p, "20:00")
    assert noche["valor"] == 2 and noche["fechas"] == 1 and noche["poca_oferta"]
    assert not _celda(p, "09:00")["poca_oferta"]  # ofrecida los cinco lunes
    # La presión más alta queda fuera de las listas: la encabeza una celda fiable.
    assert all(lugar["hora"] != "20:00" for lugar in p["mayores"] + p["menores"])


def test_en_una_semana_ninguna_celda_es_poca_oferta(nocturno, informatica, civil):
    _solicitud(informatica, nocturno)
    _solicitud(civil, nocturno)
    p = indicadores.calcular(LUNES, DOMINGO)["presion"]

    assert not _celda(p, "20:00")["poca_oferta"]
    assert {l["hora"] for l in p["mayores"][:2]} == {"20:00", "21:00"}


def test_un_feriado_no_hace_poca_oferta_a_las_celdas_de_su_dia(bloque):
    Bloqueo.objects.create(desde=CINCO_LUNES[1], hasta=CINCO_LUNES[1], motivo=Motivo.FERIADO)
    p = indicadores.calcular(CINCO_LUNES[0], CINCO_LUNES[3] + timedelta(days=6))["presion"]
    assert _celda(p, "09:00")["fechas"] == 3
    assert not _celda(p, "09:00")["poca_oferta"]


@pytest.mark.parametrize("fechas, del_dia, poca", [(1, 1, False), (3, 3, False), (4, 4, False),
                                                    (1, 3, True), (4, 13, True), (5, 13, False)])
def test_poca_oferta_es_relativa_al_periodo(fechas, del_dia, poca):
    assert indicadores.poca_oferta(fechas, del_dia) is poca
