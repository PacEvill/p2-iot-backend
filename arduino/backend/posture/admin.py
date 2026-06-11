"""
Configuração do painel administrativo para o app de postura.

Registra o modelo SensorReading com list_display, filtros e busca
para facilitar a visualização e gerenciamento das leituras.
"""
from django.contrib import admin

from .models import SensorReading


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    """Configuração do admin para leituras do sensor."""

    # Colunas exibidas na listagem
    list_display = (
        'id',
        'timestamp',
        'distance',
        'is_alert',
        'sensor_id',
    )

    # Filtros na barra lateral
    list_filter = (
        'is_alert',
        'sensor_id',
        'timestamp',
    )

    # Campos pesquisáveis
    search_fields = (
        'sensor_id',
    )

    # Ordenação padrão (mais recente primeiro)
    ordering = ('-timestamp',)

    # Campos somente leitura (timestamp é auto_now_add)
    readonly_fields = ('timestamp',)

    # Quantidade de itens por página
    list_per_page = 50

    # Navegação por data no topo
    date_hierarchy = 'timestamp'
