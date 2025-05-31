from django import forms

from .models import Person, Zone

class PersonForm(forms.ModelForm):
    class Meta:
        model = Person
        fields = ("name", "RUT", "email")


class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = "__all__"
