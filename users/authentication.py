from rest_framework.authentication import BaseAuthentication


class MiddlewareJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        user = getattr(request._request, "user", None)
        if user is None:
            return None  # DRF оставит request.user = None
        return (user, None)
