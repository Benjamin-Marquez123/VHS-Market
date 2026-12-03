from django.core.management.base import BaseCommand

from catalogo.models import Categoria

CATEGORIAS = ["Acción", "Aventura", "Ciencia ficción", "Comedia", "Documental",
              "Drama", "Infantil", "Romance", "Suspenso", "Terror"]


class Command(BaseCommand):
    help = "Carga las categorías iniciales (idempotente)."

    def handle(self, *args, **opciones):
        creadas = 0
        for nombre in CATEGORIAS:
            _, nueva = Categoria.objects.get_or_create(nombre=nombre)
            creadas += nueva
        self.stdout.write(self.style.SUCCESS(f"Categorías nuevas: {creadas}"))
