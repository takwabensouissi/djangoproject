from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, Doctor, Patient, Speciality

# Séance 3 – Étape 5 : faire apparaître les modèles dans l'Admin
# UserAdmin préserve la gestion des mots de passe.
admin.site.register(User, UserAdmin)
admin.site.register(Doctor)
admin.site.register(Patient)
admin.site.register(Speciality)
