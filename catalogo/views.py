from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from carrito.models import CarritoDetalle
from cuentas.decorators import usuario_comun_required

from .forms import CintaForm
from .models import Categoria, CintaVHS

ORDENES = {
    "recientes": "-fecha_publicacion",
    "precio_asc": "precio",
    "nombre_asc": "nombre",
    "nombre_desc": "-nombre",
}


def _entero(valor):
    return int(valor) if valor and valor.isdigit() else None


def lista(request):
    cintas = (CintaVHS.objects.filter(estado=CintaVHS.DISPONIBLE)
              .select_related("vendedor").prefetch_related("categorias"))

    q = request.GET.get("q", "").strip()
    if q:
        cintas = cintas.filter(nombre__icontains=q)

    categoria = _entero(request.GET.get("categoria", ""))
    if categoria:
        cintas = cintas.filter(categorias__id=categoria)

    pmin, pmax = _entero(request.GET.get("precio_min", "")), _entero(request.GET.get("precio_max", ""))
    if pmin is not None:
        cintas = cintas.filter(precio__gte=pmin)
    if pmax is not None:
        cintas = cintas.filter(precio__lte=pmax)

    orden = request.GET.get("orden", "recientes")
    cintas = cintas.order_by(ORDENES.get(orden, ORDENES["recientes"]), "-pk")

    pagina = Paginator(cintas, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "catalogo/lista.html", {
        "pagina": pagina,
        "categorias": Categoria.objects.filter(activa=True),
        "q": q, "categoria_sel": categoria, "orden": orden,
        "precio_min": pmin, "precio_max": pmax,
        "query_sin_pagina": params.urlencode(),
    })


def detalle(request, pk):
    cinta = get_object_or_404(
        CintaVHS.objects.select_related("vendedor").prefetch_related("categorias"), pk=pk
    )
    u = request.user
    es_dueno = u.is_authenticated and cinta.vendedor_id == u.id
    if not (cinta.disponible or es_dueno or (u.is_authenticated and u.es_admin)):
        raise Http404
    en_carrito = (u.is_authenticated and not u.es_admin and
                  CarritoDetalle.objects.filter(carrito__usuario=u, cinta=cinta).exists())
    return render(request, "catalogo/detalle.html", {
        "cinta": cinta, "es_dueno": es_dueno, "en_carrito": en_carrito,
    })


@usuario_comun_required
def publicar(request):
    form = CintaForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        cinta = form.save(commit=False)
        cinta.vendedor = request.user
        cinta.save()
        form.save_m2m()
        messages.success(request, "Tu cinta ya está publicada en el catálogo.")
        return redirect("catalogo:detalle", pk=cinta.pk)
    return render(request, "catalogo/form_cinta.html", {"form": form, "titulo": "Publicar una cinta"})


@usuario_comun_required
def editar(request, pk):
    cinta = get_object_or_404(CintaVHS, pk=pk, vendedor=request.user)
    if not cinta.disponible:
        messages.error(request, "Solo puedes editar cintas que estén disponibles.")
        return redirect("catalogo:mis_publicaciones")
    form = CintaForm(request.POST or None, request.FILES or None, instance=cinta)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Publicación actualizada.")
        return redirect("catalogo:detalle", pk=cinta.pk)
    return render(request, "catalogo/form_cinta.html", {
        "form": form, "titulo": "Editar publicación", "cinta": cinta,
    })


@usuario_comun_required
@require_POST
def eliminar(request, pk):
    cinta = get_object_or_404(CintaVHS, pk=pk, vendedor=request.user)
    if not cinta.disponible:
        messages.error(request, "Solo puedes eliminar cintas que aún no se han vendido.")
    else:
        cinta.estado = CintaVHS.ELIMINADA
        cinta.save(update_fields=["estado", "fecha_actualizacion"])
        CarritoDetalle.objects.filter(cinta=cinta).delete()
        messages.success(request, "Publicación eliminada.")
    return redirect("catalogo:mis_publicaciones")


@usuario_comun_required
def mis_publicaciones(request):
    cintas = (CintaVHS.objects.filter(vendedor=request.user)
              .exclude(estado=CintaVHS.ELIMINADA)
              .prefetch_related("retiros", "ventas__compra__comprador"))
    return render(request, "catalogo/mis_publicaciones.html", {"cintas": cintas})
