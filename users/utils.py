import bcrypt


def hash_password(raw_password: str) -> str:
    """
    Хэширует пароль через bcrypt и возвращает строку для хранения в БД.
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(raw_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def check_password(raw_password: str, password_hash: str) -> bool:
    """
    Проверяет, соответствует ли введённый пароль bcrypt-хэшу из БД.
    """
    return bcrypt.checkpw(
        raw_password.encode("utf-8"),
        password_hash.encode("utf-8")
    )
