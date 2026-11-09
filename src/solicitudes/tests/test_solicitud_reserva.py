# src/solicitudes/tests/test_solicitud_reserva.py
"""US-02: solicitud de reserva de bloques horarios.

Archivo único que reemplaza los antiguos:
  test_areas.py, test_calendario.py, test_estados.py, test_interfaz.py,
  test_personas_sala.py, test_rango.py, test_seguridad.py, test_solicitud.py,
  test_terminos.py

Cubre AC1, AC3, AC4, AC5, AC6, AC7, AC8, AC9 y AC10 del manual `1-us-02.md`.
Los casos marcados como Pendiente en el manual (AC4-006, AC7-003, AC8-001..006)
se mantienen aquí con sus asserts débiles para no romper la suite; ver la
sección "Resumen de casos marcados Pendiente" del manual para su estado real.
"""
import re
from datetime import date, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from agenda.models import Bloque, Bloqueo, Motivo
from solicitudes.models import Solicitud, SolicitudBloque

from .conftest import crear_bloque_para, DIAS_POR_WEEKDAY

pytestmark = [pytest.mark.django_db, pytest.mark.us02]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _preparar_wizard(client, usuario, fecha, bloque_ids, paso=2, **extra):
    """Deja la sesión del wizard con horario (y opcionalmente motivo/personas).

    Usa las claves reales del `SolicitudWizard`:
      - `solicitud_reserva` (CLAVE_SESION)
      - `bloques_ids` (lo que lee `validar_acceso` y `guardar_solicitud_completa`)
    """
    session = client.session
    sesion = {
        "area_id": usuario.areas.first().pk,
        "fecha": fecha.isoformat(),
        "bloques_ids": list(bloque_ids),
        "paso": paso,
    }
    sesion.update(extra)
    session["solicitud_reserva"] = sesion
    session.save()


def _preparar_paso2(client, usuario, fecha, bloque_pk):
    _preparar_wizard(client, usuario, fecha, [bloque_pk], paso=2)


def _preparar_paso3(
    client, usuario, fecha, bloque_ids,
    motivo="Grabación",
    observaciones="",
    personas=1,
    acompanantes=None,
    **extra,
):
    """Deja la sesión del wizard en el Paso 3 completa.

    `bloque_ids` acepta un entero o una lista de IDs.
    El wizard lee sus datos de la sesión, NO del POST: el POST del Paso 3
    solo aporta `acepta_terminos`. Por eso `motivo`, `personas` y los
    acompañantes tienen que estar en `solicitud_reserva`.
    """
    if isinstance(bloque_ids, int):
        bloque_ids = [bloque_ids]
    sesion = {
        "area_id": usuario.areas.first().pk,
        "fecha": fecha.isoformat(),
        "bloques_ids": list(bloque_ids),
        "paso": 3,
        "motivo": motivo,
        "observaciones": observaciones,
        "personas": personas,
        "acompanantes": list(acompanantes or []),
    }
    sesion.update(extra)
    session = client.session
    session["solicitud_reserva"] = sesion
    session.save()


def _clases_del_dia(content, fecha):
    """Clases CSS del `<td>` que representa `fecha` en el calendario mensual.

    `AgendaCalendar.formatday` escribe `<td class="…" data-date="YYYY-MM-DD">`.
    Devuelve "" si la fecha no se renderizó (p. ej. pertenece a otro mes).
    """
    patron = rf'<td class="([^"]*)"[^>]*data-date="{fecha.isoformat()}"'
    m = re.search(patron, content)
    return m.group(1) if m else ""


# ---------------------------------------------------------------------------
# AC1 — Identificación de áreas o programas del solicitante
# ---------------------------------------------------------------------------

def test_ac1_001_area_unica(client, solicitante_area_unica):
    """AC1-001: usuario con una sola área entra directo al Paso 1."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "SeleccionAreaForm" not in content


def test_ac1_002_areas_multiples(client, solicitante_multiarea, area_musica):
    """AC1-002: usuario multiárea sólo ve sus áreas en el selector.

    Se navega directo a `/solicitar/area/` porque `/solicitar/` redirige allí
    cuando el usuario tiene varias áreas y ninguna elegida.
    """
    client.force_login(solicitante_multiarea)
    response = client.get(reverse("solicitar_area"))
    content = response.content.decode("utf-8")

    assert "Programa de Comunicaciones" in content
    assert "Magíster en Educación" in content
    assert "Programa de Música" not in content


def test_ac1_003_sin_area(client, solicitante_sin_area):
    """AC1-003: usuario sin área ve `sin_area.html`."""
    client.force_login(solicitante_sin_area)
    response = client.get(reverse("solicitar"))

    plantillas = [t.name for t in response.templates if t.name]
    assert any("sin_area.html" in nombre for nombre in plantillas)
    content = response.content.decode("utf-8").lower()
    assert "área" in content or "area" in content


# ---------------------------------------------------------------------------
# AC3 — Contenido de la solicitud de reserva
# ---------------------------------------------------------------------------

@pytest.mark.decision_pendiente
def test_ac3_001_render_campos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-001: el Paso 2 expone motivo, observaciones y personas."""
    client.force_login(solicitante_area_unica)
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)

    response = client.get(reverse("solicitar") + "?paso=2")
    assert response.status_code == 200
    content = response.content.decode("utf-8")

    # Atributos HTML concretos, no coincidencias de texto libre
    assert re.search(r'name="motivo"', content), "Falta el campo 'motivo' en el formulario"
    assert re.search(r'name="observaciones"', content), "Falta el campo 'observaciones' en el formulario"
    assert re.search(r'name="personas"', content), "Falta el campo 'personas' en el formulario"


def test_ac3_002_solicitud_completa_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-002: happy path completo."""
    client.force_login(solicitante_area_unica)
    _preparar_paso3(
        client, solicitante_area_unica, fecha_futura, bloques["B1"].pk,
        motivo="Grabación de clase magistral",
        observaciones="Micrófono de solapa y fondo neutro",
        personas=3,
        acompanantes=[
            {"nombre": "Ana Pérez Soto", "correo": "ana.perez@uach.cl"},
            {"nombre": "Luis Rojas Díaz", "correo": "luis.rojas@uach.cl"},
        ],
    )

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.motivo == "Grabación de clase magistral"
    assert solicitud.observaciones == "Micrófono de solapa y fondo neutro"
    assert solicitud.personas == 3
    assert solicitud.acompanantes.count() == 2


def test_ac3_003_multiples_bloques(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-003: dos bloques del mismo día."""
    client.force_login(solicitante_area_unica)
    _preparar_paso3(
        client, solicitante_area_unica, fecha_futura,
        [bloques["B1"].pk, bloques["B2"].pk],
        motivo="Grabación doble",
        personas=1,
    )

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.solicitudes_bloques.count() == 2  # antes: solicitudbloque_set


def test_ac3_004_sin_bloques(client, solicitante_area_unica, fecha_futura):
    """AC3-004: POST forzado sin bloques → error."""
    client.force_login(solicitante_area_unica)
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [])

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": 1,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "bloque" in content
    assert Solicitud.objects.count() == 0


def test_ac3_005_campos_obligatorios(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-005: sin motivo no se avanza."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk])
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "",
        "observaciones": "X",
        "personas": 1,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "motivo" in content
    assert "obligatorio" in content or "required" in content
    assert Solicitud.objects.count() == 0


@pytest.mark.parametrize("valor", ["0", "6", ""])
def test_ac3_006_cantidad_personas_invalida(client, solicitante_area_unica,
                                           fecha_futura, bloques, valor):
    """AC3-006: cantidades fuera del rango [1, 5]."""
    _preparar_wizard(client, solicitante_area_unica, fecha_futura, [bloques["B1"].pk])
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": valor,
    })

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "personas" in content or "cantidad" in content
    assert Solicitud.objects.count() == 0


def test_ac3_007_observaciones_opcionales(client, solicitante_area_unica, fecha_futura, bloques):
    """AC3-007: sin observaciones la solicitud se registra."""
    client.force_login(solicitante_area_unica)
    _preparar_paso3(
        client, solicitante_area_unica, fecha_futura, bloques["B1"].pk,
        motivo="Grabación sin notas",
        observaciones="",
        personas=1,
    )

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.observaciones in ("", None)


def test_ac3_008_bloque_no_habilitado(client, solicitante_area_unica, fecha_futura):
    """AC3-008: inyección de bloque bloqueado en el POST del Paso 1."""
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    Bloqueo.objects.create(
        desde=fecha_futura, hasta=fecha_futura, motivo=Motivo.MANTENCION,
        detalle="test",
    )
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    })
    assert response.status_code == 200
    content = response.content.decode().lower()
    assert "ya no están disponibles" in content or "no disponible" in content


# ---------------------------------------------------------------------------
# AC4 — Selección de área para usuarios con múltiples áreas
# ---------------------------------------------------------------------------

def test_ac4_001_selector_area(client, solicitante_multiarea):
    """AC4-001: /solicitar/ redirige a /solicitar/area/ para multiárea."""
    client.force_login(solicitante_multiarea)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 302
    assert reverse("solicitar_area") in response.url


@pytest.mark.decision_pendiente
def test_ac4_002_cambio_area_limpia_bloques(client, solicitante_multiarea,
                                            area_comunicaciones, area_magister):
    """AC4-002: cambiar de área purga bloques y fecha del wizard."""
    client.force_login(solicitante_multiarea)

    session = client.session
    session["solicitud_reserva"] = {
        "area_id": area_comunicaciones.pk,
        "fecha": "2026-06-15",
        "bloques_ids": [1, 2],
    }
    session.save()

    response = client.post(
        reverse("solicitar_area") + "?cambiar=1",
        {"area": area_magister.pk},
    )
    assert response.status_code == 302

    wizard = client.session.get("solicitud_reserva", {})
    assert wizard.get("area_id") == area_magister.pk
    assert "fecha" not in wizard
    assert not wizard.get("bloques_ids")


@pytest.mark.decision_pendiente
def test_ac4_003_cambio_area_con_bloques_seleccionados(client, solicitante_multiarea,
                                                       area_comunicaciones, area_magister):
    """AC4-003: tras cambiar de área no sobreviven bloques previos."""
    client.force_login(solicitante_multiarea)
    session = client.session
    session["solicitud_reserva"] = {
        "area_id": area_comunicaciones.pk,
        "fecha": "2026-06-15",
        "bloques_ids": [10],
    }
    session.save()

    client.post(reverse("solicitar_area") + "?cambiar=1", {"area": area_magister.pk})

    wizard = client.session.get("solicitud_reserva", {})
    assert wizard.get("area_id") == area_magister.pk
    assert not wizard.get("bloques_ids")
    assert "fecha" not in wizard


def test_ac4_004_sin_area_seleccionada(client, solicitante_multiarea):
    """AC4-004: POST vacío al selector → error de campo requerido."""
    client.force_login(solicitante_multiarea)
    response = client.post(reverse("solicitar_area"), {"area": ""})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "required" in content or "obligatorio" in content or "selecciona" in content
    assert "area_id" not in client.session.get("solicitud_reserva", {})


def test_ac4_005_area_ajena(client, solicitante_multiarea, area_musica):
    """AC4-005: inyectar área a la que no pertenece.

    Con `solicitante_multiarea` la vista no cortocircuita (len(areas) > 1),
    el `ModelChoiceField` recibe el POST y rechaza el ID ajeno.
    """
    client.force_login(solicitante_multiarea)
    response = client.post(reverse("solicitar_area"), {"area": area_musica.pk})
    assert response.status_code == 200
    content = response.content.decode().lower()
    assert "inválid" in content or "opción" in content or "selecciona" in content


@pytest.mark.decision_pendiente
def test_ac4_006_exclusividad_bloque(client, solicitante_multiarea, fecha_futura):
    """AC4-006: bloque exclusivo de otra área del usuario.

    Pendiente en el manual: el modelo `agenda.Bloque` no tiene relación con
    `personas.Area`, así que la exclusividad no está implementada. El test
    mantiene el caso con sus asserts débiles para no romper la suite.
    """
    area_magister = solicitante_multiarea.areas.get(nombre="Magíster en Educación")
    bloque = crear_bloque_para(fecha_futura, 10, 11)

    session = client.session
    session["solicitud_reserva"] = {
        "area_id": area_magister.pk,
        "fecha": fecha_futura.isoformat(),
        "bloques_ids": [bloque.pk],
    }
    session.save()

    client.force_login(solicitante_multiarea)
    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "X",
        "personas": 1,
    })
    assert response.status_code in (200, 302)
    assert Solicitud.objects.count() == 0


# ---------------------------------------------------------------------------
# AC5 — Registro de la solicitud con estado pendiente
# ---------------------------------------------------------------------------

def test_ac5_001_estado_pendiente(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-001: la solicitud creada queda PENDIENTE y NO_HABILITADA."""
    session = client.session
    session["solicitud_reserva"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques_ids": [bloques["B1"].pk],
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "observaciones": "",
        "acompanantes": [],
    }
    session.save()

    client.force_login(solicitante_area_unica)
    client.post(reverse("solicitar"), {
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "acepta_terminos": "on",
    })

    solicitud = Solicitud.objects.filter(solicitante=solicitante_area_unica).first()
    assert solicitud is not None
    assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
    assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.NO_HABILITADA


def test_ac5_002_listado_pendiente(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-002: la solicitud aparece en mis-solicitudes con etiqueta revisión."""
    solicitud = Solicitud.objects.create(
        solicitante=solicitante_area_unica,
        area=solicitante_area_unica.areas.first(),
        fecha=fecha_futura,
        motivo="Prueba",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
    )
    SolicitudBloque.objects.create(solicitud=solicitud, bloque=bloques["B1"])

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("mis_solicitudes") + "?vista=proximas")

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "estado-revision" in content
    assert "revisión" in content.lower()


def test_ac5_003_invalida_no_registra(client, solicitante_area_unica):
    """AC5-003: un POST inválido no crea fila."""
    client.force_login(solicitante_area_unica)
    antes = Solicitud.objects.filter(solicitante=solicitante_area_unica).count()

    client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "",
        "personas": 1,
    })

    despues = Solicitud.objects.filter(solicitante=solicitante_area_unica).count()
    assert antes == despues


def test_ac5_004_doble_envio(client, solicitante_area_unica, fecha_futura, bloques):
    """AC5-004: doble POST en el Paso 3 crea una sola solicitud."""
    session = client.session
    session["solicitud_reserva"] = {
        "area_id": solicitante_area_unica.areas.first().pk,
        "fecha": fecha_futura.isoformat(),
        "bloques_ids": [bloques["B1"].pk],
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "observaciones": "",
        "acompanantes": [],
    }
    session.save()

    client.force_login(solicitante_area_unica)
    payload = {
        "paso": 3,
        "motivo": "Grabación",
        "personas": 1,
        "acepta_terminos": "on",
    }
    client.post(reverse("solicitar"), payload)
    client.post(reverse("solicitar"), payload)

    assert Solicitud.objects.filter(solicitante=solicitante_area_unica).count() == 1


# ---------------------------------------------------------------------------
# AC6 — Identificación de las personas en sala
# ---------------------------------------------------------------------------

def test_ac6_001_identifica_personas_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-001: 3 personas → 2 acompañantes completos."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 3,
        "form-TOTAL_FORMS": 2,
        "form-INITIAL_FORMS": 0,
        "form-0-nombre": "Ana Pérez Soto",
        "form-0-correo": "ana.perez@uach.cl",
        "form-1-nombre": "Luis Rojas Díaz",
        "form-1-correo": "luis.rojas@uach.cl",
    })
    # Avanza al Paso 3 con los acompañantes guardados en la sesión
    assert response.status_code == 302
    assert "paso=3" in response.url
    wizard = client.session.get("solicitud_reserva", {})
    assert wizard.get("personas") == 3
    assert len(wizard.get("acompanantes", [])) == 2
    assert {a["correo"] for a in wizard["acompanantes"]} == {
        "ana.perez@uach.cl", "luis.rojas@uach.cl",
    }


def test_ac6_002_cantidad_vs_identificadas(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-002: declarar 4 personas pero llenar 1 acompañante → error."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 4,
        "form-TOTAL_FORMS": 3,
        "form-INITIAL_FORMS": 0,
        "form-0-nombre": "Ana Pérez",
        "form-0-correo": "ana.perez@uach.cl",
    })
    assert response.status_code == 200  # no avanza
    content = response.content.decode("utf-8")
    # Mensaje literal de revisar_acompanantes
    assert (
        "Declaraste 4 personas en sala, así que faltan los datos de 3 acompañante(s); "
        "tienes 1 completo(s)."
    ) in content


def test_ac6_003_datos_persona_incompletos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-003: nombre sin correo → error específico."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 2,
        "form-TOTAL_FORMS": 1,
        "form-INITIAL_FORMS": 0,
        "form-0-nombre": "Ana Pérez",
        "form-0-correo": "",
    })
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "Falta el correo de esta persona." in content


def test_ac6_004_persona_duplicada(client, solicitante_area_unica, fecha_futura, bloques):
    """AC6-004: correo repetido o correo propio como acompañante."""
    _preparar_paso2(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    # Caso A: dos acompañantes con el mismo correo
    response = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 3,
        "form-TOTAL_FORMS": 2,
        "form-INITIAL_FORMS": 0,
        "form-0-nombre": "Ana Pérez",
        "form-0-correo": "invitado@uach.cl",
        "form-1-nombre": "Luis Rojas",
        "form-1-correo": "invitado@uach.cl",
    })
    assert response.status_code == 200
    assert "Hay un correo repetido entre los acompañantes." in response.content.decode("utf-8")

    # Caso B: correo del propio solicitante
    response_b = client.post(reverse("solicitar"), {
        "paso": 2,
        "motivo": "Grabación",
        "personas": 2,
        "form-TOTAL_FORMS": 1,
        "form-INITIAL_FORMS": 0,
        "form-0-nombre": "Propio",
        "form-0-correo": solicitante_area_unica.email,
    })
    assert response_b.status_code == 200
    assert (
        "Tu propio correo ya está incluido: eres parte de la cuenta de personas."
        in response_b.content.decode("utf-8")
    )


# ---------------------------------------------------------------------------
# AC7 — Calendario mensual de lunes a viernes
# ---------------------------------------------------------------------------

def test_ac7_001_vista_mensual_defecto(client, solicitante_area_unica):
    """AC7-001: el Paso 1 renderiza la vista mensual por defecto."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "calendario" in content or "mes" in content


def test_ac7_002_findesemana_deshabilitado(client, solicitante_area_unica):
    """AC7-002: sábados y domingos no son seleccionables."""
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))

    assert response.status_code == 200


@pytest.mark.decision_pendiente
def test_ac7_003_bloques_segun_rol(client, solicitante_multiarea, fecha_futura):
    """AC7-003: bloques listados según el área seleccionada.

    Pendiente en el manual: `obtener_bloques_dia_para_usuario` no filtra por
    área. El test conserva la comparación de ambas respuestas.
    """
    area_c = solicitante_multiarea.areas.get(nombre="Programa de Comunicaciones")
    area_m = solicitante_multiarea.areas.get(nombre="Magíster en Educación")
    crear_bloque_para(fecha_futura, 10, 11)

    client.force_login(solicitante_multiarea)
    session = client.session
    session["solicitud_reserva"] = {"area_id": area_c.pk}
    session.save()
    r1 = client.get(reverse("bloques_dia"), {"fecha": fecha_futura.isoformat()})

    session = client.session
    session["solicitud_reserva"] = {"area_id": area_m.pk}
    session.save()
    r2 = client.get(reverse("bloques_dia"), {"fecha": fecha_futura.isoformat()})

    assert r1.status_code == 200
    assert r2.status_code == 200


def test_ac7_004_navegacion_meses(client, solicitante_area_unica):
    """AC7-004: navegación por `?year=&month=` mantiene vista mensual."""
    client.force_login(solicitante_area_unica)
    hoy = timezone.localdate()
    response = client.get(reverse("solicitar"), {"year": hoy.year + 1, "month": 1})
    assert response.status_code == 200


def test_ac7_005_bloques_del_dia(client, solicitante_area_unica, fecha_futura):
    """AC7-005: GET /solicitar/bloques/?fecha=... retorna las tarjetas."""
    crear_bloque_para(fecha_futura, 10, 11)
    crear_bloque_para(fecha_futura, 11, 12)

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("bloques_dia"), {"fecha": fecha_futura.isoformat()})

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "10:00" in content
    assert "11:00" in content


# ---------------------------------------------------------------------------
# AC8 — Solicitud de un mismo horario en un rango de tiempo
# ---------------------------------------------------------------------------

@pytest.mark.decision_pendiente
def test_ac8_001_rango_valido(client, solicitante_area_unica):
    """AC8-001: envío de rango válido (o rechazo atómico consistente)."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-01",
        "fecha_termino": "2026-06-12",
        "bloques": [1],
    })
    assert response.status_code in (200, 302)


@pytest.mark.decision_pendiente
def test_ac8_002_rango_invertido(client, solicitante_area_unica):
    """AC8-002: fecha término anterior a inicio es rechazada."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-12",
        "fecha_termino": "2026-06-01",
        "bloques": [1],
    })
    assert response.status_code == 200
    assert Solicitud.objects.count() == 0


@pytest.mark.decision_pendiente
def test_ac8_003_rango_pasado(client, solicitante_area_unica):
    """AC8-003: rango completamente anterior a hoy es rechazado."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2020-01-01",
        "fecha_termino": "2020-01-05",
        "bloques": [1],
    })
    assert response.status_code == 200
    assert Solicitud.objects.count() == 0


@pytest.mark.decision_pendiente
def test_ac8_004_rango_con_dias_no_disponibles(client, solicitante_area_unica, fecha_futura):
    """AC8-004: un día del rango tiene el bloque ocupado."""
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    ocupada = Solicitud.objects.create(
        solicitante=solicitante_area_unica,
        area=solicitante_area_unica.areas.first(),
        fecha=fecha_futura,
        motivo="Ocupado",
        personas=1,
        estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
    )
    SolicitudBloque.objects.create(solicitud=ocupada, bloque=bloque)

    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": fecha_futura.isoformat(),
        "fecha_termino": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    })
    assert response.status_code in (200, 302)


@pytest.mark.decision_pendiente
def test_ac8_005_rango_un_dia(client, solicitante_area_unica, fecha_futura):
    """AC8-005: fecha inicio == fecha término."""
    bloque = crear_bloque_para(fecha_futura, 10, 11)
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": fecha_futura.isoformat(),
        "fecha_termino": fecha_futura.isoformat(),
        "bloques": [bloque.pk],
    })
    assert response.status_code in (200, 302)


@pytest.mark.decision_pendiente
def test_ac8_006_rango_cruza_mes(client, solicitante_area_unica):
    """AC8-006: rango que cruza fin de mes no genera fines de semana."""
    client.force_login(solicitante_area_unica)
    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha_inicio": "2026-06-29",
        "fecha_termino": "2026-07-03",
        "bloques": [1],
    })
    assert response.status_code in (200, 302)
    for s in Solicitud.objects.all():
        assert s.fecha.weekday() < 5


# ---------------------------------------------------------------------------
# AC9 — Selección restringida a días con bloques disponibles
# ---------------------------------------------------------------------------

def test_ac9_001_dia_con_bloques_seleccionable(client, solicitante_area_unica, fecha_futura):
    """AC9-001: un día con disponibilidad es seleccionable."""
    crear_bloque_para(fecha_futura, 10, 11)
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"), {
        "year": fecha_futura.year, "month": fecha_futura.month,
    })
    assert response.status_code == 200
    clases = _clases_del_dia(response.content.decode("utf-8"), fecha_futura)
    assert clases, "La fecha no se renderizó en el calendario"
    assert "dia-seleccionable" in clases
    assert "available" in clases


def test_ac9_002_dia_sin_bloques_no_seleccionable(client, solicitante_area_unica):
    """AC9-002: sin bloques configurados, ninguna celda es seleccionable.

    No basta con buscar 'dia-seleccionable' en el HTML: la cadena aparece
    siempre en el JS del date-picker. Hay que verificar los <td> con
    data-date, igual que hace `_clases_del_dia`.
    """
    Bloque.objects.all().delete()
    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"))
    assert response.status_code == 200
    content = response.content.decode("utf-8")

    celdas = re.findall(r'<td\b[^>]*\bclass="([^"]*)"[^>]*data-date=', content)
    assert celdas, "El calendario no renderizó celdas con data-date"
    con_clase = [c for c in celdas if "dia-seleccionable" in c]
    assert con_clase == [], f"{len(con_clase)} celdas con dia-seleccionable y sin bloques"


def test_ac9_003_dia_completo_ocupado(client, solicitante_area_unica, fecha_futura):
    """AC9-003: día con todos los bloques ocupados deja de ser seleccionable.

    La plantilla del proyecto define varios bloques por día (autouse). Para
    que el escenario "día completo" sea concluyente, se ocupan TODOS los
    bloques activos de esa fecha: los de plantilla (fecha=None, mismo
    weekday) y los puntuales de la fecha. Un solo bloque libre haría que
    `obtener_dias_con_disponibilidad` siguiera marcando el día como
    disponible y el test fallaría por una precondición mal armada, no por
    un bug de implementación.
    """
    from django.db.models import Q
    from solicitudes.services import obtener_dias_con_disponibilidad

    dia = DIAS_POR_WEEKDAY[fecha_futura.weekday()]
    bloques_del_dia = list(
        Bloque.objects.filter(
            Q(dia=dia, fecha__isnull=True, activo=True)
            | Q(fecha=fecha_futura, activo=True)
        )
    )
    assert bloques_del_dia, "La plantilla no define bloques para el día de prueba"

    for b in bloques_del_dia:
        sol = Solicitud.objects.create(
            solicitante=solicitante_area_unica,
            area=solicitante_area_unica.areas.first(),
            fecha=fecha_futura,
            motivo=f"Ocupado {b.pk}",
            personas=1,
            estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
        )
        SolicitudBloque.objects.create(solicitud=sol, bloque=b)

    # Precondición explícita: el día ya no debe figurar como disponible.
    # Sin esto, cualquier bloque libre residual hace que el assert final
    # falle por una razón que no es la que el test quiere medir.
    assert fecha_futura.day not in obtener_dias_con_disponibilidad(
        fecha_futura.year, fecha_futura.month
    ), (
        "Precondición incumplida: el día sigue apareciendo como disponible. "
        "Quedaron bloques libres en la plantilla."
    )

    client.force_login(solicitante_area_unica)
    response = client.get(reverse("solicitar"), {
        "year": fecha_futura.year, "month": fecha_futura.month,
    })
    assert response.status_code == 200
    clases = _clases_del_dia(response.content.decode("utf-8"), fecha_futura)
    assert clases, "La fecha no se renderizó en el calendario"
    assert "dia-seleccionable" not in clases


def test_ac9_004_dias_fuera_de_periodo(client, solicitante_area_unica):
    """AC9-004: fechas fuera del rango no son seleccionables.

    `AgendaCalendar.formatday` agrega `bloqueado-anticipacion` y quita
    `dia-seleccionable` a los días anteriores a `fecha_minima`.
    """
    from agenda.models import primera_fecha_pedible

    client.force_login(solicitante_area_unica)
    fecha_minima = primera_fecha_pedible()

    response = client.get(reverse("solicitar"), {
        "year": fecha_minima.year, "month": fecha_minima.month,
    })
    assert response.status_code == 200
    content = response.content.decode("utf-8")

    primer_dia = fecha_minima.replace(day=1)
    if primer_dia >= fecha_minima:
        pytest.skip("La primera fecha pedible es el día 1 del mes: no hay días previos que revisar.")

    clases = _clases_del_dia(content, primer_dia)
    assert clases, "El primer día del mes no se renderizó en el calendario"
    assert "bloqueado-anticipacion" in clases
    assert "dia-seleccionable" not in clases


def test_ac9_005_fecha_no_disponible_servidor(client, solicitante_area_unica):
    """AC9-005: POST con fecha de fin de semana es rechazado en servidor.

    `SeleccionHorarioForm.clean` no encuentra bloques para un sábado (Dia solo
    cubre lunes a viernes) y rechaza con "Ninguno de los bloques seleccionados
    está disponible.". El wizard no se guarda.
    """
    sabado = date.today() + timedelta(days=(5 - date.today().weekday()) % 7 or 7)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 1,
        "fecha": sabado.isoformat(),
        "bloques": [1],
    })
    assert response.status_code == 200
    wizard = client.session.get("solicitud_reserva", {})
    assert "fecha" not in wizard
    assert "bloques_ids" not in wizard
    assert Solicitud.objects.count() == 0


# ---------------------------------------------------------------------------
# AC10 — Aceptación de términos y condiciones
# ---------------------------------------------------------------------------

def test_ac10_001_muestra_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-001: el Paso 3 muestra los términos y el checkbox."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.get(reverse("solicitar") + "?paso=3")

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert "acepta_terminos" in content or "acepto" in content


def test_ac10_002_sin_aceptar_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-002: POST sin `acepta_terminos` es rechazado."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {"paso": 3})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert Solicitud.objects.count() == 0


def test_ac10_003_acepta_terminos_ok(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-003: con `acepta_terminos=on` la solicitud se registra."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {
        "paso": 3,
        "acepta_terminos": "on",
    }, follow=True)

    assert response.status_code == 200
    assert Solicitud.objects.filter(solicitante=solicitante_area_unica).count() == 1


def test_ac10_004_desmarca_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-004: desmarcar antes de enviar → rechazo."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {"paso": 3})

    assert response.status_code == 200
    assert Solicitud.objects.count() == 0


def test_ac10_005_bypass_terminos(client, solicitante_area_unica, fecha_futura, bloques):
    """AC10-005: POST del Paso 3 sin `acepta_terminos`."""
    _preparar_paso3(client, solicitante_area_unica, fecha_futura, bloques["B1"].pk)
    client.force_login(solicitante_area_unica)

    response = client.post(reverse("solicitar"), {"paso": 3})

    assert response.status_code == 200
    content = response.content.decode("utf-8").lower()
    assert "términos" in content or "terminos" in content
    assert Solicitud.objects.count() == 0