"""
Django settings for bcn_career project.
"""

import sys
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

# Safe by default: debug pages and the placeholder key only when DJANGO_DEBUG=True in .env
DEBUG = config('DJANGO_DEBUG', default=False, cast=bool)
_TESTING = 'test' in sys.argv[1:2]
_LOCAL = DEBUG or 'test' in sys.argv[1:2] or 'makemigrations' in sys.argv[1:2]
SECRET_KEY = config('DJANGO_SECRET_KEY', default='django-insecure-change-me-in-production' if _LOCAL else '')
if not SECRET_KEY or (not _LOCAL and SECRET_KEY.startswith('django-insecure')):
    from django.core.exceptions import ImproperlyConfigured
    raise ImproperlyConfigured('Set a real DJANGO_SECRET_KEY in .env before running with DEBUG off.')
ALLOWED_HOSTS = config('DJANGO_ALLOWED_HOSTS', default='localhost,127.0.0.1',
                       cast=lambda v: [h.strip() for h in v.split(',') if h.strip()])

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    # Caddy already redirects to HTTPS and sends HSTS; Django says the same so
    # `manage.py check --deploy` shows the live settings are safe.
    # If HTTPS pages ever loop, set DJANGO_SSL_REDIRECT=False in .env (Caddy still redirects).
    SECURE_SSL_REDIRECT = config('DJANGO_SSL_REDIRECT', default=True, cast=bool)
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# HSTS preload is a choice for the whole blackcatalystnetwork.ca domain, not this subdomain.
SILENCED_SYSTEM_CHECKS = ['security.W021']

# True on the live server, where Caddy sits in front (see deploy/README.md)
BEHIND_PROXY = config('DJANGO_BEHIND_PROXY', default=False, cast=bool)

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_otp',
    'django_otp.plugins.otp_totp',
    'core',
    'talent',
    'directory',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_otp.middleware.OTPMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.PermissionsPolicyMiddleware',  # also sends the Content-Security-Policy
    'core.middleware.NoStoreForMembersMiddleware',
    'core.email_confirm.EmailConfirmationMiddleware',
    'core.middleware.PageViewMiddleware',  # first-party page-view counts (Banks, 2026-12-10)
]

# Members must confirm their email before using the app (core/email_confirm.py).
# Off only inside the test run, so older tests can sign members in directly;
# core/test_email_confirm.py turns it back on. launch_check fails if it is ever off live.
EMAIL_CONFIRMATION_REQUIRED = 'test' not in sys.argv[1:2]

# Admins type a 6-digit code from an authenticator app as well as their password
# (core/admin_login.py; set one up with `manage.py setup_admin_2fa <username>`).
# Off only inside the test run, like email confirmation; launch_check fails if it is ever off live.
ADMIN_2FA_REQUIRED = 'test' not in sys.argv[1:2]
OTP_TOTP_ISSUER = 'BCN careers'

ROOT_URLCONF = 'bcn_career.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.site_meta',
            ],
        },
    },
]

WSGI_APPLICATION = 'bcn_career.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        # WAL lets pages read while someone saves or the nightly backup runs; a save
        # that meets another waits up to 20s instead of failing with "database is locked".
        # WAL keeps db.sqlite3-wal and -shm files beside the database: copy or move
        # all three together, and never rsync over them (deploy/README.md).
        'OPTIONS': {
            'init_command': 'PRAGMA journal_mode=WAL;',
            'transaction_mode': 'IMMEDIATE',
            'timeout': 20,
        },
    }
}

# Email sign-in ignores letter case (see core/auth_backend.py).
AUTHENTICATION_BACKENDS = ['core.auth_backend.EmailOrUsernameBackend']

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 10}},
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    {'NAME': 'core.password_validators.NumberAndSymbolValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/Edmonton'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
# collectstatic copies CSS and images here on the live server; Caddy serves them
STATIC_ROOT = config('DJANGO_STATIC_ROOT', default=str(BASE_DIR / 'staticfiles'))

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/resume/'
LOGOUT_REDIRECT_URL = '/'

# Login and search limits (core/throttle.py) need one count shared by every
# gunicorn worker, so the live server keeps the cache in files
if config('DJANGO_CACHE_DIR', default=''):
    CACHES = {'default': {'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
                          'LOCATION': config('DJANGO_CACHE_DIR')}}

# Resumes are deleted 6 months after a member's last activity (Banks, 2026-10-21).
# Run `manage.py purge_old_resumes` daily.
RESUME_RETENTION_DAYS = 183

# File upload limits
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# API keys (set in .env or environment)

# Main BCN website. Footer links to its pages only once the new site (AdebankeF/BCN-website) is live;
# until then the footer links to the homepage alone, so nothing points at a WordPress 404.
WEBSITE_URL = config('WEBSITE_URL', default='https://blackcatalystnetwork.ca')
NEW_WEBSITE_LIVE = config('NEW_WEBSITE_LIVE', default=False, cast=bool)

# "Share your experience" links (Banks, 2026-10-25): the Job Testimonial Google Form and BCN's
# Google review link. Empty = the footer links and the follow-up email stay off.
STORY_FORM_URL = config('STORY_FORM_URL', default='https://forms.gle/svaFpCjj4Ar6eRz27')  # Banks, 2026-10-25
GOOGLE_REVIEW_URL = config('GOOGLE_REVIEW_URL', default='https://maps.app.goo.gl/wp2SWk2LcFS8ABYY7')  # Banks, 2026-10-25
# Stripe pay-what-you-want link, footer only (Banks, 2026-11-29). Same as supportUrl on the website. Never "donate".
SUPPORT_URL = config('SUPPORT_URL', default='https://buy.stripe.com/cNifZhaFIbgA6Oea7VfIs0d')

# Absolute links in emails (Talent Pool introductions and check-ins)
SITE_URL = config('SITE_URL', default='http://localhost:8000')

# Email: prints to the terminal until ZeptoMail is set in .env. DigitalOcean blocks
# SMTP on Droplets, so the live site sends through ZeptoMail's web API instead.
ZEPTOMAIL_TOKEN = config('ZEPTOMAIL_TOKEN', default='')
ZEPTOMAIL_API_URL = config('ZEPTOMAIL_API_URL', default='https://api.zeptomail.com/v1.1/email')
EMAIL_BACKEND = config('EMAIL_BACKEND', default='core.email_backend.ZeptoMailBackend' if ZEPTOMAIL_TOKEN
                       else 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.zoho.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Black Catalyst Network <info@blackcatalystnetwork.ca>')
# Who hears about admin login lockouts (core/admin_login.py)
SECURITY_ALERT_EMAIL = config('SECURITY_ALERT_EMAIL', default='info@blackcatalystnetwork.ca')

# Server errors and failed nightly jobs are emailed here (core/ops.py). Empty = off.
ERROR_ALERT_EMAIL = config('ERROR_ALERT_EMAIL', default=SECURITY_ALERT_EMAIL)
# The weekly member count (core/member_count.py, Mondays). Empty = off.
MEMBER_COUNT_EMAIL = config('MEMBER_COUNT_EMAIL', default='info@blackcatalystnetwork.ca')
ADMINS = [('BCN', ERROR_ALERT_EMAIL)] if ERROR_ALERT_EMAIL else []
SERVER_EMAIL = DEFAULT_FROM_EMAIL  # ZeptoMail only sends from the verified domain
EMAIL_SUBJECT_PREFIX = 'BCN careers: '
DEFAULT_EXCEPTION_REPORTER_FILTER = 'core.ops.HideAllFormValues'
_ALERTS = ['mail_admins'] if ADMINS and not _TESTING else []

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'require_debug_false': {'()': 'django.utils.log.RequireDebugFalse'},
        # A filter class, not CallbackFilter: logging setup doesn't turn a dotted name into a function,
        # and a plain string here broke every error alert and error page live (break test, 2026-11-28)
        'one_alert_per_gap': {'()': 'core.ops.OneAlertPerGap'},
    },
    'handlers': {
        # Goes to the system journal on the live server: journalctl -u bcn-career
        'console': {'class': 'logging.StreamHandler'},
        'mail_admins': {
            'class': 'core.ops.TokenSafeAdminEmailHandler',
            'level': 'ERROR',
            'filters': ['require_debug_false', 'one_alert_per_gap'],
        },
    },
    'root': {'handlers': ['console'], 'level': 'WARNING'},
    'loggers': {
        'django': {'handlers': ['console'] + _ALERTS, 'level': 'WARNING', 'propagate': False},
        'core': {'handlers': ['console'] + _ALERTS, 'level': 'WARNING', 'propagate': False},
        'talent': {'handlers': ['console'] + _ALERTS, 'level': 'WARNING', 'propagate': False},
        # Bots sending a wrong Host header aren't worth an email
        'django.security.DisallowedHost': {'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
        # A failed send must never try to email about itself
        'core.email_backend': {'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
    },
}
