from chat.middlewares.auth import UsuarioActualDep
from chat.jwt import encode
from chat.schema.output.usuarios import MensajeBasico
from chat.hashing import pwd
from sqlmodel import select
from chat.models.usuario import Usuario
from chat.schema.input.usuario import UsuarioRegistro, UsuarioLogin
from chat.schema.output.usuarios import MeResponse
from chat.db import SessionDep
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/auth", tags=["Autenticacion"])

def obtener_usuario(email: str, session: SessionDep) -> Usuario | None:
    return session.exec(
        select(Usuario).where(Usuario.email == email)
    ).first()

@router.post("/register")
def registro(
    datos: UsuarioRegistro,
    session: SessionDep
):
    usuario_correo = obtener_usuario(datos.email, session)

    if usuario_correo is not None:
        raise HTTPException(status_code=422, detail="El correo ya esta en uso")
    

    password_hashed = pwd.hash(datos.password)

    nuevo_usuario = Usuario(
        nombre=datos.nombre,
        email=datos.email,
        password=password_hashed
    )
    session.add(nuevo_usuario)
    session.commit()

    return MensajeBasico(mensaje="Usuario registrado")

@router.post("/login")
def login(
    datos: UsuarioLogin,
    session: SessionDep
):
    usuario = obtener_usuario(datos.email, session)

    if usuario is None:
        raise HTTPException(status_code=422, detail="Tus credenciales son incorrectas")

    checked = pwd.verify(datos.password, usuario.password)

    if checked is False:
        raise HTTPException(status_code=422, detail="Tus credenciales son incorrectas")


    token = encode({
        "usuario_id": usuario.id
    })

    return {
        "token": token
    }

@router.get('/me')
def me(usuario: UsuarioActualDep) -> MeResponse:
    return MeResponse(
        id=usuario.id,
        nombre=usuario.nombre,
        email=usuario.email,
        role=usuario.role
    )