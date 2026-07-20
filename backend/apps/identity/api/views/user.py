from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.identity.api.serializers.user import UserSerializer
from common.responses.api import success_response


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)

        return success_response(
            data=serializer.data,
            message="Current user fetched successfully",
        )