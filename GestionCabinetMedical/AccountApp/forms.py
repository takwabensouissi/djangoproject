from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Doctor, Patient


class DoctorCreationForm(UserCreationForm):
    """Utilisé uniquement dans l'admin : seul l'administrateur crée les médecins."""

    class Meta(UserCreationForm.Meta):
        model = Doctor
        fields = ("username", "first_name", "last_name", "license_number", "phone")


class PatientCreationForm(UserCreationForm):
    """Utilisé dans l'admin et dans la page d'inscription (register)."""

    class Meta(UserCreationForm.Meta):
        model = Patient
        fields = ("username", "first_name", "last_name", "email",
                  "national_id", "phone", "birth_date")
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }


class PatientRegisterForm(PatientCreationForm):
    """Même formulaire, avec les classes CSS de Bootstrap et le nom obligatoire."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class LoginForm(AuthenticationForm):
    """Formulaire de connexion de Django, avec les classes CSS de Bootstrap."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
