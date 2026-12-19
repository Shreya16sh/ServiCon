from django import forms
from django.utils import timezone
from .models import Booking


class BookingForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        label="Preferred date & time",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M"])

    class Meta:
        model = Booking
        fields = ["scheduled_for", "address", "notes"]
        labels = {"address": "Service address", "notes": "Anything the provider should know? (optional)"}
        widgets = {"address": forms.Textarea(attrs={"rows": 3}), "notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs["class"] = "form-control"

    def clean_scheduled_for(self):
        when = self.cleaned_data["scheduled_for"]
        if when <= timezone.now():
            raise forms.ValidationError("Pick a time in the future.")
        return when
