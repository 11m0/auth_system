from django.db import models
from users.models import User


class Role(models.Model):
    """
    Роль пользователя в системе (admin, manager, user и т.д.).
    """
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class BusinessElement(models.Model):
    """
    Описывает модуль приложения, доступ к которому ограничиваем.
    Примеры: users, products, orders, access_rules.
    """
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.code

class AccessRule(models.Model):
    """
    Права роли на конкретный ресурс.
    *_all — доступ ко всем объектам ресурса,
    без *_all — только к объектам, где owner == request.user.id.
    """
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="rules")
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name="rules")

    can_read = models.BooleanField(default=False)
    can_read_all = models.BooleanField(default=False)

    can_create = models.BooleanField(default=False)

    can_update = models.BooleanField(default=False)
    can_update_all = models.BooleanField(default=False)

    can_delete = models.BooleanField(default=False)
    can_delete_all = models.BooleanField(default=False)

    class Meta:
        unique_together = ("role", "element")

    def __str__(self):
        return f"{self.role.name} -> {self.element.code}"

class UserRole(models.Model):
    """
    Связка многие-ко-многим между пользователями и ролями.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")

    class Meta:
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.email} -> {self.role.name}"
