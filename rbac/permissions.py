from rbac.models import UserRole, Role


def is_admin(user) -> bool:
    if user is None:
        return False
    admin_role = Role.objects.filter(name="admin").first()
    if not admin_role:
        return False
    return UserRole.objects.filter(user=user, role=admin_role).exists()
