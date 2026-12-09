from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("admin/", admin.site.urls),
    path("entrar/", auth_views.LoginView.as_view(), name="login"),
    path("salir/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("shops.urls")),
    path("", include("bookings.urls")),
    path("panel/", include("shops.panel_urls")),
]

# Sin almacenamiento externo, Django sirve las imágenes subidas desde el disco.
# Sirve para desarrollo y demos; en Railway ese disco se borra en cada despliegue.
if "FileSystemStorage" in settings.STORAGES["default"]["BACKEND"]:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
