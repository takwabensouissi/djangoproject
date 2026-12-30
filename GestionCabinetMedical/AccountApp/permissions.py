from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Lecture pour tout le monde, écriture réservée aux administrateurs."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)
