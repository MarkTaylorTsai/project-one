#!/bin/sh
# Apply database migrations, then start the given command (Gunicorn by default).
# Set SKIP_MIGRATIONS=1 to start without migrating (for example on extra replicas).
set -e
if [ "${SKIP_MIGRATIONS:-0}" != "1" ]; then
    python manage.py migrate --noinput
fi
exec "$@"
