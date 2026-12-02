from django.shortcuts import get_object_or_404

from apps.organizations.models import Organization


class OrganizationSelector:

    @staticmethod
    def by_id(pk):
        return get_object_or_404(
            Organization,
            pk=pk,
        )

    @staticmethod
    def active():
        return Organization.objects.filter(
            is_active=True
        )