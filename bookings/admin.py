from django.contrib import admin

from .models import Appointment, Customer


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "barbershop", "barber", "service", "customer", "status")
    list_filter = ("status", "barbershop", "date")
    date_hierarchy = "date"


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "barbershop", "data_consent")
    search_fields = ("name", "phone")
