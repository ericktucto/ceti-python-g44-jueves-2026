from fastapi.testclient import TestClient

def test_un_adminstrador_puede_guardar_productos(
    client: TestClient
):
    response = client.post("/api/v1/login", json={
        "email": "admin@testing.com",
        "password": "123456"
    })

    token: str = (response.json() or {}).get("token")

    assert response.status_code == 200

    response = client.post('/api/v1/productos', json={
        "nombre": "Quaker",
        "precio": 12
    }, headers={
        "Authorization": f"Bearer {token}"
    })

    assert response.status_code == 200

def un_cliente_no_puede_guardar_productos(
    client: TestClient
):
    response = client.post("/api/v1/login", json={
        "email": "cliente@testing.com",
        "password": "123456"
    })

    token: str = (response.json() or {}).get("token")
    print("-"*15, response.json())

    response = client.post('/api/v1/productos', data={
        "nombre": "Quaker",
        "precio": 12
    }, headers={
        "Authorization": f"Bearer {token}"
    })

    assert response.status_code == 401