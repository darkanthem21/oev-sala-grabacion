"""US-19: Exportar calendario y métricas.

La exportación todavía no existe: todos los casos terminan en
`pytest.skip("Pendiente de implementación")` al empezar la Ejecución. La página de
indicadores de US-18 sí existe, desde `3ab1b1c`, pero sin los controles que se leen
aquí, y sus reglas de cálculo se decidieron después de escribir estos casos (ADR-G-32). El Setup y el Teardown sí corren, y el código que sigue al `skip` ya está
escrito.

Contrato provisional que leen las ayudas (de `_exportar` en adelante). Quien
implemente la exportación lo cumple o cambia estas ayudas, no lo que esperan los
casos (ADR-G-14):

- las vistas `exportar_calendario` y `exportar_indicadores` responden a `GET` con
  `desde`, `hasta`, `area` (solo indicadores) y `formato`: `csv`, `excel` o `pdf`;
- el calendario (`panel_bloques`) tiene un formulario `data-exportar="calendario"`
  con los campos `Desde` y `Hasta` y un botón por formato: «CSV», «Excel» y «PDF»;
- los indicadores (`panel_indicadores`, la página de US-18) tienen un
  elemento `data-exportar="indicadores"` con un enlace por formato, que ya lleva
  los filtros de la página;
- todo archivo dice «Generado el dd/mm/aaaa» y «Periodo dd/mm/aaaa a dd/mm/aaaa»;
- el calendario es una tabla con las columnas Fecha, Inicio, Término, Área, Estado
  («Reservado» o «Bloqueado») y Motivo, con las fechas y las horas como texto;
- los indicadores son la fila «Tasa de ocupación», las tablas Área, Solicitados,
  Aprobados y Estado, Solicitudes, y las filas «Mayor demanda» y «Menor demanda»
  con su horario y sus solicitudes. Una fila vacía separa una tabla de la otra;
- la vista `registro_exportaciones` lista en una tabla el usuario, la fecha con su
  hora y el contenido, como «Indicadores · 05/04/2027 a 09/04/2027 · Decanatura ·
  PDF». El modelo es `uso.Exportacion`, con el usuario en `usuario`.

Al activar un caso que exporta desde una página, abrirla pasa al Setup, con su guion
en el `.md`: así su costo no se mide como de la exportación. AC1-006, AC2-001 y
AC6-003 la abren en la Ejecución, porque es lo que prueban.
"""

import csv
import re
import zipfile
from datetime import date, datetime, time, timedelta
from datetime import timezone as dt_timezone
from io import BytesIO, StringIO
from unittest import mock
from xml.etree import ElementTree

import pytest
from django.apps import apps
from django.utils import timezone
from pypdf import PdfReader

from utiles_pruebas import (
    cerrar, cliente, control_de, crear_area, crear_usuario, dom, eliminar, filas_de_tabla, solicitud_directa, url,
)
from utiles_pruebas import bloque as _bloque

pytestmark = [pytest.mark.django_db, pytest.mark.us19]

# Los modelos y los servicios se importan dentro de las funciones: la herramienta
# QA colecciona este archivo en commits de `main` anteriores a ellos (qa-1, 8.5).

FORMATOS = ("csv", "excel", "pdf")
CSV = "text/csv"
EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PDF = "application/pdf"
MOTIVO = "La sala está ocupada por otra actividad."


# ---------------------------------------------------------------------------
# Ayudas de US-19: datos
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _sin_reloj_pendiente():
    """Un reloj que quedó fijado porque el Setup falló no pasa a otro test."""
    yield
    mock.patch.stopall()


class _Reloj:
    """Fija la hora del servidor (America/Santiago) hasta `stop()`. La sesión de un
    cliente caduca según este reloj: se inicia después del último `mover`."""

    def __init__(self, dia, hora=time(10, 0)):
        self._parche = None
        self.mover(dia, hora)

    def mover(self, dia, hora=time(10, 0)):
        self.stop()
        momento = timezone.make_aware(datetime.combine(dia, hora)).astimezone(dt_timezone.utc)
        self._parche = mock.patch("django.utils.timezone.now", return_value=momento)
        self._parche.start()

    def stop(self):
        if self._parche is not None:
            self._parche.stop()
            self._parche = None


def _jornada(dias, horas):
    """Reemplaza la jornada semanal por bloques de 90 minutos a esas horas. Devuelve
    la que venía en la base, para `_restaurar_jornada`."""
    from agenda.models import Bloque

    anterior = list(Bloque.objects.all())
    Bloque.objects.all().delete()
    for dia in dias:
        for hora in horas:
            inicio = datetime.combine(date(2027, 1, 1), time.fromisoformat(hora))
            Bloque.objects.create(dia=dia, inicio=inicio.time(), termino=(inicio + timedelta(minutes=90)).time())
    return anterior


def _restaurar_jornada(anterior):
    from agenda.models import Bloque

    Bloque.objects.all().delete()
    Bloque.objects.bulk_create(anterior)


def _persona(correo, nombre, apellido, rol="SOLICITANTE", areas=()):
    """Cuenta con el rol `rol` (nombre del atributo de `Rol`)."""
    from personas.models import Rol

    return crear_usuario(correo, roles=[getattr(Rol, rol)], areas=areas, nombre=nombre, apellido=apellido)


def _solicitud(solicitante, area, fecha, *horas, motivo="Grabación", acompanante=None):
    """Una solicitud en revisión con los bloques de la jornada de esas horas."""
    from solicitudes.models import Acompanante

    solicitud = solicitud_directa(solicitante, area, fecha, [_bloque(fecha, h) for h in horas], motivo=motivo,
                                  personas=1 if acompanante is None else 2)
    if acompanante is not None:
        Acompanante.objects.create(solicitud=solicitud, nombre=acompanante[0], correo=acompanante[1])
    return solicitud


def _resolver(validador, solicitud, aprobar):
    """Aprueba o rechaza desde el panel del validador (US-07), la vía del sistema."""
    client = cliente(validador)
    accion = "aprobar" if aprobar else "rechazar"
    client.post(url("resolver_solicitud"), {
        "accion": accion, "solicitud": solicitud.pk, "motivo": "" if aprobar else MOTIVO})
    cerrar(client)
    solicitud.refresh_from_db()
    esperado = "ACEPTADA" if aprobar else "RECHAZADA"
    assert solicitud.estado_validacion == esperado, f"El Setup no pudo {accion} la solicitud del {solicitud.fecha}."
    return solicitud


def _como_solicitante(solicitud, nombre_vista, campo, esperado):
    """El solicitante retira, confirma o cancela desde Mis solicitudes."""
    client = cliente(solicitud.solicitante)
    client.post(url(nombre_vista, solicitud.pk))
    cerrar(client)
    solicitud.refresh_from_db()
    assert getattr(solicitud, campo) == esperado, f"El Setup no pudo dejar {esperado} la del {solicitud.fecha}."
    return solicitud


def _rechazada(validador, solicitante, area, fecha, *horas):
    return _resolver(validador, _solicitud(solicitante, area, fecha, *horas), aprobar=False)


def _aceptada(validador, solicitante, area, fecha, *horas, **datos):
    return _resolver(validador, _solicitud(solicitante, area, fecha, *horas, **datos), aprobar=True)


def _retirada(solicitante, area, fecha, *horas):
    return _como_solicitante(_solicitud(solicitante, area, fecha, *horas), "retirar_solicitud",
                             "estado_validacion", "RETIRADA")


def _confirmada(validador, solicitante, area, fecha, *horas, **datos):
    return _como_solicitante(_aceptada(validador, solicitante, area, fecha, *horas, **datos), "confirmar_solicitud",
                             "estado_confirmacion", "CONFIRMADA")


def _cancelar(solicitud):
    return _como_solicitante(solicitud, "cancelar_solicitud", "estado_confirmacion", "CANCELADA")


def _limpiar(usuarios, areas=()):
    """Borra el registro de exportaciones de esas cuentas, si ya existe, y luego lo demás."""
    try:
        exportacion = apps.get_model("uso", "Exportacion")
    except LookupError:
        pass
    else:
        exportacion.objects.filter(usuario__in=usuarios).delete()
    eliminar(usuarios=usuarios, areas=areas)


# ---------------------------------------------------------------------------
# Ayudas de US-19: exportar (contrato provisional)
# ---------------------------------------------------------------------------

def _exportar(client, contenido, formato="csv", desde="2027-04-05", hasta="2027-04-09", area=None):
    """`GET` directo de la exportación del `"calendario"` o de los `"indicadores"`."""
    filtros = {"desde": desde, "hasta": hasta, "formato": formato}
    if area is not None:
        filtros["area"] = area
    return client.get(url(f"exportar_{contenido}", **filtros))


def _indicadores(client, **filtros):
    """`GET` de la página de indicadores (US-18) con los filtros indicados."""
    return client.get(url("panel_indicadores", **filtros))


def _controles(pagina, contenido):
    """El elemento de la página que reúne los controles de exportación."""
    controles = next((n for n in dom(pagina).buscar() if n.attrs.get("data-exportar") == contenido), None)
    if controles is None:
        raise LookupError(f"La página no ofrece exportar: {contenido}")
    return controles


def _formatos(pagina, contenido):
    """El texto de cada enlace o botón de exportar."""
    controles = _controles(pagina, contenido)
    return [n.texto for n in controles.buscar("a") + controles.buscar("button")]


def _exportar_periodo(client, pagina, formato, desde, hasta):
    """Envía el formulario de exportación del calendario con el botón `formato`."""
    formulario = _controles(pagina, "calendario")
    boton = next(b for b in formulario.buscar("button") if b.texto == formato)
    return client.get(formulario.attrs["action"], {
        "desde": desde, "hasta": hasta, boton.attrs["name"]: boton.attrs["value"]})


def _exportar_filtrada(client, pagina, formato):
    """Sigue el enlace `formato` de la página de indicadores, con los filtros que lleva."""
    enlace = next(a for a in _controles(pagina, "indicadores").buscar("a") if a.texto == formato)
    return client.get(enlace.attrs["href"])


# ---------------------------------------------------------------------------
# Ayudas de US-19: leer los archivos
# ---------------------------------------------------------------------------

def _tipo(respuesta):
    return respuesta.get("Content-Type", "").split(";")[0].strip()


def _adjunto(respuesta):
    """El nombre del archivo adjunto, o None si la respuesta no trae uno."""
    disposicion = respuesta.get("Content-Disposition", "")
    if not disposicion.startswith("attachment"):
        return None
    nombre = re.search(r"filename\*?=(?:utf-8'')?\"?([^\";]+)", disposicion, re.I)
    return nombre.group(1) if nombre else ""


def _es_archivo(respuesta):
    """Si la respuesta entrega un archivo, adjunto o abierto en el navegador."""
    return _adjunto(respuesta) is not None or _tipo(respuesta) in (CSV, EXCEL, PDF)


def _contenido(respuesta):
    """Los bytes de la respuesta, también si se envía por partes."""
    if respuesta.streaming:
        if not hasattr(respuesta, "leido"):
            respuesta.leido = b"".join(respuesta.streaming_content)
        return respuesta.leido
    return respuesta.content


def _filas_csv(respuesta):
    """Las filas del CSV, separado por comas o por punto y coma."""
    texto = _contenido(respuesta).decode("utf-8-sig")
    lecturas = [list(csv.reader(StringIO(texto, newline=""), delimiter=d)) for d in (";", ",")]
    return max(lecturas, key=lambda filas: max((len(f) for f in filas), default=0))


def _columna(referencia):
    """El índice de la columna de una celda de Excel: `"C7"` es 2."""
    indice = 0
    for letra in re.match(r"[A-Z]+", referencia).group(0):
        indice = indice * 26 + ord(letra) - ord("A") + 1
    return indice - 1


def _celdas_excel(respuesta):
    """Las filas de todas las hojas del libro. Cada celda es (texto, es_numero, es_formula).

    Se lee el XML del libro: el proyecto no tiene una biblioteca de Excel. Un libro
    puede omitir sus filas vacías, que separan una tabla de otra: se reponen según el
    número de cada fila, y cada hoja termina con una."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    filas = []
    with zipfile.ZipFile(BytesIO(_contenido(respuesta))) as libro:
        nombres = libro.namelist()
        compartidos = []
        if "xl/sharedStrings.xml" in nombres:
            raiz = ElementTree.fromstring(libro.read("xl/sharedStrings.xml"))
            compartidos = ["".join(t.text or "" for t in si.iter(f"{ns}t")) for si in raiz.iter(f"{ns}si")]
        for nombre in sorted(n for n in nombres if re.fullmatch(r"xl/worksheets/[^/]+\.xml", n)):
            ultima = 0
            for row in ElementTree.fromstring(libro.read(nombre)).iter(f"{ns}row"):
                numero = int(row.get("r") or ultima + 1)
                filas += [[] for _ in range(numero - ultima - 1)]
                ultima = numero
                fila = []
                for c in row.iter(f"{ns}c"):
                    clase, valor = c.get("t", "n"), c.findtext(f"{ns}v") or ""
                    if clase == "s":
                        valor = compartidos[int(valor)]
                    elif clase == "inlineStr":
                        valor = "".join(t.text or "" for t in c.iter(f"{ns}t"))
                    elif clase == "n" and valor:
                        valor = f"{float(valor):g}"
                    indice = _columna(c.get("r")) if c.get("r") else len(fila)
                    fila += [("", False, False)] * (indice - len(fila))
                    fila.append((valor, clase == "n" and valor != "", c.find(f"{ns}f") is not None))
                filas.append(fila)
            filas.append([])
    return filas


def _filas(respuesta):
    """Las filas de un CSV o de un Excel, como listas de textos."""
    if _tipo(respuesta) == EXCEL:
        return [[celda[0] for celda in fila] for fila in _celdas_excel(respuesta)]
    return _filas_csv(respuesta)


def _texto_pdf(respuesta):
    return " ".join(pagina.extract_text() for pagina in PdfReader(BytesIO(_contenido(respuesta))).pages)


def _texto(respuesta):
    """El texto visible de un archivo en cualquiera de los tres formatos, en una línea."""
    if _tipo(respuesta) == PDF:
        texto = _texto_pdf(respuesta)
    else:
        texto = " ".join(" ".join(fila) for fila in _filas(respuesta))
    return " ".join(texto.split())


def _todo(respuesta):
    """El contenido completo: en un Excel, también lo oculto y las propiedades; en
    un PDF, también sus metadatos."""
    if _tipo(respuesta) == EXCEL:
        with zipfile.ZipFile(BytesIO(_contenido(respuesta))) as libro:
            return " ".join("".join(ElementTree.fromstring(libro.read(n)).itertext())
                            for n in libro.namelist() if n.endswith(".xml"))
    if _tipo(respuesta) == PDF:
        metadatos = PdfReader(BytesIO(_contenido(respuesta))).metadata or {}
        return " ".join([_texto(respuesta), *(str(v) for v in metadatos.values())])
    return _contenido(respuesta).decode("utf-8")


# ---------------------------------------------------------------------------
# Ayudas de US-19: leer los datos (contrato provisional)
# ---------------------------------------------------------------------------

def _tabla(respuesta, *encabezados):
    """Las filas que siguen a esos encabezados, hasta la primera fila vacía."""
    filas, dentro = [], False
    for fila in _filas(respuesta):
        if dentro and not any(fila):
            break
        if dentro:
            filas.append(fila)
        elif fila[:len(encabezados)] == list(encabezados):
            dentro = True
    return filas


def _reservas(respuesta):
    """Los bloques reservados del calendario: (fecha, inicio, término, área)."""
    if _tipo(respuesta) == PDF:
        # El área no puede contener «Bloqueado»: sería la fila anterior, que se uniría a esta.
        fila = r"(\d\d/\d\d/\d{4}) (\d\d:\d\d) (\d\d:\d\d) ((?:(?!Bloqueado).)+?) Reservado"
        return re.findall(fila, _texto(respuesta))
    return [tuple(f[:4]) for f in _tabla(respuesta, "Fecha", "Inicio", "Término", "Área", "Estado")
            if f[4] == "Reservado"]


def _bloqueados(respuesta):
    """Los días bloqueados del calendario con su motivo en minúsculas: {(fecha, motivo)}."""
    return {(f[0], f[5].lower()) for f in _tabla(respuesta, "Fecha", "Inicio", "Término", "Área", "Estado", "Motivo")
            if f[4] == "Bloqueado"}


def _tasa(respuesta):
    """La tasa de ocupación del archivo como `"30 %"`, o None si no está."""
    valor = re.search(r"Tasa de ocupación\W*(\d+(?:,\d+)?)\s*%", _texto(respuesta))
    return f"{valor.group(1)} %" if valor else None


def _ranking(respuesta):
    """El ranking del archivo: {área: (bloques solicitados, bloques aprobados)}."""
    return {f[0]: (int(f[1]), int(f[2])) for f in _tabla(respuesta, "Área", "Solicitados", "Aprobados")}


def _distribucion(respuesta):
    """Las solicitudes por estado: {"aprobadas": 2, "rechazadas": 1, ...}."""
    return {f[0].lower(): int(f[1]) for f in _tabla(respuesta, "Estado", "Solicitudes")}


def _demanda(respuesta, extremo):
    """El bloque de la fila `extremo`: (horario, solicitudes)."""
    fila = next((f for f in _filas(respuesta) if f[:1] == [extremo]), None)
    return (fila[1], int(fila[2])) if fila else (None, None)


def _generado(respuesta):
    """La fecha de generación que dice el archivo."""
    fecha = re.search(r"Generado el (\d\d/\d\d/\d{4})", _texto(respuesta))
    return fecha.group(1) if fecha else None


def _periodo(respuesta):
    """El inicio y el término del periodo que dice el archivo."""
    fechas = re.search(r"Periodo (\d\d/\d\d/\d{4}) a (\d\d/\d\d/\d{4})", _texto(respuesta))
    return fechas.groups() if fechas else (None, None)


def _tasas_de_pagina(pagina):
    """Las tasas de ocupación de la página, en la tabla del gráfico «Ocupación»: `["30 %", "20 %", "10 %"]`."""
    grafico = next((seccion for seccion in dom(pagina).buscar("section", clase="grafico")
                    if any(h.texto == "Ocupación" for h in seccion.buscar("h4"))), None)
    filas = grafico.buscar("tr") if grafico is not None else []
    return [tr.buscar("td")[-1].texto for tr in filas
            if tr.primero("th", scope="row") is not None and tr.primero("th").texto != "Ofrecida"]


def _periodo_de_pagina(pagina):
    """El inicio y el término de los campos del filtro de la página, como `dd/mm/aaaa`."""
    filtro = dom(pagina).primero("form", clase="filtros")
    campos = {n.attrs.get("name"): n.attrs.get("value") for n in filtro.buscar("input")} if filtro is not None else {}
    return [date.fromisoformat(campos[c]).strftime("%d/%m/%Y") for c in ("desde", "hasta") if campos.get(c)]


def _registro(client):
    """Las filas del registro de exportaciones: [usuario, fecha y hora, contenido]."""
    respuesta = client.get(url("registro_exportaciones"))
    assert respuesta.status_code == 200, "La página del registro de exportaciones no abre"
    return filas_de_tabla(dom(respuesta).primero("table"))


# ---------------------------------------------------------------------------
# AC1 — Exportación del calendario y de los indicadores
# ---------------------------------------------------------------------------

def test_ac1_001_calendario_de_una_semana(fases):
    """[AC1-001] Calendario de una semana con reservas de uno y de dos bloques (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            reservas = _reservas(respuesta)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo tiene la reserva de `"Decanatura"` del lunes 2027-04-05 de 08:10 a 09:40,
            assert ("05/04/2027", "08:10", "09:40", "Decanatura") in reservas
            # la del mismo lunes de 09:50 a 11:20
            assert ("05/04/2027", "09:50", "11:20", "Decanatura") in reservas
            # y la del miércoles 2027-04-07 de 08:10 a 09:40.
            assert ("07/04/2027", "08:10", "09:40", "Decanatura") in reservas
            # No tiene ninguna otra reserva.
            assert len(reservas) == 3
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_002_extremos_del_periodo(fases):
    """[AC1-002] Reservas en los extremos del periodo seleccionado."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el viernes 2027-04-02, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 2), "08:10")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 9), "08:10")
        # Una reserva confirmada de Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 12), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            fechas = [reserva[0] for reserva in _reservas(respuesta)]

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo tiene la reserva del lunes 2027-04-05
            assert "05/04/2027" in fechas
            # y la del viernes 2027-04-09.
            assert "09/04/2027" in fechas, "El archivo no incluye el último día del periodo"
            # No tiene la del viernes 2027-04-02
            assert "02/04/2027" not in fechas
            # ni la del lunes 2027-04-12.
            assert "12/04/2027" not in fechas
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_003_solicitudes_que_no_son_reservas(fases):
    """[AC1-003] Semana con solicitudes rechazadas, retiradas, canceladas y no confirmadas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una solicitud rechazada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _rechazada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
        _retirada(sofia, decanatura, date(2027, 4, 8), "08:10")
        # Una reserva aceptada para el jueves 2027-04-08, con el bloque de las 09:50, que Sofía no confirma.
        _aceptada(valeria, sofia, decanatura, date(2027, 4, 8), "09:50")
        # Una reserva de Sofía para el viernes 2027-04-09, con el bloque de las 08:10, que cancela antes de la semana de la reserva.
        _cancelar(_confirmada(valeria, sofia, decanatura, date(2027, 4, 9), "08:10"))
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            fechas = [reserva[0] for reserva in _reservas(respuesta)]

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo tiene la reserva del lunes 2027-04-05.
            assert "05/04/2027" in fechas
            # No presenta como reservado ningún bloque del miércoles 2027-04-07,
            assert "07/04/2027" not in fechas, "La solicitud rechazada figura como reserva"
            # del jueves 2027-04-08
            assert "08/04/2027" not in fechas, "La solicitud retirada o la no confirmada figura como reserva"
            # ni del viernes 2027-04-09.
            assert "09/04/2027" not in fechas, "La reserva cancelada figura como reserva"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_004_semana_con_un_dia_bloqueado(fases):
    """[AC1-004] Semana con un bloqueo que empezó antes."""
    from agenda.models import Bloqueo, Motivo
    from agenda.services import bloquear

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 7), "08:10")
        # Un bloqueo vigente del viernes 2027-04-02 al martes 2027-04-06, con el motivo Feriado.
        bloqueo = Bloqueo(desde=date(2027, 4, 2), hasta=date(2027, 4, 6), motivo=Motivo.FERIADO)
        bloquear(bloqueo, None)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            bloqueados = _bloqueados(respuesta)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo muestra bloqueados el lunes 2027-04-05 y el martes 2027-04-06
            assert {"05/04/2027", "06/04/2027"} <= {fecha for fecha, _ in bloqueados}, "El archivo no muestra los días bloqueados"
            # con el motivo `"Feriado"`, sin distinguir mayúsculas.
            assert {("05/04/2027", "feriado"), ("06/04/2027", "feriado")} <= bloqueados
            # No muestra bloqueado ningún otro día.
            assert {fecha for fecha, _ in bloqueados} == {"05/04/2027", "06/04/2027"}
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
            type(bloqueo).objects.filter(pk=bloqueo.pk).delete()
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_005_indicadores_del_dashboard(fases):
    """[AC1-005] Los cuatro indicadores del dashboard en un periodo."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 12), "08:10")
        # Una solicitud rechazada de Sofía para el lunes 2027-04-19, con el bloque de las 08:10.
        _rechazada(valeria, sofia, decanatura, date(2027, 4, 19), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-23,
            pytest.skip("Pendiente de implementación")
            pagina = _indicadores(client, desde="2027-04-05", hasta="2027-04-23")
            # exportar los indicadores a CSV desde esa página
            respuesta = _exportar_filtrada(client, pagina, "CSV")
            # y leer las filas del archivo.
            tasa, ranking, distribucion = _tasa(respuesta), _ranking(respuesta), _distribucion(respuesta)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # La tasa de ocupación del archivo es `50 %`: 3 bloques ocupados de 6.
            assert tasa == "50 %"
            # En el ranking, `"Decanatura"` tiene 4 bloques solicitados y 3 aprobados.
            assert ranking.get("Decanatura") == (4, 3)
            # La distribución por estado tiene 2 aprobadas, 1 rechazada, 0 canceladas y 0 inasistencias.
            assert distribucion == {"aprobadas": 2, "rechazadas": 1, "canceladas": 0, "inasistencias": 0}
            # El bloque con mayor demanda es el de 08:10 a 09:40, con 3 solicitudes,
            assert _demanda(respuesta, "Mayor demanda") == ("08:10 a 09:40", 3)
            # y el de menor demanda, el de 09:50 a 11:20, con 1.
            assert _demanda(respuesta, "Menor demanda") == ("09:50 a 11:20", 1)
            # La página de indicadores muestra la misma tasa de ocupación, `50 %`.
            assert "50 %" in _tasas_de_pagina(pagina)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_006_campos_del_periodo_a_exportar(fases):
    """[AC1-006] Campos para elegir el periodo del calendario a exportar."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/`
            pytest.skip("Pendiente de implementación")
            respuesta = client.get(url("panel_bloques"))
            # y leer los controles de exportación.
            formulario = _controles(respuesta, "calendario")
            label_desde, desde = control_de(formulario, "Desde")
            label_hasta, hasta = control_de(formulario, "Hasta")

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # Existe un `<label>` para el inicio del periodo
            assert label_desde is not None
            # vinculado por su `for` a un `<input>` de fecha.
            assert desde is not None and desde.tag == "input" and desde.attrs.get("type") == "date"
            # Existe un `<label>` para el término del periodo
            assert label_hasta is not None
            # vinculado por su `for` a un `<input>` de fecha.
            assert hasta is not None and hasta.tag == "input" and hasta.attrs.get("type") == "date"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea])


def test_ac1_007_exportacion_sin_sesion_o_con_otro_rol(fases):
    """[AC1-007] Exportación sin sesión o con una cuenta de otro rol."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # El personal de apoyo Pablo Apoyo.
        pablo = _persona("pablo@uach.cl", "Pablo", "Apoyo", rol="APOYO")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # Un cliente HTTP sin sesión, otro con la sesión de Sofía, otro con la de Valeria y otro con la de Pablo.
        clientes = [cliente(), cliente(sofia), cliente(valeria), cliente(pablo)]

    try:
        with fases.ejecucion():
            # Con cada uno de los cuatro clientes, pedir la exportación del calendario del 2027-04-05 al 2027-04-09 en CSV, en Excel y en PDF
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(c, "calendario", f) for c in clientes for f in FORMATOS]
            # y la de los indicadores del mismo periodo en los tres formatos.
            respuestas += [_exportar(c, "indicadores", f) for c in clientes for f in FORMATOS]

        with fases.verificacion():
            # Ninguna de las 24 respuestas retorna código HTTP `200 OK`.
            assert len(respuestas) == 24 and 200 not in [r.status_code for r in respuestas]
            # Ninguna entrega un archivo adjunto
            assert not any(_es_archivo(r) for r in respuestas)
            # ni contiene el área `"Decanatura"`.
            assert not any("Decanatura" in _todo(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(*clientes)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, pablo], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_008_un_solo_bloque_bloqueado(fases):
    """[AC1-008] Semana con un solo bloque bloqueado."""
    from agenda.models import Bloqueo, Motivo
    from agenda.services import bloquear

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Un bloqueo vigente del martes 2027-04-06, solo del bloque de las 09:50, con el motivo Mantención.
        bloqueo = Bloqueo(desde=date(2027, 4, 6), hasta=date(2027, 4, 6),
                          bloque=_bloque(date(2027, 4, 6), "09:50"), motivo=Motivo.MANTENCION)
        bloquear(bloqueo, None)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            filas = _tabla(respuesta, "Fecha", "Inicio", "Término", "Área", "Estado")
            bloqueados = [tuple(f[:3]) for f in filas if f[4] == "Bloqueado"]

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El único bloque bloqueado del archivo es el del martes 2027-04-06 de 09:50 a 11:20.
            assert bloqueados == [("06/04/2027", "09:50", "11:20")]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
            type(bloqueo).objects.filter(pk=bloqueo.pk).delete()
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac1_009_bloque_bloqueado_que_despues_se_quito(fases):
    """[AC1-009] Bloque bloqueado que después se quitó de la jornada."""
    from agenda.models import Bloqueo, Motivo
    from agenda.services import bloquear, quitar

    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Un bloqueo vigente del martes 2027-04-06, solo del bloque de las 09:50, con el motivo Mantención.
        bloqueo = Bloqueo(desde=date(2027, 4, 6), hasta=date(2027, 4, 6),
                          bloque=_bloque(date(2027, 4, 6), "09:50"), motivo=Motivo.MANTENCION)
        bloquear(bloqueo, None)
        # Con el reloj en el martes 2027-04-20 a las 10:00, el bloque de las 09:50 de los martes quitado de la jornada.
        reloj.mover(date(2027, 4, 20))
        quitar(_bloque(date(2027, 4, 20), "09:50"), None)
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            pagina = client.get(url("panel_bloques"))
            respuesta = _exportar_periodo(client, pagina, "CSV", "2027-04-05", "2027-04-09")
            # y leer las filas del archivo.
            filas = _tabla(respuesta, "Fecha", "Inicio", "Término", "Área", "Estado")
            bloqueados = [tuple(f[:3]) for f in filas if f[4] == "Bloqueado"]

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo sigue mostrando bloqueado el martes 2027-04-06 de 09:50 a 11:20.
            assert ("06/04/2027", "09:50", "11:20") in bloqueados
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
            type(bloqueo).objects.filter(pk=bloqueo.pk).delete()
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC2 — Formatos de la exportación
# ---------------------------------------------------------------------------

def test_ac2_001_formatos_ofrecidos_en_las_dos_paginas(fases):
    """[AC2-001] Formatos ofrecidos en el calendario y en los indicadores (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/`
            pytest.skip("Pendiente de implementación")
            calendario = client.get(url("panel_bloques"))
            # y la página de indicadores,
            indicadores = _indicadores(client)
            # y leer los controles de exportación de cada una.
            del_calendario = _formatos(calendario, "calendario")
            de_indicadores = _formatos(indicadores, "indicadores")

        with fases.verificacion():
            # Las dos respuestas retornan código HTTP `200 OK`.
            assert [calendario.status_code, indicadores.status_code] == [200, 200]
            # El calendario ofrece exportar en `"CSV"`, en `"Excel"` y en `"PDF"`.
            assert {"CSV", "Excel", "PDF"} <= set(del_calendario)
            # Los indicadores ofrecen exportar en `"CSV"`, en `"Excel"` y en `"PDF"`.
            assert {"CSV", "Excel", "PDF"} <= set(de_indicadores)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea])


def test_ac2_002_csv_con_comas_y_tildes(fases):
    """[AC2-002] CSV con un área que tiene comas y tildes en su nombre."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Postgrado, Magíster y Doctorado"` y la solicitante Carla Soto de esa área.
        postgrado = crear_area("Postgrado, Magíster y Doctorado")
        carla = _persona("carla@uach.cl", "Carla", "Soto", areas=[postgrado])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Carla para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, carla, postgrado, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a CSV el calendario del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _exportar(client, "calendario")
            # y leer el archivo con un lector de CSV.
            celdas = [celda for fila in _filas(respuesta) for celda in fila]

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con el tipo de contenido `text/csv`
            assert _tipo(respuesta) == "text/csv"
            # y un archivo adjunto cuyo nombre termina en `.csv`.
            assert (_adjunto(respuesta) or "").endswith(".csv")
            # El contenido se decodifica como UTF-8.
            assert "Magíster" in _contenido(respuesta).decode("utf-8")
            # El nombre `"Postgrado, Magíster y Doctorado"` ocupa una sola celda.
            assert "Postgrado, Magíster y Doctorado" in celdas
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([carla, valeria, andrea], [postgrado])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_003_excel_con_datos_numericos(fases):
    """[AC2-003] Excel con los indicadores en celdas numéricas."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10", "09:50")
        # Una solicitud rechazada de Sofía para el lunes 2027-04-19, con el bloque de las 08:10.
        _rechazada(valeria, sofia, decanatura, date(2027, 4, 19), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a Excel los indicadores del 2027-04-05 al 2027-04-23
            pytest.skip("Pendiente de implementación")
            respuesta = _exportar(client, "indicadores", "excel", hasta="2027-04-23")
            # y abrir el archivo como un libro de Excel.
            filas = _celdas_excel(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con el tipo de contenido `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
            assert _tipo(respuesta) == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            # y un archivo adjunto cuyo nombre termina en `.xlsx`.
            assert (_adjunto(respuesta) or "").endswith(".xlsx")
            # El libro se abre y tiene una celda con el área `"Decanatura"`.
            fila = next((f for f in filas if f and f[0][0] == "Decanatura"), None)
            assert fila is not None, "El libro no tiene una fila de Decanatura"
            # En la fila de esa área, los 3 bloques solicitados y los 2 aprobados son celdas numéricas.
            assert [(texto, es_numero) for texto, es_numero, _ in fila[1:3]] == [("3", True), ("2", True)]
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_004_pdf_con_los_indicadores(fases):
    """[AC2-004] PDF con los indicadores de un área con tildes en su nombre."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
        jornada = _jornada(dias=[0], horas=("08:10", "09:50"))
        # Un área activa `"Educación Continua Online"` y la solicitante Sofía Solicitante de esa área.
        educacion = crear_area("Educación Continua Online")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 5), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a PDF los indicadores del 2027-04-05 al 2027-04-23
            pytest.skip("Pendiente de implementación")
            respuesta = _exportar(client, "indicadores", "pdf", hasta="2027-04-23")
            # y extraer el texto del archivo.
            texto = _texto_pdf(respuesta)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`
            assert respuesta.status_code == 200
            # con el tipo de contenido `application/pdf`.
            assert _tipo(respuesta) == "application/pdf"
            # El contenido empieza con `%PDF`.
            assert _contenido(respuesta).startswith(b"%PDF")
            # El texto incluye el área `"Educación Continua Online"`, con su tilde,
            assert "Educación Continua Online" in " ".join(texto.split())
            # y la tasa de ocupación, `33 %`.
            assert _tasa(respuesta) == "33 %"
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_005_texto_que_empieza_como_formula(fases):
    """[AC2-005] Área y motivo que empiezan como una fórmula."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa llamada `=HYPERLINK("http://ejemplo.cl","Ver")` y la solicitante Sofía Solicitante de esa área.
        formula = crear_area('=HYPERLINK("http://ejemplo.cl","Ver")')
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[formula])
        # Otra área activa llamada `@SUM(1+1)`, también de Sofía.
        arroba = crear_area("@SUM(1+1)")
        sofia.areas.add(arroba)
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10 y el motivo `=1+1 para el curso`.
        _confirmada(valeria, sofia, formula, date(2027, 4, 5), "08:10", motivo="=1+1 para el curso")
        # Una reserva confirmada de Sofía para el martes 2027-04-06, con el bloque de las 08:10 y el área `@SUM(1+1)`.
        _confirmada(valeria, sofia, arroba, date(2027, 4, 6), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a CSV y a Excel el calendario del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            archivos = [_exportar(client, "calendario", f) for f in ("csv", "excel")]
            # y los indicadores del mismo periodo,
            archivos += [_exportar(client, "indicadores", f) for f in ("csv", "excel")]
            # y leer las celdas de los cuatro archivos.
            en_csv = [celda for r in archivos[::2] for fila in _filas(r) for celda in fila]
            en_excel = [celda for r in archivos[1::2] for fila in _celdas_excel(r) for celda in fila]

        with fases.verificacion():
            # Las cuatro respuestas retornan código HTTP `200 OK`.
            assert [r.status_code for r in archivos] == [200] * 4
            # Ninguna celda de los dos CSV empieza con `=`, `+` ni `@`.
            assert [celda for celda in en_csv if celda.startswith(("=", "+", "@"))] == []
            # Ninguna celda de los dos Excel es una fórmula.
            assert [texto for texto, _, es_formula in en_excel if es_formula] == []
            # Los cuatro archivos muestran como texto los nombres de las dos áreas.
            nombres = ('=HYPERLINK("http://ejemplo.cl","Ver")', "@SUM(1+1)")
            assert all(nombre in _texto(r) for r in archivos for nombre in nombres)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([sofia, valeria, andrea], [formula, arroba])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac2_006_formato_que_no_existe(fases):
    """[AC2-006] Formato manipulado en la petición."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, pedir la exportación del calendario del 2027-04-05 al 2027-04-09 con el formato `exe`
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(client, "calendario", "exe")]
            # y con el formato vacío.
            respuestas.append(_exportar(client, "calendario", ""))

        with fases.verificacion():
            # Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
            assert [r.status_code for r in respuestas if r.status_code >= 500] == []
            # Ninguna entrega un archivo adjunto.
            assert not any(_es_archivo(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea])


def test_ac2_007_formato_que_no_existe_en_los_indicadores(fases):
    """[AC2-007] Formato manipulado al exportar los indicadores."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, pedir la exportación de los indicadores del 2027-04-05 al 2027-04-09 con el formato `exe`
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(client, "indicadores", "exe")]
            # y con el formato vacío.
            respuestas.append(_exportar(client, "indicadores", ""))

        with fases.verificacion():
            # Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
            assert [r.status_code for r in respuestas if r.status_code >= 500] == []
            # Ninguna entrega un archivo adjunto.
            assert not any(_es_archivo(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea])


# ---------------------------------------------------------------------------
# AC3 — Filtros aplicados en pantalla
# ---------------------------------------------------------------------------

def test_ac3_001_indicadores_con_rango_y_area(fases):
    """[AC3-001] Indicadores exportados con un rango de fechas y un área elegidos (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 12), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`,
            pytest.skip("Pendiente de implementación")
            pagina = _indicadores(client, desde="2027-04-05", hasta="2027-04-09", area=decanatura.pk)
            # exportar a CSV con el control de esa misma página
            respuesta = _exportar_filtrada(client, pagina, "CSV")
            # y leer las filas del archivo.
            tasa, ranking = _tasa(respuesta), _ranking(respuesta)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # La tasa de ocupación del archivo es `10 %`: 1 bloque ocupado de 10.
            assert tasa == "10 %"
            # En el ranking, `"Decanatura"` tiene 1 bloque solicitado y 1 aprobado.
            assert ranking.get("Decanatura") == (1, 1)
            # El archivo no nombra el área `"Educación Continua Online"`.
            assert "Educación Continua Online" not in _texto(respuesta)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_002_filtros_que_cambian_entre_exportaciones(fases):
    """[AC3-002] Área cambiada entre dos exportaciones."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores del 2027-04-05 al 2027-04-09 con el área `"Decanatura"`
            pytest.skip("Pendiente de implementación")
            primera = _indicadores(client, desde="2027-04-05", hasta="2027-04-09", area=decanatura.pk)
            # y, en otra pestaña, la del mismo periodo con el área `"Educación Continua Online"`.
            segunda = _indicadores(client, desde="2027-04-05", hasta="2027-04-09", area=educacion.pk)
            # Exportar a CSV desde la segunda pestaña
            de_segunda = _exportar_filtrada(client, segunda, "CSV")
            # y después desde la primera.
            de_primera = _exportar_filtrada(client, primera, "CSV")

        with fases.verificacion():
            # Las dos exportaciones retornan código HTTP `200 OK`.
            assert [de_segunda.status_code, de_primera.status_code] == [200, 200]
            # El archivo de la segunda pestaña tiene la tasa `20 %` y nombra solo a `"Educación Continua Online"`.
            assert _tasa(de_segunda) == "20 %"
            assert set(_ranking(de_segunda)) == {"Educación Continua Online"}
            assert "Decanatura" not in _texto(de_segunda)
            # El archivo de la primera pestaña tiene la tasa `10 %` y nombra solo a `"Decanatura"`.
            assert _tasa(de_primera) == "10 %"
            assert set(_ranking(de_primera)) == {"Decanatura"}
            assert "Educación Continua Online" not in _texto(de_primera)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_003_filtros_sin_coincidencias(fases):
    """[AC3-003] Filtros que no coinciden con ningún dato."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a CSV los indicadores del 2027-04-05 al 2027-04-09 con el área `"Educación Continua Online"`
            pytest.skip("Pendiente de implementación")
            indicadores = _exportar(client, "indicadores", area=educacion.pk)
            # y el calendario del 2027-04-19 al 2027-04-23.
            calendario = _exportar(client, "calendario", desde="2027-04-19", hasta="2027-04-23")

        with fases.verificacion():
            # Las dos exportaciones retornan código HTTP `200 OK` con un archivo CSV adjunto.
            assert [r.status_code for r in (indicadores, calendario)] == [200, 200]
            assert all(_tipo(r) == CSV and _adjunto(r) is not None for r in (indicadores, calendario))
            # El archivo de los indicadores tiene la tasa `0 %`
            assert _tasa(indicadores) == "0 %"
            # y no nombra el área `"Decanatura"`.
            assert "Decanatura" not in _texto(indicadores)
            # El archivo del calendario no tiene ninguna reserva.
            assert _reservas(calendario) == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_004_filtros_con_valores_manipulados(fases):
    """[AC3-004] Filtros con valores manipulados en la petición de exportar."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Sofía para el lunes 2027-05-10, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 5, 10), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, pedir la exportación a CSV de los indicadores con el inicio `2027-13-45`, que no es una fecha,
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(client, "indicadores", desde="2027-13-45")]
            # con el periodo invertido, del 2027-04-09 al 2027-04-05,
            respuestas.append(_exportar(client, "indicadores", desde="2027-04-09", hasta="2027-04-05"))
            # con el identificador de un área que no existe
            respuestas.append(_exportar(client, "indicadores", area=decanatura.pk + 999999))
            # y con el área `abc`, que no es un identificador.
            respuestas.append(_exportar(client, "indicadores", area="abc"))

        with fases.verificacion():
            # Ninguna de las cuatro respuestas retorna un error del servidor (`5xx`).
            assert [r.status_code for r in respuestas if r.status_code >= 500] == []
            # Ninguna contiene el área `"Decanatura"` en un archivo adjunto.
            assert not any(_es_archivo(r) and "Decanatura" in _texto(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac3_005_periodo_del_calendario_manipulado(fases):
    """[AC3-005] Periodo manipulado al exportar el calendario."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Sofía para el lunes 2027-05-10, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 5, 10), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, pedir la exportación a CSV del calendario con el inicio `2027-13-45`, que no es una fecha,
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(client, "calendario", desde="2027-13-45")]
            # y con el periodo invertido, del 2027-04-09 al 2027-04-05.
            respuestas.append(_exportar(client, "calendario", desde="2027-04-09", hasta="2027-04-05"))

        with fases.verificacion():
            # Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
            assert [r.status_code for r in respuestas if r.status_code >= 500] == []
            # Ninguna contiene el área `"Decanatura"` en un archivo adjunto.
            assert not any(_es_archivo(r) and "Decanatura" in _texto(r) for r in respuestas)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC4 — Fecha de generación y periodo cubierto
# ---------------------------------------------------------------------------

def test_ac4_001_fecha_y_periodo_en_cada_archivo(fases):
    """[AC4-001] Fecha de generación y periodo en los tres formatos (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar el calendario del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
            pytest.skip("Pendiente de implementación")
            calendarios = [_exportar(client, "calendario", f) for f in FORMATOS]
            # y los indicadores del mismo periodo a los tres formatos,
            indicadores = [_exportar(client, "indicadores", f) for f in FORMATOS]
            # y leer el contenido de los seis archivos.
            generados = [_generado(r) for r in calendarios + indicadores]
            periodos = [_periodo(r) for r in calendarios + indicadores]

        with fases.verificacion():
            # Las seis exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in calendarios + indicadores] == [200] * 6
            # Los seis archivos incluyen la fecha de generación, `03/05/2027`,
            assert generados == ["03/05/2027"] * 6
            # el inicio del periodo, `05/04/2027`,
            assert [inicio for inicio, _ in periodos] == ["05/04/2027"] * 6
            # y su término, `09/04/2027`.
            assert [termino for _, termino in periodos] == ["09/04/2027"] * 6
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac4_002_fecha_de_generacion_nocturna(fases):
    """[AC4-002] Fecha de una exportación nocturna."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
        reloj.mover(date(2027, 5, 3), time(23, 30))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar el calendario del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
            pytest.skip("Pendiente de implementación")
            archivos = [_exportar(client, "calendario", f) for f in FORMATOS]
            # y leer el contenido de los tres archivos.
            textos = [_texto(r) for r in archivos]

        with fases.verificacion():
            # Las tres exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in archivos] == [200] * 3
            # Los tres archivos incluyen la fecha de generación `03/05/2027`.
            assert [_generado(r) for r in archivos] == ["03/05/2027"] * 3
            # Ninguno incluye la fecha `04/05/2027`, que es la de ese momento en UTC.
            assert not any("04/05/2027" in texto for texto in textos)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac4_003_periodo_sin_elegir_fechas(fases):
    """[AC4-003] Exportación sin haber elegido un periodo."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj = _Reloj(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir la página de indicadores sin elegir un periodo,
            pytest.skip("Pendiente de implementación")
            pagina = _indicadores(client)
            # exportar a CSV desde esa página
            respuesta = _exportar_filtrada(client, pagina, "CSV")
            # y leer el contenido del archivo.
            periodo = _periodo(respuesta)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
            assert respuesta.status_code == 200 and _tipo(respuesta) == CSV and _adjunto(respuesta) is not None
            # El archivo incluye la fecha de inicio y la de término del periodo que cubre,
            assert None not in periodo, "El archivo no dice qué periodo cubre"
            # que son las mismas que muestra la página.
            assert list(periodo) == _periodo_de_pagina(pagina)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar la administradora de prueba.
            _limpiar([andrea])


def test_ac4_004_fecha_nocturna_de_los_indicadores(fases):
    """[AC4-004] Fecha nocturna de los indicadores."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
        reloj.mover(date(2027, 5, 3), time(23, 30))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar los indicadores del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
            pytest.skip("Pendiente de implementación")
            archivos = [_exportar(client, "indicadores", f) for f in FORMATOS]
            # y leer el contenido de los tres archivos.
            textos = [_texto(r) for r in archivos]

        with fases.verificacion():
            # Las tres exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in archivos] == [200] * 3
            # Los tres archivos incluyen la fecha de generación `03/05/2027`.
            assert [_generado(r) for r in archivos] == ["03/05/2027"] * 3
            # Ninguno incluye la fecha `04/05/2027`, que es la de ese momento en UTC.
            assert not any("04/05/2027" in texto for texto in textos)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC5 — Datos personales fuera de la pantalla
# ---------------------------------------------------------------------------

def test_ac5_001_datos_personales_del_calendario(fases):
    """[AC5-001] Calendario con una reserva que tiene un acompañante (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área, con el correo `sofia.solicitante@uach.cl`.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia.solicitante@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10 y la acompañante Marcela Rivas, `marcela.rivas@ejemplo.cl`.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10",
                    acompanante=("Marcela Rivas", "marcela.rivas@ejemplo.cl"))
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` en la semana del 2027-04-05
            pytest.skip("Pendiente de implementación")
            pantalla = client.get(url("panel_bloques", vista="semana", desde="2027-04-05")).content.decode("utf-8")
            # y exportar el periodo del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF.
            archivos = [_exportar(client, "calendario", f) for f in FORMATOS]
            # Leer el contenido completo de los tres archivos, con las hojas y columnas ocultas del Excel.
            contenidos = [_todo(r) for r in archivos]

        with fases.verificacion():
            # Las tres exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in archivos] == [200] * 3
            # Ningún archivo incluye el nombre o el correo de Sofía si el calendario no lo muestra.
            de_sofia = [d for d in ("Sofía", "sofia.solicitante@uach.cl") if d not in pantalla]
            assert [d for d in de_sofia for contenido in contenidos if d in contenido] == []
            # Ningún archivo incluye el nombre o el correo de Marcela si el calendario no lo muestra.
            de_marcela = [d for d in ("Marcela", "Rivas", "marcela.rivas@ejemplo.cl") if d not in pantalla]
            assert [d for d in de_marcela for contenido in contenidos if d in contenido] == []
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac5_002_datos_personales_de_los_indicadores(fases):
    """[AC5-002] Indicadores de un periodo con reservas de una persona identificable."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área, con el correo `sofia.solicitante@uach.cl`.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia.solicitante@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar los indicadores del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF.
            pytest.skip("Pendiente de implementación")
            archivos = [_exportar(client, "indicadores", f) for f in FORMATOS]
            # Leer el contenido completo de los tres archivos, con las hojas y columnas ocultas del Excel.
            contenidos = [_todo(r) for r in archivos]

        with fases.verificacion():
            # Las tres exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in archivos] == [200] * 3
            # Ninguno de los tres archivos incluye el nombre `"Sofía"`, con su apellido o sin él,
            assert not any("Sofía" in contenido for contenido in contenidos)
            # ni el correo `sofia.solicitante@uach.cl`.
            assert not any("sofia.solicitante@uach.cl" in contenido for contenido in contenidos)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC6 — Registro de cada exportación
# ---------------------------------------------------------------------------

def test_ac6_001_registro_de_una_exportacion(fases):
    """[AC6-001] Registro de una exportación del calendario (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a CSV el calendario del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            respuesta = _exportar(client, "calendario")
            # y leer el registro de exportaciones.
            registro = _registro(client)

        with fases.verificacion():
            # La exportación retorna código HTTP `200 OK`.
            assert respuesta.status_code == 200
            # El registro tiene una sola exportación,
            assert len(registro) == 1
            usuario, fecha, contenido = registro[0]
            # hecha por Andrea Muñoz
            assert "Andrea Muñoz" in usuario
            # el 2027-05-03 a las 10:00.
            assert fecha == "03/05/2027 10:00"
            # Su contenido dice que es el calendario,
            assert "Calendario" in contenido
            # del 2027-04-05 al 2027-04-09,
            assert "05/04/2027 a 09/04/2027" in contenido
            # en CSV.
            assert "CSV" in contenido
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac6_002_registro_de_varias_exportaciones(fases):
    """[AC6-002] Exportación repetida y exportación de otra administradora."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)
        # La administradora Beatriz Rojas con la sesión iniciada en otro cliente HTTP.
        beatriz = _persona("beatriz@uach.cl", "Beatriz", "Rojas", rol="ADMINISTRADOR")
        client_beatriz = cliente(beatriz)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar dos veces a CSV el calendario del 2027-04-05 al 2027-04-09.
            pytest.skip("Pendiente de implementación")
            respuestas = [_exportar(client, "calendario") for _ in range(2)]
            # Como Beatriz, exportar a PDF los indicadores del mismo periodo con el área `"Decanatura"`.
            respuestas.append(_exportar(client_beatriz, "indicadores", "pdf", area=decanatura.pk))
            # Leer el registro de exportaciones.
            registro = _registro(client)

        with fases.verificacion():
            # Las tres exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in respuestas] == [200] * 3
            # El registro tiene tres exportaciones.
            assert len(registro) == 3
            # Dos son de Andrea Muñoz, del calendario en CSV.
            de_andrea = [contenido for usuario, _, contenido in registro if "Andrea Muñoz" in usuario]
            assert len(de_andrea) == 2 and all("Calendario" in c and "CSV" in c for c in de_andrea)
            # Una es de Beatriz Rojas, de los indicadores en PDF
            de_beatriz = [contenido for usuario, _, contenido in registro if "Beatriz Rojas" in usuario]
            assert len(de_beatriz) == 1 and "Indicadores" in de_beatriz[0] and "PDF" in de_beatriz[0]
            # con el área `"Decanatura"`.
            assert "Decanatura" in de_beatriz[0]
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, client_beatriz)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea, beatriz], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


def test_ac6_003_peticiones_que_no_exportan(fases):
    """[AC6-003] Peticiones que no entregan un archivo."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
        decanatura = crear_area("Decanatura")
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[decanatura])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, sofia, decanatura, date(2027, 4, 5), "08:10")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)
        # La validadora Valeria con la sesión iniciada en otro cliente HTTP.
        client_valeria = cliente(valeria)

    try:
        with fases.ejecucion():
            # Como Andrea, abrir el calendario `/configuracion/bloques/` y la página de indicadores sin exportar,
            pytest.skip("Pendiente de implementación")
            client.get(url("panel_bloques"))
            _indicadores(client)
            # y pedir la exportación del calendario del 2027-04-05 al 2027-04-09 con el formato `exe`, que no existe.
            respuestas = [_exportar(client, "calendario", "exe")]
            # Como Valeria, pedir la exportación a CSV del calendario del 2027-04-05 al 2027-04-09.
            respuestas.append(_exportar(client_valeria, "calendario"))
            # Leer el registro de exportaciones.
            registro = _registro(client)

        with fases.verificacion():
            # Las dos peticiones de exportar no entregan un archivo adjunto.
            assert not any(_es_archivo(r) for r in respuestas)
            # El registro no tiene ninguna exportación.
            assert registro == []
    finally:
        with fases.teardown():
            # Cerrar la sesión de los clientes HTTP.
            cerrar(client, client_valeria)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y el área de prueba.
            _limpiar([sofia, valeria, andrea], [decanatura])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)


# ---------------------------------------------------------------------------
# AC7 — Separación de la historia por formato
# ---------------------------------------------------------------------------

def test_ac7_001_mismos_datos_en_los_tres_formatos(fases):
    """[AC7-001] Mismos datos en los tres formatos con los mismos filtros (Happy Path)."""
    with fases.setup():
        # Reloj fijado en el lunes 2027-03-01 a las 10:00.
        reloj = _Reloj(date(2027, 3, 1))
        # La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
        jornada = _jornada(dias=range(5), horas=("08:10", "09:50"))
        # Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
        decanatura, educacion = crear_area("Decanatura"), crear_area("Educación Continua Online")
        bruno = _persona("bruno@uach.cl", "Bruno", "Díaz", areas=[decanatura])
        sofia = _persona("sofia@uach.cl", "Sofía", "Solicitante", areas=[educacion])
        # La validadora Valeria Vidal.
        valeria = _persona("valeria@uach.cl", "Valeria", "Vidal", rol="VALIDADOR")
        # Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 5), "08:10")
        # Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
        _confirmada(valeria, bruno, decanatura, date(2027, 4, 12), "08:10", "09:50")
        # Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
        _confirmada(valeria, sofia, educacion, date(2027, 4, 6), "08:10", "09:50")
        # Reloj fijado en el lunes 2027-05-03 a las 10:00.
        reloj.mover(date(2027, 5, 3))
        # La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
        andrea = _persona("andrea@uach.cl", "Andrea", "Muñoz", rol="ADMINISTRADOR")
        client = cliente(andrea)

    try:
        with fases.ejecucion():
            # Como Andrea, exportar a CSV, a Excel y a PDF el calendario del 2027-04-05 al 2027-04-09
            pytest.skip("Pendiente de implementación")
            calendarios = [_exportar(client, "calendario", f) for f in FORMATOS]
            # y los indicadores del mismo periodo con el área `"Decanatura"`,
            indicadores = [_exportar(client, "indicadores", f, area=decanatura.pk) for f in FORMATOS]
            # y leer el contenido de los seis archivos.
            reservas = [_reservas(r) for r in calendarios]

        with fases.verificacion():
            # Las seis exportaciones retornan código HTTP `200 OK`.
            assert [r.status_code for r in calendarios + indicadores] == [200] * 6
            # Los tres archivos del calendario tienen la reserva de `"Decanatura"` del lunes 2027-04-05 a las 08:10
            assert all(("05/04/2027", "08:10", "09:40", "Decanatura") in r for r in reservas)
            # y las dos de `"Educación Continua Online"` del martes 2027-04-06, a las 08:10 y a las 09:50.
            assert all(("06/04/2027", "08:10", "09:40", "Educación Continua Online") in r for r in reservas)
            assert all(("06/04/2027", "09:50", "11:20", "Educación Continua Online") in r for r in reservas)
            # Ninguno de los tres tiene una reserva del lunes 2027-04-12.
            assert not any(fecha == "12/04/2027" for r in reservas for fecha, *_ in r)
            # Los tres archivos de los indicadores tienen la tasa `10 %`
            assert [_tasa(r) for r in indicadores] == ["10 %"] * 3
            # y no nombran el área `"Educación Continua Online"`.
            assert not any("Educación Continua Online" in _texto(r) for r in indicadores)
    finally:
        with fases.teardown():
            # Cerrar la sesión del cliente HTTP.
            cerrar(client)
            # Restaurar el reloj.
            reloj.stop()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba.
            _limpiar([bruno, sofia, valeria, andrea], [decanatura, educacion])
            # Restaurar la jornada semanal que venía en la base.
            _restaurar_jornada(jornada)
