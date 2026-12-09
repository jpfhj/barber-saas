from datetime import date, datetime, timedelta

from .models import Appointment


def available_slots(barber, service, day: date, now: datetime | None = None):
    """Horas de inicio libres para un barbero y servicio en un día dado."""
    shop = barber.barbershop
    step = timedelta(minutes=shop.slot_minutes)
    duration = timedelta(minutes=service.duration_minutes)
    opening = datetime.combine(day, shop.opening_time)
    closing = datetime.combine(day, shop.closing_time)

    busy = [
        (datetime.combine(day, a.start_time), datetime.combine(day, a.end_time))
        for a in Appointment.objects.filter(barber=barber, date=day).exclude(
            status=Appointment.Status.CANCELED
        )
    ]

    slots = []
    current = opening
    while current + duration <= closing:
        end = current + duration
        is_past = now is not None and current <= now
        clashes = any(current < b_end and end > b_start for b_start, b_end in busy)
        if not is_past and not clashes:
            slots.append(current.time())
        current += step
    return slots
