#!/bin/bash
set -e

# Install Python dependencies
pip install -r backend/requirements.txt

# Run migrations
python backend/manage.py migrate --noinput

# Collect static files
python backend/manage.py collectstatic --noinput

# Start Gunicorn
cd backend
gunicorn project.wsgi:application --bind 0.0.0.0:8000 --workers 4
