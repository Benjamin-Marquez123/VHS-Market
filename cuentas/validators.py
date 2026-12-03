import re

from django.core.exceptions import ValidationError


class ComplejidadPasswordValidator:
    """RF-01: la contraseña debe incluir al menos una mayúscula y un símbolo."""

    def validate(self, password, user=None):
        errores = []
        if not re.search(r"[A-ZÁÉÍÓÚÑ]", password):
            errores.append(ValidationError("La contraseña debe incluir al menos una letra mayúscula.", code="sin_mayuscula"))
        if not re.search(r"[^\w\s]|_", password):
            errores.append(ValidationError("La contraseña debe incluir al menos un símbolo (por ejemplo ! @ # $ %).", code="sin_simbolo"))
        if errores:
            raise ValidationError(errores)

    def get_help_text(self):
        return "Debe incluir al menos una mayúscula y un símbolo."
