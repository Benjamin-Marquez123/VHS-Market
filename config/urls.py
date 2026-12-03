from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include("catalogo.urls")),
    path("cuentas/", include("cuentas.urls")),
    path("carrito/", include("carrito.urls")),
    path("compras/", include("compras.urls")),
    path("panel-admin/", include("administracion.urls")),
]

# En producción Nginx sirve /media/ y /static/. Esto solo aplica con DEBUG=True.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
