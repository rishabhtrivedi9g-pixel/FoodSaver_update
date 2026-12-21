import os
import tempfile
from datetime import timedelta

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["JWT_SECRET"] = "t" * 40

from fastapi.testclient import TestClient

from app.core import hasher, now_ist
from app.db.database import SessionLocal
from app.db.models import SurplusListing, User
from app.main import app

client = TestClient(app)


def call(method, path, token=None, expect=200, **kwargs):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = client.request(method, "/api/v1" + path, headers=headers, **kwargs)
    assert response.status_code == expect, (path, response.status_code, response.text)
    return response.json()


def test_full_flow():
    with SessionLocal() as db:
        db.add(User(email="staff@x.in", password_hash=hasher.hash("password1"), role="mess_staff"))
        db.commit()
    staff = call("POST", "/auth/login", json={"email": "staff@x.in", "password": "password1"})["access_token"]
    ngo_login = {"email": "ngo@x.in", "password": "password1"}
    call("POST", "/auth/register-ngo", expect=201, json={**ngo_login, "name": "Helpers"})
    ngo = call("POST", "/auth/login", json=ngo_login)["access_token"]
    call("GET", "/ngo/listings", ngo, expect=403)
    call("PATCH", "/recipients/1/approval?active=true", staff)
    call("GET", "/surplus/", ngo, expect=403)

    call("POST", "/foods/", staff, expect=201, json={"name": "Rice"})
    today = now_ist().date().isoformat()
    call("POST", "/meals/", staff, expect=201,
         json={"meal_date": today, "meal_type": "lunch", "expected_attendance": 100})
    call("POST", "/meals/1/items", staff, expect=201, json={"food_id": 1, "prepared_quantity": 30})
    first = call("POST", "/predictions/meal/1/generate", staff)
    assert call("POST", "/predictions/meal/1/generate", staff) == first and len(first) == 1
    call("PATCH", "/meals/1/attendance", staff, json={"actual_attendance": 90})
    call("PATCH", "/meals/1/items/1/leftover", staff, json={"actual_leftover": 10})
    call("POST", "/surplus/", staff, json={
        "meal_item_id": 1, "quantity_available": 10,
        "prepared_at": (now_ist() - timedelta(hours=1)).isoformat(),
        "expires_at": (now_ist() + timedelta(hours=2)).isoformat()})
    call("PATCH", "/meals/1/items/1/leftover", staff, expect=409, json={"actual_leftover": 0})
    assert call("GET", "/ngo/listings", ngo) == []
    call("PATCH", "/surplus/1/verify", staff, json={"approved": True})

    want = {"listing_id": 1, "quantity": 6}
    call("POST", "/ngo/requests", ngo, expect=409, json={**want, "quantity": 11})
    call("POST", "/ngo/requests", ngo, expect=201, json=want)
    call("POST", "/ngo/requests", ngo, expect=409, json=want)
    call("PATCH", "/requests/1/decision", staff, json={"approved": True})
    call("PATCH", "/requests/1/decision", staff, expect=409, json={"approved": True})
    assert float(call("GET", "/ngo/listings", ngo)[0]["quantity_remaining"]) == 4
    call("PATCH", "/ngo/requests/1/cancel", ngo)
    assert float(call("GET", "/ngo/listings", ngo)[0]["quantity_remaining"]) == 10
    call("POST", "/ngo/requests", ngo, expect=201, json=want)

    with SessionLocal() as db:
        db.get(SurplusListing, 1).expires_at = now_ist() - timedelta(minutes=1)
        db.commit()
    assert call("GET", "/ngo/listings", ngo) == []
    call("PATCH", "/requests/2/decision", staff, expect=409, json={"approved": True})
    call("POST", "/ngo/requests", ngo, expect=409, json=want)
