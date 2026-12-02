from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.organizations.constants import ROLE_RANK, OrganizationRole
from apps.organizations.tenancy import resolve_membership


class HasOrganizationRole(BasePermission):
    """Tenant + role gate for tenant-scoped views.

    Resolves the active membership and exposes ``request.membership`` and
    ``request.organization``. Minimum role per HTTP method comes from the
    view's ``min_role_by_method`` dict; defaults are VIEWER for safe methods
    and AGENT for writes.
    """

    default_read_role = OrganizationRole.VIEWER
    default_write_role = OrganizationRole.AGENT

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        membership = resolve_membership(request)
        request.membership = membership
        request.organization = membership.organization

        overrides = getattr(view, "min_role_by_method", {})
        default = (
            self.default_read_role
            if request.method in SAFE_METHODS
            else self.default_write_role
        )
        required = overrides.get(request.method, default)

        return ROLE_RANK[membership.role] >= ROLE_RANK[required]
