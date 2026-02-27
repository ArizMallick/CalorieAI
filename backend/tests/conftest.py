import pytest
from fastapi.testclient import TestClient

from app import main


class FakeCursor:
    def __init__(self, docs):
        self._docs = docs

    async def to_list(self, _length):
        return self._docs


class FakeCollection:
    def __init__(self):
        self.docs = []

    async def find_one(self, query):
        for doc in self.docs:
            if all(doc.get(k) == v for k, v in query.items()):
                return doc
        return None

    async def insert_one(self, doc):
        self.docs.append(dict(doc))
        return {"inserted_id": doc.get("id")}

    async def update_one(self, query, update):
        set_values = update.get("$set", {})
        modified = 0
        for doc in self.docs:
            if all(doc.get(k) == v for k, v in query.items()):
                doc.update(set_values)
                modified = 1
                break
        return {"modified_count": modified}

    def find(self, query):
        matches = [
            doc for doc in self.docs if all(doc.get(k) == v for k, v in query.items())
        ]
        return FakeCursor(matches)


class FakeDB:
    def __init__(self):
        self.users = FakeCollection()
        self.meals = FakeCollection()


@pytest.fixture
def client(monkeypatch):
    fake_db = FakeDB()

    async def fake_setup_database_hardening(_db):
        return None

    async def fake_check_db_connection():
        return True

    monkeypatch.setattr(main, "db", fake_db)
    monkeypatch.setattr(main, "setup_database_hardening", fake_setup_database_hardening)
    monkeypatch.setattr(main, "check_db_connection", fake_check_db_connection)
    monkeypatch.setattr(
        main,
        "get_calorie_estimation",
        lambda _bytes: {
            "name": "Test Food",
            "calories": 123,
            "confidence": 0.91,
            "model_version": "test-model",
        },
    )

    with TestClient(main.app) as test_client:
        yield test_client
