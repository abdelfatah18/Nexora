from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.services.health import get_health_status


class HealthCheckView(APIView):

    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(get_health_status())