from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("b/<slug:slug>/reservar/", views.booking_page, name="booking_page"),
    path("b/<slug:slug>/reservar/horas/", views.slots_partial, name="slots"),
    path("b/<slug:slug>/reservar/confirmar/", views.book, name="book"),
    path("panel/", views.dashboard, name="dashboard"),
    path("panel/cita/<int:pk>/estado/", views.update_status, name="update_status"),
]
