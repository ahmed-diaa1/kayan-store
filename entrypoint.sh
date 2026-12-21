#!/bin/sh
# Create the schema and load the catalogue, then hand over to the WSGI server.
# Demo content is opt-in through SEED_DEMO=1: this script runs on every start,
# and a restart must never rewrite rows that a real store owns.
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
