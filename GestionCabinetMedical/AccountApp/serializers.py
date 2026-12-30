from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Doctor, Patient, Specialty


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ["id", "name"]


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        # Pas de "__all__" : cela exposerait le mot de passe haché, is_superuser...
        # username et password sont seulement acceptés en écriture (création du
        # compte par un administrateur), ils n'apparaissent jamais dans les réponses.
        fields = ["id", "license_number", "first_name", "last_name",
                  "email", "phone", "specialties", "username", "password"]
        extra_kwargs = {
            "username": {"write_only": True, "required": False},
            "password": {"write_only": True, "required": False,
                         "validators": [validate_password]},
        }

    def validate_license_number(self, value):
        if self.instance and value != self.instance.license_number:
            raise serializers.ValidationError("Non modifiable après la création.")
        return value

    def validate(self, attrs):
        if self.instance is None:
            missing = {f: "Ce champ est obligatoire." for f in ("username", "password")
                       if not attrs.get(f)}
            if missing:
                raise serializers.ValidationError(missing)
        return attrs

    def create(self, validated_data):
        specialties = validated_data.pop("specialties", [])
        password = validated_data.pop("password")
        doctor = Doctor(**validated_data)
        doctor.set_password(password)  # le mot de passe est toujours haché
        doctor.save()
        doctor.specialties.set(specialties)
        return doctor

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        if password:
            instance.set_password(password)
        return super().update(instance, validated_data)


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "national_id", "first_name", "last_name",
                  "email", "phone", "birth_date"]
        read_only_fields = ["national_id"]
