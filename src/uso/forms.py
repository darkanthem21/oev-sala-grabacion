from django import forms

from personas.models import Area

from .indicadores import periodo_por_defecto
from .services import ESTADOS_SANCION


class FiltroSancionesForm(forms.Form):
    """US-12 AC2: los filtros del listado de Sanciones.

    Por GET, como el historial de US-11: la dirección se puede compartir y la
    paginación los conserva. Todos son opcionales.
    """

    texto = forms.CharField(label="Persona", required=False, max_length=100,
                            widget=forms.TextInput(attrs={"placeholder": "Nombre o correo", "type": "search"}))
    # Las inactivas también: quien está en una sigue teniendo su historial.
    area = forms.ModelChoiceField(queryset=Area.objects.all(), label="Unidad", required=False, empty_label="Todas")
    estado = forms.ChoiceField(label="Estado de la sanción", required=False,
                               choices=[("", "Todos"), *ESTADOS_SANCION.items()])

    def datos(self):
        """Los filtros válidos; uno mal escrito se ignora y el formulario lo
        marca, en vez de dejar la tabla vacía."""
        self.is_valid()
        return {campo: self.cleaned_data.get(campo) for campo in ("area", "estado", "texto")}


class FiltroIndicadoresForm(forms.Form):
    """US-18 AC5: el período y la unidad del dashboard, por GET para que la
    dirección se pueda compartir. Sin fechas, el mes en curso."""

    desde = forms.DateField(label="Desde", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    hasta = forms.DateField(label="Hasta", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    area = forms.ModelChoiceField(queryset=Area.objects.all(), label="Unidad", required=False, empty_label="Todas")

    def __init__(self, data, hoy=None, **kwargs):
        # Las fechas que faltan se completan antes de ligar el formulario, para
        # que los campos muestren el período que se está viendo.
        self.por_defecto = periodo_por_defecto(hoy)
        data = data.copy()
        for campo, valor in zip(("desde", "hasta"), self.por_defecto):
            if not data.get(campo):
                data[campo] = valor.isoformat()
        super().__init__(data, **kwargs)

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta:
            if hasta < desde:
                self.add_error("hasta", "Tiene que ser igual o posterior a Desde.")
            elif desde.year < 2000 or hasta.year > 2100:
                self.add_error("hasta", "Elige fechas entre 2000 y 2100.")
            elif (hasta - desde).days >= 366:
                self.add_error("hasta", "El período puede tener como máximo 366 días.")
        return datos

    def periodo(self):
        """(desde, hasta, área). Con un campo que no sirve se muestra el mes en
        curso y el formulario marca el error, en vez de dejar el dashboard
        vacío."""
        if not self.is_valid():
            return (*self.por_defecto, self.cleaned_data.get("area"))
        return self.cleaned_data["desde"], self.cleaned_data["hasta"], self.cleaned_data["area"]
