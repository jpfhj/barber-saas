from django import forms
from django.core.exceptions import ValidationError

from .models import Barber, Barbershop, Service

MAX_IMAGE_MB = 2
INPUT = "w-full border rounded-lg px-3 py-2"


def validate_image_size(image):
    if image and hasattr(image, "size") and image.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"La imagen no puede pesar más de {MAX_IMAGE_MB} MB.")


class StyledModelForm(forms.ModelForm):
    """Aplica estilos de Tailwind a todos los campos."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "h-4 w-4")
            elif isinstance(widget, forms.ClearableFileInput):
                widget.attrs.setdefault("class", "text-sm")
                widget.attrs.setdefault("accept", "image/*")
            else:
                widget.attrs.setdefault("class", INPUT)


class BarbershopForm(StyledModelForm):
    class Meta:
        model = Barbershop
        fields = [
            "name", "tagline", "description", "logo",
            "template", "primary_color", "accent_color",
            "address", "city", "whatsapp", "instagram",
            "opening_time", "closing_time", "slot_minutes",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "primary_color": forms.TextInput(attrs={"type": "color", "class": "h-10 w-20 border rounded"}),
            "accent_color": forms.TextInput(attrs={"type": "color", "class": "h-10 w-20 border rounded"}),
            "opening_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "closing_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def clean_logo(self):
        logo = self.cleaned_data.get("logo")
        validate_image_size(logo)
        return logo

    def clean_whatsapp(self):
        value = "".join(ch for ch in self.cleaned_data.get("whatsapp", "") if ch.isdigit())
        if value and len(value) == 10 and value.startswith("3"):
            value = "57" + value  # celular colombiano sin indicativo
        if value and not 10 <= len(value) <= 15:
            raise ValidationError("Escribe un número válido, por ejemplo 3001234567.")
        return value

    def clean_instagram(self):
        return self.cleaned_data.get("instagram", "").strip().lstrip("@")

    def clean_slot_minutes(self):
        value = self.cleaned_data["slot_minutes"]
        if value not in (10, 15, 20, 30, 45, 60):
            raise ValidationError("Usa 10, 15, 20, 30, 45 o 60 minutos.")
        return value

    def clean(self):
        data = super().clean()
        opening, closing = data.get("opening_time"), data.get("closing_time")
        if opening and closing and opening >= closing:
            raise ValidationError("La hora de cierre debe ser posterior a la de apertura.")
        return data


class ServiceForm(StyledModelForm):
    class Meta:
        model = Service
        fields = ["name", "price", "duration_minutes", "is_active"]

    def clean_duration_minutes(self):
        value = self.cleaned_data["duration_minutes"]
        if not 5 <= value <= 480:
            raise ValidationError("La duración debe estar entre 5 y 480 minutos.")
        return value


class BarberForm(StyledModelForm):
    class Meta:
        model = Barber
        fields = ["name", "bio", "photo", "is_active"]

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        validate_image_size(photo)
        return photo
