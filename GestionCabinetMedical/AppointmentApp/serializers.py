from django.utils import timezone
from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = "__all__"
        read_only_fields = ["patient", "status", "prescription", "created_at", "updated_at"]

    def validate_appointment_date(self, value):
        # DRF n'appelle pas Model.clean() : on répète la règle ici
        appointment = self.instance or Appointment()
        if appointment.date_has_changed(value) and value <= timezone.now():
            raise serializers.ValidationError("La date du rendez-vous doit être dans le futur.")
        return value

    def validate(self, attrs):
        # Même règle que dans le Front-Office (question 10)
        if self.instance and self.instance.status != Appointment.Status.PENDING:
            raise serializers.ValidationError(
                "Seul un rendez-vous « En attente » peut être modifié.")
        return attrs
