from django import forms

from .models import Parametros

# Etiqueta, controles y descripción de cada fila del panel. La descripción dice
# qué hace el sistema con el valor; de dónde salió el número lo cuenta
# `models.py`.
SECCIONES = [
    ("Recepción de solicitudes", [
        ("Límite para pedir", ["pedir_dia", "pedir_hora"],
         "Pasado ese momento la fecha más cercana que se puede pedir se corre una "
         "semana. Las solicitudes que ya llegaron se resuelven igual."),
        ("Desfase mínimo", ["semanas_desfase"],
         "Semanas completas entre la solicitud y la fecha pedida. Con 1, lo que se "
         "pide esta semana es para dentro de dos."),
        ("Anticipación máxima", ["meses_anticipacion"],
         "Si la primera fecha disponible es de octubre, con 4 meses se puede pedir hasta fines de febrero."),
    ]),
    ("Reserva", [
        ("Confirmación previa", ["plazo_confirmacion_dias"],
         "Cuándo se le pide al solicitante que confirme su asistencia. Si no responde, "
         "el bloque se libera."),
        ("Tope mensual por persona", ["tope_mensual"],
         "Por encima del tope la solicitud no se rechaza: llega marcada al validador, "
         "que decide si lo respeta."),
        ("Bloques por solicitud", ["max_bloques_solicitud"],
         "Una solicitud genera un ticket por cada bloque que pide. Por encima de este "
         "número también llega marcada."),
    ]),
    ("Cierre y sanciones", [
        ("Inasistencias para sancionar", ["inasistencias_para_sancion"],
         "Inasistencias desde su última sanción con las que la pestaña Sanciones marca "
         "a una persona. Por ahora la sanción la aplica el administrador desde ahí."),
        ("Duración de la sanción", ["dias_sancion"],
         "Cuánto impide pedir nuevas reservas, contando el día de inicio. Es lo que "
         "propone la pestaña Sanciones. No cancela las que ya estaban aprobadas."),
    ]),
    ("Acceso", [
        ("Intentos antes de bloquear", ["intentos_maximos"],
         "Contraseñas erradas seguidas que bloquean la cuenta."),
        ("Duración del bloqueo", ["minutos_bloqueo"],
         "Cuánto dura ese bloqueo. Es temporal para que nadie pueda dejar a otra persona "
         "fuera del sistema a propósito."),
    ]),
]

# Va pegada al último control de la fila, porque "8" no dice nada y "8 bloques" sí.
UNIDADES = {
    "meses_anticipacion": "meses",
    "semanas_desfase": "semanas",
    "plazo_confirmacion_dias": "días antes",
    "tope_mensual": "bloques al mes",
    "max_bloques_solicitud": "bloques",
    "inasistencias_para_sancion": "inasistencias",
    "dias_sancion": "días",
    "intentos_maximos": "intentos",
    "minutos_bloqueo": "minutos",
}


class TextoLargo(forms.CharField):
    """El navegador manda los saltos de línea del textarea como CRLF. Sin pasarlos
    a LF, el texto guardado nunca es igual al enviado y cada guardado anota en la
    bitácora un cambio de términos que nadie hizo."""

    def to_python(self, value):
        value = super().to_python(value)
        return value.replace("\r\n", "\n") if value else value

    def has_changed(self, initial, data):
        # Lo guardado antes de este arreglo puede tener CRLF.
        return super().has_changed(self.to_python(initial), data)


class ParametrosForm(forms.ModelForm):
    """Un campo por parámetro. Los `min`/`max` del HTML salen de los validadores
    del modelo, así que el rango se escribe una vez y manda el del servidor."""

    class Meta:
        model = Parametros
        fields = "__all__"
        field_classes = {"terminos": TextoLargo}
        widgets = {
            # `aria-label` porque comparte fila con el día y el <label> visible
            # es de ese. Sin `format` el value sale con segundos y hay
            # navegadores que lo descartan.
            "pedir_hora": forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time", "step": 900, "aria-label": "Hora límite para pedir"},
            ),
            "terminos": forms.Textarea(attrs={"rows": 8}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lo guardado, tal como lo dibuja el campo: la pestaña marca lo que
        # cambió y lo deshace también cuando vuelve con un error.
        for nombre, campo in self.fields.items():
            valor = campo.widget.format_value(self[nombre].initial)
            if isinstance(valor, list):
                valor = valor[0] if valor else None
            campo.widget.attrs["data-guardado"] = valor or ""

    def secciones(self):
        """Las filas listas para dibujar. `terminos` no está acá porque es un
        texto largo y ocupa su propia tarjeta."""
        return [
            (titulo, [self._fila(*fila) for fila in filas])
            for titulo, filas in SECCIONES
        ]

    def _fila(self, etiqueta, campos, detalle):
        return {
            "etiqueta": etiqueta,
            "campos": [self[campo] for campo in campos],
            "unidad": UNIDADES.get(campos[-1], ""),
            "detalle": detalle,
            "errores": [error for campo in campos for error in self[campo].errors],
        }
