import hashlib

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _crear(self, correo, password, **extra):
        if not correo:
            raise ValueError("El correo es obligatorio.")
        usuario = self.model(correo=self.normalize_email(correo).lower(), **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, correo, password=None, **extra):
        extra.setdefault("rol", "usuario")
        return self._crear(correo, password, **extra)

    def create_superuser(self, correo, password=None, **extra):
        extra["rol"] = "administrador"
        return self._crear(correo, password, **extra)


class Usuario(AbstractBaseUser):
    ROL_USUARIO = "usuario"
    ROL_ADMIN = "administrador"
    ROLES = [(ROL_USUARIO, "Usuario"), (ROL_ADMIN, "Administrador")]

    nombre = models.CharField(max_length=80)
    apellido = models.CharField(max_length=80)
    correo = models.EmailField(max_length=255, unique=True)
    rol = models.CharField(max_length=20, choices=ROLES, default=ROL_USUARIO)
    is_active = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(default=timezone.now)

    objects = UsuarioManager()

    USERNAME_FIELD = "correo"
    REQUIRED_FIELDS = ["nombre", "apellido"]

    class Meta:
        db_table = "usuarios"
        ordering = ["apellido", "nombre"]

    def __str__(self):
        return self.nombre_completo

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}".strip()

    @property
    def es_admin(self):
        return self.rol == self.ROL_ADMIN

    def get_full_name(self):
        return self.nombre_completo

    def get_short_name(self):
        return self.nombre


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class RecuperacionContrasena(models.Model):
    """Solicitudes de recuperación. Solo se guarda el hash del token (RNF-01)."""

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="recuperaciones")
    token_hash = models.CharField(max_length=64, unique=True)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()
    fecha_uso = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "recuperacion_contrasena"

    @property
    def vigente(self):
        return self.fecha_uso is None and self.fecha_expiracion > timezone.now()
