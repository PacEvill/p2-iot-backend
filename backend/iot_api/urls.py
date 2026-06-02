from django.urls import path
from .views import SensorDataCreateView, SensorDataListView, ArduinoSensorReadingView, NexusControlView

urlpatterns = [
    path('data/', SensorDataListView.as_view(), name='data-list'),
    path('data/create/', SensorDataCreateView.as_view(), name='data-create'),
    path('v1/sensors/<int:sensor_id>/reading/', ArduinoSensorReadingView.as_view(), name='arduino-reading'),
    path('nexus/', NexusControlView.as_view(), name='nexus-control'),
]
