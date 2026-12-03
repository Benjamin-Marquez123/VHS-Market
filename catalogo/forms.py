from django import forms

from cuentas.forms import estilizar

from .models import Categoria, CintaVHS


class CintaForm(forms.ModelForm):
    categorias = forms.ModelMultipleChoiceField(
        queryset=Categoria.objects.none(), required=False,
        widget=forms.CheckboxSelectMultiple, label="Categorías",
    )
    precio = forms.IntegerField(min_value=1, max_value=99_999_999, label="Precio (CLP)")

    class Meta:
        model = CintaVHS
        fields = ("nombre", "descripcion", "precio", "imagen", "categorias")
        widgets = {
            "descripcion": forms.Textarea(attrs={"rows": 4}),
            "imagen": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo categorías activas (más las que la cinta ya tenga asignadas al editar)
        qs = Categoria.objects.filter(activa=True)
        if self.instance.pk:
            qs = Categoria.objects.filter(activa=True) | self.instance.categorias.all()
        self.fields["categorias"].queryset = qs.distinct().order_by("nombre")
        estilizar(self)

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if not nombre:
            raise forms.ValidationError("El nombre es obligatorio.")
        return nombre
