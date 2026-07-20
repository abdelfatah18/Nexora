from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.identity.models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = (
            "email",
            "password",
            "first_name",
            "last_name",
            "phone",
        )
        extra_kwargs = {
            "email": {
                "error_messages": {
                    "unique": "A user with this email already exists.",
                }
            }
        }

    def validate_password(self, value):
        validate_password(value)
        return value
    


