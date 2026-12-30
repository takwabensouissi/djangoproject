from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("bonjour/<str:classe>/", views.bonjour, name="bonjour"),

    # Même page, deux méthodes : vue fonction puis ListView
    path("medecins/fonction/", views.list_medecin, name="list_medecin_fonction"),
    path("medecins/", views.ListMedecin.as_view(), name="list_medecin"),

    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(
        template_name="AccountApp/login.html", authentication_form=LoginForm,
    ), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
