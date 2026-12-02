from apps.organizations.models import Membership


class MembershipSelector:

    @staticmethod
    def for_organization(organization_id):
        return (
            Membership.objects
            .select_related("user")
            .filter(
                organization_id=organization_id,
                is_active=True,
            )
        )