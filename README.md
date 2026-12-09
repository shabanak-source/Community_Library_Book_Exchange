# PageTurn — Community Library & Book Exchange Hub

A responsive Django application for a postgraduate housing community to list, lend, swap and discover academic books.

## Included features
- Public landing page and responsive catalogue with search, subject filter and pagination (6 per page).
- Signup, login and POST-based logout.
- Book create, detail, update and delete using Django ORM.
- Listing owner checks on update and delete.
- Server-side ModelForm validation plus HTML form validation; ISBN-10/ISBN-13 checksum validation.
- Borrow / swap / question inquiry form (authenticated users).
- User profile avatar upload (JPG/JPEG/PNG/WEBP, maximum 2 MB) and bio.
- Django admin, messages, template inheritance, dynamic availability labels.
- Production-aware settings, WhiteNoise static serving, environment configuration, SQLite by default or PostgreSQL via `DATABASE_URL`.

## Run locally (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations books
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

If your machine uses `python` rather than `py -3.12`, use `python -m venv .venv`.

## Before pushing to GitHub
1. Keep `db.sqlite3`, `.env`, `media/`, `.venv/` out of Git (already covered by `.gitignore`).
2. Create migrations and commit them:
```powershell
python manage.py makemigrations books
python manage.py migrate
git init
git add .
git commit -m "Build PageTurn community book exchange hub"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```
Make further meaningful commits as you implement or test changes; do not create fake history.

## Production configuration
Set environment variables on your hosting provider:
- `SECRET_KEY`: long random secret, never commit it.
- `DEBUG=False`
- `ALLOWED_HOSTS=your-domain.example, your-app.pythonanywhere.com`
- `DATABASE_URL`: optional PostgreSQL URL. If omitted, SQLite is used.
- Persistent storage for `media/` is required for uploaded avatars. SQLite and media must live on persistent storage.

Then run:
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```
For a PaaS, use the included `Procfile` (`gunicorn book_exchange.wsgi:application`). Configure the provider's persistent disk or managed database; ephemeral filesystems will lose SQLite data and uploaded avatars on restart/redeploy.

## PythonAnywhere deployment outline
1. Push this project to GitHub and clone it in a PythonAnywhere Bash console.
2. Create a virtual environment and install requirements:
   `python3.12 -m venv ~/.virtualenvs/pageturn-env`
   `source ~/.virtualenvs/pageturn-env/bin/activate`
   `pip install -r requirements.txt`
3. In the Web tab, create a manual-config Django web app and set the virtualenv path.
4. Set the WSGI file to import `application` from `book_exchange.wsgi`.
5. Set the source code path to the folder containing `manage.py`.
6. Set environment variables in the WSGI file or hosting configuration: `SECRET_KEY`, `DEBUG=False`, and `ALLOWED_HOSTS=yourusername.pythonanywhere.com`.
7. In the Bash console run `python manage.py migrate` and `python manage.py collectstatic --noinput`.
8. In the Web tab, map `/static/` to the project's `staticfiles/` directory and `/media/` to the project's `media/` directory. Keep the database and media folder on persistent storage. Reload the web app.
9. Test signup, login/logout, add/edit/delete own listing, attempt to edit another user's listing, inquiry submission, avatar validation, search and pagination.

### PythonAnywhere note
For a small student practical, SQLite is suitable if the project directory is persistent. Back up `db.sqlite3` and `media/` regularly. On PythonAnywhere, configure static and media URL mappings in the Web tab; WhiteNoise is useful on other WSGI/PaaS hosts.

## Validation / demo checklist
- [ ] Empty title and author are rejected.
- [ ] Invalid ISBN checksum is rejected; valid ISBN-10/ISBN-13 accepted.
- [ ] Edition must be 1–100; copies must be 1–50.
- [ ] Availability is restricted to Available / Reserved / Borrowed.
- [ ] Only the owner can edit or delete a listing.
- [ ] Anonymous visitors can browse; login required for listing and inquiry actions.
- [ ] Avatar extension and 2 MB size checks work.
- [ ] Pagination handles invalid and out-of-range page values safely.
- [ ] `DEBUG=False`, allowed host configured, migrations and collectstatic completed on live host.

## Important
This ZIP contains the source project. It is not deployed and does not contain your live URL or Git history. Create genuine Git commits and complete hosting configuration after extracting it.
