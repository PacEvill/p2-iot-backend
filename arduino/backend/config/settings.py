"""
Configurações do Django para o projeto de Monitoramento de Postura IoT.

Utiliza dj-database-url para configuração do banco de dados,
whitenoise para servir arquivos estáticos em produção,
e django-cors-headers para permitir requisições do frontend Vercel.
"""
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env (apenas em desenvolvimento)
load_dotenv()

# Diretório base do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# --- Segurança ---
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-dev-key-troque-em-producao'
)
DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() in ('true', '1', 'yes')

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# --- Limiar de postura (cm) ---
# Leituras com distância abaixo deste valor são consideradas alerta
POSTURE_THRESHOLD_CM = float(os.environ.get('POSTURE_THRESHOLD_CM', '25'))

# --- Aplicativos instalados ---
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Terceiros
    'corsheaders',
    'graphene_django',
    # Apps do projeto
    'posture',
]

# --- Middleware ---
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Arquivos estáticos em produção
    'corsheaders.middleware.CorsMiddleware',        # CORS antes do CommonMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'

# --- Banco de dados ---
# Usa DATABASE_URL se disponível (PostgreSQL em produção),
# caso contrário, fallback para SQLite local
DATABASES = {
    'default': dj_database_url.config(
        default=f'sqlite:///{BASE_DIR / "db.sqlite3"}',
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# --- Validação de senhas ---
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --- Internacionalização ---
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True

# --- Arquivos estáticos ---
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

# --- Chave primária padrão ---
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# --- CORS ---
# Origens permitidas para o frontend (Vercel e desenvolvimento local)
_cors_origins = os.environ.get(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:3000,http://localhost:5173,http://127.0.0.1:5500,http://localhost:5500'
)
CORS_ALLOWED_ORIGINS = [origin.strip() for origin in _cors_origins.split(',') if origin.strip()]

# Permite envio de cookies/credenciais nas requisições cross-origin
CORS_ALLOW_CREDENTIALS = True

# --- GraphQL (Graphene) ---
GRAPHENE = {
    'SCHEMA': 'posture.schema.schema',
}

# --- CSRF ---
# Origens confiáveis para CSRF (mesmo domínio do CORS)
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS.copy()
