from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty, User

from .models import Appointment

PASSWORD = "Test-pass-2026"


def local(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


class BaseTest(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create_user(
            "doc", password=PASSWORD, license_number="123456", phone="12345678")
        self.patient = Patient.objects.create_user(
            "pat", password=PASSWORD, national_id="11111111", phone="12345678", birth_date=date(2000, 1, 1))
        self.other = Patient.objects.create_user(
            "autre", password=PASSWORD, national_id="22222222", phone="12345678", birth_date=date(2000, 1, 1))
        self.future = (timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)
        self.past = self.future - timedelta(days=10)

    def rdv(self, patient=None, **kwargs):
        kwargs.setdefault("appointment_date", self.future)
        return Appointment.objects.create(
            doctor=self.doctor, patient=patient or self.patient, reason="Contrôle", **kwargs)


class ModelTests(BaseTest):
    def test_date_rule(self):
        with self.assertRaises(ValidationError):
            Appointment(doctor=self.doctor, patient=self.patient, reason="x",
                        appointment_date=self.past).full_clean()
        old = self.rdv(appointment_date=self.past)
        old.prescription = SimpleUploadedFile("o.pdf", b"x")
        old.full_clean()  # un rendez-vous passé reste modifiable
        old.prescription = SimpleUploadedFile("o.exe", b"x")
        with self.assertRaises(ValidationError):
            old.full_clean()

    def test_unique(self):
        self.rdv()
        with self.assertRaises(ValidationError):
            Appointment(doctor=self.doctor, patient=self.other, reason="x",
                        appointment_date=self.future).full_clean()


class FrontTests(BaseTest):
    def test_access(self):
        for name in ("mes_rdv", "prendre_rdv"):
            url = reverse(name)
            self.client.logout()
            self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
            self.client.force_login(self.doctor)
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_crud(self):
        self.client.login(username="pat", password=PASSWORD)
        data = {"doctor": self.doctor.pk, "appointment_date": local(self.future), "reason": "Toux"}
        self.assertRedirects(self.client.post(reverse("prendre_rdv"), data), reverse("mes_rdv"))
        rdv = Appointment.objects.get()
        self.assertEqual((rdv.patient, rdv.status), (self.patient, "PENDING"))
        self.assertEqual(self.client.post(reverse("prendre_rdv"), data).status_code, 200)  # créneau pris
        self.assertContains(self.client.get(reverse("detail_rdv", args=[rdv.pk])), "Toux")

        url = reverse("update_rdv", args=[rdv.pk])
        self.assertContains(self.client.get(url), local(self.future))
        busy = self.rdv(self.other, appointment_date=self.future + timedelta(hours=1))
        r = self.client.post(url, {"appointment_date": local(busy.appointment_date), "reason": "x"})
        self.assertContains(r, "déjà un rendez-vous")
        r = self.client.post(url, {"appointment_date": local(self.future), "reason": "Fièvre", "status": "CONFIRMED"})
        rdv.refresh_from_db()
        self.assertEqual((rdv.reason, rdv.status), ("Fièvre", "PENDING"))

        cancel = reverse("annuler_rdv", args=[rdv.pk])
        self.assertEqual(self.client.get(cancel).status_code, 405)
        self.assertContains(self.client.post(cancel, follow=True), "disabled>Annuler")
        self.assertEqual(self.client.get(url).status_code, 404)
        for name in ("detail_rdv", "update_rdv"):
            self.assertEqual(self.client.get(reverse(name, args=[busy.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("annuler_rdv", args=[busy.pk])).status_code, 404)

    def test_specialty_filter(self):
        cardio = Specialty.objects.create(name="Cardiologie")
        self.client.force_login(self.patient)
        url = reverse("prendre_rdv")
        option = f'<option value="{self.doctor.pk}">{self.doctor}</option>'
        self.assertContains(self.client.get(url), option, html=True)
        self.assertNotContains(self.client.get(url, {"specialty": cardio.pk}), option, html=True)


class AdminTests(BaseTest):
    def test_admin(self):
        self.client.force_login(User.objects.create_superuser("admin", password=PASSWORD))
        today = self.rdv(appointment_date=timezone.now(), duration_minutes=45)
        self.rdv(appointment_date=self.past)
        url = "/admin/AppointmentApp/appointment/"
        self.client.post(url, {"action": "confirm_appointments", "_selected_action": [today.pk]})
        page = self.client.get(url)
        self.assertContains(page, 'field-doctor_confirmed_minutes_today">45<')
        for value, count in (("today", 1), ("upcoming", 0)):
            page = self.client.get(url, {"periode": value})
            self.assertEqual(page.context["cl"].result_count, count)
        self.assertEqual(self.client.get(url, {"periode": "week"}).status_code, 200)
        self.client.post(url, {"action": "cancel_appointments", "_selected_action": [today.pk]})
        today.refresh_from_db()
        self.assertEqual(today.status, "CANCELLED")
        for page in ("add/", f"{today.pk}/change/"):
            self.assertContains(self.client.get(url + page), "Suivi")


class ApiTests(BaseTest):
    url = "/api/rendezvous/"

    def token(self, username="pat"):
        return self.client.post("/api/token/", {"username": username, "password": PASSWORD}).json()

    def test_jwt(self):
        tokens = self.token()
        access = self.client.post("/api/token/refresh/", {"refresh": tokens["refresh"]}).json()["access"]
        self.assertEqual(self.client.post("/api/token/verify/", {"token": access}).status_code, 200)
        self.assertEqual(self.client.post("/api/token/verify/", {"token": "faux"}).status_code, 401)
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.get(self.url, headers={"Authorization": f"Bearer {access}"}).status_code, 200)
        # La session fonctionne en parallèle
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_crud_and_owner(self):
        auth = {"Authorization": f"Bearer {self.token()['access']}"}
        body = {"doctor": self.doctor.pk, "appointment_date": self.future.isoformat(),
                "reason": "Toux", "status": "CONFIRMED", "patient": self.other.pk}
        r = self.client.post(self.url, body, headers=auth)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual((r.json()["patient"], r.json()["status"]), (self.patient.pk, "PENDING"))
        detail = f"{self.url}{r.json()['id']}/"
        self.assertEqual(self.client.post(self.url, body, headers=auth).status_code, 400)
        past = {**body, "appointment_date": self.past.isoformat()}
        self.assertEqual(self.client.post(self.url, past, headers=auth).status_code, 400)
        r = self.client.put(detail, {**body, "reason": "Fièvre"}, content_type="application/json", headers=auth)
        self.assertEqual(r.status_code, 200, r.content)
        self.rdv(self.other, appointment_date=self.future + timedelta(hours=1))
        self.assertEqual(self.client.get(self.url, headers=auth).json()["count"], 1)
        for user in ("autre", "doc"):
            other = {"Authorization": f"Bearer {self.token(user)['access']}"}
            self.assertEqual(self.client.get(detail, headers=other).status_code, 403)
        Appointment.objects.update(status="CONFIRMED")
        r = self.client.patch(detail, {"reason": "x"}, content_type="application/json", headers=auth)
        self.assertEqual(r.status_code, 400)
