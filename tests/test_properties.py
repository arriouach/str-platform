from fastapi.testclient import TestClient
from app.main import app, PROPERTIES

# client = TestClient(app)

async def create_property(client, **overrides):
    body = {"name": "LOFT", "city": "Debai", "nightly_rate": 300.0, **overrides}
    return await client.post("/properties", json=body)

async def test_create_property(client):
    r = await create_property(client)
    assert r.status_code == 201
    assert r.json()["id"] == 1

async def test_empty_city_rejected(client):
    r = await create_property(client, city="")
    assert r.status_code == 422

async def test_get_property_not_found(client):
    r = await client.get("/properties/999")
    assert r.status_code == 404

async def test_get_property(client):
    created = (await create_property(client)).json()
    r = await client.get(f"/properties/{created['id']}")
    assert r.status_code == 200
    assert r.json()['name'] == "LOFT"

async def test_list_properties(client):
    await create_property(client, name="A")
    await create_property(client, name="B")
    r = await client.get("/properties")
    assert [p["name"] for p in r.json()] == ["A", "B"]

async def test_delete_property(client):
    created = (await create_property(client)).json()
    r = await client.delete(f"/properties/delete/{created['id']}")
    assert r.status_code == 204
    r = await client.get(f"/properties/{created['id']}")
    assert r.status_code == 404