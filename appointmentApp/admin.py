from django.contrib import admin

from .models import Appointment


# Séance 3 – Étape 10 : actions en masse (fonctions AVANT la classe ModelAdmin)
@admin.action(description='Confirmer les RDV',
              permissions=['change'])
def mark_as_confirmed(modeladmin, request, queryset):
    queryset.update(status='CONFIRMED')


@admin.action(description='Annuler les RDV',
              permissions=['change'])
def mark_as_cancelled(modeladmin, request, queryset):
    queryset.update(status='CANCELLED')


# Séance 3 – Étape 7 : ModelAdmin personnalisé (remplace admin.site.register(Appointment))
@admin.register(Appointment)
class AppointmentAdminPerso(admin.ModelAdmin):
    # Étape 7 : colonnes
    list_display = (
        'id', 'reason', 'status',
        'duration_minutes', 'appointment_date',
        'doctor', 'patient',
    )

    # Étape 8 : enrichir la liste
    list_filter = ('status', 'appointment_date')
    list_editable = ('status',)
    search_fields = ('duration_minutes',
                     'doctor__username',)
    list_per_page = 2
    ordering = ('appointment_date',)
    # décroissant : ('-appointment_date',)

    # Étape 9 : organiser le formulaire
    fieldsets = (
        ('Appointment Information', {
            'fields': ('reason', 'status')
        }),
        ('Appointment Details', {
            'fields': ('duration_minutes',
                       'appointment_date', 'doctor', 'patient')
        }),
        ('Non Editable', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

    # Étape 10 : actions
    actions = [mark_as_confirmed, mark_as_cancelled]
