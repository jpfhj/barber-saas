#!/usr/bin/env sh
# Arranque en producción: migraciones, superusuario y servidor web.
set -e
python manage.py migrate --no-input
python manage.py ensure_superuser
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2 --access-logfile -
