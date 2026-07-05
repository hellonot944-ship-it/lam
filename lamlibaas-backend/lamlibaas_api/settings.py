import os
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-secret-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"

ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

# Cloudinary gives uploaded product/payment-proof photos permanent storage —
# without this, files saved to local disk get wiped on every redeploy on
# most hosts (Railway, Render, Heroku-style). Free tier is plenty for a
# store this size. Sign up at cloudinary.com, then set CLOUDINARY_URL
# (one env var, given to you on their dashboard) — that's the only step.
import os as _os
USE_CLOUDINARY = bool(_os.environ.get("CLOUDINARY_URL"))
if USE_CLOUDINARY:
    INSTALLED_APPS += ["cloudinary_storage", "cloudinary"]

INSTALLED_APPS += [
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",

    "accounts",
    "shop",
    "orders",
    "payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "lamlibaas_api.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "lamlibaas_api.wsgi.application"

# --- Database ---------------------------------------------------------------
# Defaults to SQLite for easy local dev / quick deploys. Set DATABASE_URL
# (e.g. on Railway/Render, a Postgres URL is provided automatically) to use
# Postgres in production instead — see README "Deploying" section.
DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL:
    import dj_database_url
    DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
if USE_CLOUDINARY:
    STORAGES["default"] = {"BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"}

# Uploaded product photos live here — served at /media/... in dev, and via
# your host's storage/CDN in production (see README "Deploying" section).
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- DRF / JWT ---------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
}

# --- CORS --------------------------------------------------------------------
# Your frontend domain(s) need to be listed here once deployed, e.g.
# "https://lamlibaas.com". Comma-separated in the env var. Localhost/Vite
# dev ports are allowed by default below.
CORS_ALLOWED_ORIGINS = [o.strip() for o in os.environ.get(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
).split(",") if o.strip()]

# --- Frontend / store info ----------------------------------------------
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")
STORE_OWNER_EMAIL = os.environ.get("STORE_OWNER_EMAIL", "")

# --- Payment methods -------------------------------------------------------
# Comma-separated subset of: cod, jazzcash, easypaisa, bank_transfer.
# This is the ONLY place COD is turned on/off — no code change needed to
# re-enable it later, just add "cod" to this env var and redeploy.
ENABLED_PAYMENT_METHODS = [m.strip() for m in os.environ.get(
    "ENABLED_PAYMENT_METHODS", "jazzcash,easypaisa,bank_transfer"
).split(",") if m.strip()]

BANK_TRANSFER_DETAILS = {
    "bank_name": os.environ.get("BANK_NAME", "Set BANK_NAME in your .env"),
    "account_title": os.environ.get("BANK_ACCOUNT_TITLE", "Set BANK_ACCOUNT_TITLE in your .env"),
    "account_number": os.environ.get("BANK_ACCOUNT_NUMBER", "Set BANK_ACCOUNT_NUMBER in your .env"),
    "iban": os.environ.get("BANK_IBAN", "Set BANK_IBAN in your .env"),
}

# --- JazzCash ---------------------------------------------------------------
# Get these from your JazzCash merchant dashboard after onboarding.
JAZZCASH_MODE = os.environ.get("JAZZCASH_MODE", "sandbox")  # "sandbox" or "live"
JAZZCASH_MERCHANT_ID = os.environ.get("JAZZCASH_MERCHANT_ID", "")
JAZZCASH_PASSWORD = os.environ.get("JAZZCASH_PASSWORD", "")
JAZZCASH_INTEGRITY_SALT = os.environ.get("JAZZCASH_INTEGRITY_SALT", "")
JAZZCASH_RETURN_URL = os.environ.get("JAZZCASH_RETURN_URL", f"{FRONTEND_URL}/order-tracking.html")

# --- EasyPaisa ---------------------------------------------------------------
EASYPAISA_MODE = os.environ.get("EASYPAISA_MODE", "sandbox")
EASYPAISA_STORE_ID = os.environ.get("EASYPAISA_STORE_ID", "")
EASYPAISA_HASH_KEY = os.environ.get("EASYPAISA_HASH_KEY", "")
EASYPAISA_RETURN_URL = os.environ.get("EASYPAISA_RETURN_URL", f"{FRONTEND_URL}/order-tracking.html")

# --- Email -------------------------------------------------------------------
# Defaults to printing emails to the server log (nothing crashes, nothing
# is delivered). Set EMAIL_HOST_USER/PASSWORD to send real email — works
# with a Gmail "App Password" (myaccount.google.com/apppasswords) or any
# SMTP provider (SendGrid, Mailgun, etc).
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
if EMAIL_HOST_USER:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "True") == "True"
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
    DEFAULT_FROM_EMAIL = "noreply@lamlibaas.com"

# --- SMS (Twilio, for OTP login) --------------------------------------------
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM_NUMBER = os.environ.get("TWILIO_FROM_NUMBER", "")
