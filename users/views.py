from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.jwt_utils import create_token
from users.serializers import (LoginSerializer,
                               RegisterSerializer,
                               ProfileUpdateSerializer)


class RegisterView(APIView):
    """
    Регистрирует пользователя и возвращает базовые данные профиля.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "middle_name": user.middle_name,
                "is_active": user.is_active,
            },
            status=status.HTTP_201_CREATED,
        )

class LoginView(APIView):
    """
    Проверяет учетные данные и возвращает JWT.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        token = create_token(user.id)

        return Response(
            {"access_token": token, "token_type": "Bearer"},
            status=status.HTTP_200_OK,
        )

class MeView(APIView):
    """
    Работа с текущим пользователем:
    - GET /me  -> профиль
    - PATCH /me -> обновление
    - DELETE /me -> soft delete
    """

    def get(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        u = request.user
        return Response(
            {
                "id": u.id,
                "email": u.email,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "middle_name": u.middle_name,
                "is_active": u.is_active,
            },
            status=status.HTTP_200_OK,
        )

    def patch(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = ProfileUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=True,
            context={"user": request.user},
        )
        serializer.is_valid(raise_exception=True)
        u = serializer.save()

        return Response(
            {
                "id": u.id,
                "email": u.email,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "middle_name": u.middle_name,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        request.user.is_active = False
        request.user.save(update_fields=["is_active"])

        return Response(status=status.HTTP_204_NO_CONTENT)


class LogoutView(APIView):
    """
    Логаут пользователя.
    """
    def post(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({"detail": "Logged out (client should drop token)"}, status=status.HTTP_200_OK)
