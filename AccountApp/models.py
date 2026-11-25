from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


# Séance 3 – Étape 3 : validateur personnalisé (reçoit la VALEUR du champ)
def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError("Date invalide")


class User(AbstractUser):
    pass


class Speciality(models.Model):
    name = models.CharField(max_length=100)

    # Séance 3 – Étape 6 : nom de l'objet ("Speciality object (1)" -> "Cardiologie")
    def __str__(self):
        return self.name


class Doctor(User):
    license_number = models.CharField(max_length=6, unique=True)
    phone = models.CharField(max_length=8)
    specialties = models.ManyToManyField('Speciality', related_name='doctors')

    # Séance 3 – Étape 6 : nom du modèle
    class Meta:
        verbose_name = 'Doctor'
        verbose_name_plural = 'Doctors'


class Patient(User):
    national_id = models.CharField(max_length=8, unique=True, validators=[RegexValidator(
        r"^\d{8}$", message="La CIN doit contenir 8 chiffres.")])
    phone = models.CharField(max_length=8)
    birth_date = models.DateField(
        validators=[validate_past_date]
    )

    # Séance 3 – Étape 6 : nom du modèle
    class Meta:
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
