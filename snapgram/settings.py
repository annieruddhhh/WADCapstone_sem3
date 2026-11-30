"""
Django settings for the Snapgram project (an Instagram-inspired photo-sharing demo).
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Vercel sets VERCEL=1 for every deployment.
ON_VERCEL = os.environ.get("VERCEL") == "1"

# The secret key is read from the environment. The fallback is for local
# development only — never use it in production.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "dev-only-insecure-key-change-me-snapgram-demo",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "0" if ON_VERCEL else "1") == "1"

ALLOWED_HOSTS = ["127.0.0.1", "localhost", ".vercel.app"]
CSRF_TRUSTED_ORIGINS = ["https://*.vercel.app"]

if ON_VERCEL:
    # Vercel terminates HTTPS in front of the app.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "website",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "snapgram.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "website.context_processors.header_counts",
            ],
        },
    },
]

WSGI_APPLICATION = "snapgram.wsgi.application"


DB_PATH = BASE_DIR / "db.sqlite3"
MEDIA_PATH = BASE_DIR / "media"

if os.environ.get("SNAPGRAM_DATA_DIR"):
    # Used to build the bundled demo data:  SNAPGRAM_DATA_DIR=vercel_data python manage.py seed_demo
    DB_PATH = Path(os.environ["SNAPGRAM_DATA_DIR"]).resolve() / "db.sqlite3"
    MEDIA_PATH = Path(os.environ["SNAPGRAM_DATA_DIR"]).resolve() / "media"
elif ON_VERCEL:
    # Vercel's file system is read-only except /tmp. Each server instance starts
    # from a copy of the bundled demo data (vercel_data/), so changes made on the
    # live site (sign-ups, likes, uploads) last only while that instance is warm.
    DB_PATH = Path("/tmp/snapgram/db.sqlite3")
    MEDIA_PATH = Path("/tmp/snapgram/media")
    bundled = BASE_DIR / "vercel_data"
    if not DB_PATH.exists() and (bundled / "db.sqlite3").exists():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(bundled / "media", MEDIA_PATH, dirs_exist_ok=True)
        shutil.copy2(bundled / "db.sqlite3", DB_PATH)
        # Stories expire after 24h, so make the demo stories "recent" again.
        import sqlite3

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "UPDATE website_story SET created_at = "
                "strftime('%Y-%m-%d %H:%M:%f', 'now', '-' || ((id * 37) % 600 + 5) || ' minutes')"
            )

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DB_PATH,
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True


STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# WhiteNoise serves CSS/JS/images straight from the app's static/ folders,
# so the site works with DEBUG off (Vercel) without a collectstatic step.
WHITENOISE_USE_FINDERS = True

MEDIA_URL = "/media/"
MEDIA_ROOT = MEDIA_PATH

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"django": {"handlers": ["console"], "level": "WARNING"}},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

# Map Django message levels to CSS classes used by the toast component.
from django.contrib.messages import constants as message_constants  # noqa: E402

MESSAGE_TAGS = {message_constants.ERROR: "error"}

# Uploaded images larger than this are rejected by the forms (bytes).
MAX_UPLOAD_SIZE = 8 * 1024 * 1024

# How long a story stays visible, in hours (Instagram uses 24).
STORY_LIFETIME_HOURS = 24
