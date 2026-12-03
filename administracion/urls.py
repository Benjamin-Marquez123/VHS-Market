from django.urls import path

from . import views

app_name = "administracion"

urlpatterns = [
    path("", views.panel, name="panel"),
    path("cintas/", views.cintas, name="cintas"),
    path("cintas/<int:pk>/", views.cinta_detalle, name="cinta_detalle"),
    path("cintas/<int:pk>/retirar/", views.retirar, name="retirar"),
    path("usuarios/", views.usuarios, name="usuarios"),
    path("retiros/", views.retiros, name="retiros"),
    path("categorias/", views.categorias, name="categorias"),
    path("categorias/nueva/", views.categoria_form, name="categoria_nueva"),
    path("categorias/<int:pk>/editar/", views.categoria_form, name="categoria_editar"),
    path("categorias/<int:pk>/alternar/", views.categoria_alternar, name="categoria_alternar"),
]
