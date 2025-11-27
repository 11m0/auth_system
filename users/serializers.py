from rest_framework import serializers

from rbac.models import Role, UserRole
from users.models import User
from users.utils import hash_password


class RegisterSerializer(serializers.Serializer):
    """
    Сериализатор регистрации пользователя.

    Проверяет:
    - уникальность email;
    - совпадение password и password2.

    После чего создаёт активного пользователя с захэшированным паролем.
    """
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True)

    email = serializers.EmailField()
    password = serializers.CharField(min_length=6, write_only=True)
    password2 = serializers.CharField(min_length=6, write_only=True)

    def validate_email(self, value):
        """
        Не даём регистрировать один и тот же email дважды.
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value

    def validate(self, attrs):
        """
        Сверяем пароль и его повтор.
        """
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password2": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        raw_password = validated_data.pop("password")

        user = User.objects.create(
            **validated_data,
            password_hash=hash_password(raw_password),
            is_active=True,
        )

        # базовая роль "user"
        role = Role.objects.get(name="user")
        UserRole.objects.get_or_create(user=user, role=role)

        return user

class LoginSerializer(serializers.Serializer):
    """
    Сериализатор логина: проверяет email/пароль и возвращает пользователя.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"]
        password = attrs["password"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid credentials")

        if not user.is_active:
            raise serializers.ValidationError("User is inactive")

        from users.utils import check_password
        if not check_password(password, user.password_hash):
            raise serializers.ValidationError("Invalid credentials")

        attrs["user"] = user

        return attrs

class ProfileUpdateSerializer(serializers.Serializer):
    """
    Частичное обновление профиля текущего пользователя.
    """
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    email = serializers.EmailField(required=False)

    def validate_email(self, value):
        user = self.context["user"]
        if User.objects.filter(email=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("Email already registered")
        return value

    def update(self, instance, validated_data):
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        return instance

