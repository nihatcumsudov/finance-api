import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app

H = {"X-Token": "secret-token-123"}
body = {"title": "Weekly groceries", "amount": 45.5, "type": "expense",
        "date": "2026-12-15", "category": "food"}


def test_flow():
    with TestClient(app) as c:
        assert c.get("/records").status_code == 401
        assert c.get("/records", headers={"X-Token": "bad"}).status_code == 401
        assert c.post("/records", json=body).status_code == 401
        assert c.get("/records", headers=H).json() == []
        r = c.post("/records", json=body, headers=H)
        assert r.status_code == 201 and r.json()["id"] == 1
        assert c.get("/records", headers=H).json() == [r.json()]
        assert c.get("/records/1", headers=H).json()["title"] == "Weekly groceries"
        assert c.get("/records/99", headers=H).status_code == 404
        for bad in ({**body, "title": "ab"}, {**body, "amount": 0},
                    {**body, "type": "gift"}, {**body, "date": "15-12-2026"}):
            assert c.post("/records", json=bad, headers=H).status_code == 422
        assert c.delete("/records/1", headers=H).status_code == 200
        assert c.delete("/records/1", headers=H).status_code == 404
