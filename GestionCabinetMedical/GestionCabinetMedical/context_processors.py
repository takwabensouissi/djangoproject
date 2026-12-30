from django.conf import settings


def classe(request):
    """Rend la variable {{ CLASSE }} disponible dans tous les templates."""
    return {"CLASSE": settings.CLASSE}
