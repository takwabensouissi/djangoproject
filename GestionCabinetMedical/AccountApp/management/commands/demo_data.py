"""Crée des données de démonstration : python manage.py demo_data

Comptes de test, pour le développement local uniquement.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty, User
from AppointmentApp.models import Appointment

ADMIN_USERNAME = "admin"
PATIENT_USERNAME = "patient1"
DEMO_PASSWORD = "Cabinet-2026"  # le même pour tous les comptes de démonstration

DOCTORS = [
    ("medecin1", "Sami", "Trabelsi", "MED001", "Cardiologie"),
    ("medecin2", "Leila", "Gharbi", "MED002", "Dermatologie"),
    ("medecin3", "Karim", "Jaziri", "MED003", "Pédiatrie"),
]


class Command(BaseCommand):
    help = "Crée un admin, trois médecins, un patient et deux rendez-vous de test."

    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.exists():
            self.stdout.write("La base contient déjà des comptes : rien n'est ajouté.")
            return

        User.objects.create_superuser(ADMIN_USERNAME, password=DEMO_PASSWORD)
        doctors = []
        for username, first_name, last_name, license_number, specialty in DOCTORS:
            doctor = Doctor.objects.create_user(
                username, password=DEMO_PASSWORD, first_name=first_name,
                last_name=last_name, license_number=license_number, phone="71000000")
            doctor.specialties.add(Specialty.objects.create(name=specialty))
            doctors.append(doctor)

        patient = Patient.objects.create_user(
            PATIENT_USERNAME, password=DEMO_PASSWORD, first_name="Amine", last_name="Ali",
            national_id="00000001", phone="20000000", birth_date=date(2000, 1, 1))

        tomorrow = (timezone.localtime() + timedelta(days=1)).replace(
            hour=10, minute=0, second=0, microsecond=0)
        Appointment.objects.create(
            doctor=doctors[0], patient=patient, reason="Contrôle", appointment_date=tomorrow)
        Appointment.objects.create(
            doctor=doctors[1], patient=patient, reason="Consultation",
            appointment_date=tomorrow + timedelta(days=1), status=Appointment.Status.CONFIRMED)
        self.stdout.write(self.style.SUCCESS("Données de démonstration créées."))
