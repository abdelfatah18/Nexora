from rest_framework.permissions import BasePermission

from apps.organizations.constants import OrganizationRole
from apps.organizations.models import Membership


class IsOrganizationOwner(BasePermission):
    """
    Allows access only to organization owners.
    """

    def has_permission(self, request, view):
        organization_id = view.kwargs.get("organization_id")

        if not organization_id:
            return False

        return Membership.objects.filter(
            organization_id=organization_id,
            user=request.user,
            role=OrganizationRole.OWNER,
            is_active=True,
        ).exists()
    

class IsOrganizationAdmin(BasePermission):
    """
    Allows Owner and Admin.
    """

    def has_permission(self, request, view):
        organization_id = view.kwargs.get("organization_id")

        if not organization_id:
            return False

        return Membership.objects.filter(
            organization_id=organization_id,
            user=request.user,
            role__in=[
                OrganizationRole.OWNER,
                OrganizationRole.ADMIN,
            ],
            is_active=True,
        ).exists()