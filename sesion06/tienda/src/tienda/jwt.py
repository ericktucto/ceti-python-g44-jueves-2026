from authlib.jose.errors import BadSignatureError
import time
from authlib.jose import jwt, JWTClaims

JWT_SECRET="rNtHXk068uZaVIxjvy9EVg0KsY-QepgTuLjILLR1VhHRcHPR58pfrrQq12YY_0vCCDj83yFd91YaOCml61nGmQ"

def encode(data: dict) -> str:
    payload = {
        "exp": int(time.time()) + 3600,
        "data": data
    }

    return jwt.encode({
        "alg": "HS256",
        "type": "JWT"
    }, payload=payload, key=JWT_SECRET).decode('utf-8')

def decode(
    token: str
) -> JWTClaims | None:
    try:
        return jwt.decode(token, key=JWT_SECRET)
    except BadSignatureError:
        return None

def verify_token(token: str):
    payload = decode(token)

    if payload is None:
        return False

    return True