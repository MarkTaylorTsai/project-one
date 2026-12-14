from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import PersonForm
from .models import Person


class PersonFormTests(TestCase):
    def test_valid_form_lowercases_email(self):
        form = PersonForm(data={"name": "Ana", "gender": "female", "age": 30, "email": "Ana@Example.COM"})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["email"], "ana@example.com")

    def test_rejects_bad_age_and_gender(self):
        form = PersonForm(data={"name": "Ben", "gender": "Your gender", "age": 200, "email": "ben@example.com"})
        self.assertFalse(form.is_valid())
        self.assertIn("gender", form.errors)
        self.assertIn("age", form.errors)

    def test_email_must_be_unique(self):
        Person.objects.create(name="Ana", age=30, email="ana@example.com")
        form = PersonForm(data={"name": "Other", "age": 20, "email": "ANA@example.com"})
        # The model's unique check runs on the cleaned (lower-cased) value.
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)


class PersonViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("mark", "mark@example.com", "a-long-test-password")
        self.person = Person.objects.create(name="Ana", gender="female", age=30, email="ana@example.com")

    def test_login_required(self):
        response = self.client.get(reverse("people:list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('people:list')}")

    def test_list_and_search(self):
        self.client.force_login(self.user)
        Person.objects.create(name="Ben", age=40, email="ben@example.com")
        response = self.client.get(reverse("people:list"), {"q": "ana"})
        self.assertContains(response, "ana@example.com")
        self.assertNotContains(response, "ben@example.com")

    def test_create_update_delete(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("people:create"),
            {"name": "Cara", "gender": "", "age": 25, "email": "cara@example.com", "notes": ""},
        )
        self.assertRedirects(response, reverse("people:list"))
        cara = Person.objects.get(email="cara@example.com")

        response = self.client.post(
            reverse("people:edit", args=[cara.pk]),
            {"name": "Cara Lin", "gender": "other", "age": 26, "email": "cara@example.com", "notes": "Met at the park"},
        )
        self.assertRedirects(response, reverse("people:list"))
        cara.refresh_from_db()
        self.assertEqual((cara.name, cara.age), ("Cara Lin", 26))

        response = self.client.post(reverse("people:delete", args=[cara.pk]))
        self.assertRedirects(response, reverse("people:list"))
        self.assertFalse(Person.objects.filter(pk=cara.pk).exists())

    def test_old_create_url_redirects(self):
        response = self.client.get("/create")
        self.assertRedirects(response, reverse("people:create"), status_code=301, fetch_redirect_response=False)
