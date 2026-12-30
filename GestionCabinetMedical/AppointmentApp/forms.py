from django import forms

from AccountApp.models import Doctor, Specialty

from .models import Appointment


def date_widget():
    return forms.DateTimeInput(
        attrs={"type": "datetime-local", "class": "form-control"},
        format="%Y-%m-%dT%H:%M",
    )


class SpecialtyFilterForm(forms.Form):
    """Petit formulaire GET qui filtre la liste des médecins."""
    specialty = forms.ModelChoiceField(
        Specialty.objects.all(), required=False,
        label="Spécialité", empty_label="Toutes les spécialités",
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class PrendreRdvForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["doctor", "appointment_date", "reason"]
        widgets = {
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "appointment_date": date_widget(),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, specialty=None, **kwargs):
        super().__init__(*args, **kwargs)
        if specialty:
            self.fields["doctor"].queryset = Doctor.objects.filter(specialties=specialty)


class UpdateRdvForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["appointment_date", "reason"]
        widgets = {
            "appointment_date": date_widget(),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def clean_appointment_date(self):
        # Le médecin n'est pas dans ce formulaire, donc Django ne vérifie pas
        # la contrainte (médecin, date) tout seul : on le fait ici.
        date = self.cleaned_data["appointment_date"]
        taken = Appointment.objects.filter(
            doctor=self.instance.doctor, appointment_date=date,
        ).exclude(pk=self.instance.pk)
        if taken.exists():
            raise forms.ValidationError("Ce médecin a déjà un rendez-vous à cette date.")
        return date
