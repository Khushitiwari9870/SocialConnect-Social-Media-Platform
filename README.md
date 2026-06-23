
# SocialConnect

Simple social media platform built with Django.

Quick start

1. Create and activate a virtualenv

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Run migrations, create superuser, start server

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

3. Open http://127.0.0.1:8001/ and the admin at /admin/

Notes
- This project uses SQLite and stores media in `/media` during development.
- Replace `SECRET_KEY` in `socialconnect/settings.py` for production and set `DEBUG = False`.
# SocialConnect-Social-Media-Platform
