from apps.organizations.models import Membership, Organization
from apps.organizations.constants import OrganizationRole


class OrganizationService:

    @staticmethod
    def create(owner, validated_data):
        organization = Organization.objects.create(
            **validated_data
        )

        Membership.objects.create(
            organization=organization,
            user=owner,
            role=OrganizationRole.OWNER,
        )

        return organization