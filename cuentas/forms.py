from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm

from .models import Usuario


def estilizar(form):
    """Aplica clases de Bootstrap a los campos de texto/selección."""
    for campo in form.fields.values():
        if isinstance(campo.widget, (forms.CheckboxSelectMultiple, forms.CheckboxInput, forms.FileInput)):
            continue
        campo.widget.attrs.setdefault("class", "form-control")


class FormularioEstilizado:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        estilizar(self)


class RegistroForm(FormularioEstilizado, forms.ModelForm):
    password1 = forms.CharField(
        label="Contraseña", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Repite la contraseña", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = Usuario
        fields = ("nombre", "apellido", "correo")

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if Usuario.objects.filter(correo__iexact=correo).exists():
            raise forms.ValidationError("Ya existe una cuenta con este correo.")
        return correo

    def clean(self):
        datos = super().clean()
        p1, p2 = datos.get("password1"), datos.get("password2")
        if p1 and p2:
            if p1 != p2:
                self.add_error("password2", "Las contraseñas no coinciden.")
            else:
                usuario_temporal = Usuario(
                    nombre=datos.get("nombre", ""), apellido=datos.get("apellido", ""),
                    correo=datos.get("correo", ""),
                )
                try:
                    password_validation.validate_password(p1, usuario_temporal)
                except forms.ValidationError as e:
                    self.add_error("password1", e)
        return datos

    def save(self, commit=True):
        return Usuario.objects.create_user(
            correo=self.cleaned_data["correo"],
            password=self.cleaned_data["password1"],
            nombre=self.cleaned_data["nombre"],
            apellido=self.cleaned_data["apellido"],
        )


class LoginForm(FormularioEstilizado, AuthenticationForm):
    username = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}),
    )
    error_messages = {
        "invalid_login": "Correo o contraseña incorrectos.",
        "inactive": "Esta cuenta está desactivada.",
    }

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()


class PerfilForm(FormularioEstilizado, forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ("nombre", "apellido")


class SolicitudRecuperacionForm(FormularioEstilizado, forms.Form):
    correo = forms.EmailField(label="Correo de tu cuenta")


class NuevaPasswordForm(FormularioEstilizado, forms.Form):
    password1 = forms.CharField(
        label="Nueva contraseña", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Confirma la nueva contraseña", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def __init__(self, usuario, *args, **kwargs):
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean(self):
        datos = super().clean()
        p1, p2 = datos.get("password1"), datos.get("password2")
        if p1 and p2:
            if p1 != p2:
                self.add_error("password2", "Las contraseñas no coinciden.")
            else:
                try:
                    password_validation.validate_password(p1, self.usuario)
                except forms.ValidationError as e:
                    self.add_error("password1", e)
        return datos


class CambiarPasswordForm(FormularioEstilizado, PasswordChangeForm):
    pass
