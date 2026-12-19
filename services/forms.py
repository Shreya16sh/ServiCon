from django import forms
from .models import Service, ProviderProfile


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            if isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs["class"] = "form-check-input"
            elif isinstance(f.widget, forms.Select):
                f.widget.attrs["class"] = "form-select"
            else:
                f.widget.attrs["class"] = "form-control"


class ServiceForm(StyledModelForm):
    class Meta:
        model = Service
        fields = ["title", "category", "description", "price", "location", "is_available"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price


class ProviderProfileForm(StyledModelForm):
    class Meta:
        model = ProviderProfile
        fields = ["business_name", "bio", "city", "experience_years"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}
