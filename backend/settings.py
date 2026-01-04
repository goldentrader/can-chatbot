import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-can205-fix')
DEBUG = True
ALLOWED_HOSTS = ['*']

ROOT_URLCONF = 'api.urls'
INSTALLED_APPS = []
MIDDLEWARE = []
TEMPLATES = []

DATABASES = {}
