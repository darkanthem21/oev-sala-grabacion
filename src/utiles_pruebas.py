"""Ayudas compartidas por las pruebas de aceptación (US-01 a US-05, US-07, US-08,
US-14 y US-15).

No es un archivo de pruebas: lo importan los `test_*.py`. Reúne la lectura del
HTML, la creación de datos de prueba y la limpieza, que antes cada archivo
copiaba (ver `solicitudes/tests/test_solicitud_reserva.py`).

Los modelos se importan dentro de cada función, no al cargar el módulo. La
herramienta QA ejecuta estas pruebas sobre commits antiguos de `main`: con los
imports arriba, un modelo que aún no existía hacía fallar la colección de todas
las historias que usan este archivo, aunque sus pruebas no lo necesitaran.
Además, el runner copia este archivo en cada commit (ruta fija): si una ayuda que
corre en Ejecución cambia, hay que regenerar los CSV de las historias que la usan.
"""
import json
from datetime import time
from html.parser import HTMLParser

from django.apps import apps
from django.contrib.auth.models import Group
from django.test import Client
from django.urls import reverse
from django.utils import timezone

CLAVE = "ClaveValida123"

# Elementos HTML sin etiqueta de cierre.
VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


# ---------------------------------------------------------------------------
# Lectura del HTML
# ---------------------------------------------------------------------------

class Nodo:
    """Un elemento del documento con sus atributos, hijos y texto."""

    def __init__(self, tag, attrs, padre=None):
        self.tag = tag
        self.attrs = {k: ("" if v is None else v) for k, v in attrs}
        self.padre = padre
        self.hijos = []

    @property
    def clases(self):
        return self.attrs.get("class", "").split()

    @property
    def texto(self):
        partes = []
        for hijo in self.hijos:
            partes.append(hijo if isinstance(hijo, str) else hijo.texto)
        return " ".join(" ".join(partes).split())

    def buscar(self, tag=None, clase=None, **attrs):
        """Descendientes con esa etiqueta, esa clase y esos atributos (`data_date` es `data-date`)."""
        esperados = {k.replace("_", "-"): v for k, v in attrs.items()}
        encontrados = []
        for hijo in self.hijos:
            if isinstance(hijo, str):
                continue
            if ((tag is None or hijo.tag == tag)
                    and (clase is None or clase in hijo.clases)
                    and all(hijo.attrs.get(k) == v for k, v in esperados.items())):
                encontrados.append(hijo)
            encontrados.extend(hijo.buscar(tag, clase, **attrs))
        return encontrados

    def primero(self, tag=None, clase=None, **attrs):
        encontrados = self.buscar(tag, clase, **attrs)
        return encontrados[0] if encontrados else None


class _Lector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo("documento", [])
        self.actual = self.raiz

    def handle_starttag(self, tag, attrs):
        nodo = Nodo(tag, attrs, self.actual)
        self.actual.hijos.append(nodo)
        if tag not in VACIOS:
            self.actual = nodo

    def handle_startendtag(self, tag, attrs):
        self.actual.hijos.append(Nodo(tag, attrs, self.actual))

    def handle_endtag(self, tag):
        nodo = self.actual
        while nodo is not None and nodo.tag != tag:
            nodo = nodo.padre
        if nodo is not None and nodo.padre is not None:
            self.actual = nodo.padre

    def handle_data(self, data):
        self.actual.hijos.append(data)


def dom(response_o_html):
    """El documento (una respuesta o un texto HTML) como árbol de nodos."""
    html = response_o_html
    if not isinstance(html, str):
        html = response_o_html.content.decode("utf-8")
    lector = _Lector()
    lector.feed(html)
    return lector.raiz


def avisos(raiz):
    """Los avisos flotantes (mensajes de Django) visibles en la página."""
    return [div.primero("span", clase="texto").texto for div in raiz.buscar("div", clase="aviso-flotante")
            if div.primero("span", clase="texto") is not None]


def control_de(raiz, texto_label):
    """El `<label>` con ese texto y el control cuyo `id` coincide con su atributo `for`."""
    label = next((lb for lb in raiz.buscar("label") if lb.texto == texto_label), None)
    if label is None or not label.attrs.get("for"):
        return label, None
    control = next((n for n in raiz.buscar() if n.attrs.get("id") == label.attrs["for"]), None)
    return label, control


def filas_de_tabla(tabla):
    """Las filas de `<tbody>` como listas con el texto de cada celda."""
    cuerpo = tabla.primero("tbody") if tabla is not None else None
    if cuerpo is None:
        return []
    return [[td.texto for td in tr.buscar("td")] for tr in cuerpo.buscar("tr")]


def encabezados(tabla):
    """El texto de cada `<th>` de la cabecera de una tabla."""
    cabeza = tabla.primero("thead") if tabla is not None else None
    return [th.texto for th in cabeza.buscar("th")] if cabeza is not None else []


def datos_json(response, id_script):
    """Los datos que una página entrega a su componente con `json_script`."""
    script = dom(response).primero("script", id=id_script)
    return json.loads(script.texto) if script else None


# ---------------------------------------------------------------------------
# Datos de prueba
# ---------------------------------------------------------------------------

def _modelo(app, nombre):
    """El modelo `app.nombre`, o None si en este commit todavía no existe."""
    try:
        return apps.get_model(app, nombre)
    except LookupError:
        return None


def crear_area(nombre, activa=True, prioridad=3, nota=""):
    """Área de prueba. `nota` solo se envía si trae texto: el campo llegó después
    (US-05) y las historias anteriores se miden también en commits sin él."""
    from personas.models import Area

    campos = {"nota": nota} if nota else {}
    return Area.objects.create(nombre=nombre, activa=activa, prioridad=prioridad, **campos)


def crear_usuario(correo, roles=None, areas=(), nombre="", apellido="", clave=CLAVE, **extra):
    """Cuenta de prueba con sus roles (grupos) y áreas. Sin `roles`, solo Solicitante."""
    from personas.models import Rol, Usuario

    if roles is None:
        roles = (Rol.SOLICITANTE,)
    # Nombre y apellido solo si traen texto, igual que `nota` en `crear_area`.
    campos = {k: v for k, v in (("first_name", nombre), ("last_name", apellido)) if v}
    usuario = Usuario.objects.create_user(email=correo, password=clave, **campos, **extra)
    for rol in roles:
        usuario.groups.add(Group.objects.get_or_create(name=rol)[0])
    usuario.areas.add(*areas)
    return usuario


def cliente(usuario=None):
    """Cliente HTTP con la sesión del usuario iniciada (o sin sesión)."""
    client = Client()
    # Cada cliente carga su cadena de middleware en su primera petición: se carga
    # aquí para que no la mida la Ejecución del test que lo usa por primera vez.
    client.handler.load_middleware()
    if usuario is not None:
        client.force_login(usuario)
    return client


def cerrar(*clientes):
    """Cierra la sesión y limpia las cookies de cada cliente HTTP."""
    for client in clientes:
        if client is not None:
            client.logout()
            client.cookies.clear()


def fecha_base():
    """El lunes de la primera semana que se puede pedir hoy."""
    from agenda.models import primera_fecha_pedible

    return primera_fecha_pedible()


def jornada_semanal(Bloque):
    """Filtro de los bloques de la jornada semanal. Los bloques con `fecha` son de
    un día puntual; el campo llegó en `8d11c4c`, y antes todos eran semanales."""
    return {"fecha__isnull": True} if any(c.name == "fecha" for c in Bloque._meta.get_fields()) else {}


def bloque(fecha, inicio):
    """El bloque de la jornada semanal que empieza a esa hora el día de la semana de `fecha`."""
    from agenda.models import Bloque

    hora, minuto = (int(p) for p in inicio.split(":"))
    return Bloque.objects.get(activo=True, dia=fecha.weekday(), inicio=time(hora, minuto), **jornada_semanal(Bloque))


def bloques_del_dia(fecha):
    from agenda.models import Bloque

    return list(Bloque.objects.filter(activo=True, dia=fecha.weekday(), **jornada_semanal(Bloque)).order_by("inicio"))


def marcar_bloques(bloques, activo):
    """Activa o desactiva esos bloques directamente en la base. Desde `37d0a86` uno
    inactivo exige `vigente_hasta` y uno activo no la admite; antes el campo no
    existía (ADR-P-04)."""
    from agenda.models import Bloque

    campos = {"activo": activo}
    if any(c.name == "vigente_hasta" for c in Bloque._meta.get_fields()):
        campos["vigente_hasta"] = None if activo else timezone.localdate()
    Bloque.objects.filter(pk__in=[b.pk for b in bloques]).update(**campos)


def url(nombre, *args, **query):
    destino = reverse(nombre, args=args)
    if query:
        destino += "?" + "&".join(f"{k}={v}" for k, v in query.items())
    return destino


def solicitud_directa(solicitante, area, fecha, bloques, estado=None,
                      confirmacion=None, motivo="Solicitud previa", personas=1, **extra):
    """Una solicitud registrada directamente en base de datos, con sus bloques.

    Los bloques se agregan mientras la solicitud está pendiente, porque el
    modelo no deja agregar un bloque ya aprobado para otra; el estado final se
    fija después con un UPDATE, sin pasar por las reglas de la vista. Sin
    `estado`, queda pendiente de validación."""
    from solicitudes.models import Solicitud, SolicitudBloque

    if estado is None:
        estado = Solicitud.EstadoValidacion.PENDIENTE
    solicitud = Solicitud.objects.create(
        solicitante=solicitante, area=area, fecha=fecha, motivo=motivo, personas=personas, **extra,
    )
    for b in bloques:
        SolicitudBloque.objects.create(solicitud=solicitud, bloque=b)
    cambios = {}
    if estado != Solicitud.EstadoValidacion.PENDIENTE:
        cambios["estado_validacion"] = estado
    if confirmacion is not None:
        cambios["estado_confirmacion"] = confirmacion
    if cambios:
        Solicitud.objects.filter(pk=solicitud.pk).update(**cambios)
        solicitud.refresh_from_db()
    return solicitud


def eliminar(usuarios=(), areas=(), solicitudes=(), otros=()):
    """Borra lo creado por el test, en el orden que permiten las claves foráneas.

    Las solicitudes, las sanciones y los registros de cambios protegen a sus
    cuentas y áreas (PROTECT); se borran primero con un DELETE directo. Los
    registros que en un commit antiguo todavía no existen se saltan."""
    from django.db.models import Q

    from personas.models import Area, Usuario
    from solicitudes.models import Solicitud

    usuarios = [u for u in usuarios if u is not None and u.pk]
    areas = [a for a in areas if a is not None and a.pk]
    for objeto in otros:
        if objeto is not None and objeto.pk:
            type(objeto).objects.filter(pk=objeto.pk).delete()
    ids = [s.pk for s in solicitudes if s is not None and s.pk]
    borrar = Solicitud.objects.filter(Q(pk__in=ids) | Q(solicitante__in=usuarios) | Q(area__in=areas))
    # `asignada_a` protege a la solicitud que ganó un tope: se suelta antes de borrar.
    if any(f.name == "asignada_a" for f in Solicitud._meta.get_fields()):
        Solicitud.objects.filter(asignada_a__in=borrar).update(asignada_a=None)
    borrar.delete()
    for app, nombre, campo, objetos in (
        ("personas", "Sancion", "usuario", usuarios),
        ("personas", "CambioUsuario", "usuario", usuarios),
        ("personas", "CambioArea", "area", areas),
        ("configuracion", "CambioParametro", "quien", usuarios),
    ):
        modelo = _modelo(app, nombre)
        if modelo is not None:
            modelo.objects.filter(**{f"{campo}__in": objetos}).delete()
    Usuario.objects.filter(pk__in=[u.pk for u in usuarios]).delete()
    Area.objects.filter(pk__in=[a.pk for a in areas]).delete()


# ---------------------------------------------------------------------------
# Asistente de solicitud (US-02), para las historias que lo atraviesan
# ---------------------------------------------------------------------------

def ficha(raiz, contenedor=None):
    """Los pares `<dt>`/`<dd>` de la primera `<dl class="ficha">`, en orden."""
    base = contenedor or raiz
    dl = base.primero("dl", clase="ficha")
    if dl is None:
        return {}
    pares, termino = {}, None
    for hijo in dl.hijos:
        if isinstance(hijo, str):
            continue
        if hijo.tag == "dt":
            termino = hijo.texto
        elif hijo.tag == "dd" and termino is not None:
            pares[termino] = hijo.texto
    return pares


def titulo(raiz):
    """El texto del `<h1>` del contenido principal (`<main>`)."""
    main = raiz.primero("main")
    h1 = main.primero("h1") if main else None
    return h1.texto if h1 else None


def celdas(raiz):
    """Las celdas del calendario mensual por fecha (`data-date`)."""
    return {td.attrs["data-date"]: td for td in raiz.buscar("td") if "data-date" in td.attrs}


def seleccionable(td):
    """Si la celda del calendario permite elegir el día."""
    return td is not None and "dia-seleccionable" in td.clases and td.primero("a") is not None


def calendario(client, fecha):
    """El paso 1 del asistente ubicado en el mes de `fecha`, como árbol de nodos."""
    return dom(client.get(url("solicitar", year=fecha.year, month=fecha.month)))


def horarios_ofrecidos(client, fecha):
    """Los horarios («08:10 - 09:40») que el asistente ofrece para `fecha`."""
    raiz = dom(client.get(url("bloques_dia", fecha=fecha.isoformat(), paso=1)))
    horas = []
    for label in raiz.buscar("label", clase="tarjeta-bloque"):
        fuerte = label.primero("strong")
        horas.append(fuerte.texto if fuerte else "")
    return horas


def elegir_area(client, area):
    return client.post(reverse("solicitar_area"), {"area": area.id})


def post_horario(client, fecha, bloques):
    """Envía el paso 1 con la fecha y los bloques indicados."""
    return client.post(url("solicitar", paso=1), {
        "paso": "1",
        "fecha": fecha if isinstance(fecha, str) else fecha.isoformat(),
        "bloques": [b if isinstance(b, (int, str)) else b.id for b in bloques],
    })


def datos_actividad(motivo="Grabación de cápsula de Bases de Datos", observaciones="", personas=1,
                    acompanantes=(), total_filas=4):
    """El POST del paso 2: motivo, requerimientos, personas y filas de acompañantes."""
    datos = {
        "paso": "2", "motivo": motivo, "observaciones": observaciones, "personas": str(personas),
        "form-TOTAL_FORMS": str(total_filas), "form-INITIAL_FORMS": "0",
        "form-MIN_NUM_FORMS": "0", "form-MAX_NUM_FORMS": "4",
    }
    for i in range(total_filas):
        nombre, correo = acompanantes[i] if i < len(acompanantes) else ("", "")
        datos[f"form-{i}-nombre"] = nombre
        datos[f"form-{i}-correo"] = correo
    return datos


def post_datos(client, **kwargs):
    return client.post(url("solicitar", paso=2), datos_actividad(**kwargs))


def post_confirmacion(client, acepta="1", **extra):
    datos = {"paso": "3", **extra}
    if acepta is not None:
        datos["acepta_terminos"] = acepta
    return client.post(url("solicitar", paso=3), datos)


def preparar_confirmacion(client, fecha, bloques, **datos):
    """Deja el asistente listo en el paso 3: horario y datos de la actividad ya enviados."""
    paso1 = post_horario(client, fecha, bloques)
    assert paso1.status_code == 302, "El paso 1 de la preparación no avanzó."
    paso2 = post_datos(client, **datos)
    assert paso2.status_code == 302, "El paso 2 de la preparación no avanzó."


def enviar_solicitud(client, fecha, bloques, area=None, **datos):
    """Recorre el asistente completo y devuelve la respuesta del envío del paso 3."""
    if area is not None:
        elegir_area(client, area)
    client.get(url("solicitar"))
    preparar_confirmacion(client, fecha, bloques, **datos)
    return post_confirmacion(client)
