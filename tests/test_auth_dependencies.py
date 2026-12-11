from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.services.security import create_access_token
from app.services.auth_dependencies import get_current_user


class FakeQuery:
    def __init__(self, user):
        self.user = user

    def filter(self, condition):
        return self

    def first(self):
        return self.user


class FakeDB:
    def __init__(self, user):
        self.user = user

    def query(self, model):
        return FakeQuery(self.user)


def test_valid_token_returns_active_user():
    user = SimpleNamespace(
        user_id=7,
        is_active=True,
        role="Employee"
    )

    token = create_access_token({"sub": "7"})

    credentials = SimpleNamespace(credentials=token)
    db = FakeDB(user)

    result = get_current_user(credentials, db)

    assert result.user_id == 7
    assert result.is_active is True


def test_invalid_token_is_rejected():
    credentials = SimpleNamespace(
        credentials="invalid.token.value"
    )

    db = FakeDB(None)

    with pytest.raises(HTTPException) as error:
        get_current_user(credentials, db)

    assert error.value.status_code == 401


def test_inactive_user_is_rejected():
    user = SimpleNamespace(
        user_id=7,
        is_active=False,
        role="Employee"
    )

    token = create_access_token({"sub": "7"})

    credentials = SimpleNamespace(credentials=token)
    db = FakeDB(user)

    with pytest.raises(HTTPException) as error:
        get_current_user(credentials, db)

    assert error.value.status_code == 403