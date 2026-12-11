from pydantic import BaseModel

class MeResponse(BaseModel):
    id: int
    nombre: str
    email: str
    role: str