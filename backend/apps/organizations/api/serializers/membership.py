from rest_framework import serializers

from apps.identity.api.serializers.user import UserSerializer
from apps.organizations.constants import ROLE_CHOICES
from apps.organizations.models import Membership


class MembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ("id", "user", "role", "is_active", "created_at")
        read_only_fields = ("id", "user", "is_active", "created_at")


class MembershipRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=ROLE_CHOICES)


class MyMembershipSerializer(serializers.ModelSerializer):
    """The organizations the current user belongs to (used by /auth/me/)."""

    organization_id = serializers.UUIDField(source="organization.id", read_only=True)
    name = serializers.CharField(source="organization.name", read_only=True)
    slug = serializers.CharField(source="organization.slug", read_only=True)

    class Meta:
        model = Membership
        fields = ("organization_id", "name", "slug", "role")
