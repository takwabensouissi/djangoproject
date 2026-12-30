from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.admin import AppointmentInline

from .forms import DoctorCreationForm, PatientCreationForm
from .models import Doctor, Patient, Specialty, User

admin.site.register(User, UserAdmin)


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    search_fields = ["name"]


# ---------- Question III.2 : Patient ----------
class PatientAdmin(UserAdmin):
    add_form = PatientCreationForm
    add_fieldsets = (
        (None, {"fields": ("username", "first_name", "last_name", "email",
                           "national_id", "phone", "birth_date",
                           "password1", "password2")}),
    )
    fieldsets = UserAdmin.fieldsets + (
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )
    list_display = ["username", "last_name", "first_name", "national_id", "phone"]
    search_fields = ["last_name", "first_name", "national_id"]
    inlines = [AppointmentInline]

    def get_readonly_fields(self, request, obj=None):
        # obj vaut None à la création, et le patient existant à la modification
        return ["national_id"] if obj else []


admin.site.register(Patient, PatientAdmin)


# ---------- Question III.3 : Doctor ----------
@admin.register(Doctor)
class DoctorAdmin(UserAdmin):
    add_form = DoctorCreationForm
    add_fieldsets = (
        (None, {"fields": ("username", "first_name", "last_name",
                           "license_number", "phone",
                           "password1", "password2")}),
    )
    fieldsets = UserAdmin.fieldsets + (
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )
    list_display = ["username", "last_name", "first_name", "license_number", "phone"]
    filter_horizontal = ["specialties"]
    search_fields = ["license_number", "last_name", "first_name"]

    def get_readonly_fields(self, request, obj=None):
        return ["license_number"] if obj else []
