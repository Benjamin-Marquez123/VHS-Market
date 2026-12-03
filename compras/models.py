from django.conf import settings
from django.db import models


class Compra(models.Model):
    COMPLETADA = "completada"

    comprador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="compras")
    fecha_compra = models.DateTimeField(auto_now_add=True)
    total = models.PositiveIntegerField()
    estado = models.CharField(max_length=20, default=COMPLETADA)

    class Meta:
        db_table = "compras"
        ordering = ["-fecha_compra"]


class CompraDetalle(models.Model):
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name="detalles")
    cinta = models.ForeignKey("catalogo.CintaVHS", on_delete=models.PROTECT, related_name="ventas")
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="ventas")
    nombre_cinta = models.CharField(max_length=150)   # se conserva al momento de la venta
    precio_pagado = models.PositiveIntegerField()     # precio histórico

    class Meta:
        db_table = "compra_detalle"
        constraints = [
            # Defensa en base de datos: una cinta solo puede venderse una vez (RNF-04)
            models.UniqueConstraint(fields=["cinta"], name="uq_cinta_vendida_una_vez"),
        ]
