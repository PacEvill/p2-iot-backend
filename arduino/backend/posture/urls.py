"""
URLs do app de postura.

Define o endpoint REST para receber leituras do Arduino:
    POST /api/v1/sensors/<sensor_id>/reading/
"""
from django.urls import path

from . import views

# Namespace do app para evitar conflitos de nomes
app_name = 'posture'

urlpatterns = [
    # Endpoint REST para o Arduino enviar leituras
    path(
        'api/v1/sensors/<str:sensor_id>/reading/',
        views.create_reading,
        name='create-reading',
    ),
]
