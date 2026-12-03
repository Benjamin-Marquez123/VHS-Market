from django.conf import settings
from django.db import models


class Carrito(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="carrito")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "carritos"


class CarritoDetalle(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name="detalles")
    cinta = models.ForeignKey("catalogo.CintaVHS", on_delete=models.CASCADE, related_name="en_carritos")
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "carrito_detalle"
        constraints = [models.UniqueConstraint(fields=["carrito", "cinta"], name="uq_carrito_cinta")]
        ordering = ["fecha_agregado"]


def obtener_carrito(usuario):
    carrito, _ = Carrito.objects.get_or_create(usuario=usuario)
    return carrito
