# Security policy

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's
[private vulnerability reporting](https://github.com/MarkTaylorTsai/project-one/security/advisories/new)
with steps to reproduce. You should get a reply within a week.

## Notes for deployers

- Set a long random `DJANGO_SECRET_KEY` and keep `DJANGO_DEBUG=0` in production.
- Behind HTTPS, turn on `DJANGO_SECURE_COOKIES`, `DJANGO_SECURE_SSL_REDIRECT` and `DJANGO_SECURE_HSTS_SECONDS`
  (see `.env.example`). `python manage.py check --deploy` lists anything still missing.
- The app stores personal data (names, ages, e-mail addresses). Restrict who has accounts, back up the
  database, and follow the privacy rules that apply to you.
- Earlier commits contained a hard-coded Django secret key and database password; treat both as leaked.
