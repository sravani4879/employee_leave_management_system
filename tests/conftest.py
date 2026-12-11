import pytest
from types import SimpleNamespace
from fastapi.testclient import TestClient

from app.main import app
from database import get_db
from app.services.security import hash_password


class FakeQuery:
    def __init__(self, user):
        self.user = user

    def filter(self, condition):
        return self

    def join(self, *args, **kwargs):
        return self

    def order_by(self, *args):
        return self

    def first(self):
        return self.user

    def all(self):
        return []


class FakeDB:
    def __init__(self, user):
        self.user = user

    def query(self, model):
        return FakeQuery(self.user)


@pytest.fixture
def fake_user():
    return SimpleNamespace(
        user_id=7,
        employee_id=103,
        password_hash=hash_password("TestPassword123"),
        role="Employee",
        is_active=True
    )


@pytest.fixture
def fake_hr_user():
    return SimpleNamespace(
        user_id=9,
        employee_id=6,
        password_hash=hash_password("TestHRPassword123"),
        role="HR",
        is_active=True
    )


@pytest.fixture
def fake_manager_user():
    return SimpleNamespace(
        user_id=5,
        employee_id=1,
        password_hash=hash_password("TestManagerPassword123"),
        role="Manager",
        is_active=True
    )


@pytest.fixture
def client(fake_user):
    def override_get_db():
        yield FakeDB(fake_user)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def hr_client(fake_hr_user):
    def override_get_db():
        yield FakeDB(fake_hr_user)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def manager_client(fake_manager_user):
    def override_get_db():
        yield FakeDB(fake_manager_user)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()