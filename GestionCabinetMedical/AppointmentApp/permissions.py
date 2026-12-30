from rest_framework import permissions


class IsPatientOwner(permissions.BasePermission):
    """Réservé aux patients, et chacun n'accède qu'à ses propres rendez-vous."""

    def has_permission(self, request, view):
        return hasattr(request.user, "patient")

    def has_object_permission(self, request, view, obj):
        return (hasattr(request.user, "patient")
                and obj.patient_id == request.user.patient.pk)
