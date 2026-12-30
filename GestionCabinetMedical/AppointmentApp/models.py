from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    reason = models.TextField("motif")
    prescription = models.FileField(
        "ordonnance",
        upload_to="prescriptions/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )
    status = models.CharField(
        "statut", max_length=10, choices=Status.choices, default=Status.PENDING,
    )
    duration_minutes = models.PositiveIntegerField("durée (minutes)", default=30)
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)
    doctor = models.ForeignKey(
        "AccountApp.Doctor", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="médecin",
    )
    patient = models.ForeignKey(
        "AccountApp.Patient", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="patient",
    )
    appointment_date = models.DateTimeField("date du rendez-vous")

    class Meta:
        verbose_name = "rendez-vous"
        verbose_name_plural = "rendez-vous"
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
                violation_error_message="Ce médecin a déjà un rendez-vous à cette date.",
            ),
        ]

    def __str__(self):
        date = timezone.localtime(self.appointment_date).strftime("%d/%m/%Y %H:%M")
        return f"{self.patient} avec {self.doctor} le {date} ({self.get_status_display()})"

    def date_has_changed(self, new_date):
        """Vrai à la création, ou si new_date diffère de la date enregistrée."""
        if self.pk is None:
            return True
        old_date = (Appointment.objects.filter(pk=self.pk)
                    .values_list("appointment_date", flat=True).first())
        return old_date != new_date

    def clean(self):
        super().clean()
        # appointment_date vaut None si le champ est vide ou invalide
        if (self.appointment_date
                and self.date_has_changed(self.appointment_date)
                and self.appointment_date <= timezone.now()):
            raise ValidationError({
                "appointment_date": "La date du rendez-vous doit être dans le futur.",
            })
