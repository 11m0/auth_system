from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from rbac.models import AccessRule
from rbac.permissions import is_admin
from rbac.serializers import AccessRuleSerializer, AccessRuleUpdateSerializer


class AccessRuleListView(APIView):
    """
    Только для admin: список всех правил доступа.
    """

    def get(self, request):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        if not is_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        rules = AccessRule.objects.select_related("role", "element").all()
        data = AccessRuleSerializer(rules, many=True).data
        return Response(data, status=status.HTTP_200_OK)


class AccessRuleDetailView(APIView):
    """
    Только для admin: обновление флагов правила.
    """

    def patch(self, request, pk: int):
        if request.user is None:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        if not is_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        try:
            rule = AccessRule.objects.get(pk=pk)
        except AccessRule.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AccessRuleUpdateSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(AccessRuleSerializer(rule).data, status=status.HTTP_200_OK)
