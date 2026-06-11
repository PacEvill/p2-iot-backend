"""
URLs raiz do projeto de Monitoramento de Postura IoT.

Inclui:
    - /admin/       → Painel administrativo do Django
    - /graphql/     → Endpoint GraphQL (Graphene)
    - /api/v1/...   → Endpoints REST (compatibilidade Arduino)
"""
from django.contrib import admin
from django.urls import include, path
from graphene_django.views import GraphQLView
from django.views.decorators.csrf import csrf_exempt

urlpatterns = [
    # Painel administrativo
    path('admin/', admin.site.urls),

    # Endpoint GraphQL para o frontend
    # csrf_exempt necessário para consultas do frontend via fetch/Apollo
    path('graphql/', csrf_exempt(GraphQLView.as_view(graphiql=True)), name='graphql'),

    # Endpoints REST do app de postura (Arduino)
    path('', include('posture.urls')),
]
