from django.urls import path

from . import views

urlpatterns = [
    path("", views.MesRdv.as_view(), name="mes_rdv"),
    path("prendre/", views.PrendreRdv.as_view(), name="prendre_rdv"),
    path("<int:pk>/", views.DetailRdv.as_view(), name="detail_rdv"),
    path("<int:pk>/modifier/", views.UpdateRdv.as_view(), name="update_rdv"),
    path("<int:pk>/annuler/", views.annuler_rdv, name="annuler_rdv"),
]
