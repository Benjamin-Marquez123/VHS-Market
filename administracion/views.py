from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from carrito.models import CarritoDetalle
from catalogo.models import Categoria, CintaVHS, RetiroPublicacion
from cuentas.decorators import admin_required
from cuentas.models import Usuario

from .forms import CategoriaForm, RetiroForm


@admin_required
def panel(request):
    por_estado = dict(CintaVHS.objects.values_list("estado").annotate(n=Count("id")))
    return render(request, "administracion/panel.html", {
        "usuarios": Usuario.objects.count(),
        "por_estado": {etq: por_estado.get(k, 0) for k, etq in CintaVHS.ESTADOS},
        "retiros": RetiroPublicacion.objects.count(),
        "categorias": Categoria.objects.count(),
    })


@admin_required
def cintas(request):
    qs = CintaVHS.objects.select_related("vendedor").all()
    estado = request.GET.get("estado", "")
    if estado in dict(CintaVHS.ESTADOS):
        qs = qs.filter(estado=estado)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(nombre__icontains=q) | Q(vendedor__nombre__icontains=q) | Q(vendedor__apellido__icontains=q))
    return render(request, "administracion/cintas.html", {
        "cintas": qs[:200], "estados": CintaVHS.ESTADOS, "estado": estado, "q": q,
    })


@admin_required
def cinta_detalle(request, pk):
    cinta = get_object_or_404(
        CintaVHS.objects.select_related("vendedor").prefetch_related("categorias", "retiros__administrador"), pk=pk
    )
    return render(request, "administracion/cinta_detalle.html", {"cinta": cinta, "form": RetiroForm()})


@admin_required
@require_POST
def retirar(request, pk):
    form = RetiroForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Debes indicar un motivo de al menos 5 caracteres.")
        return redirect("administracion:cinta_detalle", pk=pk)
    with transaction.atomic():
        cinta = get_object_or_404(CintaVHS.objects.select_for_update(), pk=pk)
        if cinta.estado != CintaVHS.DISPONIBLE:
            messages.error(request, "Solo se pueden retirar publicaciones disponibles.")
            return redirect("administracion:cinta_detalle", pk=pk)
        RetiroPublicacion.objects.create(
            cinta=cinta, administrador=request.user, motivo=form.cleaned_data["motivo"].strip()
        )
        cinta.estado = CintaVHS.RETIRADA
        cinta.save(update_fields=["estado", "fecha_actualizacion"])
        CarritoDetalle.objects.filter(cinta=cinta).delete()
    messages.success(request, f"«{cinta.nombre}» fue retirada del catálogo.")
    return redirect("administracion:cintas")


@admin_required
def usuarios(request):
    qs = (Usuario.objects.annotate(
        n_publicadas=Count("cintas_publicadas", distinct=True),
        n_compras=Count("compras", distinct=True),
    ).order_by("-fecha_registro"))
    return render(request, "administracion/usuarios.html", {"usuarios": qs})


@admin_required
def retiros(request):
    qs = RetiroPublicacion.objects.select_related("cinta__vendedor", "administrador")
    return render(request, "administracion/retiros.html", {"retiros": qs})


@admin_required
def categorias(request):
    return render(request, "administracion/categorias.html", {
        "categorias": Categoria.objects.annotate(n=Count("cintas")),
    })


@admin_required
def categoria_form(request, pk=None):
    categoria = get_object_or_404(Categoria, pk=pk) if pk else None
    form = CategoriaForm(request.POST or None, instance=categoria)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Categoría guardada.")
        return redirect("administracion:categorias")
    return render(request, "administracion/categoria_form.html", {"form": form, "categoria": categoria})


@admin_required
@require_POST
def categoria_alternar(request, pk):
    c = get_object_or_404(Categoria, pk=pk)
    c.activa = not c.activa
    c.save(update_fields=["activa"])
    messages.success(request, f"Categoría «{c.nombre}» {'activada' if c.activa else 'desactivada'}.")
    return redirect("administracion:categorias")
