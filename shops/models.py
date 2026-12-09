from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.utils.text import slugify

hex_color = RegexValidator(r"^#[0-9a-fA-F]{6}$", "Usa un color en formato #RRGGBB.")


class Barbershop(models.Model):
    """Una barbería cliente (tenant). Cada una tiene su página pública."""

    class Template(models.TextChoices):
        CLASSIC = "classic", "Clásica"
        MODERN = "modern", "Moderna"

    class MembershipStatus(models.TextChoices):
        TRIAL = "trial", "Prueba"
        ACTIVE = "active", "Activa"
        PAST_DUE = "past_due", "Pago pendiente"
        CANCELED = "canceled", "Cancelada"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="barbershops"
    )
    name = models.CharField("nombre", max_length=120)
    slug = models.SlugField(unique=True, max_length=80)
    tagline = models.CharField("eslogan", max_length=200, blank=True)
    description = models.TextField("descripción", blank=True)
    logo = models.ImageField(upload_to="logos/", blank=True)
    primary_color = models.CharField("color principal", max_length=7, default="#111827", validators=[hex_color])
    accent_color = models.CharField("color de acento", max_length=7, default="#d97706", validators=[hex_color])
    template = models.CharField("plantilla", max_length=20, choices=Template.choices, default=Template.CLASSIC)
    address = models.CharField("dirección", max_length=200, blank=True)
    city = models.CharField("ciudad", max_length=80, blank=True)
    whatsapp = models.CharField("WhatsApp", max_length=20, blank=True, help_text="Con indicativo, ej. 573001234567")
    instagram = models.CharField(max_length=80, blank=True)
    opening_time = models.TimeField("abre", default="09:00")
    closing_time = models.TimeField("cierra", default="19:00")
    slot_minutes = models.PositiveSmallIntegerField("intervalo de agenda (min)", default=30)
    membership_status = models.CharField(
        max_length=20, choices=MembershipStatus.choices, default=MembershipStatus.TRIAL
    )
    membership_until = models.DateField("membresía vigente hasta", null=True, blank=True)
    is_published = models.BooleanField("publicada", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "barbería"
        verbose_name_plural = "barberías"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:80]
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        return self.is_published and self.membership_status in (
            self.MembershipStatus.TRIAL,
            self.MembershipStatus.ACTIVE,
        )


class Barber(models.Model):
    barbershop = models.ForeignKey(Barbershop, on_delete=models.CASCADE, related_name="barbers")
    name = models.CharField("nombre", max_length=100)
    photo = models.ImageField(upload_to="barbers/", blank=True)
    bio = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField("activo", default=True)

    class Meta:
        verbose_name = "barbero"

    def __str__(self):
        return self.name


class Service(models.Model):
    barbershop = models.ForeignKey(Barbershop, on_delete=models.CASCADE, related_name="services")
    name = models.CharField("nombre", max_length=100)
    price = models.PositiveIntegerField("precio (COP)")
    duration_minutes = models.PositiveSmallIntegerField("duración (min)", default=30)
    is_active = models.BooleanField("activo", default=True)

    class Meta:
        verbose_name = "servicio"
        ordering = ["price"]

    def __str__(self):
        return f"{self.name} (${self.price:,})".replace(",", ".")
