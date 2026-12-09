from django.urls import path

from . import views

app_name = "shops"

urlpatterns = [
    path("b/<slug:slug>/", views.shop_page, name="shop_page"),
]
