from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Usuario


class PasswordTests(TestCase):
    def test_rechaza_sin_mayuscula(self):
        with self.assertRaises(ValidationError):
            validate_password("minuscula!123")

    def test_rechaza_sin_simbolo(self):
        with self.assertRaises(ValidationError):
            validate_password("SinSimbolo123")

    def test_rechaza_corta(self):
        with self.assertRaises(ValidationError):
            validate_password("Ab!1")

    def test_acepta_valida(self):
        validate_password("Cinta#VHS2026")


class RegistroTests(TestCase):
    def test_registro_crea_usuario_con_hash(self):
        r = self.client.post(reverse("cuentas:registro"), {
            "nombre": "Ana", "apellido": "Pérez", "correo": "Ana@Correo.cl",
            "password1": "Cinta#VHS2026", "password2": "Cinta#VHS2026",
        })
        self.assertEqual(r.status_code, 302)
        u = Usuario.objects.get(correo="ana@correo.cl")
        self.assertNotEqual(u.password, "Cinta#VHS2026")
        self.assertTrue(u.check_password("Cinta#VHS2026"))

    def test_correo_unico(self):
        Usuario.objects.create_user("a@a.cl", "Cinta#VHS2026", nombre="A", apellido="B")
        r = self.client.post(reverse("cuentas:registro"), {
            "nombre": "X", "apellido": "Y", "correo": "A@a.cl",
            "password1": "Cinta#VHS2026", "password2": "Cinta#VHS2026",
        })
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Usuario.objects.count(), 1)
