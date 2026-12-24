import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Set real values as environment variables on the server. Never commit them.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "replace-me-set-DJANGO_SECRET_KEY")
DEBUG = os.environ.get("DJANGO_DEBUG", "true").lower() == "true"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "products",
]

MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "cloudcart.urls"
WSGI_APPLICATION = "cloudcart.wsgi.application"

# SQLite keeps the first version simple. DJANGO_DB_PATH lets Docker keep the file on a volume, so data
# survives a redeploy. A real database (for example PostgreSQL) is a stretch goal.
# Default: SQLite (a file). If DB_HOST is set, the app uses PostgreSQL instead (backlog story CC-11).
if os.environ.get("DB_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("DB_NAME", "cloudcart"),
            "USER": os.environ.get("DB_USER", "cloudcart"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ["DB_HOST"],
            "PORT": os.environ.get("DB_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.environ.get("DJANGO_DB_PATH", BASE_DIR / "db.sqlite3"),
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}
