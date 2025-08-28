from django import forms

from .models import Person, TokenID, Zone


class PersonForm(forms.ModelForm):
    class Meta:
        model = Person
        fields = ("name", "RUT", "email")


class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = "__all__"


class RequestForm(forms.Form):
    person_name = forms.CharField(label="Nombre Completo", max_length=100)
    rut = forms.CharField(label="RUT", max_length=12)
    email = forms.EmailField(required=False)
    rfid_code = forms.CharField(label="Código RFID", max_length=50)
    visit_reason = forms.CharField(label="Motivo de la visita", widget=forms.Textarea, required=False)

    def clean_rfid_code(self):
        code = self.cleaned_data["rfid_code"]
        if TokenID.objects.filter(RFIDCode=code).exists():
            raise forms.ValidationError(f"Token con código RFID '{code}' ya existe.")
        return code
