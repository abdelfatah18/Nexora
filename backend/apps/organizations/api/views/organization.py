from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.organizations.api.serializers.organization import OrganizationSerializer
from apps.organizations.constants import OrganizationRole
from apps.organizations.models import Membership
from apps.organizations.permissions.tenant import HasOrganizationRole
from apps.organizations.services import OrganizationService
from common.responses.api import success_response


class OrganizationListCreateView(APIView):
    """GET: organizations I belong to. POST: create a new one (I become owner)."""

    permission_classes = (IsAuthenticated,)

    def get(self, request):
        memberships = Membership.objects.select_related("organization").filter(
            user=request.user, is_active=True, organization__is_active=True
        )
        data = [
            {**OrganizationSerializer(m.organization).data, "role": m.role}
            for m in memberships
        ]
        return success_response(data=data, message="Organizations fetched successfully")

    def post(self, request):
        serializer = OrganizationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        organization = OrganizationService.create(
            owner=request.user,
            validated_data=serializer.validated_data,
        )

        return success_response(
            data=OrganizationSerializer(organization).data,
            message="Organization created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class CurrentOrganizationView(APIView):
    """The organization selected by X-Organization-ID (or the user's only one)."""

    permission_classes = (HasOrganizationRole,)
    min_role_by_method = {"PATCH": OrganizationRole.ADMIN}

    def get(self, request):
        return success_response(
            data=OrganizationSerializer(request.organization).data,
            message="Organization fetched successfully",
        )

    def patch(self, request):
        serializer = OrganizationSerializer(
            request.organization, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        organization = OrganizationService.update(
            request.organization, serializer.validated_data
        )
        return success_response(
            data=OrganizationSerializer(organization).data,
            message="Organization updated successfully",
        )
