from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.identity.models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    organization_name = serializers.CharField(
        write_only=True, required=False, allow_blank=True, max_length=255
    )

    class Meta:
        model = User
        fields = (
            "email",
            "password",
            "first_name",
            "last_name",
            "phone",
            "organization_name",
        )
        extra_kwargs = {
            "email": {
                "error_messages": {
                    "unique": "A user with this email already exists.",
                }
            }
        }

    def validate(self, attrs):
        # Run Django's validators with the user's data so "similar to email" works.
        candidate = User(
            email=attrs.get("email", ""),
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )
        try:
            validate_password(attrs["password"], user=candidate)
        except Exception as exc:  # DjangoValidationError
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs
