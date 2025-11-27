import jwt
from django.utils.deprecation import MiddlewareMixin

from users.jwt_utils import decode_token
from users.models import User


class JWTAuthMiddleware(MiddlewareMixin):
    """
    Достаёт пользователя из Authorization Bearer токена
    и кладёт в request.user (или None).
    """
    def process_request(self, request):
        request.user = None  # по умолчанию аноним

        auth = request.headers.get("Authorization")
        if not auth or not auth.startswith("Bearer "):
            return

        token = auth.split(" ", 1)[1].strip()
        try:
            payload = decode_token(token)
        except jwt.InvalidTokenError:
            return

        user_id = payload.get("sub")
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return

        try:
            user = User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            return

        request.user = user
