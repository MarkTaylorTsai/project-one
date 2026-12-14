# Area Book Planner

A Django web app for keeping a book of the people in an area and planning
"quests" (tasks) to do, grouped by category. People are managed through web
pages; quests and categories through the Django admin or a GraphQL API.

## Features

- **People** (`/people/`, login required) – list with search and paging,
  add, edit and delete. Each person has a name, gender, age, unique e-mail
  and notes.
- **Quests** – categories and quests with a description, due date and done
  flag. Managed in the admin (`/admin/`) or with GraphQL (`/graphql/`):
  - queries: `category`, `allCategories`, `quest`, `allQuests` (relay
    connections with filters such as `title_Icontains`, `completed`,
    `category_Title`, `dueDate_Lte`)
  - mutations (login required): `createCategory`, `updateCategory`,
    `deleteCategory`, `createQuest`, `updateQuest` (partial), `deleteQuest`
- **Home page** – recent people and open quests once logged in.
- Custom user model (`users.CustomUser`) with a unique e-mail.

## Tech stack

Python 3.10, Django 5.0, graphene-django 3, django-filter, PostgreSQL (or
SQLite for local development), uWSGI, Docker Compose.

## Local setup (SQLite, no Docker)

```sh
cd area_book_planner/src
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export DJANGO_DEBUG=1              # Windows: set DJANGO_DEBUG=1
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. With `DJANGO_DEBUG=1` and no
`DJANGO_SECRET_KEY`, a random key is generated on each start. The GraphiQL
explorer at `/graphql/` is only shown in debug mode.

`psycopg2` needs the PostgreSQL client headers to build. If you only use
SQLite locally and it fails to install, install `psycopg2-binary` instead.

## Running with Docker Compose (PostgreSQL)

```sh
cd area_book_planner/src
cp .env.example .env               # fill in a secret key and database credentials
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

The app is served by uWSGI on http://localhost:8004/. Migrations run when
the container starts and static files are collected during the build.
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
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | PostgreSQL database; SQLite is used when `POSTGRES_DB` is empty |
| `DB_HOST`, `DB_PORT` | PostgreSQL host (default `db`) and port (default `5432`) |

## GraphQL example

GraphQL requests must send the CSRF token (the `csrftoken` cookie value in an
`X-CSRFToken` header) and a logged-in session for mutations.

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

## Tests

```sh
cd area_book_planner/src
DJANGO_DEBUG=1 python manage.py test
```

## Project structure

```
area_book_planner/src/
  area_book_planner/   settings, URLs, GraphQL schema, home view
  people/              Person model, forms, views, URLs, tests
  quest/               Category and Quest models, GraphQL types/queries/mutations, tests
  users/               Custom user model and admin
  templates/           base, home, people and login templates
  Dockerfile, docker-compose.yml, docker-entrypoint.sh, uwsgi.ini, kong.yml
  .devcontainer/       VS Code dev container
  requirements.in/.txt Dependencies (pip-tools)
```
