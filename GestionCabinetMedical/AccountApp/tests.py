from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Doctor, Patient, Specialty, User

PASSWORD = "Test-pass-2026"


class ModelTests(TestCase):
    def test_validators(self):
        patient = Patient(username="p", password="x", national_id="123", phone="abc",
                          birth_date=timezone.localdate())
        with self.assertRaises(ValidationError) as cm:
            patient.full_clean()
        self.assertEqual(set(cm.exception.message_dict), {"national_id", "phone", "birth_date"})
        with self.assertRaises(ValidationError) as cm:
            Doctor(username="d", password="x", license_number="123", phone="12345678").full_clean()
        self.assertEqual(set(cm.exception.message_dict), {"license_number"})


class FrontTests(TestCase):
    def test_public_pages(self):
        doctor = Doctor.objects.create(username="d", last_name="Salah", license_number="123456", phone="12345678")
        doctor.specialties.add(Specialty.objects.create(name="Cardiologie"))
        self.assertContains(self.client.get("/bonjour/3A1/"), "Bonjour 3A1")
        for name in ("list_medecin", "list_medecin_fonction"):
            self.assertContains(self.client.get(reverse(name)), "Cardiologie")

    def test_register_login_logout(self):
        data = {"username": "amine", "first_name": "Amine", "last_name": "Ali",
                "email": "a@example.com", "national_id": "12345678", "phone": "22345678",
                "birth_date": "2000-01-01", "password1": PASSWORD, "password2": PASSWORD}
        self.assertRedirects(self.client.post(reverse("register"), data), reverse("login"))
        self.assertEqual(Patient.objects.get().pk, User.objects.get().pk)
        response = self.client.post(reverse("login"), {"username": "amine", "password": PASSWORD}, follow=True)
        self.assertContains(response, "Bonjour <strong>amine</strong>")
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("home"))
        # Le même username ou CIN une deuxième fois : erreur de formulaire
        response = self.client.post(reverse("register"), data)
        self.assertEqual(set(response.context["form"].errors), {"username", "national_id"})


class AdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("admin", password=PASSWORD))

    def test_create_and_readonly(self):
        response = self.client.post("/admin/AccountApp/doctor/add/", {
            "username": "doc", "license_number": "123456", "phone": "12345678",
            "password1": PASSWORD, "password2": PASSWORD})
        doctor = Doctor.objects.get()
        self.assertEqual(response.status_code, 302)
        self.assertTrue(doctor.check_password(PASSWORD))
        page = self.client.get(f"/admin/AccountApp/doctor/{doctor.pk}/change/")
        self.assertNotContains(page, 'name="license_number"')
        self.assertContains(page, 'name="specialties"')

        page = self.client.get("/admin/AccountApp/patient/add/")
        self.assertContains(page, 'name="national_id"')
        self.client.post("/admin/AccountApp/patient/add/", {
            "username": "pat", "national_id": "12345678", "phone": "12345678",
            "birth_date": "2000-01-01", "password1": PASSWORD, "password2": PASSWORD,
            "appointments-TOTAL_FORMS": 0, "appointments-INITIAL_FORMS": 0})
        patient = Patient.objects.get()
        page = self.client.get(f"/admin/AccountApp/patient/{patient.pk}/change/")
        self.assertNotContains(page, 'name="national_id"')
        self.assertContains(page, "appointments-TOTAL_FORMS")
        self.assertContains(self.client.get("/admin/AccountApp/patient/?q=12345678"), "pat")


class DoctorApiTests(TestCase):
    def test_read_public_write_admin(self):
        self.assertEqual(self.client.get("/api/medecins/").status_code, 200)
        body = {"license_number": "123456", "phone": "12345678", "first_name": "A",
                "last_name": "B", "email": "", "username": "doc", "password": PASSWORD}
        self.assertEqual(self.client.post("/api/medecins/", body).status_code, 401)
        self.client.force_login(User.objects.create_superuser("admin", password=PASSWORD))
        response = self.client.post("/api/medecins/", body)
        self.assertEqual(response.status_code, 201, response.content)
        self.assertNotIn("password", response.json())
        doctor = Doctor.objects.get()
        self.assertTrue(doctor.check_password(PASSWORD))
        url = f"/api/medecins/{doctor.pk}/"
        for body, code in (({"license_number": "999999"}, 400), ({"phone": "87654321"}, 200)):
            r = self.client.patch(url, body, content_type="application/json")
            self.assertEqual(r.status_code, code, r.content)
        r = self.client.post("/api/medecins/", {"license_number": "111111", "phone": "12345678"})
        self.assertEqual(set(r.json()), {"username", "password"})
        self.assertEqual(self.client.delete(url).status_code, 204)
