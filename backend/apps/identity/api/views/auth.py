from rest_framework import status
from rest_framework.views import APIView

from apps.identity.api.serializers.auth import RegisterSerializer
from apps.identity.api.serializers.login import LoginSerializer
from apps.identity.api.serializers.user import UserSerializer
from apps.identity.services.auth import AuthService
from common.responses.api import success_response


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        user = AuthService.register(serializer.validated_data)

        return success_response(
            data={
                "id": str(user.id),
                "email": user.email,
            },
            message="User registered successfully",
            status_code=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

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