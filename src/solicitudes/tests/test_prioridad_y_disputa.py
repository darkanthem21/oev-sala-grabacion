"""US-06: Prioridad entre áreas y disputa hasta el corte.

Una disputa son dos o más solicitudes pendientes por un mismo bloque y fecha.
Las fechas son fijas: con los parámetros por defecto, el corte del miércoles
2027-04-07 es el viernes 2027-03-26 a las 10:00.
"""

import re
from datetime import date, datetime, time
from datetime import timezone as dt_timezone
from unittest import mock

import pytest
from django.core import mail
from django.utils import timezone

from utiles_pruebas import (
    avisos, bloque, cerrar, cliente, crear_area, crear_usuario, datos_json, dom, eliminar, encabezados,
    filas_de_tabla, post_confirmacion, preparar_confirmacion, solicitud_directa, url,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us06]

HOY = date(2027, 3, 10)
FECHA = date(2027, 4, 7)
EN_DISPUTA = "Hay más de una solicitud para este horario."
EN_REVISION = "En revisión por la Oficina"
MOTIVO = "El bloque se asignó a otra solicitud."


class _Reloj:
    """La hora del servidor, fija en America/Santiago hasta `stop()`. `now()` la
    entrega en UTC, como en producción."""

    def __init__(self, dia=HOY, hora=time(15, 0)):
        self.mover(dia, hora)
        self._parche = mock.patch("django.utils.timezone.now", side_effect=lambda: self.momento)
        self._parche.start()

    def mover(self, dia, hora):
        self.momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)

    def stop(self):
        self._parche.stop()


def _admin():
    return crear_usuario("admin@uach.cl", roles=["Administrador"], nombre="Andrea", apellido="Admin")


def _validador():
    return crear_usuario("vera@uach.cl", roles=["Validador"], nombre="Vera", apellido="Valida")


def _persona(nombre, *areas):
    """Solicitante de esas áreas; `"Rosa Pérez"` entra con `rosa@uach.cl`."""
    propio, apellido = nombre.split()
    return crear_usuario(f"{propio.lower()}@uach.cl", areas=areas, nombre=propio, apellido=apellido)


def _pedir(quien, area, fecha=FECHA, horas=("08:10",), **extra):
    """Una solicitud pendiente por los bloques de la jornada que empiezan a esas horas."""
    return solicitud_directa(quien, area, fecha, [bloque(fecha, h) for h in horas], **extra)


def _estado(solicitud):
    solicitud.refresh_from_db()
    return solicitud.estado_validacion


def _editar_area(client, area, prioridad):
    """Guarda el diálogo de edición de la pestaña Áreas con otra prioridad."""
    return client.post(url("panel_areas"), {
        "accion": "editar", "area": area.pk, "nombre": area.nombre, "prioridad": prioridad,
    }, follow=True)


def _prioridad(area):
    area.refresh_from_db()
    return area.prioridad


def _reglas(client, **cambios):
    """Guarda en Reglas los valores vigentes con esos cambios."""
    from configuracion.forms import ParametrosForm
    from configuracion.models import Parametros

    vigentes = Parametros.cargar()
    datos = {campo: getattr(vigentes, campo) for campo in ParametrosForm.base_fields}
    datos["pedir_hora"] = f"{vigentes.pedir_hora:%H:%M}"
    return client.post(url("panel_reglas"), {**datos, **cambios}, follow=True)


def _restaurar_parametros():
    """Vuelve al plazo por defecto, el de la base de pruebas: viernes a las 10:00 y 1 semana."""
    from configuracion.models import Parametros

    Parametros.objects.filter(pk=1).update(pedir_dia=4, pedir_hora=time(10, 0), semanas_desfase=1)


def _resolver(client, solicitud, accion, motivo=""):
    return client.post(url("resolver_solicitud"), {"accion": accion, "solicitud": solicitud.pk, "motivo": motivo})


def _panel(client):
    """Los datos que el panel del validador entrega a su componente."""
    return datos_json(client.get(url("panel_validador")), "datos-panel")


def _disputa(datos, fecha=FECHA, inicio="08:10"):
    """Las solicitudes que piden ese bloque, como las ordena el navegador: en el
    orden en que llegan del servidor y, sobre ese, por la prioridad del área."""
    prioridad = {a["id"]: a["prioridad"] for a in datos["areas"]}
    pedido = bloque(fecha, inicio).pk
    piden = [s for s in datos["solicitudes"]
             if s["fecha"] == fecha.isoformat() and any(b["bloque"] == pedido for b in s["bloques"])]
    return sorted(piden, key=lambda s: prioridad[s["area"]])


def _areas_en_orden(datos, **donde):
    nombre = {a["id"]: a["nombre"] for a in datos["areas"]}
    return [nombre[s["area"]] for s in _disputa(datos, **donde)]


def _corte(datos, fecha=FECHA):
    """El corte de esa fecha que recibe el panel, o None si no lo trae."""
    return datos.get("cortes", {}).get(fecha.isoformat())


def _filas(client):
    """Las filas de Mis solicitudes por número de solicitud (`"#12"`)."""
    tabla = dom(client.get(url("mis_solicitudes"))).primero("table", clase="historial")
    filas = tabla.primero("tbody").buscar("tr") if tabla is not None else []
    return {tr.primero("td").texto: tr for tr in filas}


def _fila(client, solicitud):
    return _filas(client)[f"#{solicitud.pk}"]


def _en_orden(texto, *nombres):
    """Si todos los nombres están en el texto y en ese orden."""
    lugares = [texto.find(n) for n in nombres]
    return -1 not in lugares and lugares == sorted(lugares)


# ---------------------------------------------------------------------------
# AC1 — Prioridad de cada área
# ---------------------------------------------------------------------------

def test_ac1_001_edicion_de_la_prioridad_de_un_area(fases):
    """[AC1-001] Edición de la prioridad de un área desde la pestaña Áreas (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada en su cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Área activa `"Educación Continua"` con prioridad 5.
        continua = crear_area("Educación Continua", prioridad=5)

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/areas/` con `accion=editar`, el mismo nombre y prioridad `2`.
            respuesta = _editar_area(client, continua, 2)

        with fases.verificacion():
            # La respuesta final retorna `200 OK` con el aviso `"Guardaste «Educación Continua»."`.
            raiz = dom(respuesta)
            assert respuesta.status_code == 200
            assert "Guardaste «Educación Continua»." in avisos(raiz)
            # El área queda guardada con prioridad `2`.
            assert _prioridad(continua) == 2
            # El listado muestra `2` en la columna `"Prioridad"` de esa área.
            tabla = raiz.primero("section", clase="areas").primero("table")
            fila = next(f for f in filas_de_tabla(tabla) if f[0] == "Educación Continua")
            assert dict(zip(encabezados(tabla), fila))["Prioridad"] == "2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[continua])


def test_ac1_002_campo_de_la_prioridad_en_el_formulario(fases):
    """[AC1-002] Campo de la prioridad en el formulario del área."""
    with fases.setup():
        # Administrador con sesión iniciada en su cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Área activa `"Educación Continua"` con prioridad 5.
        continua = crear_area("Educación Continua", prioridad=5)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/areas/` y leer el formulario de edición del área.
            raiz = dom(client.get(url("panel_areas")))
            formulario = next((f for f in raiz.buscar("form")
                               if f.primero("input", name="accion", value="editar")
                               and f.primero("input", name="area", value=str(continua.pk))), None)

        with fases.verificacion():
            # Existe un `<label>` con el texto `"Prioridad (1 es la más alta)"`
            assert formulario is not None, "La pestaña no ofrece editar el área"
            label = next((lb for lb in formulario.buscar("label") if lb.texto == "Prioridad (1 es la más alta)"), None)
            assert label is not None, "El formulario no pide la prioridad con su etiqueta"
            # que contiene el `<input name="prioridad">`
            campo = label.primero("input", name="prioridad")
            assert campo is not None
            # el cual es numérico (`type="number"`), obligatorio y con `1` como mínimo
            assert campo.attrs["type"] == "number" and "required" in campo.attrs and campo.attrs["min"] == "1"
            # y trae el valor vigente del área, `5`.
            assert campo.attrs["value"] == "5"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[continua])


def test_ac1_003_dos_areas_con_la_misma_prioridad(fases):
    """[AC1-003] Dos áreas con la misma prioridad."""
    with fases.setup():
        # Administrador con sesión iniciada en su cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/areas/` con `accion=editar` y prioridad `1` para `"Educación Continua"`.
            respuesta = _editar_area(client, continua, 1)

        with fases.verificacion():
            # La respuesta final muestra el aviso `"Guardaste «Educación Continua»."`.
            assert "Guardaste «Educación Continua»." in avisos(dom(respuesta))
            # `"Educación Continua"` queda con prioridad `1`.
            assert _prioridad(continua) == 1
            # `"Decanatura"` conserva su prioridad `1`.
            assert _prioridad(decanatura) == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[decanatura, continua])


def test_ac1_004_prioridad_invalida(fases):
    """[AC1-004] Prioridad vacía, fuera de la escala o no numérica."""
    with fases.setup():
        # Administrador con sesión iniciada en su cliente HTTP.
        admin = _admin()
        client = cliente(admin)
        # Área activa `"Educación Continua"` con prioridad 5.
        continua = crear_area("Educación Continua", prioridad=5)

    try:
        with fases.ejecucion():
            # Enviar `POST` con `accion=editar` y la prioridad vacía, `0`, `-1`, `100`, `1.5` y `"alta"`, una vez cada una.
            respuestas = {valor: _editar_area(client, continua, valor) for valor in ("", "0", "-1", "100", "1.5", "alta")}

        with fases.verificacion():
            # Ninguna respuesta muestra el aviso `"Guardaste «Educación Continua»."`.
            mensajes = {valor: avisos(dom(r)) for valor, r in respuestas.items()}
            assert [v for v, m in mensajes.items() if "Guardaste «Educación Continua»." in m] == []
            # Todas terminan el aviso con `"No se guardó nada."`.
            assert [v for v, m in mensajes.items() if not any(t.endswith("No se guardó nada.") for t in m)] == []
            # El área conserva la prioridad `5`.
            assert _prioridad(continua) == 5
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[continua])


def test_ac1_005_cambio_de_prioridad_con_una_disputa_abierta(fases):
    """[AC1-005] Cambio de prioridad con una disputa abierta."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_continua = _pedir(rosa, continua)
        de_decanatura = _pedir(luis, decanatura)
        # Administrador y validador, cada uno con sesión iniciada en su cliente HTTP.
        admin, validador = _admin(), _validador()
        client_admin, client = cliente(admin), cliente(validador)
        # Orden de la disputa en el panel antes del cambio: primero la de `"Decanatura"`.
        assert _areas_en_orden(_panel(client)) == ["Decanatura", "Educación Continua"]

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/areas/` con `accion=editar` y prioridad `9` para `"Decanatura"`.
            _editar_area(client_admin, decanatura, 9)
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Las dos solicitudes siguen pendientes por el mismo bloque y fecha.
            assert {s["id"] for s in _disputa(datos)} == {de_continua.pk, de_decanatura.pk}
            # Ordenadas por prioridad, la de `"Educación Continua"` queda primero.
            assert _areas_en_orden(datos) == ["Educación Continua", "Decanatura"]
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_admin, client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, validador, rosa, luis], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC2 — Cuándo una solicitud está en disputa
# ---------------------------------------------------------------------------

def test_ac2_001_mismo_bloque_y_misma_fecha(fases):
    """[AC2-001] Dos solicitudes pendientes por el mismo bloque y fecha (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", decanatura)
        de_rosa = _pedir(rosa, decanatura)
        # Solicitud pendiente de `"Luis Soto"`, enviada después, por el mismo bloque y fecha.
        luis = _persona("Luis Soto", decanatura)
        de_luis = _pedir(luis, decanatura)
        # Un cliente HTTP con sesión iniciada por cada solicitante.
        client_rosa, client_luis = cliente(rosa), cliente(luis)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como cada solicitante y leer la fila de su solicitud.
            fila_rosa, fila_luis = _fila(client_rosa, de_rosa), _fila(client_luis, de_luis)

        with fases.verificacion():
            # La fila de `"Rosa Pérez"` avisa `"Hay más de una solicitud para este horario."`.
            assert EN_DISPUTA in fila_rosa.texto
            # La fila de `"Luis Soto"` muestra el mismo aviso.
            assert EN_DISPUTA in fila_luis.texto
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_rosa, client_luis)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura])


def test_ac2_002_coincidencia_en_uno_de_varios_bloques(fases):
    """[AC2-002] Solicitudes de varios bloques que coinciden solo en uno."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Solicitud pendiente de `"Rosa Pérez"` por los bloques de las 08:10 y 09:40 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", decanatura)
        de_rosa = _pedir(rosa, decanatura, horas=("08:10", "09:40"))
        # Solicitud pendiente de `"Luis Soto"` por los bloques de las 09:40 y 11:10 de la misma fecha.
        luis = _persona("Luis Soto", decanatura)
        _pedir(luis, decanatura, horas=("09:40", "11:10"))
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La fila muestra los bloques `08:10 – 09:40` y `09:40 – 11:10`.
            assert [li.texto for li in fila.buscar("li")] == ["08:10 – 09:40", "09:40 – 11:10"]
            # La fila avisa `"Hay más de una solicitud para este horario."`.
            assert EN_DISPUTA in fila.texto
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura])


def test_ac2_003_coincidencia_solo_en_el_bloque_o_en_la_fecha(fases):
    """[AC2-003] Solicitudes que coinciden solo en el bloque o solo en la fecha."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", decanatura)
        de_rosa = _pedir(rosa, decanatura)
        # Solicitud pendiente de `"Luis Soto"` por el mismo bloque, una semana después.
        luis = _persona("Luis Soto", decanatura)
        _pedir(luis, decanatura, fecha=date(2027, 4, 14))
        # Solicitud pendiente de `"Ana Díaz"` por el bloque de las 09:40 del miércoles 2027-04-07.
        ana = _persona("Ana Díaz", decanatura)
        _pedir(ana, decanatura, horas=("09:40",))
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La fila dice `"En revisión por la Oficina"`.
            assert EN_REVISION in fila.texto
            # La fila no avisa de ninguna disputa.
            assert EN_DISPUTA not in fila.texto
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis, ana], areas=[decanatura])


def test_ac2_004_rival_retirada_o_resuelta(fases):
    """[AC2-004] Rival retirada, rechazada o aceptada y luego cancelada."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # `"Rosa Pérez"` con sesión iniciada y tres solicitudes pendientes por el bloque de las 08:10: miércoles 2027-04-07, jueves 2027-04-08 y viernes 2027-04-09.
        rosa, luis, validador = _persona("Rosa Pérez", decanatura), _persona("Luis Soto", decanatura), _validador()
        client_rosa, client_luis, client_validador = cliente(rosa), cliente(luis), cliente(validador)
        miercoles, jueves, viernes = FECHA, date(2027, 4, 8), date(2027, 4, 9)
        propias = [_pedir(rosa, decanatura, fecha=f) for f in (miercoles, jueves)]
        # Una solicitud rival de `"Luis Soto"` en cada una de esas fechas, por el mismo bloque.
        del_miercoles, del_jueves, del_viernes = [_pedir(luis, decanatura, fecha=f) for f in (miercoles, jueves, viernes)]
        # La del viernes la aceptó el validador antes de que `"Rosa Pérez"` enviara la suya, y `"Luis Soto"` la canceló.
        assert _resolver(client_validador, del_viernes, "aprobar").status_code == 200
        client_luis.post(url("cancelar_solicitud", del_viernes.pk))
        propias.append(_pedir(rosa, decanatura, fecha=viernes))
        # Las tres filas de `"Rosa Pérez"` antes del cambio: en disputa la del miércoles y la del jueves, y no la del viernes.
        antes = _filas(client_rosa)
        assert [EN_DISPUTA in antes[f"#{s.pk}"].texto for s in propias] == [True, True, False]

    try:
        with fases.ejecucion():
            # Retirar como `"Luis Soto"` la solicitud del miércoles.
            client_luis.post(url("retirar_solicitud", del_miercoles.pk))
            # Rechazar como validador la solicitud de `"Luis Soto"` del jueves.
            _resolver(client_validador, del_jueves, "rechazar", "La sala estará en mantención.")
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer las filas de sus solicitudes.
            filas = _filas(client_rosa)
            textos = [filas[f"#{s.pk}"].texto for s in propias]

        with fases.verificacion():
            # Las tres filas dicen `"En revisión por la Oficina"`.
            assert all(EN_REVISION in t for t in textos)
            # Ninguna de las tres filas avisa de una disputa.
            assert [EN_DISPUTA in t for t in textos] == [False, False, False]
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_rosa, client_luis, client_validador)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura])


# ---------------------------------------------------------------------------
# AC3 — Corte de cada fecha
# ---------------------------------------------------------------------------

def test_ac3_001_corte_con_los_parametros_por_defecto(fases):
    """[AC3-001] Corte de una fecha con los parámetros por defecto (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00 y parámetros por defecto: viernes a las 10:00, con 1 semana de desfase.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Solicitudes pendientes por el bloque de las 08:10 del lunes 2027-04-05, el miércoles 2027-04-07 y el viernes 2027-04-09.
        rosa = _persona("Rosa Pérez", decanatura)
        lunes, viernes = date(2027, 4, 5), date(2027, 4, 9)
        for fecha in (lunes, FECHA, viernes):
            _pedir(rosa, decanatura, fecha=fecha)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # El corte del lunes 2027-04-05 es el viernes 2027-03-26 a las 10:00.
            assert _corte(datos, lunes) == "2027-03-26T10:00:00-03:00"
            # El corte del miércoles 2027-04-07 es el mismo.
            assert _corte(datos, FECHA) == "2027-03-26T10:00:00-03:00"
            # El corte del viernes 2027-04-09 es el mismo.
            assert _corte(datos, viernes) == "2027-03-26T10:00:00-03:00"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa], areas=[decanatura])


def test_ac3_002_solicitud_en_el_corte_y_un_minuto_despues(fases):
    """[AC3-002] Solicitud enviada en el corte y un minuto después."""
    with fases.setup():
        # Reloj fijado en el viernes 2027-03-26 a las 09:50, diez minutos antes del corte del miércoles 2027-04-07.
        corte = date(2027, 3, 26)
        reloj = _Reloj(corte, time(9, 50))
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Dos solicitantes, `"Rosa Pérez"` y `"Luis Soto"`, con el asistente en el último paso para el bloque de las 08:10 de esa fecha.
        rosa, luis = _persona("Rosa Pérez", decanatura), _persona("Luis Soto", decanatura)
        client_rosa, client_luis = cliente(rosa), cliente(luis)
        for client in (client_rosa, client_luis):
            client.get(url("solicitar"))
            preparar_confirmacion(client, FECHA, [bloque(FECHA, "08:10")])

    try:
        with fases.ejecucion():
            # Mover el reloj a las 10:00 y enviar la solicitud de `"Rosa Pérez"`.
            reloj.mover(corte, time(10, 0))
            post_confirmacion(client_rosa)
            # Mover el reloj a las 10:01 y enviar la solicitud de `"Luis Soto"`.
            reloj.mover(corte, time(10, 1))
            post_confirmacion(client_luis)

        with fases.verificacion():
            # La solicitud de `"Rosa Pérez"` queda registrada y pendiente.
            assert [s.estado_validacion for s in rosa.solicitudes.all()] == ["PENDIENTE"]
            # La de `"Luis Soto"` no se registra: la fecha ya no se puede pedir.
            assert not luis.solicitudes.exists(), "Se registró una solicitud después del corte"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_rosa, client_luis)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura])


def test_ac3_003_cambio_de_los_parametros_del_plazo(fases):
    """[AC3-003] Cambio del día, la hora y el desfase del plazo para pedir."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Dos solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07, con su corte el viernes 2027-03-26 a las 10:00.
        rosa, luis = _persona("Rosa Pérez", decanatura), _persona("Luis Soto", decanatura)
        _pedir(rosa, decanatura)
        _pedir(luis, decanatura)
        # Administrador y validador, cada uno con sesión iniciada en su cliente HTTP.
        admin, validador = _admin(), _validador()
        client_admin, client = cliente(admin), cliente(validador)
        assert _corte(_panel(client)) == "2027-03-26T10:00:00-03:00"

    try:
        with fases.ejecucion():
            # Guardar en Reglas el jueves como día límite, las `15:30` como hora y un desfase mínimo de `2` semanas.
            _reglas(client_admin, pedir_dia=3, pedir_hora="15:30", semanas_desfase=2)
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Los tres parámetros quedaron guardados.
            from configuracion.models import Parametros

            vigentes = Parametros.cargar()
            assert (vigentes.pedir_dia, vigentes.pedir_hora, vigentes.semanas_desfase) == (3, time(15, 30), 2)
            # El corte de la fecha en disputa pasó al jueves 2027-03-18 a las 15:30.
            assert _corte(datos) == "2027-03-18T15:30:00-03:00"
    finally:
        with fases.teardown():
            # Restaurar los parámetros originales.
            _restaurar_parametros()
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_admin, client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, validador, rosa, luis], areas=[decanatura])


def test_ac3_004_corte_antes_y_despues_del_cambio_de_hora(fases):
    """[AC3-004] Cortes antes y después del cambio de hora."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Solicitudes pendientes por el bloque de las 08:10 del lunes 2027-04-12 y del lunes 2027-04-19.
        rosa = _persona("Rosa Pérez", decanatura)
        abril_12, abril_19 = date(2027, 4, 12), date(2027, 4, 19)
        _pedir(rosa, decanatura, fecha=abril_12)
        _pedir(rosa, decanatura, fecha=abril_19)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # El corte del lunes 2027-04-12 es el viernes 2027-04-02 a las 10:00 en horario de verano (`-03:00`).
            assert _corte(datos, abril_12) == "2027-04-02T10:00:00-03:00"
            # El corte del lunes 2027-04-19 es el viernes 2027-04-09 a las 10:00 en horario de invierno (`-04:00`).
            assert _corte(datos, abril_19) == "2027-04-09T10:00:00-04:00"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa], areas=[decanatura])


# ---------------------------------------------------------------------------
# AC4 — Disputa ordenada con su corte para el validador
# ---------------------------------------------------------------------------

def test_ac4_001_disputa_entre_areas_de_distinta_prioridad(fases):
    """[AC4-001] Disputa entre áreas de distinta prioridad (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1), `"Posgrado"` (prioridad 3) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        posgrado = crear_area("Posgrado", prioridad=3)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07, enviadas de la prioridad más baja a la más alta.
        rosa, luis, ana = (_persona("Rosa Pérez", continua), _persona("Luis Soto", posgrado),
                           _persona("Ana Díaz", decanatura))
        enviadas = [_pedir(rosa, continua), _pedir(luis, posgrado), _pedir(ana, decanatura)]
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Las tres solicitudes están en el mismo bloque y fecha.
            assert {s["id"] for s in _disputa(datos)} == {s.pk for s in enviadas}
            # Ordenadas por la prioridad de su área quedan `"Decanatura"`, `"Posgrado"` y `"Educación Continua"`.
            assert _areas_en_orden(datos) == ["Decanatura", "Posgrado", "Educación Continua"]
            # El panel trae el corte de esa fecha: viernes 2027-03-26 a las 10:00.
            assert _corte(datos) == "2027-03-26T10:00:00-03:00"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis, ana], areas=[decanatura, posgrado, continua])


def test_ac4_002_empate_de_prioridad(fases):
    """[AC4-002] Disputa entre áreas con la misma prioridad."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` y `"Posgrado"`, las dos con prioridad 2.
        decanatura = crear_area("Decanatura", prioridad=2)
        posgrado = crear_area("Posgrado", prioridad=2)
        # Solicitud pendiente de `"Posgrado"` por el bloque de las 08:10 del miércoles 2027-04-07, enviada a las 15:00.
        luis = _persona("Luis Soto", posgrado)
        _pedir(luis, posgrado)
        # Solicitud pendiente de `"Decanatura"` por el mismo bloque y fecha, enviada a las 15:20.
        reloj.mover(HOY, time(15, 20))
        rosa = _persona("Rosa Pérez", decanatura)
        _pedir(rosa, decanatura)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Las dos solicitudes traen la misma prioridad.
            assert {a["prioridad"] for a in datos["areas"] if a["id"] in (decanatura.pk, posgrado.pk)} == {2}
            # La de `"Posgrado"`, enviada antes, queda primero.
            assert _areas_en_orden(datos) == ["Posgrado", "Decanatura"]
            # Cada una muestra su hora de envío: `15:00` y `15:20`.
            assert [s["enviada"] for s in _disputa(datos)] == ["2027-03-10T15:00", "2027-03-10T15:20"]
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, posgrado])


def test_ac4_003_disputas_en_semanas_distintas(fases):
    """[AC4-003] Disputas en fechas de semanas distintas."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-03-24.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        marzo = date(2027, 3, 24)
        _pedir(rosa, continua, fecha=marzo)
        _pedir(luis, decanatura, fecha=marzo)
        # Una solicitud pendiente de cada área por el mismo bloque del miércoles 2027-04-07.
        _pedir(rosa, continua)
        _pedir(luis, decanatura)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # El corte de la disputa del 2027-03-24 es el viernes 2027-03-12 a las 10:00.
            assert _corte(datos, marzo) == "2027-03-12T10:00:00-03:00"
            # El corte de la disputa del 2027-04-07 es el viernes 2027-03-26 a las 10:00.
            assert _corte(datos) == "2027-03-26T10:00:00-03:00"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC5 — Aprobación de una disputa antes del corte
# ---------------------------------------------------------------------------

def test_ac5_001_advertencia_y_confirmacion_antes_del_corte(fases):
    """[AC5-001] Advertencia y confirmación antes del corte (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_continua = _pedir(rosa, continua)
        de_decanatura = _pedir(luis, decanatura)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos y el HTML del panel.
            respuesta = client.get(url("panel_validador"))
            datos = datos_json(respuesta, "datos-panel")
            html = respuesta.content.decode("utf-8")

        with fases.verificacion():
            # El corte de la fecha en disputa es posterior a la hora actual.
            corte = _corte(datos)
            assert corte is not None, "El panel no recibe el corte de la fecha en disputa"
            assert datetime.fromisoformat(corte) > timezone.now()
            # El panel trae la advertencia `"todavía puede llegar otra solicitud"`
            assert "todavía puede llegar otra solicitud" in html
            # y la completa con `"con más prioridad."` cuando un área con más prioridad puede pedir el bloque.
            assert "con más prioridad." in html
            # El panel trae el botón `"Confirmar"`, que aprueba, y el botón `"Volver"`, que no resuelve.
            botones = dom(html).buscar("button")
            assert any("'Confirmar'" in b.attrs.get("x-text", "") and "aprobar(" in b.attrs.get("@click", "") for b in botones)
            assert any(b.texto == "Volver" for b in botones)
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, continua])


def test_ac5_002_aprobacion_antes_del_corte_de_la_menor_prioridad(fases):
    """[AC5-002] Aprobación confirmada antes del corte de la solicitud de menor prioridad."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_continua = _pedir(rosa, continua)
        de_decanatura = _pedir(luis, decanatura)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Aprobar la solicitud de `"Educación Continua"` con el motivo `"El bloque se asignó a otra solicitud."`.
            respuesta = _resolver(client, de_continua, "aprobar", MOTIVO)

        with fases.verificacion():
            # La respuesta retorna `200 OK` con `{"ok": true}`.
            assert respuesta.status_code == 200 and respuesta.json() == {"ok": True}
            # La solicitud de `"Educación Continua"` queda aceptada.
            assert _estado(de_continua) == "ACEPTADA"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, continua])


def test_ac5_003_disputa_con_el_corte_vencido(fases):
    """[AC5-003] Disputa cuyo corte ya pasó."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_continua = _pedir(rosa, continua)
        de_decanatura = _pedir(luis, decanatura)
        # Reloj movido al viernes 2027-03-26 a las 10:01, un minuto después del corte.
        reloj.mover(date(2027, 3, 26), time(10, 1))
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _panel(client)

        with fases.verificacion():
            # Las dos solicitudes siguen en disputa.
            assert {s["id"] for s in _disputa(datos)} == {de_continua.pk, de_decanatura.pk}
            # El corte de la fecha es el viernes 2027-03-26 a las 10:00, anterior a la hora actual.
            assert _corte(datos) == "2027-03-26T10:00:00-03:00"
            assert datetime.fromisoformat(_corte(datos)) < timezone.now()
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC6 — Resolución inmediata de las solicitudes sin disputa
# ---------------------------------------------------------------------------

def test_ac6_001_resolucion_sin_disputa_antes_del_corte(fases):
    """[AC6-001] Aprobación y rechazo de solicitudes sin disputa antes del corte (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Dos solicitudes pendientes sin disputa del miércoles 2027-04-07: una por el bloque de las 08:10 y otra por el de las 09:40.
        rosa = _persona("Rosa Pérez", decanatura)
        primera = _pedir(rosa, decanatura)
        segunda = _pedir(rosa, decanatura, horas=("09:40",))
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Aprobar la primera sin escribir un motivo.
            aprobada = _resolver(client, primera, "aprobar")
            # Rechazar la segunda con el motivo `"La sala estará en mantención."`.
            rechazada = _resolver(client, segunda, "rechazar", "La sala estará en mantención.")

        with fases.verificacion():
            # Las dos respuestas retornan `200 OK` con `{"ok": true}`.
            for respuesta in (aprobada, rechazada):
                assert respuesta.status_code == 200 and respuesta.json() == {"ok": True}
            # La primera queda aceptada y la segunda rechazada, con la hora de resolución de ese momento: 2027-03-10 a las 15:00.
            assert (_estado(primera), _estado(segunda)) == ("ACEPTADA", "RECHAZADA")
            ahora = timezone.make_aware(datetime(2027, 3, 10, 15, 0))
            assert primera.resuelta_en == ahora and segunda.resuelta_en == ahora
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa], areas=[decanatura])


def test_ac6_002_solicitud_cuya_rival_se_retiro(fases):
    """[AC6-002] Solicitud cuya rival se retiró."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Área activa `"Decanatura"`.
        decanatura = crear_area("Decanatura")
        # Dos solicitudes pendientes, de `"Rosa Pérez"` y `"Luis Soto"`, por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", decanatura), _persona("Luis Soto", decanatura)
        de_rosa, de_luis = _pedir(rosa, decanatura), _pedir(luis, decanatura)
        # `"Luis Soto"` retiró la suya desde Mis solicitudes.
        client_luis = cliente(luis)
        client_luis.post(url("retirar_solicitud", de_luis.pk))
        assert _estado(de_luis) == "RETIRADA"
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Aprobar la solicitud de `"Rosa Pérez"` sin escribir un motivo.
            respuesta = _resolver(client, de_rosa, "aprobar")

        with fases.verificacion():
            # La respuesta retorna `200 OK` con `{"ok": true}`.
            assert respuesta.status_code == 200 and respuesta.json() == {"ok": True}
            # La solicitud de `"Rosa Pérez"` queda aceptada.
            assert _estado(de_rosa) == "ACEPTADA"
            # La de `"Luis Soto"` sigue retirada.
            assert _estado(de_luis) == "RETIRADA"
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, client_luis)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura])


# ---------------------------------------------------------------------------
# AC7 — Rechazo de las demás solicitudes en disputa
# ---------------------------------------------------------------------------

def test_ac7_001_aprobacion_en_una_disputa_de_tres(fases):
    """[AC7-001] Aprobación en una disputa de tres solicitudes (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Tres solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07: una de `"Decanatura"` y dos de `"Educación Continua"`.
        rosa, ana, luis = (_persona("Rosa Pérez", continua), _persona("Ana Díaz", continua),
                           _persona("Luis Soto", decanatura))
        otras = [_pedir(rosa, continua), _pedir(ana, continua)]
        de_decanatura = _pedir(luis, decanatura)
        # Validador con sesión iniciada en su cliente HTTP.
        validador = _validador()
        client = cliente(validador)

    try:
        with fases.ejecucion():
            # Aprobar la solicitud de `"Decanatura"` con el motivo `"El bloque se asignó a otra solicitud."`.
            _resolver(client, de_decanatura, "aprobar", MOTIVO)

        with fases.verificacion():
            # La solicitud de `"Decanatura"` queda aceptada.
            assert _estado(de_decanatura) == "ACEPTADA"
            # Las otras dos quedan rechazadas con ese motivo.
            assert [_estado(s) for s in otras] == ["RECHAZADA", "RECHAZADA"]
            assert [s.motivo_resolucion for s in otras] == [MOTIVO, MOTIVO]
            # Las dos registran que el bloque se asignó a la solicitud de `"Decanatura"`.
            assert [s.asignada_a_id for s in otras] == [de_decanatura.pk, de_decanatura.pk]
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, ana, luis], areas=[decanatura, continua])


@pytest.mark.vigilar_en_produccion
def test_ac7_002_explicacion_que_recibe_el_solicitante_rechazado(fases, django_capture_on_commit_callbacks):
    """[AC7-002] Explicación que recibe el solicitante rechazado."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitud pendiente de `"Rosa Pérez"`, de `"Educación Continua"`, por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", continua)
        de_rosa = _pedir(rosa, continua)
        # Solicitud pendiente de `"Luis Soto"`, de `"Decanatura"`, por el mismo bloque y fecha.
        luis = _persona("Luis Soto", decanatura)
        de_luis = _pedir(luis, decanatura)
        # Validador y `"Rosa Pérez"`, cada uno con sesión iniciada en su cliente HTTP, y bandeja de correo vacía.
        validador = _validador()
        client_validador, client = cliente(validador), cliente(rosa)
        mail.outbox.clear()

    try:
        with fases.ejecucion():
            # Aprobar la solicitud de `"Luis Soto"` con un motivo que no explica la asignación: `"Decisión de la jefatura."`.
            with django_capture_on_commit_callbacks(execute=True):
                _resolver(client_validador, de_luis, "aprobar", "Decisión de la jefatura.")
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La solicitud de `"Rosa Pérez"` queda rechazada.
            assert _estado(de_rosa) == "RECHAZADA"
            # El correo que recibe `"Rosa Pérez"` dice `"Uno o más de esos bloques se asignaron a otra solicitud."`.
            correos = [m.body for m in mail.outbox if m.to == ["rosa@uach.cl"]]
            assert len(correos) == 1
            assert "Uno o más de esos bloques se asignaron a otra solicitud." in correos[0]
            # La fila de su solicitud también dice que el bloque se asignó a otra solicitud.
            assert re.search(r"asign\w+ a otra solicitud", fila.texto), (
                f"Mis solicitudes no explica que el bloque se asignó a otra solicitud: {fila.texto!r}")
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_validador, client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[validador, rosa, luis], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC8 — Detalle de la disputa en Mis solicitudes
# ---------------------------------------------------------------------------

def test_ac8_001_rivales_de_un_bloque_con_su_orden(fases):
    """[AC8-001] Rivales de un bloque en disputa con su orden (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1), `"Posgrado"` (prioridad 3) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        posgrado = crear_area("Posgrado", prioridad=3)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07, enviadas en este orden: `"Luis Soto"` (`"Educación Continua"`), `"Rosa Pérez"` (`"Posgrado"`) y `"Ana Díaz"` (`"Decanatura"`).
        luis, rosa, ana = (_persona("Luis Soto", continua), _persona("Rosa Pérez", posgrado),
                           _persona("Ana Díaz", decanatura))
        _pedir(luis, continua)
        de_rosa = _pedir(rosa, posgrado)
        _pedir(ana, decanatura)
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            pytest.skip("Pendiente de implementación")
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La fila nombra a `"Ana Díaz"` con su área `"Decanatura"`.
            assert "Ana Díaz" in fila.texto and "Decanatura" in fila.texto
            # La fila nombra a `"Luis Soto"` con su área `"Educación Continua"`.
            assert "Luis Soto" in fila.texto and "Educación Continua" in fila.texto
            # El orden es `"Ana Díaz"`, `"Rosa Pérez"` y `"Luis Soto"`.
            assert _en_orden(fila.texto, "Ana Díaz", "Rosa Pérez", "Luis Soto")
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis, ana], areas=[decanatura, posgrado, continua])


def test_ac8_002_varios_bloques_con_rivales_distintos(fases):
    """[AC8-002] Solicitud con varios bloques y rivales distintos en cada uno."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitud pendiente de `"Rosa Pérez"` por los bloques de las 08:10, 09:40 y 11:10 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", continua)
        de_rosa = _pedir(rosa, continua, horas=("08:10", "09:40", "11:10"))
        # Solicitud pendiente de `"Luis Soto"` por el bloque de las 08:10 y otra de `"Ana Díaz"` por el de las 09:40, en la misma fecha.
        luis, ana = _persona("Luis Soto", decanatura), _persona("Ana Díaz", decanatura)
        _pedir(luis, decanatura)
        _pedir(ana, decanatura, horas=("09:40",))
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            pytest.skip("Pendiente de implementación")
            fila = _fila(client, de_rosa)
            primero, segundo, tercero = [li.texto for li in fila.buscar("li") if re.match(r"\d\d:\d\d", li.texto)]

        with fases.verificacion():
            # El bloque de las 08:10 nombra a `"Luis Soto"` y no a `"Ana Díaz"`.
            assert "Luis Soto" in primero and "Ana Díaz" not in primero
            # El bloque de las 09:40 nombra a `"Ana Díaz"` y no a `"Luis Soto"`.
            assert "Ana Díaz" in segundo and "Luis Soto" not in segundo
            # El bloque de las 11:10 no nombra a ninguno de los dos.
            assert "Luis Soto" not in tercero and "Ana Díaz" not in tercero
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis, ana], areas=[decanatura, continua])


def test_ac8_003_rivales_con_la_misma_prioridad(fases):
    """[AC8-003] Rivales con la misma prioridad."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` y `"Posgrado"`, las dos con prioridad 2.
        decanatura = crear_area("Decanatura", prioridad=2)
        posgrado = crear_area("Posgrado", prioridad=2)
        # Solicitud pendiente de `"Luis Soto"` (`"Posgrado"`) por el bloque de las 08:10 del miércoles 2027-04-07, enviada a las 15:00.
        luis = _persona("Luis Soto", posgrado)
        _pedir(luis, posgrado)
        # Solicitud pendiente de `"Rosa Pérez"` (`"Decanatura"`) por el mismo bloque y fecha, enviada a las 15:20.
        reloj.mover(HOY, time(15, 20))
        rosa = _persona("Rosa Pérez", decanatura)
        de_rosa = _pedir(rosa, decanatura)
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            pytest.skip("Pendiente de implementación")
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # `"Luis Soto"`, que envió antes, queda primero y `"Rosa Pérez"` después.
            assert _en_orden(fila.texto, "Luis Soto", "Rosa Pérez")
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura, posgrado])


@pytest.mark.vigilar_en_produccion
def test_ac8_004_desde_cuando_se_puede_resolver(fases):
    """[AC8-004] Momento desde el que se puede resolver la disputa."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_rosa = _pedir(rosa, continua)
        _pedir(luis, decanatura)
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La fila muestra la fecha y la hora del corte: `viernes 26/03` a las `10:00`
            assert "viernes 26/03 a las 10:00" in fila.texto
            # y dice que desde ese momento se puede resolver.
            assert re.search(r"\bres(olver|uelve)", fila.texto), (
                f"La fila no dice desde cuándo se puede resolver la disputa: {fila.texto!r}")
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura, continua])


def test_ac8_005_otros_datos_de_los_rivales(fases):
    """[AC8-005] Otros datos personales de los rivales."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa = _persona("Rosa Pérez", continua)
        _pedir(rosa, continua)
        # Solicitud pendiente de `"Luis Soto"` por el mismo bloque y fecha, con el motivo `"Entrevista confidencial"` y la acompañante `"Eva Mora"`.
        luis = _persona("Luis Soto", decanatura)
        de_luis = _pedir(luis, decanatura, motivo="Entrevista confidencial", personas=2)
        de_luis.acompanantes.create(nombre="Eva Mora", correo="eva@uach.cl")
        # Solicitud pendiente de `"Ana Díaz"` por el bloque de las 09:40 de esa fecha, que nadie más pide.
        ana = _persona("Ana Díaz", continua)
        _pedir(ana, continua, horas=("09:40",))
        # `"Rosa Pérez"` y `"Ana Díaz"`, cada una con sesión iniciada en su cliente HTTP.
        client_rosa, client_ana = cliente(rosa), cliente(ana)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y como `"Ana Díaz"`.
            pytest.skip("Pendiente de implementación")
            de_la_rival, de_otra = [c.get(url("mis_solicitudes")).content.decode("utf-8") for c in (client_rosa, client_ana)]

        with fases.verificacion():
            # La página de `"Rosa Pérez"` nombra a `"Luis Soto"`
            assert "Luis Soto" in de_la_rival
            # pero no muestra su correo, su motivo ni su acompañante.
            for dato in ("luis@uach.cl", "Entrevista confidencial", "Eva Mora", "eva@uach.cl"):
                assert dato not in de_la_rival, dato
            # La página de `"Ana Díaz"` no nombra a `"Rosa Pérez"` ni a `"Luis Soto"`.
            assert "Rosa Pérez" not in de_otra and "Luis Soto" not in de_otra
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client_rosa, client_ana)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis, ana], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC9 — Orden de referencia, sin intercambios
# ---------------------------------------------------------------------------

def test_ac9_001_texto_que_acompana_a_la_disputa(fases):
    """[AC9-001] Texto que acompaña a la disputa (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_rosa = _pedir(rosa, continua)
        _pedir(luis, decanatura)
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
            fila = _fila(client, de_rosa)

        with fases.verificacion():
            # La fila dice `"La prioridad de la unidad y la hora de envío son una referencia"`
            assert "La prioridad de la unidad y la hora de envío son una referencia" in fila.texto
            # y `"decide la Oficina"`.
            assert "decide la Oficina" in fila.texto
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura, continua])


def test_ac9_002_acciones_disponibles_en_una_disputa(fases):
    """[AC9-002] Acciones disponibles en una solicitud en disputa."""
    with fases.setup():
        # Reloj fijado en el miércoles 2027-03-10 a las 15:00.
        reloj = _Reloj()
        # Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
        decanatura = crear_area("Decanatura", prioridad=1)
        continua = crear_area("Educación Continua", prioridad=5)
        # Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
        rosa, luis = _persona("Rosa Pérez", continua), _persona("Luis Soto", decanatura)
        de_rosa = _pedir(rosa, continua)
        _pedir(luis, decanatura)
        # `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
        client = cliente(rosa)
        # Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer las acciones de la fila de su solicitud.
            raiz = dom(client.get(url("mis_solicitudes")))
            fila = next(tr for tr in raiz.primero("table", clase="historial").buscar("tr") if f"#{de_rosa.pk}" in tr.texto)
            acciones = [n.texto for n in fila.buscar() if n.tag in ("a", "button")]
            destinos = [f.attrs.get("action") for f in fila.buscar("form")]

        with fases.verificacion():
            # La única acción de la fila es `"Retirar"`, que envía a `/solicitar/mis-solicitudes/<id>/retirar/` de su propia solicitud.
            assert acciones == ["Retirar"]
            assert destinos == [f"/solicitar/mis-solicitudes/{de_rosa.pk}/retirar/"]
            # La página no ofrece intercambiar, permutar ni ceder el bloque.
            assert not re.search(r"intercambi|permut|ceder", raiz.primero("main").texto, re.IGNORECASE)
    finally:
        with fases.teardown():
            # Restaurar el reloj.
            reloj.stop()
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client)
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            eliminar(usuarios=[rosa, luis], areas=[decanatura, continua])
