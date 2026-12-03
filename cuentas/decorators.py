from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def usuario_comun_required(vista):
    """Solo cuentas con rol 'usuario' pueden comprar/vender (el administrador no)."""

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if request.user.es_admin:
            messages.warning(request, "Las cuentas de administración no pueden comprar ni vender.")
            return redirect("administracion:panel")
        return vista(request, *args, **kwargs)

    return envoltura


def admin_required(vista):
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.es_admin:
            raise PermissionDenied
        return vista(request, *args, **kwargs)

    return envoltura
