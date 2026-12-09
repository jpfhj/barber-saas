from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from shops.models import Barber, Barbershop, Service


class Command(BaseCommand):
    help = "Crea una barbería de demostración (usuario: demo / demo12345)."

    def handle(self, *args, **opts):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="demo")
        if created:
            user.set_password("demo12345")
            user.save()
        shop, _ = Barbershop.objects.get_or_create(
            slug="el-corte-fino",
            defaults=dict(owner=user, name="El Corte Fino", tagline="Estilo clásico, atención de primera",
                          address="Cra 7 # 45-10", city="Bogotá", whatsapp="573000000000"),
        )
        for name in ["Andrés", "Camilo"]:
            Barber.objects.get_or_create(barbershop=shop, name=name)
        for name, price, mins in [("Corte clásico", 25000, 30), ("Corte + barba", 35000, 60), ("Arreglo de barba", 15000, 30)]:
            Service.objects.get_or_create(barbershop=shop, name=name, defaults=dict(price=price, duration_minutes=mins))
        self.stdout.write(self.style.SUCCESS(f"Listo: /b/{shop.slug}/ · panel con demo / demo12345"))
