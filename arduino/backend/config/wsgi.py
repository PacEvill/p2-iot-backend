"""
Configuração WSGI para o projeto de Monitoramento de Postura IoT.

Expõe o callable WSGI como uma variável de nível de módulo chamada 'application'.
Usado pelo Gunicorn em produção.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
