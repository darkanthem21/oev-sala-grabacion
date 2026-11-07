import pytest
from datetime import date
from unittest import mock

from django.contrib.auth import get_user_model
<<<<<<< HEAD
from django.contrib.auth.models import Group
from django.test import TestCase
=======
>>>>>>> c64dc70 (fix(docs): Actualización QA)
from django.urls import reverse

from agenda.models import Bloque, Bloqueo, Dia
from personas.models import Rol

@pytest.fixture
def setup_vista_semanal(client, db):
    admin = get_user_model().objects.create_user(
        email="admin@uach.cl", password="clave-de-prueba", is_staff=True
    )
    client.force_login(admin)
    bloque = Bloque.objects.filter(dia=Dia.MIERCOLES, activo=True).order_by("inicio").first()
    return {"client": client, "bloque": bloque}

def semana(client, desde):
    return client.get(reverse("panel_bloques"), {"vista": "semana", "desde": desde})

@pytest.mark.us17
def test_el_titulo_dice_que_semana_es(client, setup_vista_semanal):
    respuesta = semana(client, "2026-10-07")
    assert respuesta.context["titulo"] == "Semana del 5 al 9 de octubre de 2026"

@pytest.mark.us17
def test_una_semana_entre_dos_meses_nombra_los_dos(client, setup_vista_semanal):
    respuesta = semana(client, "2026-10-01")
    assert respuesta.context["titulo"] == "Semana del 28 de septiembre al 2 de octubre de 2026"

@pytest.mark.us17
def test_se_mueve_de_a_una_semana(client, setup_vista_semanal):
    respuesta = semana(client, "2026-10-07")
    assert respuesta.context["anterior"] == date(2026, 9, 30)
    assert respuesta.context["siguiente"] == date(2026, 10, 14)

@pytest.mark.us17
def test_un_domingo_hoy_lleva_a_la_semana_que_viene(client, setup_vista_semanal):
    with mock.patch("agenda.views.timezone.localdate", return_value=date(2026, 10, 4)):
        respuesta = client.get(reverse("panel_bloques"), {"vista": "semana"})
    assert respuesta.context["dias"][0]["fecha"] == date(2026, 10, 5)

@pytest.mark.us17
def test_el_mini_calendario_marca_la_semana_elegida(client, setup_vista_semanal):
    respuesta = semana(client, "2026-10-07")
    elegidos = [d["fecha"] for s in respuesta.context["mini"]["semanas"] for d in s if d["elegida"]]
    assert elegidos[0] == date(2026, 10, 5)
    assert elegidos[-1] == date(2026, 10, 11)

@pytest.mark.us17
def test_raya_el_bloque_bloqueado_solo_en_su_fecha(client, setup_vista_semanal):
    Bloqueo.objects.create(desde=date(2026, 10, 7), hasta=date(2026, 10, 7),
                           bloque=setup_vista_semanal["bloque"], motivo=Bloqueo._meta.get_field("motivo").choices[0][0])
    miercoles = semana(client, "2026-10-07").context["dias"][Dia.MIERCOLES]
    assert setup_vista_semanal["bloque"].pk in miercoles["bloqueados"]
    otro = semana(client, "2026-10-14").context["dias"][Dia.MIERCOLES]
    assert setup_vista_semanal["bloque"].pk not in otro["bloqueados"]

@pytest.mark.us17
def test_avisa_que_los_horarios_valen_para_todas_las_semanas(client, setup_vista_semanal):
    assert "todas las semanas" in semana(client, "2026-10-07").content.decode()
