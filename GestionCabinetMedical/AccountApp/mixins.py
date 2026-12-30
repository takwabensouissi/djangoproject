from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.utils.decorators import method_decorator


def patient_required(view):
    """Non connecté -> page de login ; connecté mais pas patient -> 403."""

    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, "patient"):
            return HttpResponseForbidden("Cette page est réservée aux patients.")
        return view(request, *args, **kwargs)

    return wrapper


@method_decorator(patient_required, name="dispatch")
class PatientRequiredMixin:
    """Version de patient_required pour les vues classes."""

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
