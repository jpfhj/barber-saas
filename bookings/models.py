from datetime import datetime, timedelta

from django.core.exceptions import ValidationError
from django.db import models

from shops.models import Barber, Barbershop, Service


class Customer(models.Model):
    """Cliente final de una barbería. Requiere consentimiento (Ley 1581 de 2012)."""

    barbershop = models.ForeignKey(Barbershop, on_delete=models.CASCADE, related_name="customers")
    name = models.CharField("nombre", max_length=120)
    phone = models.CharField("teléfono", max_length=20)
    data_consent = models.BooleanField("autoriza tratamiento de datos", default=False)
    consent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "cliente"
        unique_together = [("barbershop", "phone")]

    def __str__(self):
        return f"{self.name} ({self.phone})"


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        CONFIRMED = "confirmed", "Confirmada"
        DONE = "done", "Atendida"
        CANCELED = "canceled", "Cancelada"
        NO_SHOW = "no_show", "No asistió"

    barbershop = models.ForeignKey(Barbershop, on_delete=models.CASCADE, related_name="appointments")
    barber = models.ForeignKey(Barber, on_delete=models.PROTECT, related_name="appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="appointments")
    date = models.DateField("fecha")
    start_time = models.TimeField("hora")
    end_time = models.TimeField("hora fin", editable=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.CharField("notas", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "cita"
        ordering = ["date", "start_time"]

    def __str__(self):
        return f"{self.date} {self.start_time:%H:%M} · {self.customer.name} con {self.barber.name}"

    def _compute_end(self):
        start = datetime.combine(self.date, self.start_time)
        return (start + timedelta(minutes=self.service.duration_minutes)).time()

    def clean(self):
        if not (self.date and self.start_time and self.service_id and self.barber_id):
            return
        self.end_time = self._compute_end()
        shop = self.barbershop
        if self.start_time < shop.opening_time or self.end_time > shop.closing_time:
            raise ValidationError("La cita está fuera del horario de la barbería.")
        overlapping = Appointment.objects.filter(
            barber=self.barber,
            date=self.date,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        ).exclude(status=self.Status.CANCELED).exclude(pk=self.pk)
        if overlapping.exists():
            raise ValidationError("El barbero ya tiene una cita en ese horario.")

    def save(self, *args, **kwargs):
        self.end_time = self._compute_end()
        super().save(*args, **kwargs)
