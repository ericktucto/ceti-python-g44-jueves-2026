import time
from joserfc.errors import InvalidPayloadError, BadSignatureError
from joserfc import jwt, jwk

JWT_SECRET="rNtHXk068uZaVIxjvy9EVg0KsY-QepgTuLjILLR1VhHRcHPR58pfrrQq12YY_0vCCDj83yFd91YaOCml61nGmQ"
key = jwk.import_key(JWT_SECRET, "oct")

def encode(data: dict) -> str:
    payload = {
        "exp": int(time.time()) + 3600,
        "data": data
    }

    return jwt.encode({
        "alg": "HS256"
    }, payload, key)

def decode(
    token: str
) -> jwt.Token | None:
    try:
        return jwt.decode(token, key)
    except InvalidPayloadError:
        return None
    except BadSignatureError:
        return None

def verify_token(token: str):
    payload = decode(token)

    if payload is None:
        return False

    return True