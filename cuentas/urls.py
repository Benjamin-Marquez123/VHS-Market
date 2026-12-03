from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "cuentas"

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("ingresar/", views.IniciarSesion.as_view(), name="login"),
    path("salir/", LogoutView.as_view(), name="logout"),
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/password/", views.CambiarPassword.as_view(), name="cambiar_password"),
    path("recuperar/", views.recuperar_solicitud, name="recuperar"),
    path("recuperar/<str:token>/", views.recuperar_confirmar, name="recuperar_confirmar"),
]
