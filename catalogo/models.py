import os
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        db_table = "categorias"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


def ruta_imagen(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"cintas/{uuid.uuid4().hex}{ext}"


def validar_tamano_imagen(archivo):
    if archivo.size > settings.IMAGEN_MAX_BYTES:
        mb = settings.IMAGEN_MAX_BYTES // (1024 * 1024)
        raise ValidationError(f"La imagen no puede superar {mb} MB.")


class CintaVHS(models.Model):
    DISPONIBLE = "disponible"
    VENDIDA = "vendida"
    RETIRADA = "retirada"
    ELIMINADA = "eliminada"
    ESTADOS = [
        (DISPONIBLE, "Disponible"),
        (VENDIDA, "Vendida"),
        (RETIRADA, "Retirada por administración"),
        (ELIMINADA, "Eliminada"),
    ]

    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="cintas_publicadas"
    )
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    precio = models.PositiveIntegerField(validators=[MinValueValidator(1)])  # pesos chilenos
    imagen = models.ImageField(
        upload_to=ruta_imagen, blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"]), validar_tamano_imagen],
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default=DISPONIBLE, db_index=True)
    categorias = models.ManyToManyField(Categoria, db_table="cinta_categoria", related_name="cintas", blank=True)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "cintas_vhs"
        ordering = ["-fecha_publicacion"]
        constraints = [
            models.CheckConstraint(condition=models.Q(precio__gt=0), name="cinta_precio_positivo"),
        ]

    def __str__(self):
        return self.nombre

    @property
    def disponible(self):
        return self.estado == self.DISPONIBLE


class RetiroPublicacion(models.Model):
    cinta = models.ForeignKey(CintaVHS, on_delete=models.PROTECT, related_name="retiros")
    administrador = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="retiros_realizados"
    )
    motivo = models.TextField()
    fecha_retiro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "retiros_publicaciones"
        ordering = ["-fecha_retiro"]
