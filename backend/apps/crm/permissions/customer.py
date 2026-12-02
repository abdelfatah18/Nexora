from rest_framework.permissions import BasePermission

from apps.crm.models import Customer


class IsCustomerOwner(BasePermission):

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):

        return (
            obj.organization
            ==
            request.user.memberships.first().organization
        )