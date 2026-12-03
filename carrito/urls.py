from django.urls import path

from . import views

app_name = "carrito"

urlpatterns = [
    path("", views.ver, name="ver"),
    path("agregar/<int:pk>/", views.agregar, name="agregar"),
    path("quitar/<int:pk>/", views.quitar, name="quitar"),
]
