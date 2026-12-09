from django.contrib import admin

from .models import Barber, Barbershop, Service


class BarberInline(admin.TabularInline):
    model = Barber
    extra = 0


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 0


@admin.register(Barbershop)
class BarbershopAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "owner", "template", "membership_status", "membership_until", "is_published")
    list_filter = ("membership_status", "template", "city")
    search_fields = ("name", "slug", "owner__username")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [BarberInline, ServiceInline]
