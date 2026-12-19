from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=[(5, "5 – Excellent"), (4, "4 – Good"), (3, "3 – Okay"), (2, "2 – Poor"), (1, "1 – Terrible")],
        coerce=int, widget=forms.RadioSelect(attrs={"class": "form-check-input"}))

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 4, "class": "form-control",
                                                    "placeholder": "What went well? What could be better?"})}
