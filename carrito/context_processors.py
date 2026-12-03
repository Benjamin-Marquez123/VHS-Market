from .models import CarritoDetalle


def carrito_resumen(request):
    u = request.user
    if u.is_authenticated and not u.es_admin:
        return {"carrito_cantidad": CarritoDetalle.objects.filter(carrito__usuario=u).count()}
    return {"carrito_cantidad": 0}
