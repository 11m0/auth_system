from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from rbac.services import has_access


class ProductsMockView(APIView):
    """
    Моковый эндпоинт каталога товаров.

    Используется для демонстрации авторизации:
    - если пользователь не аутентифицирован → 401;
    - если аутентифицирован, но нет права read на ресурс "products" → 403;
    - иначе возвращает тестовый список товаров.
    """

    def get(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        if not has_access(request.user, "products", "read"):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        return Response(
            [
                {"id": 1, "name": "Fake Product #1"},
                {"id": 2, "name": "Fake Product #2"},
            ]
        )

class OrdersMockView(APIView):
    """
    Моковый эндпоинт заказов с демонстрацией owner-логики.
    """
    def get(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        orders = [
            {"id": 1, "title": "My order", "owner_id": request.user.id},
            {"id": 2, "title": "Someone else's order", "owner_id": 999},
        ]


        if has_access(request.user, "orders", "read", owner_id=None):
            return Response(orders, status=status.HTTP_200_OK)

        my_orders = [o for o in orders if has_access(request.user, "orders", "read", owner_id=o["owner_id"])]
        if my_orders:
            return Response(my_orders, status=status.HTTP_200_OK)

        return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
