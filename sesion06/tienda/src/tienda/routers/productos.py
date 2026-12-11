from tienda.middlewares.auth import AdminDep
from sqlmodel import select
from tienda.db import SessionDep
from tienda.models.producto import Producto as ProductoModel
from tienda.schema.output.productos import Producto as ProductoResponse, MensajeBasico
from tienda.schema.input.productos import NuevoProducto, ActualizarProducto

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1", tags=["Productos"])

@router.get("/productos")
def obtener_todos_los_productos(
    session: SessionDep
):
    return session.exec(
        select(ProductoModel)
    ).all()

@router.post("/productos")
def crear_un_producto(
    datos: NuevoProducto,
    usuario: AdminDep,
    session: SessionDep
) -> MensajeBasico:
    """Tu necesitas usar un usuario **administrador** para el uso de este recurso
        - Primer elemento
        - Segundo elemento
    """
    nuevo_producto = ProductoModel(
        nombre=datos.nombre,
        precio=datos.precio
    )

    session.add(nuevo_producto)
    session.commit()

    return MensajeBasico(mensaje="Producto creado")


@router.get("/productos/buscar")
def buscar_productos_por_el_nombre(session: SessionDep, nombre: str):
    return session.exec(
        select(ProductoModel).where(ProductoModel.nombre.lower() in nombre.lower())
    ).all()

def obtener_producto(session: SessionDep, id) -> ProductoModel | None:
    return session.get(ProductoModel, id)

# /api/v1/productos/1
# /api/v1/productos/2
# /api/v1/productos/3
# ...
@router.get("/productos/{id}")
def informacion_del_producto(session: SessionDep, id: int) -> ProductoResponse:
    producto = obtener_producto(session, id)

    if producto is None:
        raise HTTPException(status_code=404)

    return ProductoResponse(id=producto.id, nombre=producto.nombre, precio=producto.precio)

    



@router.put("/productos/{id}")
def actualizar_producto(
    session: SessionDep,
    usuario: AdminDep,
    id: str,
    datos: ActualizarProducto
) -> MensajeBasico:
    producto = obtener_producto(session, id)

    if producto is None:
        raise HTTPException(status_code=404)

    producto.nombre = datos.nombre
    producto.precio = datos.precio

    session.commit()

    return MensajeBasico(mensaje="Producto actualizado")

@router.delete("/productos/{id}")
def eliminar_producto(
    session: SessionDep,
    usuario: AdminDep,
    id: str
) -> MensajeBasico:
    producto = obtener_producto(session, id)

    if producto is None:
        raise HTTPException(status_code=404)

    session.delete(producto)
    session.commit()

    return MensajeBasico(mensaje="Producto eliminado")

