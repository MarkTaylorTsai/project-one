# Area Book Planner

[![CI](https://github.com/MarkTaylorTsai/project-one/actions/workflows/ci.yml/badge.svg)](https://github.com/MarkTaylorTsai/project-one/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![Django 5.2 LTS](https://img.shields.io/badge/Django-5.2%20LTS-0C4B33)

A Django web app for keeping a book of the people in an area and planning
"quests" (tasks) to do, grouped by category. People are managed through web
pages; quests and categories through the Django admin or a GraphQL API.

## Features

- **People** (`/people/`, login required) – list with search and paging,
  add, edit and delete. Each person has a name, gender, age, unique e-mail
  and notes.
- **Quests** – categories and quests with a description, due date and done
  flag. Managed in the admin (`/admin/`) or with GraphQL (`/graphql/`):
  - queries (login required): `category`, `allCategories`, `quest`,
    `allQuests` (relay connections with filters such as `title_Icontains`,
    `completed`, `category_Title`, `dueDate_Lte`)
  - mutations (login required): `createCategory`, `updateCategory`,
    `deleteCategory`, `createQuest`, `updateQuest` (partial), `deleteQuest`
- **Home page** – recent people and open quests once logged in.
- Custom user model (`users.CustomUser`) with a unique e-mail.
- `/healthz` health check (checks the database) for Docker and load balancers.

<!-- Screenshots: add images of the people list and home page here. -->

## Tech stack

- Python 3.12+, Django 5.2 LTS, graphene-django 3, django-filter
- PostgreSQL 16 via psycopg 3 (SQLite for local development)
- Gunicorn and WhiteNoise (compressed, cache-busted static files)
- Docker multi-stage image and Docker Compose
- pytest + pytest-django, ruff (lint and format), GitHub Actions, Dependabot

## Local setup (SQLite, no Docker)

```sh
cd area_book_planner/src
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
export DJANGO_DEBUG=1              # Windows: set DJANGO_DEBUG=1
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. With `DJANGO_DEBUG=1` and no
`DJANGO_SECRET_KEY`, a random key is generated on each start. The GraphiQL
explorer at `/graphql/` is only shown in debug mode.

The PostgreSQL driver is `psycopg[binary]`, which ships its own client
library, so nothing needs to be compiled.

## Running with Docker Compose (PostgreSQL)

```sh
cd area_book_planner/src
cp .env.example .env               # fill in a secret key and database credentials
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

The app is served by Gunicorn on http://localhost:8004/. Migrations run when
the container starts (set `SKIP_MIGRATIONS=1` to skip them, e.g. on extra
replicas), static files are collected during the build and served by
WhiteNoise, and the image has a `HEALTHCHECK` on `/healthz`. The image is a
two-stage build on `python:3.12-slim` and runs as a non-root user.
`kong.yml` is a declarative Kong config that routes `/myapp` to the `web`
service if you put Kong in front of it.

## Configuration

All settings come from environment variables (see
`area_book_planner/src/.env.example`):

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required unless `DJANGO_DEBUG` is on |
| `DJANGO_DEBUG` | `1` for development; default off |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names (default `localhost,127.0.0.1`) |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated origins when served over HTTPS behind a proxy |
| `DJANGO_SECURE_COOKIES` | `1` to send session/CSRF cookies over HTTPS only |
| `DJANGO_SECURE_SSL_REDIRECT` | `1` to redirect HTTP to HTTPS (`/healthz` is exempt) |
| `DJANGO_SECURE_HSTS_SECONDS` | HSTS max-age in seconds; `0` (default) turns HSTS off |
| `DJANGO_SECURE_HSTS_PRELOAD` | `1` to allow submitting the site to the HSTS preload list |
| `DJANGO_BEHIND_PROXY` | `1` to trust `X-Forwarded-Proto` from a TLS-terminating proxy |
| `DJANGO_LOG_LEVEL` | Console log level (default `INFO`) |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | PostgreSQL database; SQLite is used when `POSTGRES_DB` is empty |
| `DB_HOST`, `DB_PORT` | PostgreSQL host (default `db`) and port (default `5432`) |
| `DB_CONN_MAX_AGE` | Seconds to reuse database connections (default `60`) |
| `GUNICORN_WORKERS`, `GUNICORN_THREADS`, `GUNICORN_TIMEOUT` | Gunicorn tuning (see `gunicorn.conf.py`) |

Before going live, run `python manage.py check --deploy` with your production
environment; CI runs it with HTTPS settings turned on.

## GraphQL example

GraphQL requests must send the CSRF token (the `csrftoken` cookie value in an
`X-CSRFToken` header) and come from a logged-in session.

```graphql
mutation {
  createCategory(title: "Service") { category { id title } }
}

mutation {
  createQuest(input: { title: "Visit Ana", category: "1", dueDate: "2027-01-15" }) {
    quest { id title completed dueDate }
  }
}

{
  allQuests(completed: false) {
    edges { node { id title dueDate category { title } } }
  }
}
```

## Development

Run these from `area_book_planner/src`:

| Command | What it does |
| --- | --- |
| `pytest` | Run the test suite (uses `area_book_planner.settings_test`) |
| `pytest --cov` | Tests with a coverage report |
| `ruff check .` / `ruff format .` | Lint / format |
| `DJANGO_DEBUG=1 python manage.py makemigrations --check --dry-run` | Check that migrations are committed |
| `DJANGO_DEBUG=1 python manage.py runserver` | Development server |
| `pip-compile --strip-extras requirements.in` | Re-pin dependencies after editing `requirements.in` |

`python manage.py test --settings=area_book_planner.settings_test` also works.

## Testing and CI

The tests cover the people pages and form, the user admin and
`createsuperuser`, the quest models, every GraphQL mutation and query
(including login checks and error messages), the health check, the home page
and the settings for debug and production environments.

GitHub Actions (`.github/workflows/ci.yml`) runs on every pull request:
ruff, a migrations check and `check --deploy`; the tests on Python 3.12 and
3.13 with SQLite and on PostgreSQL 16; and a Docker job that builds the image,
starts the Compose stack with a throwaway `.env`, waits for both health checks
and smoke-tests the site. Dependabot checks pip, Docker and GitHub Actions
updates weekly and keeps Django on the 5.2 LTS line.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Deployment notes

- Build the image from `area_book_planner/src` and provide the environment
  variables above (never bake `.env` into the image; `.dockerignore` excludes it).
- Put HTTPS in front (Kong, nginx or a cloud load balancer), then set
  `DJANGO_BEHIND_PROXY=1`, `DJANGO_SECURE_COOKIES=1`,
  `DJANGO_SECURE_SSL_REDIRECT=1`, `DJANGO_SECURE_HSTS_SECONDS` and
  `DJANGO_CSRF_TRUSTED_ORIGINS`.
- Logs go to stdout/stderr.

## Project structure

```
area_book_planner/src/
  area_book_planner/   settings (+ settings_test), URLs, GraphQL schema, home and health views
  people/              Person model, forms, views, URLs, tests
  quest/               Category and Quest models, GraphQL types/queries/mutations, permissions, tests
  users/               Custom user model and admin
  templates/           base, home, people and login templates
  Dockerfile, docker-compose.yml, docker-entrypoint.sh, healthcheck.py, gunicorn.conf.py, kong.yml
  .devcontainer/       VS Code dev container
  requirements*.in/.txt  Runtime and dev dependencies (pip-tools)
  pyproject.toml       ruff, pytest and coverage settings
.github/               CI workflow, Dependabot, issue and PR templates
```
