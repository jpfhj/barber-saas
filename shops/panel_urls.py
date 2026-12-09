from django.urls import path

from . import panel_views as v

app_name = "panel"

urlpatterns = [
    path("mi-pagina/", v.edit_shop, name="edit_shop"),
    path("<str:kind>/", v.item_list, name="item_list"),
    path("<str:kind>/nuevo/", v.item_edit, name="item_new"),
    path("<str:kind>/<int:pk>/", v.item_edit, name="item_edit"),
    path("<str:kind>/<int:pk>/eliminar/", v.item_delete, name="item_delete"),
]
