REG = {"company_name": "Acme", "email": "a@acme.com", "password": "secret123"}

async def test_register(client):
    r = await client.post("/auth/register", json=REG)
    assert r.status_code == 201
    assert r.json()["role"] == "owner"
    assert "password" not in r.json() and "password_hash" not in r.json()

async def test_duplicate_email(client):
    await client.post("/auth/register", json=REG)
    r = await client.post("/auth/register", json=REG)
    assert r.status_code == 409 

async def test_short_password_rejected(client):
    r = await client.post("/auth/register", json={**REG, "password":"short"})
    assert r.status_code == 422

async def test_login_ok(client):
    await client.post("/auth/register", json=REG)
    r = await client.post("/auth/login", data={"username":"a@acme.com", "password":"secret123"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"

async def test_login_wrong_password(client):
    await client.post("/auth/login", json=REG)
    r = await client.post("/auth/login", data={"username": "a@acme.com", "password": "wrong-pass"})
    assert r.status_code == 401

async def test_login_email_case_insensitive(client):
    await client.post("/auth/register", json={**REG, "email": "A@Acme.com"})
    r = await client.post("/auth/login", data={"username": "a@acme.com", "password":"secret123"})
    assert r.status_code == 200

async def test_register_different_emails(client):
    r1 = await client.post("/auth/register", json={**REG, "email": "a@acme1.com"})
    r2 = await client.post("/auth/register", json={**REG, "email": "a@acme2.com"})

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["tenant_id"] != r2.json()["tenant_id"]