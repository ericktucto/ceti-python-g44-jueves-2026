import asyncio
from starlette.staticfiles import StaticFiles
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from aiortc import RTCPeerConnection, RTCSessionDescription, MediaStreamTrack
from aiortc.contrib.media import MediaRelay

app = FastAPI()
relay = MediaRelay()

class Puente(MediaStreamTrack):
    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind
        self.pista: MediaStreamTrack | None = None
        self.hay_pista = asyncio.Event()

    def conectar(self, pista: MediaStreamTrack):
        self.pista = pista
        self.hay_pista.set()
    
    def desconectar(self):
        self.pista = None
        self.hay_pista.clear()

    async def recv(self):
        await self.hay_pista.wait()
        return await self.pista.recv()

class Participante:
    def __init__(self, ws: WebSocket, nombre: str):
        self.ws = ws
        self.nombre = nombre
        self.pc = RTCPeerConnection()
        self.mipista: dict[str, MediaStreamTrack] = {}
        self.invitadopista: dict[str, Puente] = {
            "audio": Puente("audio"),
            "video": Puente("video")
        }
    
    async def avisar(self, mensaje: dict):
        try:
            await self.ws.send_json(mensaje)
        except Exception:
            print("Se desconecto")

sala: list[Participante] = []

@app.websocket("/ws")
async def senalizacion(ws: WebSocket):
    await ws.accept()
    yo: Participante | None = None
    try:
        while True:
            msg = await ws.receive_json()
            if msg["tipo"] != "oferta" or yo is not None:
                continue

            if len(sala) >= 2:
                await ws.send_json({ "tipo": "llena" })
                await ws.close()
                return

            yo = Participante(ws=ws, nombre=msg["nombre"])
            otro: Participante | None = sala[0] if sala else None

            sala.append(yo)

            @yo.pc.on("track")
            def al_recibir_pista(pista: MediaStreamTrack):
                """pista.kind donde kind puede ser "audio" o "video"
                """
                yo.mipista[pista.kind] = pista
                for participante in sala:
                    if participante is not yo:
                        participante.invitadopista[pista.kind].conectar(
                            relay.subscribe(pista)
                        )
            
            oferta = RTCSessionDescription(sdp=msg["sdp"], type="offer")
            await yo.pc.setRemoteDescription(oferta)

            for pista in yo.invitadopista.values():
                yo.pc.addTrack(pista)

            await yo.pc.setLocalDescription(await yo.pc.createAnswer())

            await ws.send_json({
                "tipo": "respuesta",
                "sdp": yo.pc.localDescription.sdp
            })

            if otro:
                await otro.avisar({
                    "tipo": "entro",
                    "nombre": yo.nombre
                })
                await yo.avisar({
                    "tipo": "entro",
                    "nombre": otro.nombre
                })

    except WebSocketDisconnect:
        print("se fue: desconectado")
    finally:
        if yo:
            await salir(yo)


async def salir(yo: Participante):
    sala.remove(yo)

    await yo.pc.close()
    print(f"{yo.nombre} salio de la videollamada")


app.mount("/", StaticFiles(directory="public", html=True))