from rest_framework import viewsets

from .models import Doctor, Specialty
from .permissions import IsAdminOrReadOnly
from .serializers import DoctorSerializer, SpecialtySerializer


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.prefetch_related("specialties")
    serializer_class = DoctorSerializer
    permission_classes = [IsAdminOrReadOnly]


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [IsAdminOrReadOnly]
