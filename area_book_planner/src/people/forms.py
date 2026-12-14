from django import forms

from .models import Person


class PersonForm(forms.ModelForm):
    class Meta:
        model = Person
        fields = ["name", "gender", "age", "email", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_email(self):
        # Store e-mail addresses in lower case so the unique check is case-insensitive.
        return self.cleaned_data["email"].strip().lower()
