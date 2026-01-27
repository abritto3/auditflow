from fastapi.testclient import TestClient

from app.main import app


def test_ingest_event_idempotent():
    client = TestClient(app)

    headers = {"Idempotency-Key": "test-001"}
    payload = {
        "actor_id": "user_1",
        "action": "login",
        "entity_type": "user",
        "entity_id": "user_1",
        "payload": {"method": "password"},
    }

    r1 = client.post("/v1/events", json=payload, headers=headers)
    assert r1.status_code == 201
    first_id = r1.json()["id"]

    r2 = client.post("/v1/events", json=payload, headers=headers)
    assert r2.status_code == 201
    assert r2.json()["id"] == first_id
