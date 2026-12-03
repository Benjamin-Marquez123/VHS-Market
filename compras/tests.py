from django.test import TestCase
from django.urls import reverse

from carrito.models import CarritoDetalle, obtener_carrito
from catalogo.models import CintaVHS
from cuentas.models import Usuario

CLAVE = "Cinta#VHS2026"


class CompraTests(TestCase):
    def setUp(self):
        mk = lambda c, n: Usuario.objects.create_user(c, CLAVE, nombre=n, apellido="Test")
        self.pedro, self.maria = mk("pedro@t.cl", "Pedro"), mk("maria@t.cl", "María")
        self.ana, self.beto = mk("ana@t.cl", "Ana"), mk("beto@t.cl", "Beto")
        self.admin = Usuario.objects.create_superuser("admin@t.cl", CLAVE, nombre="Admin", apellido="Root")
        self.c1 = CintaVHS.objects.create(vendedor=self.pedro, nombre="Jurassic Park", precio=5000)
        self.c2 = CintaVHS.objects.create(vendedor=self.maria, nombre="Alien", precio=8000)

    def agregar(self, usuario, cinta):
        self.client.force_login(usuario)
        return self.client.post(reverse("carrito:agregar", args=[cinta.pk]))

    def test_compra_multiples_vendedores(self):
        self.agregar(self.ana, self.c1)
        self.agregar(self.ana, self.c2)
        r = self.client.post(reverse("compras:confirmar"))
        self.assertEqual(r.status_code, 302)
        from compras.models import Compra
        compra = Compra.objects.get()
        self.assertEqual(compra.total, 13000)
        self.assertEqual(compra.detalles.count(), 2)
        self.c1.refresh_from_db(); self.c2.refresh_from_db()
        self.assertEqual((self.c1.estado, self.c2.estado), ("vendida", "vendida"))
        self.assertFalse(CarritoDetalle.objects.filter(carrito__usuario=self.ana).exists())

    def test_cinta_vendida_a_otro_cancela_compra(self):
        self.agregar(self.ana, self.c1)
        self.agregar(self.beto, self.c1)
        self.agregar(self.ana, self.c2)
        self.client.force_login(self.ana)
        self.client.post(reverse("compras:confirmar"))      # Ana compra primero
        self.client.force_login(self.beto)
        self.agregar(self.beto, self.c2)                    # c2 ya vendida -> no se agrega
        self.client.post(reverse("compras:confirmar"))      # Beto: c1 ya vendida
        from compras.models import Compra
        self.assertEqual(Compra.objects.count(), 1)
        self.assertFalse(CarritoDetalle.objects.filter(carrito__usuario=self.beto).exists())

    def test_no_puede_comprar_propia(self):
        self.agregar(self.pedro, self.c1)
        self.assertEqual(obtener_carrito(self.pedro).detalles.count(), 0)

    def test_admin_no_compra(self):
        r = self.agregar(self.admin, self.c1)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(CarritoDetalle.objects.count(), 0)

    def test_vendida_no_aparece_en_catalogo(self):
        self.c1.estado = "vendida"; self.c1.save()
        r = self.client.get(reverse("catalogo:lista"))
        self.assertNotContains(r, "Jurassic Park")
        self.assertContains(r, "Alien")

    def test_historial_aislado_por_usuario(self):
        self.agregar(self.ana, self.c1)
        self.client.post(reverse("compras:confirmar"))
        from compras.models import Compra
        compra = Compra.objects.get()
        self.client.force_login(self.beto)
        self.assertEqual(self.client.get(reverse("compras:detalle", args=[compra.pk])).status_code, 404)
