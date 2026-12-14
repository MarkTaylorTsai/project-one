import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from area_book_planner.settings import env_bool, env_int, env_list
from people.models import Person
from quest.models import Category, Quest

SRC = Path(__file__).resolve().parent.parent


class EnvHelperTests(SimpleTestCase):
    def test_env_bool(self):
        with mock.patch.dict(os.environ, {"FLAG": " Yes "}):
            self.assertTrue(env_bool("FLAG"))
        with mock.patch.dict(os.environ, {"FLAG": "0"}):
            self.assertFalse(env_bool("FLAG", True))
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertTrue(env_bool("FLAG", True))

    def test_env_list(self):
        with mock.patch.dict(os.environ, {"HOSTS": " a.example , ,b.example "}):
            self.assertEqual(env_list("HOSTS"), ["a.example", "b.example"])
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(env_list("HOSTS", "x,y"), ["x", "y"])

    def test_env_int(self):
        with mock.patch.dict(os.environ, {"N": "42"}):
            self.assertEqual(env_int("N"), 42)
        with mock.patch.dict(os.environ, {"N": ""}):
            self.assertEqual(env_int("N", 7), 7)
        with mock.patch.dict(os.environ, {"N": "soon"}), self.assertRaises(ImproperlyConfigured):
            env_int("N")


class SettingsStartupTests(SimpleTestCase):
    """Import the real settings module in a fresh interpreter with a given environment."""

    def load(self, **env):
        clean = {key: value for key, value in os.environ.items() if not key.startswith(("DJANGO_", "POSTGRES_"))}
        clean.update(env)
        code = (
            "import area_book_planner.settings as s;"
            "print(s.DEBUG, s.DATABASES['default']['ENGINE'], s.SECURE_HSTS_SECONDS, s.SECURE_SSL_REDIRECT,"
            " s.STORAGES['staticfiles']['BACKEND'].rsplit('.', 1)[-1])"
        )
        return subprocess.run(
            [sys.executable, "-c", code], cwd=SRC, env=clean, capture_output=True, text=True, check=False
        )

    def test_secret_key_is_required_outside_debug(self):
        result = self.load()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr)

    def test_production_settings(self):
        result = self.load(
            DJANGO_SECRET_KEY="x" * 60,
            POSTGRES_DB="abp",
            DJANGO_SECURE_HSTS_SECONDS="3600",
            DJANGO_SECURE_SSL_REDIRECT="1",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.split(),
            ["False", "django.db.backends.postgresql", "3600", "True", "CompressedManifestStaticFilesStorage"],
        )

    def test_debug_settings_use_sqlite_and_plain_static_files(self):
        result = self.load(DJANGO_DEBUG="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.split(), ["True", "django.db.backends.sqlite3", "0", "False", "StaticFilesStorage"]
        )


class HealthCheckTests(TestCase):
    def test_ok(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertIn("no-cache", response["Cache-Control"])

    def test_database_down(self):
        with mock.patch("area_book_planner.views.connection.cursor", side_effect=DatabaseError("down")):
            response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["database"], "unavailable")

    def test_only_get(self):
        self.assertEqual(self.client.post(reverse("health")).status_code, 405)


class HomePageTests(TestCase):
    def test_dashboard_counts_and_lists(self):
        user = get_user_model().objects.create_user("mark", "mark@example.com", "a-long-test-password")
        category = Category.objects.create(title="Service")
        Quest.objects.create(title="Visit Ana", category=category)
        Quest.objects.create(title="Done already", category=category, completed=True)
        Person.objects.create(name="Ana", age=30, email="ana@example.com")
        self.client.force_login(user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.context["people_count"], 1)
        self.assertEqual(response.context["open_quest_count"], 1)
        self.assertEqual(response.context["done_quest_count"], 1)
        self.assertContains(response, "Visit Ana")
        self.assertNotContains(response, "Done already")

    def test_security_headers(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["Referrer-Policy"], "same-origin")
