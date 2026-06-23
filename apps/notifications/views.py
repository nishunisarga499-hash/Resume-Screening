from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

class HealthView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request):
        return Response({'app': 'notifications', 'status': 'ok'})
