from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.organizations.api.serializers.membership import (
    MembershipRoleSerializer,
    MembershipSerializer,
)
from apps.organizations.models import Membership
from apps.organizations.permissions.organization import IsOrganizationAdmin
from apps.organizations.selectors.membership import MembershipSelector
from apps.organizations.services import MembershipService
from common.responses.api import success_response


class OrganizationMembersView(APIView):
    permission_classes = (IsAuthenticated, IsOrganizationAdmin)

    def get(self, request, organization_id):
        memberships = MembershipSelector.for_organization(
            organization_id=organization_id,
        )
        serializer = MembershipSerializer(memberships, many=True)
        return success_response(
            data=serializer.data,
            message="Members fetched successfully",
        )


class OrganizationMemberDetailView(APIView):
    """PATCH: change a member's role. DELETE: remove a member."""

    permission_classes = (IsAuthenticated, IsOrganizationAdmin)

    def _context(self, request, organization_id, membership_id):
        actor = Membership.objects.get(
            organization_id=organization_id, user=request.user, is_active=True
        )
        target = get_object_or_404(
            Membership.objects.select_related("user"),
            id=membership_id,
            organization_id=organization_id,
            is_active=True,
        )
        return actor, target

    def patch(self, request, organization_id, membership_id):
        actor, target = self._context(request, organization_id, membership_id)

        serializer = MembershipRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target = MembershipService.change_role(
            actor, target, serializer.validated_data["role"]
        )
        return success_response(
            data=MembershipSerializer(target).data,
            message="Member role updated successfully",
        )

    def delete(self, request, organization_id, membership_id):
        actor, target = self._context(request, organization_id, membership_id)
        MembershipService.remove(actor, target)
        return success_response(message="Member removed successfully")
