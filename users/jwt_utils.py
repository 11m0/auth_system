import os
from datetime import datetime, timedelta, timezone

import jwt


def create_token(user_id: int) -> str:
    """
    Создаёт access JWT с sub=user_id и сроком жизни из .env.
    """
    exp_minutes = int(os.getenv("JWT_EXP_MINUTES", "30"))
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=exp_minutes),
    }

    secret = os.getenv("JWT_SECRET")
    alg = os.getenv("JWT_ALG", "HS256")

    return jwt.encode(payload, secret, algorithm=alg)

def decode_token(token: str) -> dict:
    """
    Декодирует и валидирует JWT.
    """
    secret = os.getenv("JWT_SECRET")
    alg = os.getenv("JWT_ALG", "HS256")

    return jwt.decode(token, secret, algorithms=[alg])
