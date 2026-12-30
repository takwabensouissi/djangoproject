from datetime import timedelta

from django.contrib import admin
from django.db.models import Sum
from django.utils import timezone

from .models import Appointment


class AppointmentInline(admin.TabularInline):
    """Historique des rendez-vous, affiché dans la fiche d'un patient."""
    model = Appointment
    fields = ["doctor", "appointment_date", "duration_minutes", "status", "reason"]
    extra = 0


class AppointmentDateFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = "periode"

    def lookups(self, request, model_admin):
        return [
            ("today", "Aujourd'hui"),
            ("week", "Cette semaine"),
            ("upcoming", "À venir"),
        ]

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == "today":
            return queryset.filter(appointment_date__date=today)
        if self.value() == "week":
            monday = today - timedelta(days=today.weekday())
            sunday = monday + timedelta(days=6)
            return queryset.filter(appointment_date__date__range=(monday, sunday))
        if self.value() == "upcoming":
            return queryset.filter(appointment_date__gt=timezone.now())
        return queryset


@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    # update() ne déclenche pas auto_now : on renseigne updated_at nous-mêmes
    count = queryset.update(status=Appointment.Status.CONFIRMED, updated_at=timezone.now())
    modeladmin.message_user(request, f"{count} rendez-vous confirmé(s).")


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    count = queryset.update(status=Appointment.Status.CANCELLED, updated_at=timezone.now())
    modeladmin.message_user(request, f"{count} rendez-vous annulé(s).")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    # --- Liste ---
    list_display = ["__str__", "doctor", "patient", "appointment_date",
                    "duration_minutes", "status", "doctor_confirmed_minutes_today"]
    list_select_related = ["doctor", "patient"]
    list_filter = ["status", "doctor", AppointmentDateFilter]
    list_per_page = 10
    actions = [confirm_appointments, cancel_appointments]

    # --- Formulaire ---
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        ("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    readonly_fields = ["created_at", "updated_at"]
    autocomplete_fields = ["doctor", "patient"]

    @admin.display(description="Total confirmé du médecin aujourd'hui (min)")
    def doctor_confirmed_minutes_today(self, obj):
        total = Appointment.objects.filter(
            doctor=obj.doctor,
            status=Appointment.Status.CONFIRMED,
            appointment_date__date=timezone.localdate(),
        ).aggregate(total=Sum("duration_minutes"))["total"]
        return total or 0
