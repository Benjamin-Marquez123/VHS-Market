from django import forms

from cuentas.forms import estilizar


class FiltroFechasForm(forms.Form):
    desde = forms.DateField(required=False, label="Desde", widget=forms.DateInput(attrs={"type": "date"}))
    hasta = forms.DateField(required=False, label="Hasta", widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        estilizar(self)

    def clean(self):
        datos = super().clean()
        d, h = datos.get("desde"), datos.get("hasta")
        if d and h and d > h:
            raise forms.ValidationError("La fecha «Desde» no puede ser posterior a «Hasta».")
        return datos
