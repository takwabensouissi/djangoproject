from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView

from .forms import PatientRegisterForm
from .models import Doctor, Patient


class HomeView(TemplateView):
    template_name = "home.html"


# Question 5
def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}", content_type="text/plain; charset=utf-8")


# Question 6, méthode 1 : vue fonction
def list_medecin(request):
    doctors = Doctor.objects.all()
    return render(request, "AccountApp/list_medecin.html", {"doctors": doctors})


# Question 6, méthode 2 : vue générique
class ListMedecin(ListView):
    model = Doctor
    template_name = "AccountApp/list_medecin.html"
    context_object_name = "doctors"


# Question 15
class RegisterView(CreateView):
    model = Patient
    form_class = PatientRegisterForm
    template_name = "AccountApp/register.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        messages.success(self.request, "Compte créé. Vous pouvez vous connecter.")
        return super().form_valid(form)
