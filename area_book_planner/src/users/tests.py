from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class UserTests(TestCase):
    def test_createsuperuser_command(self):
        call_command(
            "createsuperuser",
            interactive=False,
            username="admin",
            email="admin@example.com",
            stdout=StringIO(),
        )
        user = get_user_model().objects.get(username="admin")
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.email, "admin@example.com")

    def test_admin_add_user_hashes_password(self):
        admin = get_user_model().objects.create_superuser("root", "root@example.com", "a-long-test-password")
        self.client.force_login(admin)
        response = self.client.post(
            reverse("admin:users_customuser_add"),
            {
                "username": "newbie",
                "email": "newbie@example.com",
                "password1": "Another-long-pass-123",
                "password2": "Another-long-pass-123",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username="newbie")
        self.assertNotEqual(user.password, "Another-long-pass-123")
        self.assertTrue(user.check_password("Another-long-pass-123"))

    def test_home_page(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Log in")
        user = get_user_model().objects.create_user("mark", "mark@example.com", "a-long-test-password")
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Open quests")
