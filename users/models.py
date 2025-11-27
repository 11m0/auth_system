from django.db import models


class User(models.Model):
    """
    Кастомная модель пользователя для собственной системы аутентификации.

    Хранит базовые данные профиля и bcrypt-хэш пароля.
    Поле is_active используется для мягкого удаления: при False
    пользователь считается удалённым и не может логиниться.
    """
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150, blank=True)

    email = models.EmailField(unique=True)

    password_hash = models.CharField(max_length=255)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email

    @property
    def is_authenticated(self):
        """
        Для нашей модели любой существующий пользователь считается аутентифицированным.
        """
        return True

