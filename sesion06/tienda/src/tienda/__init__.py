from contextlib import asynccontextmanager
from tienda.db import crear_tablas
import tienda.models
from tienda.routers.productos import router as productoRouter
from tienda.routers.usuarios import router as authRouter
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    crear_tablas()
    yield


app = FastAPI(lifespan=lifespan)

@app.get("/")
def saludo():
    return {"mensaje": "Hola"}

# MODULO DE AUTENTICACION
app.include_router(authRouter)

# MODULO DE PRODUCTOS
app.include_router(productoRouter)


def main() -> None:
    print("Hello from tienda!")

