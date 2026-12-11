from tienda.models.usuario import ROLE_ADMIN
from tienda.jwt import verify_token, decode
from tienda.db import SessionDep
from tienda.models import Usuario
from typing import Annotated
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

bearer = HTTPBearer()

AuthDep = Annotated[HTTPAuthorizationCredentials, Depends(bearer)]


def usuario_actual(
    credentials: AuthDep,
    session: SessionDep
) -> Usuario:
    token = credentials.credentials

    if verify_token(token) is False:
        raise HTTPException(status_code=401, detail="No autorizado")
    payload = decode(token)
    usuario_id: int = payload.claims["data"]["usuario_id"]

    usuario = session.get(
        Usuario, usuario_id
    )

    if usuario is None:
        raise HTTPException(status_code=401, detail="No autorizado")

    return usuario

UsuarioActualDep = Annotated[Usuario, Depends(usuario_actual)]

def usuario_admin(
    credentials: AuthDep,
    session: SessionDep
):
    usuario = usuario_actual(credentials, session)

    if usuario.role != ROLE_ADMIN:
        raise HTTPException(status_code=401, detail="No autorizado")

    return usuario

AdminDep = Annotated[Usuario, Depends(usuario_admin)]