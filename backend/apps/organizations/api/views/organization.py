from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.organizations.api.serializers.organization import (
    OrganizationSerializer,
)
from apps.organizations.services import OrganizationService
from common.responses.api import success_response


class OrganizationCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = OrganizationSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        organization = OrganizationService.create(
            owner=request.user,
            validated_data=serializer.validated_data,
        )

        return success_response(
            data=OrganizationSerializer(
                organization
            ).data,
            message="Organization created successfully",
        )