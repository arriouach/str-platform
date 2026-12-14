import asyncio

async def make_property(client):
    r = await client.post("/properties", json={"name":"LOF", "city": "Dubai", "nightly_rate": 350})
    return r.json()["id"]

def body(property_id, check_in, check_out, guest= "A"):
    return {
        "property_id": property_id,
        "check_in": check_in,
        "check_out": check_out, 
        "guest_name": guest
    }

async def test_create_reservation(client):
    pid = await make_property(client)
    r = await client.post("/reservations", json= body(pid, "2026-12-10", "2026-12-15"))
    assert r.status_code == 201
    assert r.json()["status"] == "confirmed"

async def test_overlap_rejected(client):
    pid = await make_property(client)
    await client.post("/reservations", json= body(pid, "2026-12-10", "2026-12-15"))
    r = await client.post("/reservations", json=body(pid, "2026-12-14", "2026-12-18", "B"))
    assert r.status_code == 409

async def test_back_to_back_allowed(client):
    pid = await make_property(client)
    await client.post("/reservations", json=body(pid, "2026-12-10", "2026-12-15"))
    r = await client.post("/reservations", json= body(pid, "2026-12-15", "2026-12-18"))
    assert r.status_code == 201

async def test_invalid_dates(client):
    pid = await make_property(client)
    r = await client.post("/reservations", json=body(pid, "2026-12-15", "2026-12-10"))
    assert r.status_code == 422

async def test_unknow_property(client):
    r = await client.post("/reservations", json=body(999, "2026-12-10", "2026-12-15"))
    assert r.status_code  == 404

async def concurrent_bookings_one_wins(client):
    pid = await make_property(client)
    results = await asyncio.gather(
        *[
             client.post("/reservations", json=body(pid, "2026-12-10", "2026-12-15", f"G{i}"))
             for i in range(5)
        ]
    )
    codes = sorted(r.status_code for r in results)
    assert codes == [201, 409, 409, 409, 409]


async def test_cancel_frees_dates(client):
    pid = await make_property(client)
    first = (await client.post("/reservations", json=body(pid, "2026-12-10", "2026-12-15"))).json()

    r = await client.patch(f"/reservations/{first['id']}/cancel")
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled" 

    again = await client.post("/reservations", json=body(pid, "2026-12-10", "2026-12-15", "B"))
    assert again.status_code == 201

async def test_cancel_not_found(client):
    r = await client.patch("/reservations/999/cancel")
    assert r.status_code == 404