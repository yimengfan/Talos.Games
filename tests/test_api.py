"""Tests for the REST API endpoints."""

import pytest
from fastapi.testclient import TestClient

from talos.api import app
from talos.models import Difficulty, GameType


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


class TestFactoryStatus:
    def test_status_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_status_fields(self, client):
        data = client.get("/").json()
        assert "version" in data
        assert "games_manufactured" in data
        assert "supported_types" in data
        assert "supported_difficulties" in data

    def test_supported_types_complete(self, client):
        data = client.get("/").json()
        expected = {t.value for t in GameType}
        assert set(data["supported_types"]) == expected

    def test_supported_difficulties_complete(self, client):
        data = client.get("/").json()
        expected = {d.value for d in Difficulty}
        assert set(data["supported_difficulties"]) == expected


class TestManufactureEndpoint:
    def test_manufacture_returns_201(self, client):
        payload = {"game_type": "puzzle", "difficulty": "easy", "level_count": 2}
        response = client.post("/manufacture", json=payload)
        assert response.status_code == 201

    def test_manufacture_returns_game_fields(self, client):
        payload = {"game_type": "strategy", "level_count": 3}
        data = client.post("/manufacture", json=payload).json()
        assert "id" in data
        assert "title" in data
        assert "rules" in data
        assert "levels" in data
        assert "assets" in data

    def test_manufacture_level_count_matches(self, client):
        payload = {"game_type": "adventure", "level_count": 4}
        data = client.post("/manufacture", json=payload).json()
        assert len(data["levels"]) == 4

    def test_manufacture_custom_title(self, client):
        payload = {
            "game_type": "trivia",
            "custom_title": "Super Quiz",
            "level_count": 2,
        }
        data = client.post("/manufacture", json=payload).json()
        assert data["title"] == "Super Quiz"

    def test_manufacture_invalid_type_422(self, client):
        payload = {"game_type": "nonexistent"}
        response = client.post("/manufacture", json=payload)
        assert response.status_code == 422

    @pytest.mark.parametrize("gtype", [t.value for t in GameType])
    def test_manufacture_all_types(self, client, gtype):
        payload = {"game_type": gtype, "level_count": 1}
        response = client.post("/manufacture", json=payload)
        assert response.status_code == 201


class TestManufactureBatchEndpoint:
    def test_batch_201(self, client):
        payload = [
            {"game_type": "puzzle", "level_count": 1},
            {"game_type": "trivia", "level_count": 1},
        ]
        response = client.post("/manufacture/batch", json=payload)
        assert response.status_code == 201

    def test_batch_count_matches(self, client):
        payload = [{"game_type": t.value, "level_count": 1} for t in GameType]
        data = client.post("/manufacture/batch", json=payload).json()
        assert len(data) == len(GameType)

    def test_empty_batch_400(self, client):
        response = client.post("/manufacture/batch", json=[])
        assert response.status_code == 400


class TestCatalogEndpoint:
    def test_catalog_200(self, client):
        response = client.get("/catalog")
        assert response.status_code == 200

    def test_catalog_has_all_types(self, client):
        data = client.get("/catalog").json()
        produced_types = {g["game_type"] for g in data}
        expected = {t.value for t in GameType}
        assert produced_types == expected


class TestGameTypesEndpoint:
    def test_200(self, client):
        assert client.get("/game-types").status_code == 200

    def test_all_types_present(self, client):
        data = client.get("/game-types").json()
        assert set(data["game_types"]) == {t.value for t in GameType}


class TestDifficultiesEndpoint:
    def test_200(self, client):
        assert client.get("/difficulties").status_code == 200

    def test_all_difficulties_present(self, client):
        data = client.get("/difficulties").json()
        assert set(data["difficulties"]) == {d.value for d in Difficulty}
