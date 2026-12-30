from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from AccountApp.mixins import PatientRequiredMixin, patient_required

from .forms import PrendreRdvForm, SpecialtyFilterForm, UpdateRdvForm
from .models import Appointment


# Question 7
class PrendreRdv(PatientRequiredMixin, CreateView):
    model = Appointment
    form_class = PrendreRdvForm
    template_name = "AppointmentApp/prendre_rdv.html"
    success_url = reverse_lazy("mes_rdv")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        self.filter_form = SpecialtyFilterForm(self.request.GET)
        if self.filter_form.is_valid():
            kwargs["specialty"] = self.filter_form.cleaned_data["specialty"]
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        return context

    def form_valid(self, form):
        # Le patient vient de la session, jamais du formulaire
        form.instance.patient = self.request.user.patient
        form.instance.status = Appointment.Status.PENDING
        messages.success(self.request, "Demande de rendez-vous enregistrée.")
        return super().form_valid(form)


# Question 8
class MesRdv(PatientRequiredMixin, ListView):
    template_name = "AppointmentApp/mes_rdv.html"
    context_object_name = "appointments"

    def get_queryset(self):
        return (Appointment.objects.filter(patient=self.request.user.patient)
                .select_related("doctor").order_by("appointment_date"))


# Question 9
class DetailRdv(PatientRequiredMixin, DetailView):
    template_name = "AppointmentApp/detail_rdv.html"
    context_object_name = "appointment"

    def get_queryset(self):
        # Le rendez-vous d'un autre patient donne donc une erreur 404
        return Appointment.objects.filter(patient=self.request.user.patient)


# Question 10
class UpdateRdv(PatientRequiredMixin, UpdateView):
    form_class = UpdateRdvForm
    template_name = "AppointmentApp/update_rdv.html"
    success_url = reverse_lazy("mes_rdv")

    def get_queryset(self):
        # Modifiable seulement tant qu'il est « En attente »
        return Appointment.objects.filter(
            patient=self.request.user.patient, status=Appointment.Status.PENDING,
        )


# Question 11
@require_POST
@patient_required
def annuler_rdv(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, patient=request.user.patient)
    appointment.status = Appointment.Status.CANCELLED
    appointment.save()
    messages.success(request, "Rendez-vous annulé.")
    return redirect("mes_rdv")
