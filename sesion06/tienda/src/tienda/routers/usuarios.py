from tienda.middlewares.auth import AuthDep, UsuarioActualDep
from tienda.jwt import decode, encode, verify_token
from tienda.schema.output.productos import MensajeBasico
from tienda.hashing import pwd
from sqlmodel import select
from tienda.models.usuario import Usuario
from tienda.schema.input.usuario import UsuarioRegistro, UsuarioLogin
from tienda.schema.output.usuarios import MeResponse
from tienda.db import SessionDep
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1", tags=["Autenticacion"])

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