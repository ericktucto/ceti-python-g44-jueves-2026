from pydantic import BaseModel

class MensajeBasico(BaseModel):
    mensaje: str


class MeResponse(BaseModel):
    id: int
    nombre: str
    email: str
    role: str