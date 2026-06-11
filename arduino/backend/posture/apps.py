"""
Configuração do app de monitoramento de postura.
"""
from django.apps import AppConfig


class PostureConfig(AppConfig):
    """Configuração do aplicativo 'posture'."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'posture'
    verbose_name = 'Monitoramento de Postura'
