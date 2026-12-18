from socketio.exceptions import ConnectionRefusedError
from chat.models import Usuario
from chat.jwt import verify_token, decode
from chat.middlewares.auth import usuario_actual
from chat.db import crear_tablas, engine
from contextlib import asynccontextmanager
import socketio
from fastapi import FastAPI
from chat.routers.usuarios import router as authRouter
from sqlmodel import Session

# servidor de websocket con socket.io
sio = socketio.AsyncServer(async_mode="asgi") # wsgi

@asynccontextmanager
async def lifespan(app: FastAPI):
    crear_tablas()
    yield

# servidor http
api = FastAPI(lifespan=lifespan)
api.frontend('/', directory='public')
api.include_router(authRouter)

# Servidor Principal
app = socketio.ASGIApp(sio, api)

@sio.event
async def connect(sid, environ, auth):

    # VERIFICACION DE SESSION
    token = auth['token'] or ''

    try:
        with Session(engine) as session:
            if verify_token(token) is False:
                raise ConnectionRefusedError('authentication failed')

            payload = decode(token)
            usuario_id: int = payload.claims["data"]["usuario_id"]

            usuario = session.get(
                Usuario, usuario_id
            )

            if usuario is None:
                raise ConnectionRefusedError('authentication failed')
    except:
        print("Desconectando")
        await sio.disconnect(sid)
        raise ConnectionRefusedError('authentication failed')

    print("-" * 15, "conectado")


@sio.on('join')
async def unirse(sid: str, datos):
    room = datos['room']
    username = datos['username']

    await sio.save_session(sid, {
        "room": room,
        "username": username
    })

    await sio.enter_room(sid, room)

@sio.on('message')
async def mensaje(sid: str, datos):
    session = await sio.get_session(sid)

    room = session['room']
    username = session['username']

    await sio.emit('message', data={
        "id": sid,
        "room": room,
        "username": username,
        "text": datos["text"]
    }, room=room, skip_sid=sid)