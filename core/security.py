from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from core.config import ACCESS_TOKEN_EXPIRE_MINUTES,ALGORITHM,SECRET_KEY

def create_access_token(username: str, role: str) -> str:
    expire_time = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": username,
        "role": role,
        "exp": expire_time,
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return token


def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        return payload

    except JWTError:
        return None