"""Settings for the test suite: production settings with test-friendly overrides.

Used by pytest (see pyproject.toml) and by
`python manage.py test --settings=area_book_planner.settings_test`.
"""

import os

# A fixed key so tests run without a .env file. Never used outside tests.
os.environ.setdefault("DJANGO_SECRET_KEY", "test-only-secret-key-not-for-production-use-0123456789")

from area_book_planner.settings import *

# Plain static file storage: the hashed manifest only exists after collectstatic.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Fast password hashing; the tests do not test hash strength.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# WhiteNoise serves the collectstatic output, which tests do not build (the
# Docker CI job checks static files end to end).
MIDDLEWARE = [entry for entry in MIDDLEWARE if not entry.startswith("whitenoise.")]
