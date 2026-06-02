from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.generic import TemplateView
from .models import SensorData
from .serializers import SensorDataSerializer

class NexusControlView(TemplateView):
    template_name = 'iot_api/nexus_control.html'

class SensorDataCreateView(generics.CreateAPIView):
    queryset = SensorData.objects.all()
    serializer_class = SensorDataSerializer

class SensorDataListView(generics.ListAPIView):
    serializer_class = SensorDataSerializer
    
    def get_queryset(self):
        # Otimização: Retornar apenas os últimos 20 registros ordenados do mais recente pro mais antigo
        return SensorData.objects.all().order_by('-timestamp')[:20]

class ArduinoSensorReadingView(APIView):
    def post(self, request, sensor_id, *args, **kwargs):
        # O Arduino envia: {"value": 12.34}
        # Vamos embutir o sensor_id no payload
        payload_data = request.data.copy()
        payload_data["sensor_id"] = sensor_id
        
        data = {
            "payload": payload_data
        }
        
        serializer = SensorDataSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

