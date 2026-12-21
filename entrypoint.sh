#!/bin/sh
# Create the schema, load the catalogue, then hand over to the WSGI server.
set -e

python seed.py

exec gunicorn \
  --bind 0.0.0.0:8000 \
  --workers "${WEB_WORKERS:-3}" \
  --threads "${WEB_THREADS:-4}" \
  --timeout 30 \
  --access-logfile - \
  --error-logfile - \
  "app:create_app()"
