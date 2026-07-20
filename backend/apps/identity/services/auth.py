from rest_framework_simplejwt.tokens import RefreshToken

from apps.identity.models import User


class AuthService:
    @staticmethod
    def register(validated_data):
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data,
        )

        return user

    @staticmethod
    def login(user):
        refresh = RefreshToken.for_user(user)

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }