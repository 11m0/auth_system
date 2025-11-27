from rbac.models import AccessRule, BusinessElement, UserRole


def has_access(user, element_code: str, action: str, owner_id=None) -> bool:
    """
    Проверяет доступ пользователя к ресурсу element_code для действия action.

    action: read | create | update | delete
    owner_id: id владельца объекта
    """
    if user is None or not getattr(user, "is_authenticated", False):
        return False

    try:
        element = BusinessElement.objects.get(code=element_code)
    except BusinessElement.DoesNotExist:
        return False

    role_ids = UserRole.objects.filter(user=user).values_list("role_id", flat=True)
    rules = AccessRule.objects.filter(role_id__in=role_ids, element=element)

    if not rules.exists():
        return False

    for rule in rules:
        if action == "read":
            if rule.can_read_all:
                return True
            if rule.can_read and owner_id == user.id:
                return True

        elif action == "create":
            if rule.can_create:
                return True

        elif action == "update":
            if rule.can_update_all:
                return True
            if rule.can_update and owner_id == user.id:
                return True

        elif action == "delete":
            if rule.can_delete_all:
                return True
            if rule.can_delete and owner_id == user.id:
                return True

    return False
