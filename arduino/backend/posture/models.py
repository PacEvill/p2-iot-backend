"""
Modelo de dados para leituras do sensor de postura.

O sensor ultrassônico HC-SR04 mede a distância entre o sensor
e o usuário. Leituras abaixo do limiar indicam postura inadequada.
"""
from django.db import models


class SensorReading(models.Model):
    """
    Representa uma leitura individual do sensor ultrassônico.

    Campos:
        timestamp  - Data/hora da leitura (preenchido automaticamente)
        distance   - Distância medida em centímetros
        is_alert   - Indica se a leitura ultrapassou o limiar de postura
        sensor_id  - Identificador do sensor que realizou a leitura
    """

    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data/Hora',
        help_text='Momento em que a leitura foi registrada',
    )
    distance = models.FloatField(
        verbose_name='Distância (cm)',
        help_text='Distância em cm medida pelo sensor ultrassônico',
    )
    is_alert = models.BooleanField(
        default=False,
        verbose_name='Alerta',
        help_text='Verdadeiro se a distância está abaixo do limiar de postura',
    )
    sensor_id = models.CharField(
        max_length=50,
        default='HC_SR04_01',
        verbose_name='ID do Sensor',
        help_text='Identificador único do sensor',
    )

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Leitura do Sensor'
        verbose_name_plural = 'Leituras do Sensor'
        indexes = [
            models.Index(fields=['-timestamp'], name='idx_reading_timestamp'),
            models.Index(fields=['sensor_id'], name='idx_reading_sensor'),
            models.Index(fields=['is_alert'], name='idx_reading_alert'),
        ]

    def __str__(self):
        """Representação textual da leitura."""
        status = '⚠️ ALERTA' if self.is_alert else '✅ OK'
        return f'[{self.timestamp:%d/%m/%Y %H:%M:%S}] {self.distance:.1f}cm - {status}'
