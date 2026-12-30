from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Appointment
from .permissions import IsPatientOwner
from .serializers import AppointmentSerializer


class AppointmentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsPatientOwner]

    def get_queryset(self):
        return Appointment.objects.filter(patient=self.request.user.patient)

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient)


class AppointmentDetailAPIView(generics.RetrieveUpdateAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    # IsPatientOwner renvoie 403 pour le rendez-vous d'un autre patient
    permission_classes = [IsAuthenticated, IsPatientOwner]
