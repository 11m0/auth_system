from django.core.management.base import BaseCommand
from rbac.models import Role, BusinessElement, AccessRule


class Command(BaseCommand):
    """
    Management-команда для заполнения RBAC-таблиц тестовыми данными.

    Создаёт:
    - базовые роли (admin/manager/user),
    - бизнес-ресурсы (users/products/orders/shops/access_rules),
    - правила доступа для демонстрации работы авторизации.
    """
    help = "Seed RBAC tables with demo roles, elements, and rules"

    def handle(self, *args, **options):
        roles_data = [
            ("admin", "System administrator"),
            ("manager", "Manager"),
            ("user", "Regular user"),
        ]
        roles = {}
        for name, desc in roles_data:
            role, _ = Role.objects.get_or_create(name=name, defaults={"description": desc})
            roles[name] = role

        elements_data = [
            ("users", "Users module"),
            ("products", "Products catalog"),
            ("orders", "Orders"),
            ("shops", "Shops"),
            ("access_rules", "RBAC rules management"),
        ]
        elements = {}
        for code, desc in elements_data:
            el, _ = BusinessElement.objects.get_or_create(code=code, defaults={"description": desc})
            elements[code] = el

        # admin
        for el in elements.values():
            AccessRule.objects.update_or_create(
                role=roles["admin"],
                element=el,
                defaults={
                    "can_read": True, "can_read_all": True,
                    "can_create": True,
                    "can_update": True, "can_update_all": True,
                    "can_delete": True, "can_delete_all": True,
                }
            )

        # manager
        AccessRule.objects.update_or_create(
            role=roles["manager"], element=elements["products"],
            defaults={
                "can_read": True, "can_read_all": True,
                "can_create": True,
                "can_update": True, "can_update_all": True,
                "can_delete": False, "can_delete_all": False,
            }
        )
        AccessRule.objects.update_or_create(
            role=roles["manager"], element=elements["orders"],
            defaults={
                "can_read": True, "can_read_all": True,
                "can_create": False,
                "can_update": False, "can_update_all": False,
                "can_delete": False, "can_delete_all": False,
            }
        )
        AccessRule.objects.update_or_create(
            role=roles["manager"], element=elements["access_rules"],
            defaults={
                "can_read": True, "can_read_all": True,
                "can_create": False,
                "can_update": True, "can_update_all": True,
                "can_delete": False, "can_delete_all": False,
            }
        )

        # user
        AccessRule.objects.update_or_create(
            role=roles["user"], element=elements["orders"],
            defaults={
                "can_read": True, "can_read_all": False,
                "can_create": True,
                "can_update": True, "can_update_all": False,
                "can_delete": True, "can_delete_all": False,
            }
        )
        AccessRule.objects.update_or_create(
            role=roles["user"], element=elements["products"],
            defaults={
                "can_read": True, "can_read_all": True,
                "can_create": False,
                "can_update": False, "can_update_all": False,
                "can_delete": False, "can_delete_all": False,
            }
        )

        self.stdout.write(self.style.SUCCESS("RBAC seeded successfully"))
