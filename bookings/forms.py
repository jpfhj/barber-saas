from django import forms


class BookingForm(forms.Form):
    barber = forms.IntegerField(widget=forms.HiddenInput)
    service = forms.IntegerField(widget=forms.HiddenInput)
    date = forms.DateField(widget=forms.HiddenInput)
    start_time = forms.TimeField(widget=forms.HiddenInput)
    name = forms.CharField(label="Tu nombre", max_length=120)
    phone = forms.CharField(label="Celular / WhatsApp", max_length=20)
    data_consent = forms.BooleanField(
        label="Autorizo el tratamiento de mis datos personales para gestionar mi cita.",
        required=True,
    )
