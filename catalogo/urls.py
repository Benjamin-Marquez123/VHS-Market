from django.urls import path

from . import views

app_name = "catalogo"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("cinta/<int:pk>/", views.detalle, name="detalle"),
    path("vender/", views.publicar, name="publicar"),
    path("vender/publicados/", views.mis_publicaciones, name="mis_publicaciones"),
    path("cinta/<int:pk>/editar/", views.editar, name="editar"),
    path("cinta/<int:pk>/eliminar/", views.eliminar, name="eliminar"),
]
