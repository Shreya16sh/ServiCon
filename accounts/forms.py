from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=[("customer", "I want to book services"),
                                      ("provider", "I want to offer services")],
                             initial="customer")
    business_name = forms.CharField(max_length=120, required=False,
                                    help_text="Providers only: your business or professional name.")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "phone", "city")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["first_name"].required = True
        for name, f in self.fields.items():
            f.widget.attrs["class"] = "form-select" if name == "role" else "form-control"

    def clean(self):
        data = super().clean()
        if data.get("role") == "provider" and not data.get("business_name"):
            self.add_error("business_name", "Enter a business name to register as a provider.")
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data["role"]
        if commit:
            user.save()
            if user.is_provider:
                from services.models import ProviderProfile
                ProviderProfile.objects.create(user=user, business_name=self.cleaned_data["business_name"],
                                               city=user.city)
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "city")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs["class"] = "form-control"
