from rest_framework import serializers

from rbac.models import Role, BusinessElement, AccessRule


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "description"]


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ["id", "code", "description"]


class AccessRuleSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    element = BusinessElementSerializer(read_only=True)

    class Meta:
        model = AccessRule
        fields = [
            "id",
            "role",
            "element",
            "can_read", "can_read_all",
            "can_create",
            "can_update", "can_update_all",
            "can_delete", "can_delete_all",
        ]


class AccessRuleUpdateSerializer(serializers.ModelSerializer):
    """
    Для PATCH, чтобы менять только булевые флаги.
    """
    class Meta:
        model = AccessRule
        fields = [
            "can_read", "can_read_all",
            "can_create",
            "can_update", "can_update_all",
            "can_delete", "can_delete_all",
        ]
