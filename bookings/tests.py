from datetime import date, datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from shops.models import Barber, Barbershop, Service

from .availability import available_slots
from .models import Appointment, Customer


class BaseCase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("owner", password="x")
        self.shop = Barbershop.objects.create(owner=self.user, name="Test Shop",
                                              opening_time=time(9), closing_time=time(12))
        self.barber = Barber.objects.create(barbershop=self.shop, name="Ana")
        self.cut = Service.objects.create(barbershop=self.shop, name="Corte", price=20000, duration_minutes=30)
        self.long = Service.objects.create(barbershop=self.shop, name="Completo", price=40000, duration_minutes=60)
        self.day = date.today() + timedelta(days=1)
        self.customer = Customer.objects.create(barbershop=self.shop, name="Luis", phone="3001")

    def book(self, start, service=None):
        a = Appointment(barbershop=self.shop, barber=self.barber, service=service or self.cut,
                        customer=self.customer, date=self.day, start_time=start)
        a.full_clean()
        a.save()
        return a


class AvailabilityTests(BaseCase):
    def test_empty_day(self):
        slots = available_slots(self.barber, self.cut, self.day)
        self.assertEqual(slots[0], time(9)); self.assertEqual(slots[-1], time(11, 30)); self.assertEqual(len(slots), 6)

    def test_booked_slot_removed(self):
        self.book(time(10))
        self.assertNotIn(time(10), available_slots(self.barber, self.cut, self.day))
        # Un servicio de 60 min no puede empezar a las 9:30 porque choca con la de 10:00
        self.assertNotIn(time(9, 30), available_slots(self.barber, self.long, self.day))

    def test_past_slots_hidden(self):
        now = datetime.combine(self.day, time(10, 15))
        self.assertEqual(available_slots(self.barber, self.cut, self.day, now=now)[0], time(10, 30))

    def test_overlap_rejected(self):
        self.book(time(10), self.long)
        with self.assertRaises(ValidationError):
            self.book(time(10, 30))

    def test_outside_hours_rejected(self):
        with self.assertRaises(ValidationError):
            self.book(time(11, 30), self.long)


class FlowTests(BaseCase):
    def test_public_page_and_inactive(self):
        self.assertEqual(self.client.get(f"/b/{self.shop.slug}/").status_code, 200)
        self.shop.membership_status = Barbershop.MembershipStatus.CANCELED
        self.shop.save()
        self.assertEqual(self.client.get(f"/b/{self.shop.slug}/").status_code, 404)

    def test_booking_requires_consent_and_creates(self):
        url = reverse("bookings:book", args=[self.shop.slug])
        data = {"barber": self.barber.pk, "service": self.cut.pk, "date": self.day.isoformat(),
                "start_time": "09:00", "name": "Pedro", "phone": "3009"}
        self.client.post(url, data)
        self.assertFalse(Appointment.objects.exists())
        r = self.client.post(url, {**data, "data_consent": "on"})
        self.assertContains(r, "Cita reservada")
        self.assertTrue(Customer.objects.get(phone="3009").data_consent)

    def test_slots_partial(self):
        r = self.client.get(reverse("bookings:slots", args=[self.shop.slug]),
                            {"barber": self.barber.pk, "service": self.cut.pk, "date": self.day.isoformat()})
        self.assertContains(r, "Horas disponibles")

    def test_dashboard_only_own_shop(self):
        other = get_user_model().objects.create_user("other", password="x")
        a = self.book(time(9))
        self.client.force_login(other)
        r = self.client.post(reverse("bookings:update_status", args=[a.pk]), {"status": "canceled"})
        self.assertEqual(r.status_code, 404)
        self.client.force_login(self.user)
        r = self.client.get(reverse("bookings:dashboard") + f"?date={self.day.isoformat()}")
        self.assertContains(r, "Luis")


class HealthTests(TestCase):
    def test_healthz_any_host(self):
        r = self.client.get("/healthz/", HTTP_HOST="healthcheck.interno")
        self.assertEqual(r.status_code, 200)
