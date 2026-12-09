from datetime import date, datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from shops.models import Barbershop
from shops.views import get_active_shop

from .availability import available_slots
from .forms import BookingForm
from .models import Appointment, Customer


def booking_page(request, slug):
    shop = get_active_shop(slug)
    context = {
        "shop": shop,
        "services": shop.services.filter(is_active=True),
        "barbers": shop.barbers.filter(is_active=True),
        "today": timezone.localdate().isoformat(),
    }
    return render(request, "bookings/booking.html", context)


def slots_partial(request, slug):
    """Fragmento HTMX con las horas libres."""
    shop = get_active_shop(slug)
    barber = shop.barbers.filter(pk=request.GET.get("barber"), is_active=True).first()
    service = shop.services.filter(pk=request.GET.get("service"), is_active=True).first()
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = None

    slots = []
    if barber and service and day and day >= timezone.localdate():
        now = timezone.localtime().replace(tzinfo=None)
        slots = available_slots(barber, service, day, now=now)
    return render(
        request,
        "bookings/_slots.html",
        {"slots": slots, "ready": bool(barber and service and day), "barber": barber, "service": service, "day": day},
    )


def book(request, slug):
    shop = get_active_shop(slug)
    if request.method != "POST":
        return redirect("bookings:booking_page", slug=slug)
    form = BookingForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Revisa los datos: debes completar todos los campos y aceptar el tratamiento de datos.")
        return redirect("bookings:booking_page", slug=slug)

    data = form.cleaned_data
    barber = get_object_or_404(shop.barbers, pk=data["barber"], is_active=True)
    service = get_object_or_404(shop.services, pk=data["service"], is_active=True)

    try:
        with transaction.atomic():
            customer, _ = Customer.objects.get_or_create(
                barbershop=shop, phone=data["phone"], defaults={"name": data["name"]}
            )
            customer.name = data["name"]
            customer.data_consent = True
            customer.consent_at = timezone.now()
            customer.save()
            appt = Appointment(
                barbershop=shop, barber=barber, service=service, customer=customer,
                date=data["date"], start_time=data["start_time"],
            )
            appt.full_clean()
            appt.save()
    except ValidationError as e:
        messages.error(request, " ".join(e.messages))
        return redirect("bookings:booking_page", slug=slug)

    return render(request, "bookings/confirmed.html", {"shop": shop, "appointment": appt})


@login_required
def dashboard(request):
    shops = Barbershop.objects.filter(owner=request.user)
    shop = shops.first()
    if shop is None:
        return render(request, "bookings/dashboard.html", {"shop": None})
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = timezone.localdate()
    appointments = shop.appointments.filter(date=day).select_related("barber", "service", "customer")
    return render(request, "bookings/dashboard.html", {"shop": shop, "day": day, "appointments": appointments, "section": "agenda"})


@login_required
def update_status(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, barbershop__owner=request.user)
    status = request.POST.get("status")
    if request.method == "POST" and status in Appointment.Status.values:
        appt.status = status
        appt.save(update_fields=["status"])
    return redirect(f"/panel/?date={appt.date.isoformat()}")
