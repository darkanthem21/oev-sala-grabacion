"""US-18, ADR-18-01: la vigencia de los bloques de la jornada.

`quitar`, `cambiar` y reponer dejan dicho desde y hasta qué día un bloque fue
parte de la jornada, y la base rechaza un bloque inactivo sin esa fecha.
"""

from datetime import time, timedelta

import pytest
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from agenda import services
from agenda.models import Bloque, Dia
from personas.models import Area, Rol, Usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def administrador():
    usuario = Usuario.objects.create_user(email="admin@uach.cl", password="x")
    usuario.groups.add(Group.objects.get(name=Rol.ADMINISTRADOR))
    return usuario


@pytest.fixture
def bloque():
    """Uno de la jornada por defecto: lunes de 08:10 a 09:40."""
    return Bloque.objects.get(dia=Dia.LUNES, inicio=time(8, 10), fecha__isnull=True, activo=True)


def test_un_bloque_nuevo_es_vigente_desde_hoy():
    nuevo = Bloque.objects.create(dia=Dia.LUNES, inicio=time(18, 40), termino=time(19, 0))
    assert nuevo.vigente_desde == timezone.localdate()
    assert nuevo.vigente_hasta is None


def test_quitar_de_todas_las_semanas_cierra_la_vigencia_hoy(bloque, administrador):
    services.quitar(bloque, administrador)

    bloque.refresh_from_db()
    assert not bloque.activo
    assert bloque.vigente_hasta == timezone.localdate()


def test_quitar_una_semana_no_cierra_la_vigencia(bloque, administrador):
    hoy = timezone.localdate()
    proximo_lunes = hoy + timedelta(days=7 - hoy.weekday())

    services.quitar(bloque, administrador, fecha=proximo_lunes)

    bloque.refresh_from_db()
    assert bloque.activo
    assert bloque.vigente_hasta is None


def test_cambiar_cierra_el_viejo_y_el_nuevo_empieza_hoy(bloque, administrador):
    area = Area.objects.create(nombre="Informática", activa=True)
    bloque.areas.set([area])

    nuevo = services.cambiar(bloque, time(8, 0), time(9, 40), administrador)

    bloque.refresh_from_db()
    hoy = timezone.localdate()
    assert (bloque.activo, bloque.vigente_hasta) == (False, hoy)
    assert (nuevo.activo, nuevo.vigente_desde, nuevo.vigente_hasta) == (True, hoy, None)
    assert list(nuevo.areas.all()) == [area]


def test_reponer_crea_un_bloque_nuevo_y_el_quitado_conserva_su_vigencia(client, bloque, administrador):
    area = Area.objects.create(nombre="Informática", activa=True)
    bloque.areas.set([area])
    client.force_login(administrador)
    url = reverse("editar_bloque")

    client.post(url, {"accion": "quitar", "bloque": bloque.pk})
    client.post(url, {"accion": "reponer", "bloque": bloque.pk})

    bloque.refresh_from_db()
    hoy = timezone.localdate()
    assert (bloque.activo, bloque.vigente_hasta) == (False, hoy)
    repuesto = Bloque.objects.get(dia=Dia.LUNES, inicio=time(8, 10), fecha__isnull=True, activo=True)
    assert repuesto.pk != bloque.pk
    assert (repuesto.termino, repuesto.vigente_desde, repuesto.vigente_hasta) == (time(9, 40), hoy, None)
    assert list(repuesto.areas.all()) == [area]


def test_la_base_rechaza_un_bloque_inactivo_sin_fin_de_vigencia(bloque):
    with pytest.raises(IntegrityError), transaction.atomic():
        Bloque.objects.filter(pk=bloque.pk).update(activo=False)


def test_la_base_rechaza_un_bloque_activo_con_fin_de_vigencia(bloque):
    with pytest.raises(IntegrityError), transaction.atomic():
        Bloque.objects.filter(pk=bloque.pk).update(vigente_hasta=timezone.localdate())


def test_validar_el_bloque_explica_la_vigencia_incoherente(bloque):
    """Lo que ve quien lo desactiva a mano desde la administración de Django."""
    bloque.activo = False

    with pytest.raises(ValidationError) as error:
        bloque.full_clean()

    assert "Un bloque activo no tiene fin de vigencia; uno inactivo sí." in error.value.messages
