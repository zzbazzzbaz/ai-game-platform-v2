"""游戏创建：沙盒模式必填，并按选择持久化。"""

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api.dependencies import get_cos, get_pg_admin
from app.core.config import Settings
from app.core.security import create_access_token
from app.main import create_app
from app.models.game import Game
from app.models.user import User
from tests.fakes import FakeCos, FakePgAdmin

GAMES_PATH = "/api/v1/games"


@pytest.fixture
def api_client(settings: Settings) -> Iterator[TestClient]:
    application = create_app(settings)
    application.dependency_overrides[get_cos] = FakeCos
    application.dependency_overrides[get_pg_admin] = FakePgAdmin
    with TestClient(application) as client:
        yield client


@pytest.fixture
def auth_headers(user: User) -> dict[str, str]:
    token, _ = create_access_token(str(user.user_id))
    return {"Authorization": f"Bearer {token}"}


def test_create_game_persists_sandbox_mode(
    api_client: TestClient,
    auth_headers: dict[str, str],
    session: Session,
    user: User,
) -> None:
    response = api_client.post(
        GAMES_PATH,
        json={"name": "轻量游戏", "sandbox_mode": "lite"},
        headers=auth_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["sandbox_mode"] == "lite"
    game = session.get(Game, uuid.UUID(data["game_id"]))
    assert game is not None
    assert game.owner_id == user.user_id
    assert game.sandbox_mode == "lite"


def test_create_game_rejects_unknown_sandbox_mode(
    api_client: TestClient, auth_headers: dict[str, str]
) -> None:
    response = api_client.post(
        GAMES_PATH,
        json={"name": "未知模式", "sandbox_mode": "vnc"},
        headers=auth_headers,
    )

    assert response.status_code == 422
