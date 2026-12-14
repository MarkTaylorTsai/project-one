# Contributing

The Django project lives in `area_book_planner/src`; run the commands below from there.

## Set up

```bash
python -m venv .venv
source .venv/bin/activate                    # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env                         # optional; DJANGO_DEBUG=1 is enough locally
DJANGO_DEBUG=1 python manage.py migrate
DJANGO_DEBUG=1 python manage.py runserver
```

## Before you open a pull request

```bash
ruff check . && ruff format --check .
pytest
DJANGO_DEBUG=1 python manage.py makemigrations --check --dry-run
```

- Add tests next to the app you change (`people/tests.py`, `quest/tests/`, ...).
- Commit migrations with the model changes that need them.
- To change dependencies, edit `requirements.in` or `requirements-dev.in` and run
  `pip-compile --strip-extras <file>.in` (from `pip-tools`), then commit both files.
- Never commit `.env`, database files or real personal data.
