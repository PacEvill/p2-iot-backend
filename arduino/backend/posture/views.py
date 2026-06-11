"""
View REST para compatibilidade com o Arduino.

O Arduino envia leituras via POST HTTP simples (não GraphQL),
então este endpoint REST recebe os dados e cria uma SensorReading.

Endpoint: POST /api/v1/sensors/<sensor_id>/reading/
Body:     {"value": float}
Resposta: {"status": "ok", "reading": {...}} ou {"error": "..."}
"""
import json

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import SensorReading


@csrf_exempt  # Arduino não envia token CSRF
@require_POST
def create_reading(request, sensor_id):
    """
    Recebe uma leitura do sensor via REST (POST).

    O Arduino envia: {"value": float}
    O campo 'value' representa a distância em cm medida pelo sensor.
    O is_alert é calculado automaticamente com base no POSTURE_THRESHOLD_CM.

    Args:
        request: Requisição HTTP com body JSON
        sensor_id: Identificador do sensor (vem da URL)

    Returns:
        JsonResponse com os dados da leitura criada ou mensagem de erro
    """
    try:
        # Decodifica o body JSON enviado pelo Arduino
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse(
            {'error': 'JSON inválido. Envie {"value": float}'},
            status=400,
        )

    # Valida presença do campo 'value'
    value = body.get('value')
    if value is None:
        return JsonResponse(
            {'error': 'Campo "value" é obrigatório'},
            status=400,
        )

    # Valida que o valor é numérico
    try:
        distance = float(value)
    except (TypeError, ValueError):
        return JsonResponse(
            {'error': 'Campo "value" deve ser um número'},
            status=400,
        )

    # Calcula se é alerta com base no limiar
    threshold = settings.POSTURE_THRESHOLD_CM
    is_alert = distance < threshold

    # Cria a leitura no banco de dados
    reading = SensorReading.objects.create(
        distance=distance,
        sensor_id=sensor_id,
        is_alert=is_alert,
    )

    # Retorna os dados da leitura criada
    return JsonResponse({
        'status': 'ok',
        'reading': {
            'id': reading.id,
            'timestamp': reading.timestamp.isoformat(),
            'distance': reading.distance,
            'is_alert': reading.is_alert,
            'sensor_id': reading.sensor_id,
        }
    }, status=201)
