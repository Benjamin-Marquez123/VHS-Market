from django.urls import path

from . import views

app_name = "compras"

urlpatterns = [
    path("confirmar/", views.confirmar, name="confirmar"),
    path("historial/", views.historial, name="historial"),
    path("historial/<int:pk>/", views.detalle, name="detalle"),
    path("ventas/", views.ventas, name="ventas"),
]
