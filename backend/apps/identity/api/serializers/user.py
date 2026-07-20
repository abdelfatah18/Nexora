from rest_framework import serializers

from apps.identity.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
            "language",
            "timezone",
            "is_verified",
        )
        read_only_fields = fields