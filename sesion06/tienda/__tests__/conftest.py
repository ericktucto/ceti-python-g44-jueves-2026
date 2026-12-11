from tienda.hashing import pwd
from tienda.models.usuario import ROLE_ADMIN, ROLE_CLIENTE
from tienda.models import Producto, Usuario
from tienda.db import get_session
from sqlmodel import create_engine, Session, SQLModel
from tienda import app
from fastapi.testclient import TestClient
import pytest

TEST_DATABASE_URL="postgresql+psycopg://erick:1234@localhost:5432/tienda_test"

test_engine = create_engine(
    TEST_DATABASE_URL
)

@pytest.fixture
def session():
    connection = test_engine.connect()
    transaction = connection.begin()
    s = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield s
    finally:
        s.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def client(
    session: Session
):
    def get_test_session():
        yield session

    app.dependency_overrides[get_session] = get_test_session

    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    SQLModel.metadata.create_all(test_engine)

    seed_database()

    yield

    SQLModel.metadata.drop_all(test_engine)

def seed_database():
    with Session(test_engine) as session:
        # Crear 2 Productos
        nuevo_producto = Producto(
            nombre="Te verde",
            precio=6
        )
        session.add(nuevo_producto)
        nuevo_producto = Producto(
            nombre="Manzanilla",
            precio=5
        )
        session.add(nuevo_producto)

        # Crear usuario adminstrador
        usuario = Usuario(
            nombre="Admin Testing",
            email="admin@testing.com",
            password=pwd.hash("123456"),
            role=ROLE_ADMIN
        )
        session.add(usuario)

        # Crear usuario cliente
        usuario = Usuario(
            nombre="Cliente Testing",
            email="cliente@testing.com",
            password=pwd.hash("123456"),
            role=ROLE_CLIENTE
        )
        session.add(usuario)

        session.commit()