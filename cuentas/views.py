import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import (CambiarPasswordForm, LoginForm, NuevaPasswordForm, PerfilForm, RegistroForm,
                    SolicitudRecuperacionForm)
from .models import RecuperacionContrasena, Usuario, hash_token

log = logging.getLogger(__name__)


class IniciarSesion(LoginView):
    template_name = "cuentas/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class CambiarPassword(PasswordChangeView):
    template_name = "cuentas/cambiar_password.html"
    form_class = CambiarPasswordForm
    success_url = reverse_lazy("cuentas:perfil")

    def form_valid(self, form):
        messages.success(self.request, "Tu contraseña fue actualizada.")
        return super().form_valid(form)


def registro(request):
    if request.user.is_authenticated:
        return redirect("catalogo:lista")
    form = RegistroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(request, f"¡Bienvenido a VHS Market, {usuario.nombre}!")
        return redirect("catalogo:lista")
    return render(request, "cuentas/registro.html", {"form": form})


@login_required
def perfil(request):
    form = PerfilForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil actualizado.")
        return redirect("cuentas:perfil")
    return render(request, "cuentas/perfil.html", {"form": form})


def recuperar_solicitud(request):
    form = SolicitudRecuperacionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        usuario = Usuario.objects.filter(
            correo__iexact=form.cleaned_data["correo"].strip(), is_active=True
        ).first()
        if usuario:
            token = secrets.token_urlsafe(32)
            ahora = timezone.now()
            with transaction.atomic():
                # Un solo enlace activo por usuario
                RecuperacionContrasena.objects.filter(
                    usuario=usuario, fecha_uso__isnull=True
                ).update(fecha_uso=ahora)
                RecuperacionContrasena.objects.create(
                    usuario=usuario,
                    token_hash=hash_token(token),
                    fecha_expiracion=ahora + timedelta(hours=settings.RECUPERACION_HORAS_VALIDEZ),
                )
            enlace = request.build_absolute_uri(reverse("cuentas:recuperar_confirmar", args=[token]))
            cuerpo = render_to_string("cuentas/email_recuperacion.txt", {
                "usuario": usuario, "enlace": enlace,
                "horas": settings.RECUPERACION_HORAS_VALIDEZ,
            })
            try:
                send_mail("Recupera tu contraseña de VHS Market", cuerpo,
                          settings.DEFAULT_FROM_EMAIL, [usuario.correo])
            except Exception:  # noqa: BLE001 - no revelar si el correo existe
                log.exception("No se pudo enviar el correo de recuperación")
        # Mensaje idéntico exista o no la cuenta (evita enumerar usuarios)
        messages.info(request, "Si el correo está registrado, te enviamos un enlace para cambiar tu contraseña.")
        return redirect("cuentas:login")
    return render(request, "cuentas/recuperar_solicitud.html", {"form": form})


@require_http_methods(["GET", "POST"])
def recuperar_confirmar(request, token):
    rec = (RecuperacionContrasena.objects.select_related("usuario")
           .filter(token_hash=hash_token(token)).first())
    if not rec or not rec.vigente or not rec.usuario.is_active:
        return render(request, "cuentas/enlace_invalido.html", status=400)
    form = NuevaPasswordForm(rec.usuario, request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            rec.usuario.set_password(form.cleaned_data["password1"])
            rec.usuario.save(update_fields=["password"])
            rec.fecha_uso = timezone.now()
            rec.save(update_fields=["fecha_uso"])
        messages.success(request, "Contraseña actualizada. Ya puedes iniciar sesión.")
        return redirect("cuentas:login")
    return render(request, "cuentas/recuperar_confirmar.html", {"form": form})
