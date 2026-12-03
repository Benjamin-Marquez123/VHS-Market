from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from carrito.models import CarritoDetalle, obtener_carrito
from catalogo.models import CintaVHS
from cuentas.decorators import usuario_comun_required

from .forms import FiltroFechasForm
from .models import Compra, CompraDetalle


class _CompraRevertida(Exception):
    pass


@usuario_comun_required
@require_POST
def confirmar(request):
    usuario = request.user
    carrito = obtener_carrito(usuario)
    ids = list(carrito.detalles.values_list("cinta_id", flat=True))
    if not ids:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("carrito:ver")

    no_disponibles, compra = [], None
    try:
        with transaction.atomic():
            # Bloqueo de filas: dos compradores no pueden confirmar la misma cinta a la vez
            cintas = list(CintaVHS.objects.select_for_update(of=("self",))
                          .filter(pk__in=ids).order_by("pk"))
            no_disponibles = [c for c in cintas
                              if c.estado != CintaVHS.DISPONIBLE or c.vendedor_id == usuario.id]
            if no_disponibles or len(cintas) != len(ids):
                raise _CompraRevertida

            compra = Compra.objects.create(comprador=usuario, total=sum(c.precio for c in cintas))
            CompraDetalle.objects.bulk_create([
                CompraDetalle(compra=compra, cinta=c, vendedor_id=c.vendedor_id,
                              nombre_cinta=c.nombre, precio_pagado=c.precio)
                for c in cintas
            ])
            actualizadas = (CintaVHS.objects
                            .filter(pk__in=[c.pk for c in cintas], estado=CintaVHS.DISPONIBLE)
                            .update(estado=CintaVHS.VENDIDA, fecha_actualizacion=timezone.now()))
            if actualizadas != len(cintas):
                raise _CompraRevertida
            CarritoDetalle.objects.filter(carrito=carrito, cinta_id__in=ids).delete()
    except _CompraRevertida:
        compra = None

    if compra is None:
        if no_disponibles:
            CarritoDetalle.objects.filter(carrito=carrito, cinta__in=no_disponibles).delete()
            nombres = ", ".join(f"«{c.nombre}»" for c in no_disponibles)
            messages.error(request, f"No se realizó la compra: {nombres} ya no está disponible. "
                                    "La quitamos de tu carrito; revisa el resto y confirma de nuevo.")
        else:
            messages.error(request, "No pudimos completar la compra. Revisa tu carrito e inténtalo otra vez.")
        return redirect("carrito:ver")

    messages.success(request, "¡Compra simulada confirmada!")
    return redirect("compras:detalle", pk=compra.pk)


def _filtrar_fechas(qs, form, campo):
    if form.is_valid():
        if form.cleaned_data.get("desde"):
            qs = qs.filter(**{f"{campo}__date__gte": form.cleaned_data["desde"]})
        if form.cleaned_data.get("hasta"):
            qs = qs.filter(**{f"{campo}__date__lte": form.cleaned_data["hasta"]})
    return qs


@usuario_comun_required
def historial(request):
    form = FiltroFechasForm(request.GET or None)
    compras = (Compra.objects.filter(comprador=request.user)
               .prefetch_related("detalles"))
    compras = _filtrar_fechas(compras, form, "fecha_compra")
    return render(request, "compras/historial.html", {"compras": compras, "form": form})


@usuario_comun_required
def detalle(request, pk):
    compra = get_object_or_404(Compra, pk=pk, comprador=request.user)
    grupos = {}
    for d in compra.detalles.select_related("vendedor").order_by("vendedor_id", "id"):
        g = grupos.setdefault(d.vendedor_id, {"vendedor": d.vendedor, "items": [], "subtotal": 0})
        g["items"].append(d)
        g["subtotal"] += d.precio_pagado
    return render(request, "compras/detalle.html", {"compra": compra, "grupos": grupos.values()})


@usuario_comun_required
def ventas(request):
    form = FiltroFechasForm(request.GET or None)
    qs = (CompraDetalle.objects.filter(vendedor=request.user)
          .select_related("compra__comprador").order_by("-compra__fecha_compra"))
    qs = _filtrar_fechas(qs, form, "compra__fecha_compra")
    subtotal = qs.aggregate(t=Sum("precio_pagado"))["t"] or 0
    return render(request, "compras/ventas.html", {"ventas": qs, "form": form, "subtotal": subtotal})
