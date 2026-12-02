# Spotify Data Analytics

A Django dashboard for exploring a cleaned Spotify tracks dataset. It shows track and popularity summaries, charts for genres and artists, and a genre filter for the summaries and top-tracks table.

## Requirements

- Python 3.14
- The cleaned dataset file `spotify_cleaned.csv` in the project root

The dashboard reads this CSV directly. Django's default SQLite database is used for Django's built-in apps; the MySQL scripts are separate analysis/import experiments and are not the dashboard's data source.

## Run locally (Windows)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

## Configuration

The application loads environment variables from `.env` when present. `.env` is ignored by Git; use `.env.example` as a starting point.

- `DJANGO_DEBUG`: set to `false` for production.
- `DJANGO_ALLOWED_HOSTS`: comma-separated host names, such as `example.com`.
- `DJANGO_SECRET_KEY`: required when `DJANGO_DEBUG=false`. Generate one with:

  ```powershell
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```

Do not commit `.env` or share its secrets. In local development, Django generates a temporary secret key if one is not configured.

## Deploy to Railway

The repository includes `railway.json` for production static-file collection, database migrations, and the Gunicorn start command.

1. Push the project to a GitHub repository. Do not include `.env` or `db.sqlite3`.
2. In Railway, create a project from that GitHub repository and add a public domain.
3. Configure these Railway variables:
   - `DJANGO_DEBUG=false`
   - `DJANGO_SECRET_KEY` with a newly generated secret
   - `DJANGO_ALLOWED_HOSTS` with the Railway domain, without `https://`
4. Deploy. The dashboard reads `spotify_cleaned.csv` from the project, so make sure the dataset is present in the repository and that its license permits sharing.

Deployment has not been published from this workspace; it is not connected to a GitHub repository or Railway account.

## Tests

```powershell
python manage.py test dashboard
```

## Dataset attribution

Keep the dataset's original source and license with your project materials, and credit the provider when sharing or deploying the dashboard.
