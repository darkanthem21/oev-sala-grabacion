"""US-05: Definición de áreas académicas."""

from datetime import time, timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from agenda.models import Bloque
from personas.models import Area, Rol, Usuario
from solicitudes.models import Solicitud
from utiles_pruebas import (
    avisos, bloque, celdas, cerrar, cliente, crear_area, crear_usuario, dom, eliminar, encabezados,
    elegir_area, fecha_base, ficha, filas_de_tabla, horarios_ofrecidos, post_datos, post_horario,
    jornada_semanal, post_confirmacion, seleccionable, solicitud_directa, titulo, url, calendario,
)

pytestmark = [pytest.mark.django_db, pytest.mark.us05]

TITULO_PASO_1 = "Paso 1: Selecciona fecha y horario"
SIN_AREA = "No puedes solicitar todavía"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def _admin(correo="admin@uach.cl", **extra):
    return crear_usuario(correo, roles=[Rol.ADMINISTRADOR], nombre="Ana", apellido="Admin", **extra)


def _fila_area(raiz, nombre):
    """La fila del listado de áreas cuyo nombre coincide, con cada celda bajo su encabezado."""
    tabla = raiz.primero("section", clase="areas").primero("table")
    fila = next((f for f in filas_de_tabla(tabla) if f and f[0] == nombre), None)
    return dict(zip(encabezados(tabla), fila)) if fila else None


def _post_area(client, accion, area=None, **datos):
    """Envía una acción del panel de áreas. Al crear y al editar va la prioridad
    3, la que trae puesta el formulario, salvo que el caso dé otra."""
    envio = {"accion": accion, **datos}
    if accion in ("crear", "editar"):
        envio.setdefault("prioridad", 3)
    if area is not None:
        envio["area"] = area if isinstance(area, (int, str)) else area.pk
    return client.post(url("panel_areas"), envio, follow=True)


def _datos_cuenta(nombre, correo, roles, areas=(), apellido="Prueba"):
    return {"accion": "guardar", "first_name": nombre, "last_name": apellido, "email": correo,
            "roles": list(roles), "areas": [a.pk for a in areas]}


def _recorrer_asistente(client, fecha, bloques, area):
    """Recorre el asistente completo con `area` y devuelve la respuesta de cada paso, sin afirmar nada."""
    eleccion = elegir_area(client, area)
    client.get(url("solicitar"))
    return [eleccion, post_horario(client, fecha, bloques), post_datos(client), post_confirmacion(client)]


def _restringir(client, el_bloque, areas, fecha, **extra):
    """Envía al editor de la jornada el mismo horario del bloque con `areas` en «Solo para»."""
    return client.post(url("editar_bloque"), {
        "bloque": el_bloque.pk, "inicio": f"{el_bloque.inicio:%H:%M}", "termino": f"{el_bloque.termino:%H:%M}",
        "areas": [a.pk for a in areas], "desde": fecha.isoformat(), **extra,
    }, follow=True)


# ---------------------------------------------------------------------------
# AC1 — Edición y desactivación de áreas académicas
# ---------------------------------------------------------------------------

def test_ac1_001_creacion_de_un_area(fases):
    """[AC1-001] Creación de un área con nombre e identificador (Happy Path)."""
    with fases.setup():
        # Administrador (`admin@uach.cl`) con sesión iniciada en el cliente HTTP.
        admin = _admin()
        client = cliente(admin)

    area = None
    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/areas/` con `accion=crear`, nombre `"Instituto de Informática"`, prioridad `2` y una nota.
            respuesta = _post_area(client, "crear", nombre="Instituto de Informática", prioridad=2,
                                   nota="Graba en la tarde.")

        with fases.verificacion():
            # La respuesta final retorna `200 OK` con el aviso `"Creaste la unidad «Instituto de Informática»."`.
            assert respuesta.status_code == 200
            assert "Creaste la unidad «Instituto de Informática»." in avisos(dom(respuesta))
            # El área existe, está activa y conserva su prioridad y su nota.
            area = Area.objects.filter(nombre="Instituto de Informática").first()
            assert area is not None and area.activa
            assert area.prioridad == 2 and area.nota == "Graba en la tarde."
            # Tiene un identificador propio (clave primaria numérica).
            assert isinstance(area.pk, int) and area.pk > 0
            # El listado muestra la fila del área con estado `"Activa"`.
            fila = _fila_area(dom(respuesta), "Instituto de Informática")
            assert fila is not None and fila["Estado"] == "Activa"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el área y el administrador creados en base de datos.
            eliminar(usuarios=[admin], areas=[area])


def test_ac1_002_edicion_del_nombre_de_un_area(fases):
    """[AC1-002] Edición del nombre de un área existente."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Educacion Continua"` (nombre mal escrito).
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Educacion Continua")
        # Solicitante de esa área con una solicitud pendiente registrada, con sesión iniciada.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        solicitud = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        identificador = area.pk

    try:
        with fases.ejecucion():
            # Enviar `POST` con `accion=editar` y el nombre `"Educación Continua"` para esa área.
            respuesta = _post_area(client, "editar", area, nombre="Educación Continua", nota="")
            # Realizar `GET` a `/solicitar/mis-solicitudes/` como el solicitante.
            historial = cliente_solicitante.get(url("mis_solicitudes")).content.decode("utf-8")

        with fases.verificacion():
            # Se muestra el aviso `"Guardaste «Educación Continua»."`.
            assert "Guardaste «Educación Continua»." in avisos(dom(respuesta))
            # El área conserva su identificador y ahora se llama `"Educación Continua"`.
            area.refresh_from_db()
            assert area.pk == identificador and area.nombre == "Educación Continua"
            # La solicitud sigue ligada a la misma área.
            solicitud.refresh_from_db()
            assert solicitud.area_id == identificador
            # El historial del solicitante muestra el nombre nuevo y no el anterior.
            assert "Educación Continua" in historial and "Educacion Continua" not in historial
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar la solicitud, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


def test_ac1_003_nombre_vacio_o_duplicado(fases):
    """[AC1-003] Nombre vacío o duplicado."""
    with fases.setup():
        # Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Rectoría"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")
        otra = crear_area("Rectoría")
        areas_antes = Area.objects.count()

    try:
        with fases.ejecucion():
            # Enviar `accion=crear` con nombre vacío, con solo espacios y con `"DECANATURA"`.
            vacio = _post_area(client, "crear", nombre="", nota="")
            espacios = _post_area(client, "crear", nombre="   ", nota="")
            duplicado = _post_area(client, "crear", nombre="DECANATURA", nota="")
            # Enviar `accion=editar` de `"Rectoría"` con el nombre `"decanatura"`.
            renombrar = _post_area(client, "editar", otra, nombre="decanatura", nota="")

        with fases.verificacion():
            # El nombre vacío y el de solo espacios avisan `"Escribe el nombre de la unidad. No se guardó nada."`.
            assert "Escribe el nombre de la unidad. No se guardó nada." in avisos(dom(vacio))
            assert "Escribe el nombre de la unidad. No se guardó nada." in avisos(dom(espacios))
            # El duplicado avisa `"Ya existe una unidad con ese nombre. No se guardó nada."`, al crear y al editar.
            assert "Ya existe una unidad con ese nombre. No se guardó nada." in avisos(dom(duplicado))
            assert "Ya existe una unidad con ese nombre. No se guardó nada." in avisos(dom(renombrar))
            # No se creó ninguna área y la editada conserva su nombre.
            assert Area.objects.count() == areas_antes
            otra.refresh_from_db()
            assert otra.nombre == "Rectoría"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[area, otra])


def test_ac1_004_desactivacion_y_reactivacion(fases):
    """[AC1-004] Desactivación y reactivación de un área."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura")

    try:
        with fases.ejecucion():
            # Enviar `accion=desactivar` para el área y leer su estado y su fila del listado.
            desactivar = _post_area(client, "desactivar", area)
            area.refresh_from_db()
            activa_tras_desactivar = area.activa
            fila_inactiva = _fila_area(dom(desactivar), "Decanatura")
            # Enviar `accion=reactivar` para el área y leer su estado.
            reactivar = _post_area(client, "reactivar", area)

        with fases.verificacion():
            # Desactivar avisa `"Desactivaste «Decanatura». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."`.
            assert ("Desactivaste «Decanatura». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."
                    in avisos(dom(desactivar)))
            # El área sigue existiendo, inactiva, y el listado la muestra con estado `"Inactiva"`.
            assert activa_tras_desactivar is False
            assert fila_inactiva is not None and fila_inactiva["Estado"] == "Inactiva"
            # Reactivar avisa `"Reactivaste «Decanatura». Vuelve a ofrecerse al pedir."` y el área queda activa.
            assert "Reactivaste «Decanatura». Vuelve a ofrecerse al pedir." in avisos(dom(reactivar))
            area.refresh_from_db()
            assert area.activa is True
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador y el área de prueba.
            eliminar(usuarios=[admin], areas=[area])


@pytest.mark.vigilar_en_produccion
def test_ac1_005_accion_repetida_o_desconocida(fases):
    """[AC1-005] Acción repetida, desconocida o sobre un área inexistente."""
    from personas.models import CambioArea

    with fases.setup():
        # Administrador con sesión iniciada, área inactiva `"Decanatura"` y área activa `"Rectoría"`.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Decanatura", activa=False)
        rectoria = crear_area("Rectoría")
        cambios_antes = CambioArea.objects.filter(area__in=[area, rectoria]).count()

    try:
        with fases.ejecucion():
            # Enviar `accion=desactivar` sobre el área ya inactiva y `accion=reactivar` sobre el área ya activa.
            repetida = _post_area(client, "desactivar", area)
            reactivada = _post_area(client, "reactivar", rectoria)
            # Enviar `accion=borrar` (acción desconocida), y `accion=desactivar` sobre un identificador inexistente y sobre uno no numérico (`abc`).
            desconocida = client.post(url("panel_areas"), {"accion": "borrar", "area": area.pk})
            inexistente = client.post(url("panel_areas"), {"accion": "desactivar", "area": 999999})
            client.raise_request_exception = False
            no_numerico = client.post(url("panel_areas"), {"accion": "desactivar", "area": "abc"})
            client.raise_request_exception = True

        with fases.verificacion():
            # Las acciones repetidas avisan `"«Decanatura» ya estaba inactiva."` y `"«Rectoría» ya estaba activa."`, y no agregan registros de cambio.
            assert "«Decanatura» ya estaba inactiva." in avisos(dom(repetida))
            assert "«Rectoría» ya estaba activa." in avisos(dom(reactivada))
            assert CambioArea.objects.filter(area__in=[area, rectoria]).count() == cambios_antes
            # La acción desconocida retorna `400 Bad Request`.
            assert desconocida.status_code == 400
            # El identificador inexistente retorna `404 Not Found`, y el no numérico se rechaza sin error del servidor (`400` o `404`).
            assert inexistente.status_code == 404
            assert no_numerico.status_code in (400, 404), f"El identificador no numérico respondió {no_numerico.status_code}"
            # Las áreas siguen existiendo, con su estado.
            area.refresh_from_db()
            rectoria.refresh_from_db()
            assert area.activa is False and rectoria.activa is True
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas de prueba.
            eliminar(usuarios=[admin], areas=[area, rectoria])


def test_ac1_006_gestion_restringida_al_administrador(fases):
    """[AC1-006] Gestión de áreas restringida al administrador."""
    with fases.setup():
        # Área activa `"Decanatura"`, área inactiva `"Rectoría"`, un cliente sin sesión y, con sesión iniciada, un solicitante, un validador y una cuenta de soporte (`is_staff` sin roles).
        area = crear_area("Decanatura")
        rectoria = crear_area("Rectoría", activa=False)
        anonimo = cliente()
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        soporte = crear_usuario("soporte@uach.cl", roles=[], is_staff=True)
        clientes = {"anónimo": anonimo, "solicitante": cliente(solicitante), "validador": cliente(validador),
                    "soporte": cliente(soporte)}

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/areas/` con cada cliente.
            listados = {k: c.get(url("panel_areas")) for k, c in clientes.items()}
            # Enviar `accion=crear`, `accion=editar` y `accion=desactivar` sobre `"Decanatura"`, y `accion=reactivar` sobre `"Rectoría"`, con cada cliente.
            creaciones = {k: c.post(url("panel_areas"), {"accion": "crear", "nombre": f"Intrusa {k}"})
                          for k, c in clientes.items()}
            ediciones = {k: c.post(url("panel_areas"), {"accion": "editar", "area": area.pk, "nombre": f"Intrusa {k}"})
                         for k, c in clientes.items()}
            bajas = {k: c.post(url("panel_areas"), {"accion": "desactivar", "area": area.pk})
                     for k, c in clientes.items()}
            altas = {k: c.post(url("panel_areas"), {"accion": "reactivar", "area": rectoria.pk})
                     for k, c in clientes.items()}

        with fases.verificacion():
            for nombre in clientes:
                # Cada `GET` y cada `POST` redirige con `302` al ingreso de administración `/configuracion/entrar/`.
                for respuesta in (listados[nombre], creaciones[nombre], ediciones[nombre], bajas[nombre], altas[nombre]):
                    assert respuesta.status_code == 302, nombre
                    assert respuesta["Location"].startswith("/configuracion/entrar/"), nombre
            # No se creó ninguna área, `"Decanatura"` conserva su nombre y sigue activa, y `"Rectoría"` sigue inactiva.
            assert not Area.objects.filter(nombre__startswith="Intrusa").exists()
            area.refresh_from_db()
            rectoria.refresh_from_db()
            assert area.nombre == "Decanatura" and area.activa is True
            assert rectoria.activa is False
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(*clientes.values())
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[solicitante, validador, soporte], areas=[area, rectoria])


# ---------------------------------------------------------------------------
# AC2 — Pertenencia de un usuario a varias áreas
# ---------------------------------------------------------------------------

def test_ac2_001_asociacion_a_varias_areas(fases):
    """[AC2-001] Asociación de un usuario a varias áreas (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")

    docente = None
    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/usuarios/nueva/` con el rol Solicitante y ambas áreas.
            respuesta = client.post(url("panel_usuario_nuevo"), _datos_cuenta(
                "Rosa", "docente@uach.cl", [Rol.SOLICITANTE], [decanatura, continua]), follow=True)

        with fases.verificacion():
            # La cuenta se crea y queda con las dos áreas.
            assert respuesta.status_code == 200
            docente = Usuario.objects.filter(email="docente@uach.cl").first()
            assert docente is not None
            assert set(docente.areas.values_list("nombre", flat=True)) == {"Decanatura", "Educación Continua"}
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, docente], areas=[decanatura, continua])


def test_ac2_002_areas_disponibles_al_solicitar(fases):
    """[AC2-002] Áreas del usuario disponibles al solicitar."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante con ambas áreas y sesión iniciada.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, continua])
        client = cliente(docente)
        fecha = fecha_base()
        temprano, siguiente = bloque(fecha, "08:10"), bloque(fecha, "09:40")

    try:
        with fases.ejecucion():
            # Enviar una solicitud completa del bloque de las 08:10 eligiendo `"Decanatura"`.
            primera = _recorrer_asistente(client, fecha, [temprano], decanatura)
            # Enviar otra solicitud del bloque de las 09:40 eligiendo `"Educación Continua"`.
            client.get(url("solicitar", cambiar_area=1))
            segunda = _recorrer_asistente(client, fecha, [siguiente], continua)

        with fases.verificacion():
            # Cada paso de los dos recorridos avanza con `302`, y ambos envíos terminan en la confirmación de la solicitud.
            for paso, respuesta in enumerate(primera + segunda):
                assert respuesta.status_code == 302, f"El paso {paso % 4} del recorrido {paso // 4 + 1} no avanzó"
            # Quedan dos solicitudes, cada una ligada al área elegida.
            registradas = list(Solicitud.objects.filter(solicitante=docente).order_by("id"))
            assert [s.area.nombre for s in registradas] == ["Decanatura", "Educación Continua"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar las solicitudes, el usuario y las áreas de prueba.
            eliminar(usuarios=[docente], areas=[decanatura, continua])


def test_ac2_003_retiro_de_una_de_sus_areas(fases):
    """[AC2-003] Retiro de una de sus áreas."""
    with fases.setup():
        # Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante con ambas áreas, sesión iniciada y una solicitud pendiente con `"Educación Continua"`.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, continua], nombre="Rosa", apellido="Docente")
        cliente_docente = cliente(docente)
        fecha = fecha_base()
        solicitud = solicitud_directa(docente, continua, fecha, [bloque(fecha, "08:10")])
        libre = bloque(fecha, "09:40")
        # Segundo solicitante con ambas áreas y `"Rectoría"`, sesión iniciada, que ya eligió `"Educación Continua"` en el asistente y envió el paso 1.
        rectoria = crear_area("Rectoría")
        otra = crear_usuario("otra@uach.cl", areas=[decanatura, continua, rectoria], nombre="Olga", apellido="Docente")
        cliente_otra = cliente(otra)
        elegir_area(cliente_otra, continua)
        cliente_otra.get(url("solicitar"))
        post_horario(cliente_otra, fecha, [libre])

    try:
        with fases.ejecucion():
            # Enviar `POST` a `/configuracion/usuarios/<id>/` dejando solo `"Decanatura"`.
            client.post(url("panel_usuario", docente.pk), _datos_cuenta(
                "Rosa", "docente@uach.cl", [Rol.SOLICITANTE], [decanatura], apellido="Docente"))
            # Como el solicitante, realizar `GET` a `/solicitar/`, avanzar el paso 1 y parsear el paso 2.
            cliente_docente.get(url("solicitar"))
            post_horario(cliente_docente, fecha, [libre])
            paso2 = dom(cliente_docente.get(url("solicitar", paso=2)))
            # Quitar `"Educación Continua"` también al segundo solicitante, que envía el paso 2.
            client.post(url("panel_usuario", otra.pk), _datos_cuenta(
                "Olga", "otra@uach.cl", [Rol.SOLICITANTE], [decanatura, rectoria], apellido="Docente"))
            paso2_otra = post_datos(cliente_otra)

        with fases.verificacion():
            # El usuario queda solo con `"Decanatura"`.
            assert list(docente.areas.values_list("nombre", flat=True)) == ["Decanatura"]
            # El asistente fija `"Decanatura"` como área de la solicitud nueva.
            assert ficha(paso2).get("Unidad académica") == "Decanatura"
            # La solicitud ya enviada conserva `"Educación Continua"`.
            solicitud.refresh_from_db()
            assert solicitud.area_id == continua.pk
            # El paso 2 del segundo solicitante redirige con `302` a `/solicitar/area/?cambiar=1` y no se registra ninguna solicitud suya.
            assert paso2_otra.status_code == 302
            assert paso2_otra["Location"] == "/solicitar/area/?cambiar=1"
            assert not Solicitud.objects.filter(solicitante=otra).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, cliente_docente, cliente_otra)
            # Eliminar la solicitud, los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, docente, otra], areas=[decanatura, continua, rectoria])


def test_ac2_004_solicitante_sin_area_activa(fases):
    """[AC2-004] Solicitante sin ninguna área activa."""
    with fases.setup():
        # Administrador con sesión iniciada y área inactiva `"Decanatura"`.
        admin = _admin()
        client = cliente(admin)
        inactiva = crear_area("Decanatura", activa=False)
        # Solicitante existente `rosa@uach.cl` cuya única área, `"Rectoría"`, se desactivó.
        rectoria = crear_area("Rectoría")
        rosa = crear_usuario("rosa@uach.cl", areas=[rectoria], nombre="Rosa", apellido="Prueba")
        Area.objects.filter(pk=rectoria.pk).update(activa=False)

    try:
        with fases.ejecucion():
            # Enviar la creación de un solicitante sin áreas.
            sin_areas = client.post(url("panel_usuario_nuevo"), _datos_cuenta(
                "Rosa", "sinarea@uach.cl", [Rol.SOLICITANTE]))
            # Enviar la creación de un solicitante solo con el área inactiva.
            con_inactiva = client.post(url("panel_usuario_nuevo"), _datos_cuenta(
                "Rosa", "inactiva@uach.cl", [Rol.SOLICITANTE], [inactiva]))
            # Guardar la cuenta de `rosa@uach.cl` con el nombre `"Rosa María"` y su área inactiva.
            existente = client.post(url("panel_usuario", rosa.pk), _datos_cuenta(
                "Rosa María", "rosa@uach.cl", [Rol.SOLICITANTE], [rectoria]))

        with fases.verificacion():
            # Sin áreas, la página retorna `200 OK` con `"Un solicitante necesita al menos una unidad activa para pedir la sala."`.
            assert sin_areas.status_code == 200
            assert "Un solicitante necesita al menos una unidad activa para pedir la sala." in sin_areas.content.decode()
            # Con el área inactiva, la página retorna `200 OK` sin crear la cuenta.
            assert con_inactiva.status_code == 200
            # No se creó ninguna de las dos cuentas.
            assert not Usuario.objects.filter(email__in=["sinarea@uach.cl", "inactiva@uach.cl"]).exists()
            # Con la cuenta existente, la página retorna `200 OK` con el mismo mensaje y la cuenta no cambia.
            assert existente.status_code == 200
            assert "Un solicitante necesita al menos una unidad activa para pedir la sala." in existente.content.decode()
            rosa.refresh_from_db()
            assert rosa.first_name == "Rosa" and list(rosa.areas.values_list("pk", flat=True)) == [rectoria.pk]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, rosa], areas=[inactiva, rectoria])


def test_ac2_005_conteo_de_personas_por_area(fases):
    """[AC2-005] Conteo de personas por área."""
    with fases.setup():
        # Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Un solicitante con ambas áreas y otro solo con `"Decanatura"`.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, continua])
        otro = crear_usuario("otro@uach.cl", areas=[decanatura])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/areas/` y leer la columna `"Personas"` de cada área.
            raiz = dom(client.get(url("panel_areas")))
            fila_decanatura = _fila_area(raiz, "Decanatura")
            fila_continua = _fila_area(raiz, "Educación Continua")

        with fases.verificacion():
            # `"Decanatura"` cuenta `2` personas y `"Educación Continua"` cuenta `1`.
            assert fila_decanatura["Personas"] == "2"
            assert fila_continua["Personas"] == "1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[admin, docente, otro], areas=[decanatura, continua])


# ---------------------------------------------------------------------------
# AC3 — Desactivación sin pérdida de historial
# ---------------------------------------------------------------------------

def test_ac3_001_area_desactivada_fuera_del_formulario(fases):
    """[AC3-001] Área desactivada fuera del formulario de solicitud."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Rectoría"` e inactiva `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        rectoria = crear_area("Rectoría")
        continua = crear_area("Educación Continua", activa=False)
        # Solicitante con las tres áreas y otro solo con `"Educación Continua"`, ambos con sesión iniciada.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, rectoria, continua])
        solo_inactiva = crear_usuario("inactiva@uach.cl", areas=[continua])
        cliente_docente, cliente_inactiva = cliente(docente), cliente(solo_inactiva)
        # Parámetros del sistema ya creados, con sus valores por defecto.
        from configuracion.models import Parametros
        Parametros.cargar()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/` con el primero y leer las opciones del selector.
            selector = dom(cliente_docente.get(url("solicitar_area"))).primero("select", name="area")
            opciones = [o.texto for o in selector.buscar("option") if o.attrs.get("value")]
            # Realizar `GET` a `/solicitar/` con el segundo.
            pagina = dom(cliente_inactiva.get(url("solicitar")))

        with fases.verificacion():
            # El selector ofrece exactamente `"Decanatura"` y `"Rectoría"`.
            assert sorted(opciones) == ["Decanatura", "Rectoría"]
            # Quien solo tiene el área inactiva ve el título `"No puedes solicitar todavía"`.
            assert titulo(pagina) == SIN_AREA
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_docente, cliente_inactiva)
            # Eliminar los usuarios y las áreas de prueba.
            eliminar(usuarios=[docente, solo_inactiva], areas=[decanatura, rectoria, continua])


def test_ac3_002_envio_con_un_area_desactivada(fases):
    """[AC3-002] Envío con un área desactivada."""
    with fases.setup():
        # Áreas activas `"Decanatura"`, `"Rectoría"` e `"Instituto de Informática"`, e inactiva `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        rectoria = crear_area("Rectoría")
        informatica = crear_area("Instituto de Informática")
        continua = crear_area("Educación Continua", activa=False)
        # Solicitante con las cuatro áreas y sesión iniciada.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, rectoria, informatica, continua])
        client = cliente(docente)
        fecha = fecha_base()

    try:
        with fases.ejecucion():
            # Enviar el selector de área con el identificador de `"Educación Continua"` (manipulado).
            manipulado = elegir_area(client, continua)
            # Elegir `"Rectoría"`, enviar el paso 1 y desactivar `"Rectoría"` antes del paso 2.
            elegir_area(client, rectoria)
            post_horario(client, fecha, [bloque(fecha, "08:10")])
            Area.objects.filter(pk=rectoria.pk).update(activa=False)
            # Enviar el paso 2.
            paso2 = post_datos(client)

        with fases.verificacion():
            # El área manipulada retorna `200 OK` con el selector y sin avanzar.
            assert manipulado.status_code == 200
            # Con el área desactivada a mitad del asistente, el paso 2 redirige con `302` a `/solicitar/area/?cambiar=1`.
            assert paso2.status_code == 302
            assert paso2["Location"] == "/solicitar/area/?cambiar=1"
            # No se registró ninguna solicitud.
            assert not Solicitud.objects.filter(solicitante=docente).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el usuario y las áreas de prueba.
            eliminar(usuarios=[docente], areas=[decanatura, rectoria, informatica, continua])


def test_ac3_003_conservacion_del_historial(fases):
    """[AC3-003] Conservación del historial de solicitudes del área."""
    with fases.setup():
        # Administrador y validador con sesión iniciada, y área activa `"Educación Continua"`.
        admin = _admin()
        cliente_admin = cliente(admin)
        validador = crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR], nombre="Vera")
        cliente_validador = cliente(validador)
        area = crear_area("Educación Continua")
        # Solicitante del área con sesión iniciada, una solicitud pendiente y otra aceptada.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)
        fecha = fecha_base()
        pendiente = solicitud_directa(solicitante, area, fecha, [bloque(fecha, "08:10")])
        aceptada = solicitud_directa(solicitante, area, fecha + timedelta(days=1), [bloque(fecha + timedelta(days=1), "08:10")],
                                     estado=Solicitud.EstadoValidacion.ACEPTADA)

    try:
        with fases.ejecucion():
            # Desactivar `"Educación Continua"` desde el panel de áreas.
            desactivar = _post_area(cliente_admin, "desactivar", area)
            # Aprobar la solicitud pendiente como validador.
            aprobar = cliente_validador.post(url("resolver_solicitud"), {"accion": "aprobar", "solicitud": pendiente.pk})
            # Leer el historial del solicitante y el historial de validación.
            historial = cliente_solicitante.get(url("mis_solicitudes")).content.decode("utf-8")
            validacion = cliente_validador.get(url("historial_validacion")).content.decode("utf-8")

        with fases.verificacion():
            # El área queda inactiva, con el aviso `"Desactivaste «Educación Continua». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."`, y ambas solicitudes la conservan.
            assert ("Desactivaste «Educación Continua». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."
                    in avisos(dom(desactivar)))
            area.refresh_from_db()
            assert area.activa is False
            pendiente.refresh_from_db()
            aceptada.refresh_from_db()
            assert pendiente.area_id == area.pk and aceptada.area_id == area.pk
            # La pendiente se pudo aprobar (`200 OK`) y quedó aceptada.
            assert aprobar.status_code == 200
            assert pendiente.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA
            # El historial del solicitante y el historial de validación muestran `"Educación Continua"`.
            assert "Educación Continua" in historial
            assert "Educación Continua" in validacion
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(cliente_admin, cliente_validador, cliente_solicitante)
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            eliminar(usuarios=[admin, validador, solicitante], areas=[area])


def test_ac3_004_imposibilidad_de_borrar_un_area(fases):
    """[AC3-004] Imposibilidad de borrar un área."""
    with fases.setup():
        # Superusuario de soporte con sesión iniciada y área activa `"Decanatura"`.
        soporte = _admin("soporte@uach.cl", is_staff=True, is_superuser=True)
        client = cliente(soporte)
        area = crear_area("Decanatura")

    try:
        with fases.ejecucion():
            # Realizar `GET` y `POST` a `/admin/personas/area/<id>/delete/`.
            ver_borrado = client.get(f"/admin/personas/area/{area.pk}/delete/")
            borrar = client.post(f"/admin/personas/area/{area.pk}/delete/", {"post": "yes"})
            # Enviar `accion=eliminar` al panel de áreas.
            desde_panel = client.post(url("panel_areas"), {"accion": "eliminar", "area": area.pk})

        with fases.verificacion():
            # La administración de Django responde `403 Forbidden` al borrado.
            assert ver_borrado.status_code == 403
            assert borrar.status_code == 403
            # El panel responde `400 Bad Request`.
            assert desde_panel.status_code == 400
            # El área sigue existiendo.
            assert Area.objects.filter(pk=area.pk).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el superusuario y el área de prueba.
            eliminar(usuarios=[soporte], areas=[area])


def test_ac3_005_area_desactivada_en_la_cuenta(fases):
    """[AC3-005] Área desactivada en la cuenta de sus usuarios."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Educación Continua"`.
        admin = _admin()
        cliente_admin = cliente(admin)
        area = crear_area("Educación Continua")
        # Solicitante solo de esa área, con sesión iniciada.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[area])
        cliente_solicitante = cliente(solicitante)

    try:
        with fases.ejecucion():
            # Desactivar el área y leer las casillas de área del formulario de cuenta nueva.
            _post_area(cliente_admin, "desactivar", area)
            casillas = dom(cliente_admin.get(url("panel_usuario_nuevo"))).buscar("input", name="areas")
            conserva = list(solicitante.areas.values_list("pk", flat=True))
            # Reactivar el área y realizar `GET` a `/solicitar/` como el solicitante.
            _post_area(cliente_admin, "reactivar", area)
            pagina = dom(cliente_solicitante.get(url("solicitar")))

        with fases.verificacion():
            # El solicitante conserva el área mientras está desactivada.
            assert conserva == [area.pk]
            # El formulario de cuenta nueva no ofrece el área desactivada.
            assert str(area.pk) not in [c.attrs.get("value") for c in casillas]
            # Tras reactivarla, el asistente abre con el título `"Paso 1: Selecciona fecha y horario"`.
            assert titulo(pagina) == TITULO_PASO_1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_admin, cliente_solicitante)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area])


# ---------------------------------------------------------------------------
# AC5 — Áreas iniciales como datos cargados
# ---------------------------------------------------------------------------

def test_ac5_001_areas_como_registros_editables(fases):
    """[AC5-001] Áreas almacenadas como registros editables."""
    with fases.setup():
        # Administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        # Solicitante `solicitante@uach.cl` cuya única área, `"Rectoría"`, está inactiva, con sesión iniciada.
        rectoria = crear_area("Rectoría", activa=False)
        solicitante = crear_usuario("solicitante@uach.cl", areas=[rectoria], nombre="Sol", apellido="Prueba")
        cliente_solicitante = cliente(solicitante)

    area = None
    try:
        with fases.ejecucion():
            # Crear el área `"Instituto de Informática"` desde el panel de áreas.
            _post_area(client, "crear", nombre="Instituto de Informática", nota="")
            area = Area.objects.get(nombre="Instituto de Informática")
            # Leer las casillas del formulario de cuenta nueva y el filtro de áreas de `/configuracion/usuarios/`.
            casillas = [c.attrs.get("value") for c in dom(client.get(url("panel_usuario_nuevo"))).buscar("input", name="areas")]
            filtro = dom(client.get(url("panel_usuarios"))).primero("select", name="area")
            # Asociar el solicitante al área nueva desde `/configuracion/usuarios/<id>/` y realizar `GET` a `/solicitar/` con su sesión.
            client.post(url("panel_usuario", solicitante.pk), _datos_cuenta(
                "Sol", "solicitante@uach.cl", [Rol.SOLICITANTE], [area]))
            pagina = dom(cliente_solicitante.get(url("solicitar")))

        with fases.verificacion():
            # El formulario de cuentas ofrece el área nueva.
            assert str(area.pk) in casillas
            # El filtro de usuarios la ofrece por su identificador.
            assert str(area.pk) in [o.attrs.get("value") for o in filtro.buscar("option")]
            # El solicitante de esa área llega al paso 1 del asistente.
            assert titulo(pagina) == TITULO_PASO_1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de los clientes HTTP.
            cerrar(client, cliente_solicitante)
            # Eliminar los usuarios y el área de prueba.
            eliminar(usuarios=[admin, solicitante], areas=[area, rectoria])


def test_ac5_002_instalacion_sin_areas_fijas(fases):
    """[AC5-002] Instalación nueva sin áreas fijas en el código."""
    with fases.setup():
        # Base de datos recién migrada y administrador con sesión iniciada.
        admin = _admin()
        client = cliente(admin)
        existentes = Area.objects.count()

    creadas = []
    try:
        with fases.ejecucion():
            # Realizar `GET` a `/configuracion/areas/`.
            vacio = dom(client.get(url("panel_areas"))).primero("p", clase="vacio")
            # Crear `"Decanatura"` y `"Educación Continua Online"` desde el panel.
            for nombre in ("Decanatura", "Educación Continua Online"):
                _post_area(client, "crear", nombre=nombre, nota="")

        with fases.verificacion():
            # La instalación no trae áreas y el panel lo dice con `"Todavía no hay unidades. Sin una unidad activa, nadie puede solicitar la sala."`.
            assert existentes == 0
            assert vacio is not None
            assert vacio.texto == "Todavía no hay unidades. Sin una unidad activa, nadie puede solicitar la sala."
            # El nombre del área no tiene opciones fijas en el modelo.
            assert not Area._meta.get_field("nombre").choices
            # Las áreas creadas son exactamente las registradas por el administrador.
            creadas = list(Area.objects.order_by("nombre"))
            assert [a.nombre for a in creadas] == ["Decanatura", "Educación Continua Online"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador y las áreas creadas.
            eliminar(usuarios=[admin], areas=creadas)


def test_ac5_003_validacion_contra_los_datos_cargados(fases):
    """[AC5-003] Validación de áreas contra los datos cargados."""
    with fases.setup():
        # Administrador con sesión iniciada y área activa `"Educación Continua"` recién creada.
        admin = _admin()
        client = cliente(admin)
        area = crear_area("Educación Continua")
        # Planilla CSV con una fila para `"Educación Continua"` y otra para `"Área Fantasma"`.
        planilla = SimpleUploadedFile("cuentas.csv", (
            "correo,nombre,apellido,roles,areas\n"
            "uno@uach.cl,Uno,Prueba,solicitante,Educación Continua\n"
            "dos@uach.cl,Dos,Prueba,solicitante,Área Fantasma\n"
        ).encode("utf-8"), content_type="text/csv")

    try:
        with fases.ejecucion():
            # Enviar la planilla a `/configuracion/usuarios/cargar/` con `accion=revisar`.
            respuesta = client.post(url("panel_usuarios_cargar"), {"accion": "revisar", "planilla": planilla})
            filas = filas_de_tabla(dom(respuesta).primero("section", aria_labelledby="vista-previa").primero("table"))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con la vista previa.
            assert respuesta.status_code == 200
            # La fila de `"Educación Continua"` reconoce el área.
            assert any("uno@uach.cl" in " ".join(f) and "Educación Continua" in f for f in filas)
            # La fila de `"Área Fantasma"` marca el error `"No existe la unidad «Área Fantasma»."`.
            assert any("dos@uach.cl" in " ".join(f) and "No existe la unidad «Área Fantasma»." in " ".join(f) for f in filas)
            # No se creó ninguna cuenta.
            assert not Usuario.objects.filter(email__in=["uno@uach.cl", "dos@uach.cl"]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Eliminar el administrador y el área de prueba.
            eliminar(usuarios=[admin], areas=[area])


# ---------------------------------------------------------------------------
# AC6 — Bloques de la jornada reservados para algunas áreas
# ---------------------------------------------------------------------------

def test_ac6_001_restriccion_de_un_bloque(fases):
    """[AC6-001] Restricción de un bloque a una o más áreas (Happy Path)."""
    with fases.setup():
        # Administrador con sesión iniciada, áreas activas `"Decanatura"` y `"Educación Continua"` e inactiva `"Rectoría"`.
        admin = _admin()
        client = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        rectoria = crear_area("Rectoría", activa=False)
        # Bloque de la jornada de las 08:10 del día de la primera fecha pedible.
        fecha = fecha_base()
        el_bloque = bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Enviar el mismo horario del bloque con `"Decanatura"` y `"Educación Continua"` en «Solo para».
            respuesta = _restringir(client, el_bloque, [decanatura, continua], fecha)
            exclusivas = set(el_bloque.areas.values_list("nombre", flat=True))
            # Enviar el mismo bloque solo con `"Rectoría"` (inactiva).
            con_inactiva = _restringir(client, el_bloque, [rectoria], fecha)
            # Realizar `GET` a la jornada semanal de esa fecha.
            jornada = client.get(url("panel_bloques", vista="semana", desde=fecha.isoformat())).content.decode()

        with fases.verificacion():
            # Se muestra el aviso `"Ahora el bloque de los lunes de 08:10 a 09:40 es solo para Decanatura y Educación Continua."`.
            assert ("Ahora el bloque de los lunes de 08:10 a 09:40 es solo para Decanatura y Educación Continua."
                    in avisos(dom(respuesta)))
            # El bloque queda restringido exactamente a esas dos áreas.
            assert exclusivas == {"Decanatura", "Educación Continua"}
            # El área inactiva no se acepta y la restricción no cambia.
            assert avisos(dom(con_inactiva))
            assert set(el_bloque.areas.values_list("nombre", flat=True)) == {"Decanatura", "Educación Continua"}
            # La jornada muestra el bloque con `"Solo Decanatura y Educación Continua"`.
            assert "Solo Decanatura y Educación Continua" in jornada
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar la restricción del bloque y eliminar el administrador y las áreas de prueba.
            el_bloque.areas.clear()
            eliminar(usuarios=[admin], areas=[decanatura, continua, rectoria])


def test_ac6_002_bloque_exclusivo_oculto(fases):
    """[AC6-002] Bloque exclusivo oculto para otras áreas."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[continua])
        client = cliente(solicitante)
        client.get(url("solicitar"))
        # El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
        fecha = fecha_base()
        exclusivo = bloque(fecha, "08:10")
        exclusivo.areas.set([decanatura])
        # Todos los bloques del martes siguiente quedan solo para `"Decanatura"`.
        martes = fecha + timedelta(days=1)
        for otro in Bloque.objects.filter(activo=True, **jornada_semanal(Bloque), dia=martes.weekday()):
            otro.areas.set([decanatura])

    try:
        with fases.ejecucion():
            # Consultar los bloques que el asistente ofrece esa fecha.
            ofrecidos = horarios_ofrecidos(client, fecha)
            # Leer en el calendario la celda de la primera fecha pedible y la del martes siguiente.
            celda = celdas(calendario(client, fecha)).get(fecha.isoformat())
            celda_martes = celdas(calendario(client, martes)).get(martes.isoformat())

        with fases.verificacion():
            # El bloque de `"08:10 - 09:40"` no se ofrece y el de `"09:40 - 11:10"` sí.
            assert "08:10 - 09:40" not in ofrecidos
            assert "09:40 - 11:10" in ofrecidos
            # La primera fecha pedible, que conserva otros bloques libres, sigue seleccionable.
            assert celda is not None and seleccionable(celda)
            # El martes, con todos sus bloques exclusivos de otra área, no es seleccionable.
            assert celda_martes is not None and not seleccionable(celda_martes)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar las restricciones y eliminar el usuario y las áreas de prueba.
            for otro in Bloque.objects.filter(**jornada_semanal(Bloque), dia__in=[fecha.weekday(), martes.weekday()]):
                otro.areas.clear()
            eliminar(usuarios=[solicitante], areas=[decanatura, continua])


def test_ac6_003_rechazo_en_servidor(fases):
    """[AC6-003] Rechazo en servidor de un bloque exclusivo ajeno."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[continua])
        client = cliente(solicitante)
        client.get(url("solicitar"))
        # El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
        fecha = fecha_base()
        exclusivo, libre = bloque(fecha, "08:10"), bloque(fecha, "09:40")
        exclusivo.areas.set([decanatura])

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con el bloque exclusivo (envío manipulado).
            manipulado = post_horario(client, fecha, [exclusivo])
            # Enviar el paso 1 con el bloque de las 09:40, dejarlo solo para `"Decanatura"` y realizar `GET` al paso 2.
            post_horario(client, fecha, [libre])
            libre.areas.set([decanatura])
            paso2 = client.get(url("solicitar", paso=2), follow=True)

        with fases.verificacion():
            # El envío manipulado retorna `200 OK` en el paso 1, con `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.
            assert manipulado.status_code == 200
            assert titulo(dom(manipulado)) == TITULO_PASO_1
            assert ("Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
                    in manipulado.content.decode())
            # Al cambiar las áreas a mitad del asistente, vuelve al paso 1 con `"El bloque de las 09:40 es solo para Decanatura. Elige otro horario."`.
            assert titulo(dom(paso2)) == TITULO_PASO_1
            assert "El bloque de las 09:40 es solo para Decanatura. Elige otro horario." in avisos(dom(paso2))
            # No se registró ninguna solicitud.
            assert not Solicitud.objects.filter(solicitante=solicitante).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar las restricciones y eliminar el usuario y las áreas de prueba.
            exclusivo.areas.clear()
            libre.areas.clear()
            eliminar(usuarios=[solicitante], areas=[decanatura, continua])


def test_ac6_004_usuario_con_varias_areas(fases):
    """[AC6-004] Usuario con varias áreas."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante con ambas áreas y sesión iniciada.
        docente = crear_usuario("docente@uach.cl", areas=[decanatura, continua])
        client = cliente(docente)
        # El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
        fecha = fecha_base()
        exclusivo = bloque(fecha, "08:10")
        exclusivo.areas.set([decanatura])

    try:
        with fases.ejecucion():
            # Elegir `"Educación Continua"` y consultar los bloques ofrecidos esa fecha.
            elegir_area(client, continua)
            con_continua = horarios_ofrecidos(client, fecha)
            # Cambiar a `"Decanatura"` y consultar de nuevo.
            client.get(url("solicitar", cambiar_area=1))
            elegir_area(client, decanatura)
            con_decanatura = horarios_ofrecidos(client, fecha)

        with fases.verificacion():
            # Con `"Educación Continua"` no se ofrece `"08:10 - 09:40"`.
            assert "08:10 - 09:40" not in con_continua
            # Con `"Decanatura"` sí se ofrece.
            assert "08:10 - 09:40" in con_decanatura
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar la restricción y eliminar el usuario y las áreas de prueba.
            exclusivo.areas.clear()
            eliminar(usuarios=[docente], areas=[decanatura, continua])


def test_ac6_005_bloque_sin_areas_o_con_areas_inactivas(fases):
    """[AC6-005] Bloque sin áreas o con áreas desactivadas."""
    with fases.setup():
        # Áreas activas `"Decanatura"` y `"Educación Continua"`.
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[continua])
        client = cliente(solicitante)
        client.get(url("solicitar"))
        fecha = fecha_base()
        el_bloque = bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Consultar los bloques ofrecidos con el bloque de las 08:10 sin áreas.
            sin_areas = horarios_ofrecidos(client, fecha)
            # Dejar el bloque solo para `"Decanatura"`, desactivar `"Decanatura"` y consultar de nuevo.
            el_bloque.areas.set([decanatura])
            Area.objects.filter(pk=decanatura.pk).update(activa=False)
            con_inactiva = horarios_ofrecidos(client, fecha)

        with fases.verificacion():
            # Sin áreas, el bloque `"08:10 - 09:40"` se ofrece.
            assert "08:10 - 09:40" in sin_areas
            # Con su única área desactivada, el bloque vuelve a ofrecerse a cualquiera.
            assert "08:10 - 09:40" in con_inactiva
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar la restricción y eliminar el usuario y las áreas de prueba.
            el_bloque.areas.clear()
            eliminar(usuarios=[solicitante], areas=[decanatura, continua])


def test_ac6_006_restriccion_con_solicitudes_existentes(fases):
    """[AC6-006] Restricción de un bloque con solicitudes existentes."""
    with fases.setup():
        # Administrador con sesión iniciada, y áreas activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        client = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante de `"Educación Continua"` con una reserva aceptada a las 08:10 y una pendiente a las 09:40.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[continua])
        fecha = fecha_base()
        reservado, pedido = bloque(fecha, "08:10"), bloque(fecha, "09:40")
        aceptada = solicitud_directa(solicitante, continua, fecha, [reservado], estado=Solicitud.EstadoValidacion.ACEPTADA)
        pendiente = solicitud_directa(solicitante, continua, fecha, [pedido])

    try:
        with fases.ejecucion():
            # Dejar ambos bloques solo para `"Decanatura"` desde la jornada semanal.
            respuestas = [_restringir(client, reservado, [decanatura], fecha), _restringir(client, pedido, [decanatura], fecha)]

        with fases.verificacion():
            # Cada envío avisa `"Ahora el bloque de los lunes de <inicio> a <término> es solo para Decanatura."` y los dos bloques quedan solo para `"Decanatura"`.
            for el_bloque, respuesta in zip((reservado, pedido), respuestas):
                aviso = f"Ahora el bloque de los lunes de {el_bloque.inicio:%H:%M} a {el_bloque.termino:%H:%M} es solo para Decanatura."
                assert aviso in avisos(dom(respuesta))
                assert list(el_bloque.areas.values_list("nombre", flat=True)) == ["Decanatura"]
            # La reserva aceptada sigue aceptada con el mismo bloque y horario `08:10 - 09:40`.
            aceptada.refresh_from_db()
            pendiente.refresh_from_db()
            assert aceptada.estado_validacion == Solicitud.EstadoValidacion.ACEPTADA
            sb = aceptada.solicitudes_bloques.get()
            assert sb.bloque_id == reservado.pk
            assert (sb.bloque.inicio, sb.bloque.termino) == (time(8, 10), time(9, 40))
            # La solicitud pendiente sigue pendiente, a resolver por el validador.
            assert pendiente.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            cerrar(client)
            # Quitar las restricciones y eliminar las solicitudes, los usuarios y las áreas de prueba.
            reservado.areas.clear()
            pedido.areas.clear()
            eliminar(usuarios=[admin, solicitante], areas=[decanatura, continua])


def test_ac6_007_restriccion_en_todas_las_semanas(fases):
    """[AC6-007] Restricción vigente en todas las semanas."""
    from agenda.models import Bloqueo

    with fases.setup():
        # Administrador con sesión iniciada, y áreas activas `"Decanatura"` y `"Educación Continua"`.
        admin = _admin()
        cliente_admin = cliente(admin)
        decanatura = crear_area("Decanatura")
        continua = crear_area("Educación Continua")
        # Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
        solicitante = crear_usuario("solicitante@uach.cl", areas=[continua])
        client = cliente(solicitante)
        client.get(url("solicitar"))
        # El bloque de las 08:10 queda solo para `"Decanatura"`.
        fecha = fecha_base()
        exclusivo = bloque(fecha, "08:10")
        exclusivo.areas.set([decanatura])

    try:
        with fases.ejecucion():
            # Consultar los bloques ofrecidos en la primera fecha pedible y una semana después.
            semana_1 = horarios_ofrecidos(client, fecha)
            semana_2 = horarios_ofrecidos(client, fecha + timedelta(weeks=1))
            # Cambiar el horario del bloque a `08:00 - 09:30` solo en la semana de la primera fecha.
            cambio = cliente_admin.post(url("editar_bloque"), {
                "bloque": exclusivo.pk, "inicio": "08:00", "termino": "09:30",
                "alcance": "semana", "desde": fecha.isoformat(),
            }, follow=True)
            semana_movida = horarios_ofrecidos(client, fecha)

        with fases.verificacion():
            # El bloque exclusivo no se ofrece en ninguna de las dos semanas.
            assert "08:10 - 09:40" not in semana_1 and "08:10 - 09:40" not in semana_2
            # El cambio avisa `"Cambiaste el bloque del lunes <día> de <mes> de 08:10 a 09:40: ahora es de 08:00 a 09:30, solo esa semana."`.
            assert (f"Cambiaste el bloque del lunes {fecha.day} de {MESES[fecha.month - 1]} de 08:10 a 09:40: "
                    "ahora es de 08:00 a 09:30, solo esa semana.") in avisos(dom(cambio))
            # El bloque movido de esa semana conserva la restricción a `"Decanatura"`.
            movido = Bloque.objects.get(activo=True, fecha=fecha, inicio=time(8, 0))
            assert list(movido.areas.values_list("nombre", flat=True)) == ["Decanatura"]
            # Y tampoco se ofrece con su nuevo horario `"08:00 - 09:30"`.
            assert "08:00 - 09:30" not in semana_movida
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            cerrar(cliente_admin, client)
            # Quitar la restricción y eliminar el bloque movido, los usuarios y las áreas de prueba.
            exclusivo.areas.clear()
            Bloqueo.objects.filter(bloque=exclusivo, desde=fecha).delete()
            Bloque.objects.filter(fecha=fecha, inicio=time(8, 0)).delete()
            eliminar(usuarios=[admin, solicitante], areas=[decanatura, continua])
