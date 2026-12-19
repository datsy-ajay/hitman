import sqlite3

import pytest

from app.main import app
from app.services import expense_service


@pytest.fixture()
def client(monkeypatch, tmp_path):
    database_path = tmp_path / "test_expenses.sqlite3"

    def connection():
        return sqlite3.connect(database_path)

    monkeypatch.setattr(expense_service, "get_connection", connection)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


PAYLOAD = {
    "title": "Lunch",
    "amount": 12.50,
    "category": "Food",
    "date": "2026-01-15",
    "description": "Work lunch",
}


def test_expense_crud(client):
    response = client.post("/expenses", json=PAYLOAD)
    assert response.status_code == 201
    expense_id = response.get_json()["id"]

    assert client.get("/expenses").status_code == 200
    assert client.get(f"/expenses/{expense_id}").get_json()["title"] == "Lunch"
    assert client.put(f"/expenses/{expense_id}", json={"amount": 15}).status_code == 200
    assert client.delete(f"/expenses/{expense_id}").status_code == 204
    assert client.get(f"/expenses/{expense_id}").status_code == 404


def test_validation_and_aggregates(client):
    assert client.post("/expenses", json={"title": "Incomplete"}).status_code == 400
    client.post("/expenses", json=PAYLOAD)
    client.post("/expenses", json={**PAYLOAD, "title": "Bus", "category": "Travel", "amount": 5})
    assert client.get("/expenses?category=Food").get_json()[0]["title"] == "Lunch"
    assert client.get("/expenses/total").get_json()["total"] == 17.5
    assert len(client.get("/expenses/summary").get_json()) == 2




# We have completed the code and we have pushed the code in to the repo hitman 
