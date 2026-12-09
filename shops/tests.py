import io
import shutil
import tempfile
from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from bookings.models import Appointment, Customer

from .models import Barber, Barbershop, Service
from .templatetags.cop import cop

MEDIA = tempfile.mkdtemp()


def png(size=(20, 20)):
    buf = io.BytesIO()
    Image.new("RGB", size, "red").save(buf, "PNG")
    return SimpleUploadedFile("logo.png", buf.getvalue(), content_type="image/png")


def shop_data(**over):
    data = {
        "name": "Nuevo Nombre", "tagline": "", "description": "", "template": "modern",
        "primary_color": "#000000", "accent_color": "#ff0000", "address": "Calle 1",
        "city": "Medellín", "whatsapp": "300 123 4567", "instagram": "@corte",
        "opening_time": "08:00", "closing_time": "18:00", "slot_minutes": 30,
    }
    data.update(over)
    return data


@override_settings(MEDIA_ROOT=MEDIA)
class EditorTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user("owner", password="x")
        self.intruder = User.objects.create_user("intruder", password="x")
        self.shop = Barbershop.objects.create(owner=self.owner, name="Mi Shop", slug="mi-shop")
        self.other_shop = Barbershop.objects.create(owner=self.intruder, name="Otra", slug="otra")
        self.service = Service.objects.create(barbershop=self.shop, name="Corte", price=20000)
        self.barber = Barber.objects.create(barbershop=self.shop, name="Ana")
        self.client.force_login(self.owner)

    def test_login_required(self):
        self.client.logout()
        r = self.client.get(reverse("panel:edit_shop"))
        self.assertEqual(r.status_code, 302)

    def test_edit_shop_updates_public_page(self):
        r = self.client.post(reverse("panel:edit_shop"), shop_data(logo=png()))
        self.assertRedirects(r, reverse("panel:edit_shop"))
        self.shop.refresh_from_db()
        self.assertEqual(self.shop.name, "Nuevo Nombre")
        self.assertEqual(self.shop.slug, "mi-shop")  # la URL no cambia al renombrar
        self.assertEqual(self.shop.whatsapp, "573001234567")
        self.assertEqual(self.shop.instagram, "corte")
        self.assertTrue(self.shop.logo)
        self.assertContains(self.client.get("/b/mi-shop/"), "Nuevo Nombre")

    def test_invalid_hours_and_color(self):
        r = self.client.post(reverse("panel:edit_shop"), shop_data(opening_time="18:00", closing_time="08:00"))
        self.assertContains(r, "posterior a la de apertura")
        r = self.client.post(reverse("panel:edit_shop"), shop_data(primary_color="rojo"))
        self.assertContains(r, "#RRGGBB")

    @override_settings(DATA_UPLOAD_MAX_MEMORY_SIZE=None)
    def test_large_image_rejected(self):
        big = SimpleUploadedFile("big.png", png().read() + b"0" * (3 * 1024 * 1024), content_type="image/png")
        r = self.client.post(reverse("panel:edit_shop"), shop_data(logo=big))
        self.assertContains(r, "2 MB")

    def test_crud_service(self):
        r = self.client.post(reverse("panel:item_new", args=["servicios"]),
                             {"name": "Barba", "price": 15000, "duration_minutes": 30, "is_active": "on"})
        self.assertRedirects(r, reverse("panel:item_list", args=["servicios"]))
        s = Service.objects.get(name="Barba")
        self.assertEqual(s.barbershop, self.shop)
        self.client.post(reverse("panel:item_edit", args=["servicios", s.pk]),
                         {"name": "Barba", "price": 18000, "duration_minutes": 30})
        s.refresh_from_db()
        self.assertEqual(s.price, 18000)
        self.assertFalse(s.is_active)
        self.client.post(reverse("panel:item_delete", args=["servicios", s.pk]))
        self.assertFalse(Service.objects.filter(pk=s.pk).exists())

    def test_crud_barber_with_photo(self):
        self.client.post(reverse("panel:item_new", args=["barberos"]),
                         {"name": "Luis", "bio": "Fade", "is_active": "on", "photo": png()})
        self.assertTrue(Barber.objects.get(name="Luis").photo)

    def test_delete_with_appointments_deactivates(self):
        customer = Customer.objects.create(barbershop=self.shop, name="C", phone="1")
        Appointment.objects.create(barbershop=self.shop, barber=self.barber, service=self.service,
                                   customer=customer, date=date.today() + timedelta(days=1), start_time=time(10))
        self.client.post(reverse("panel:item_delete", args=["barberos", self.barber.pk]))
        self.barber.refresh_from_db()
        self.assertFalse(self.barber.is_active)

    def test_cannot_touch_other_shop(self):
        foreign = Service.objects.create(barbershop=self.other_shop, name="Ajeno", price=1)
        self.assertEqual(self.client.get(reverse("panel:item_edit", args=["servicios", foreign.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("panel:item_delete", args=["servicios", foreign.pk])).status_code, 404)
        self.assertTrue(Service.objects.filter(pk=foreign.pk).exists())
        self.assertEqual(self.client.get(reverse("panel:item_list", args=["clientes"])).status_code, 404)

    def test_user_without_shop(self):
        lonely = get_user_model().objects.create_user("lonely", password="x")
        self.client.force_login(lonely)
        self.assertEqual(self.client.get(reverse("panel:edit_shop")).status_code, 404)


class CopFilterTests(TestCase):
    def test_format(self):
        self.assertEqual(cop(15000), "$15.000")
        self.assertEqual(cop(1250000), "$1.250.000")
