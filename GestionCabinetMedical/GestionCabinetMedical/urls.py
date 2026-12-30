from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework import routers
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView, TokenVerifyView,
)

from AccountApp.api_views import DoctorViewSet, SpecialtyViewSet
from AppointmentApp.api_views import (
    AppointmentDetailAPIView, AppointmentListCreateAPIView,
)

# Question 27 : routes générées automatiquement pour les ViewSets
router = routers.DefaultRouter()
router.register("medecins", DoctorViewSet)
router.register("specialites", SpecialtyViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),

    # Front-Office
    path("", include("AccountApp.urls")),
    path("rendezvous/", include("AppointmentApp.urls")),

    # API REST
    path("api/", include(router.urls)),
    path("api/rendezvous/", AppointmentListCreateAPIView.as_view(), name="api_rdv_list"),
    path("api/rendezvous/<int:pk>/", AppointmentDetailAPIView.as_view(), name="api_rdv_detail"),

    # Bouton « Log in » de l'interface navigable de DRF
    path("api-auth/", include("rest_framework.urls")),
]

# Question 21 : jetons JWT
urlpatterns += [
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/token/verify/", TokenVerifyView.as_view(), name="token_verify"),
]

# En développement, Django sert lui-même les fichiers de MEDIA_ROOT
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
