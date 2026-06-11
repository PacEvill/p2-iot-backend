"""
Schema GraphQL para o monitoramento de postura.

Disponibiliza queries e mutations para o frontend consumir dados
das leituras do sensor via endpoint /graphql/.

Queries:
    - latestReadings(limit) → últimas N leituras
    - stats → estatísticas gerais (total, alertas, média, taxa de conformidade)
    - alertsByHour → contagem de alertas agrupados por hora (para gráfico de barras)

Mutations:
    - createReading(distance, sensorId) → cria uma leitura e calcula is_alert
"""
import graphene
from graphene_django import DjangoObjectType
from django.conf import settings
from django.db.models import Avg, Count
from django.db.models.functions import ExtractHour

from .models import SensorReading


# --- Tipos GraphQL ---

class SensorReadingType(DjangoObjectType):
    """Tipo GraphQL que mapeia o modelo SensorReading."""

    class Meta:
        model = SensorReading
        fields = ('id', 'timestamp', 'distance', 'is_alert', 'sensor_id')


class StatsType(graphene.ObjectType):
    """Estatísticas gerais das leituras do sensor."""
    total_readings = graphene.Int(description='Total de leituras registradas')
    total_alerts = graphene.Int(description='Total de alertas disparados')
    avg_distance = graphene.Float(description='Distância média em cm')
    compliance_rate = graphene.Float(
        description='Taxa de conformidade (porcentagem de leituras sem alerta)'
    )


class AlertByHourType(graphene.ObjectType):
    """Contagem de alertas por hora do dia (0-23)."""
    hour = graphene.Int(description='Hora do dia (0-23)')
    count = graphene.Int(description='Quantidade de alertas nessa hora')


# --- Queries ---

class Query(graphene.ObjectType):
    """Queries disponíveis para consulta de dados de postura."""

    latest_readings = graphene.List(
        SensorReadingType,
        limit=graphene.Int(default_value=50, description='Quantidade de leituras a retornar'),
        description='Retorna as últimas N leituras do sensor',
    )
    stats = graphene.Field(
        StatsType,
        description='Retorna estatísticas gerais das leituras',
    )
    alerts_by_hour = graphene.List(
        AlertByHourType,
        description='Retorna contagem de alertas agrupados por hora do dia',
    )

    def resolve_latest_readings(self, info, limit=50):
        """Resolve as últimas leituras, ordenadas por timestamp decrescente."""
        return SensorReading.objects.all()[:limit]

    def resolve_stats(self, info):
        """
        Calcula e retorna as estatísticas gerais:
        - total de leituras
        - total de alertas
        - distância média
        - taxa de conformidade (% de leituras sem alerta)
        """
        qs = SensorReading.objects.all()
        total = qs.count()

        if total == 0:
            return StatsType(
                total_readings=0,
                total_alerts=0,
                avg_distance=0.0,
                compliance_rate=100.0,
            )

        total_alerts = qs.filter(is_alert=True).count()
        avg_distance = qs.aggregate(avg=Avg('distance'))['avg'] or 0.0

        # Taxa de conformidade: porcentagem de leituras SEM alerta
        compliance_rate = ((total - total_alerts) / total) * 100

        return StatsType(
            total_readings=total,
            total_alerts=total_alerts,
            avg_distance=round(avg_distance, 2),
            compliance_rate=round(compliance_rate, 2),
        )

    def resolve_alerts_by_hour(self, info):
        """
        Agrupa alertas por hora do dia para exibição em gráfico de barras.
        Retorna todas as 24 horas, mesmo as sem alertas (count=0).
        """
        # Consulta agrupada por hora
        alerts_qs = (
            SensorReading.objects
            .filter(is_alert=True)
            .annotate(hour=ExtractHour('timestamp'))
            .values('hour')
            .annotate(count=Count('id'))
            .order_by('hour')
        )

        # Converte para dicionário para preencher horas sem alertas
        alerts_dict = {item['hour']: item['count'] for item in alerts_qs}

        # Retorna todas as 24 horas
        return [
            AlertByHourType(hour=h, count=alerts_dict.get(h, 0))
            for h in range(24)
        ]


# --- Mutations ---

class CreateReading(graphene.Mutation):
    """
    Mutation para criar uma nova leitura do sensor.

    Calcula automaticamente is_alert com base no limiar
    definido na variável de ambiente POSTURE_THRESHOLD_CM.
    """

    class Arguments:
        distance = graphene.Float(
            required=True,
            description='Distância medida pelo sensor em cm',
        )
        sensor_id = graphene.String(
            default_value='HC_SR04_01',
            description='Identificador do sensor',
        )

    # Campos retornados após a mutation
    reading = graphene.Field(SensorReadingType)

    def mutate(self, info, distance, sensor_id='HC_SR04_01'):
        """Cria a leitura e determina se é um alerta."""
        threshold = settings.POSTURE_THRESHOLD_CM
        is_alert = distance < threshold

        reading = SensorReading.objects.create(
            distance=distance,
            sensor_id=sensor_id,
            is_alert=is_alert,
        )
        return CreateReading(reading=reading)


class Mutation(graphene.ObjectType):
    """Mutations disponíveis para criação de dados."""
    create_reading = CreateReading.Field(
        description='Cria uma nova leitura do sensor',
    )


# --- Schema raiz ---
schema = graphene.Schema(
    query=Query,
    mutation=Mutation,
)
