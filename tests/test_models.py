"""Tests for core data models."""

import pytest
from pydantic import ValidationError as PydanticValidationError

from talos.models import (
    Difficulty,
    Game,
    GameAsset,
    GameLevel,
    GameOrder,
    GameRule,
    GameType,
)


class TestGameRule:
    def test_auto_id_assigned(self):
        rule = GameRule(description="Move pieces only to adjacent cells.", priority=0)
        assert rule.id
        assert len(rule.id) == 36  # UUID format

    def test_two_rules_have_different_ids(self):
        r1 = GameRule(description="Rule A")
        r2 = GameRule(description="Rule B")
        assert r1.id != r2.id


class TestGameLevel:
    def test_basic_construction(self):
        level = GameLevel(number=1, name="Start", description="First level.")
        assert level.number == 1
        assert level.objectives == []
        assert level.reward == ""

    def test_objectives_stored(self):
        level = GameLevel(
            number=2,
            name="Hard Level",
            description="Tricky.",
            objectives=["Survive 5 minutes", "Collect 10 coins"],
        )
        assert len(level.objectives) == 2


class TestGameAsset:
    def test_construction(self):
        asset = GameAsset(name="hero_sprite", asset_type="sprite", description="Player sprite.")
        assert asset.name == "hero_sprite"


class TestGame:
    def test_auto_id_and_timestamp(self):
        game = Game(
            title="Test Game",
            game_type=GameType.PUZZLE,
            difficulty=Difficulty.EASY,
            description="A test.",
        )
        assert game.id
        assert game.created_at is not None

    def test_level_count_and_rule_count(self):
        game = Game(
            title="Full Game",
            game_type=GameType.STRATEGY,
            difficulty=Difficulty.MEDIUM,
            description="Strategy game.",
            rules=[GameRule(description="Rule 1"), GameRule(description="Rule 2")],
            levels=[
                GameLevel(number=1, name="L1", description="First."),
                GameLevel(number=2, name="L2", description="Second."),
            ],
        )
        assert game.rule_count == 2
        assert game.level_count == 2

    def test_summary_contains_key_info(self):
        game = Game(
            title="Summary Game",
            game_type=GameType.TRIVIA,
            difficulty=Difficulty.HARD,
            description="Trivia game.",
        )
        summary = game.summary()
        assert "TRIVIA" in summary
        assert "Summary Game" in summary
        assert "hard" in summary


class TestGameOrder:
    def test_defaults(self):
        order = GameOrder(game_type=GameType.ADVENTURE)
        assert order.difficulty == Difficulty.MEDIUM
        assert order.level_count == 5
        assert order.custom_title is None

    def test_level_count_bounds(self):
        with pytest.raises(PydanticValidationError):
            GameOrder(game_type=GameType.PUZZLE, level_count=0)
        with pytest.raises(PydanticValidationError):
            GameOrder(game_type=GameType.PUZZLE, level_count=51)

    def test_custom_title(self):
        order = GameOrder(game_type=GameType.PLATFORMER, custom_title="My Custom Game")
        assert order.custom_title == "My Custom Game"
