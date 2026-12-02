from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.identity.api.serializers.auth import RegisterSerializer
from apps.identity.api.serializers.login import LoginSerializer
from apps.identity.api.serializers.user import UserSerializer
from apps.identity.services.auth import AuthService
from apps.organizations.api.serializers.organization import OrganizationSerializer
from common.responses.api import error_response, success_response


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, organization = AuthService.register(serializer.validated_data)
        tokens = AuthService.login(user)

        return success_response(
            data={
                "id": str(user.id),
                "email": user.email,
                "access": tokens["access"],
                "refresh": tokens["refresh"],
                "user": UserSerializer(user).data,
                "organization": (
                    OrganizationSerializer(organization).data if organization else None
                ),
            },
            message="User registered successfully",
            status_code=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        tokens = AuthService.login(user)

        return success_response(
            data={
                "access": tokens["access"],
                "refresh": tokens["refresh"],
                "user": UserSerializer(user).data,
            },
            message="Login successful",
        )


class RefreshView(TokenRefreshView):
    throttle_scope = "auth"


class LogoutView(APIView):
    """Blacklists the refresh token so it can no longer be used."""

    def post(self, request):
        token = request.data.get("refresh")
        if not token:
            return error_response(
                errors={"refresh": ["This field is required."]},
                message="Validation error",
            )
        try:
            RefreshToken(token).blacklist()
        except TokenError:
            return error_response(message="Invalid or expired token")
        return success_response(message="Logged out successfully")
