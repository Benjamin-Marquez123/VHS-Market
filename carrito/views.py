from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalogo.models import CintaVHS
from cuentas.decorators import usuario_comun_required

from .models import CarritoDetalle, obtener_carrito


@usuario_comun_required
def ver(request):
    carrito = obtener_carrito(request.user)
    items = list(carrito.detalles.select_related("cinta__vendedor"))
    for it in items:
        it.disponible = it.cinta.estado == CintaVHS.DISPONIBLE
    total = sum(it.cinta.precio for it in items if it.disponible)
    return render(request, "carrito/ver.html", {
        "items": items, "total": total,
        "hay_no_disponibles": any(not it.disponible for it in items),
        "hay_disponibles": any(it.disponible for it in items),
    })


@usuario_comun_required
@require_POST
def agregar(request, pk):
    cinta = get_object_or_404(CintaVHS, pk=pk)
    destino = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        destino = ""

    if not cinta.disponible:
        messages.error(request, "Esta cinta ya no está disponible.")
    elif cinta.vendedor_id == request.user.id:
        messages.error(request, "No puedes comprar tu propia cinta.")
    else:
        _, creada = CarritoDetalle.objects.get_or_create(
            carrito=obtener_carrito(request.user), cinta=cinta
        )
        messages.success(request, f"«{cinta.nombre}» se añadió al carrito." if creada
                         else "Esa cinta ya estaba en tu carrito.")
    return redirect(destino or "carrito:ver")


@usuario_comun_required
@require_POST
def quitar(request, pk):
    CarritoDetalle.objects.filter(carrito__usuario=request.user, cinta_id=pk).delete()
    messages.info(request, "Cinta quitada del carrito.")
    return redirect("carrito:ver")
