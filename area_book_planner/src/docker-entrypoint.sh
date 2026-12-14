#!/bin/sh
# Apply database migrations, then start the given command (uWSGI by default).
set -e
python manage.py migrate --noinput
exec "$@"
