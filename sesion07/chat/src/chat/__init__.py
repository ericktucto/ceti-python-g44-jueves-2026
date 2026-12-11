import socketio
from fastapi import FastAPI

# servidor de websocket con socket.io
sio = socketio.AsyncServer(async_mode="asgi") # wsgi

# servidor http
api = FastAPI()
api.frontend('/', directory='public')

# Servidor Principal
app = socketio.ASGIApp(sio, api)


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