#!/bin/sh

set -e
python manage.py wait_for_db &&
# python manage.py makemigrations  &&
python manage.py migrate &&

python manage.py init_groups &&
python manage.py add_slack_user_ids &&

if [ "$DEBUG" = "0" ]; then
    python -m gunicorn app.wsgi:application --bind 0.0.0.0:8000 --workers 3
else
    python manage.py runserver 0.0.0.0:8000
fi
