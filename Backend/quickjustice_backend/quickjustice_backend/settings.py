import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-replace-this-key'
DEBUG = False
ALLOWED_HOSTS = ['quickjustice.onrender.com', 'localhost', '127.0.0.1']

JAZZMIN_SETTINGS = {
    "site_title": "QUICKJUSTICE Admin",
    "site_header": "QUICKJUSTICE",
    "site_brand": "QUICKJUSTICE",
    "welcome_sign": "Welcome to QUICKJUSTICE Admin Panel",
    "copyright": "QuickJustice AI Legal Tech",
    "search_model": "QUICK_APP.Complaint",
    "user_avatar": None,
    "topmenu_links": [
        {"name": "Home",  "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "View Site", "url": "/", "new_window": True},
    ],
    "show_sidebar": True,
    "navigation_expanded": True,
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "QUICK_APP.Complaint": "fas fa-file-contract",
        "QUICK_APP.Report": "fas fa-file-medical-alt",
        "QUICK_APP.User": "fas fa-user-shield",
        "QUICK_APP.News": "fas fa-newspaper",
        "QUICK_APP.ContactMessage": "fas fa-envelope",
    },
    "default_icon_parents": "fas fa-chevron-circle-right",
    "default_icon_children": "fas fa-circle",
    "changeform_format": "horizontal_tabs",
    "show_ui_builder": True,
}

INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third Party
    'rest_framework',
    'corsheaders',

    'QUICK_APP',   # ✅ YOUR APP
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # New CORS Middleware
     'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # 'django.middleware.csrf.CsrfViewMiddleware',  # Disabled CSRF for API
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True  # Required for cookies/sessions

CSRF_TRUSTED_ORIGINS = [
    'http://127.0.0.1:5500', 
    'http://localhost:5500',
]

# Ensure CSRF cookie is sent
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read CSRF token
CSRF_USE_SESSIONS = False  # Use cookie instead of session



ROOT_URLCONF = 'quickjustice_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'quickjustice_backend.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password Validators
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 4,  # Reduced from 8 to 4 for easier testing
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'QUICK_APP.User'

# Media Files Configuration
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Authentication Backends
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

# Session Configuration
SESSION_COOKIE_AGE = 1209600  # 2 weeks
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_SAVE_EVERY_REQUEST = False

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # Changed from IsAuthenticatedOrReadOnly
    ],
}

# OpenAI API Key (Configure this for AI-powered legal report generation)
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY = ''  # Add your OpenAI API key here or use environment variable

# ========== EMAIL CONFIGURATION ==========
# IMPORTANT: Replace EMAIL_HOST_USER and EMAIL_HOST_PASSWORD with your real Gmail details!

# Enable SMTP for real email sending
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True

# ⚠️ CHANGE THESE VALUES ⚠️
EMAIL_HOST_USER = 'hj968485@gmail.com'  # ← Replace with YOUR Gmail address (example: john@gmail.com)
EMAIL_HOST_PASSWORD = 'vothwsxxlocnepra'  # ← Replace with YOUR 16-digit App Password from Google
DEFAULT_FROM_EMAIL = 'hj968485@gmail.com'  # ← Sender name and email

# How to get App Password:
# 1. Go to: https://myaccount.google.com/security
# 2. Enable "2-Step Verification"
# 3. Search for "App Passwords"
# 4. Create new password for "Mail" on "Windows Computer"
# 5. Copy the 16-digit password (with or without spaces)
