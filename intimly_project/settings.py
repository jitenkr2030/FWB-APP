"""
Django settings for INTIMLY — a premium, private, safety-first platform
connecting adults who mutually want friendship combined with consensual
physical intimacy (Friends with Benefits), without traditional romantic
commitment.

Initial market: India. Designed so additional countries can be enabled
through configuration rather than rebuilding the platform.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-intimly-dev-secret-change-before-production-9f2c1a"

DEBUG = True

# In production this must list the real domains.
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # INTIMLY domain apps (ordered by dependency)
    "accounts",          # 01 Auth & account security, 04 profile, 09 privacy
    "preferences",       # 05 FWB preferences & compatibility
    "discovery",         # 06 Discovery & recommendations, 07 likes & matching
    "messaging",         # 08 Private messaging & communication
    "safety",            # 10 Trust, safety & moderation
    "billing",           # 11 Premium membership & payments
    "notifications",     # 12 Notifications & engagement
    "ai_engine",         # 13 AI & smart recommendations
    "adminpanel",        # 15 Admin & business management
    "growth",            # 16 Referral & growth
    "support",           # 14 User support & help centre
    "plus",              # v2 gap-closing features (Modules 01/04/06/08/09/10/11/13/15/17)
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "intimly_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "accounts.context_processors.platform_context",
            ],
        },
    },
]

WSGI_APPLICATION = "intimly_project.wsgi.application"
ASGI_APPLICATION = "intimly_project.asgi.application"

# SQLite for the demonstrable build. Swap to PostgreSQL for production.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Custom user model — verified-adult identity is central to INTIMLY.
AUTH_USER_MODEL = "accounts.User"

AUTHENTICATION_BACKENDS = [
    "accounts.backends.EmailPhoneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "discovery:feed"
LOGOUT_REDIRECT_URL = "accounts:landing"

LANGUAGE_CODE = "en-in"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# INTIMLY product configuration
# ---------------------------------------------------------------------------

# Critical product rule: exactly ONE relationship category.
INTIMLY_RELATIONSHIP_CATEGORY = "Friends with Benefits"

# Mandatory 18+ age gate. India legal adulthood = 18.
INTIMLY_MIN_AGE = 18
INTIMLY_MARKET_COUNTRY = "IN"
INTIMLY_DEFAULT_CURRENCY = "INR"

# Free-tier daily discovery allowance (freemium model).
INTIMLY_FREE_DAILY_DISCOVERY = 10

# Compatibility scoring weights — S = 0.35I + 0.25P + 0.20H + 0.10L + 0.10A
INTIMLY_COMPAT_WEIGHTS = {
    "intention": 0.35,
    "preferences": 0.25,
    "interests": 0.20,
    "language": 0.10,
    "availability": 0.10,
}

# Demo OTP — in production this is delivered via SMS/email gateway and never
# returned to the client. Shown only in DEBUG builds for testability.
INTIMLY_DEMO_OTP = "123456"

# Plans are illustrative for product planning, not validated market pricing.
INTIMLY_PLANS = {
    "FREE": {"price": 0, "currency": "INR", "discovery_daily": 10},
    "PLUS": {"price": 199, "currency": "INR", "discovery_daily": 50},
    "PREMIUM": {"price": 399, "currency": "INR", "discovery_daily": 100},
    "ELITE": {"price": 799, "currency": "INR", "discovery_daily": 200},
}
