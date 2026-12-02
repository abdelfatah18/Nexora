from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken

from apps.identity.models import User
from apps.organizations.services import OrganizationService


class AuthService:

    @staticmethod
    @transaction.atomic
    def register(validated_data):
        """Create the user and, when a company name is given, their organization."""
        data = dict(validated_data)
        password = data.pop("password")
        organization_name = (data.pop("organization_name", "") or "").strip()

        user = User.objects.create_user(password=password, **data)

        organization = None
        if organization_name:
            organization = OrganizationService.create(
                owner=user,
                validated_data={"name": organization_name},
            )

        return user, organization

    @staticmethod
    def login(user):
        refresh = RefreshToken.for_user(user)

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }
