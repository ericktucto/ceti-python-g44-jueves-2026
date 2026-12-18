from sqlmodel import SQLModel, Field

ROLE_CLIENTE = 'cliente'
ROLE_ADMIN = 'administrador'

class Usuario(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(index=False)
    email: str = Field(index=False)
    password: str = Field(index=False)
    role: str = Field(default=ROLE_CLIENTE)