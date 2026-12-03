from django import forms

from catalogo.models import Categoria
from cuentas.forms import FormularioEstilizado


class RetiroForm(FormularioEstilizado, forms.Form):
    motivo = forms.CharField(
        label="Motivo del retiro", min_length=5, max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )


class CategoriaForm(FormularioEstilizado, forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ("nombre", "descripcion")
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 2})}
