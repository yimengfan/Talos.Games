"""Tests for the game factory pipeline."""

import pytest

from talos.factory import GameFactory, ValidationError
from talos.models import Difficulty, Game, GameOrder, GameType


@pytest.fixture()
def factory() -> GameFactory:
    return GameFactory(ai_seed=7)


class TestManufacture:
    def test_returns_game(self, factory):
        order = GameOrder(game_type=GameType.PUZZLE, level_count=3)
        game = factory.manufacture(order)
        assert isinstance(game, Game)

    def test_game_type_matches_order(self, factory):
        order = GameOrder(game_type=GameType.STRATEGY)
        game = factory.manufacture(order)
        assert game.game_type == GameType.STRATEGY

    def test_difficulty_matches_order(self, factory):
        order = GameOrder(game_type=GameType.TRIVIA, difficulty=Difficulty.HARD)
        game = factory.manufacture(order)
        assert game.difficulty == Difficulty.HARD

    def test_level_count_matches_order(self, factory):
        order = GameOrder(game_type=GameType.ADVENTURE, level_count=8)
        game = factory.manufacture(order)
        assert game.level_count == 8

    def test_custom_title_preserved(self, factory):
        order = GameOrder(game_type=GameType.PLATFORMER, custom_title="My Epic Game")
        game = factory.manufacture(order)
        assert game.title == "My Epic Game"

    def test_game_has_rules(self, factory):
        order = GameOrder(game_type=GameType.PUZZLE)
        game = factory.manufacture(order)
        assert game.rule_count >= 1

    def test_game_has_assets(self, factory):
        order = GameOrder(game_type=GameType.ADVENTURE)
        game = factory.manufacture(order)
        assert len(game.assets) > 0

    def test_game_has_metadata(self, factory):
        order = GameOrder(game_type=GameType.TRIVIA)
        game = factory.manufacture(order)
        assert "factory_version" in game.metadata

    def test_theme_included_in_title(self, factory):
        order = GameOrder(
            game_type=GameType.ADVENTURE,
            theme="ocean",
            level_count=2,
        )
        game = factory.manufacture(order)
        assert "Ocean" in game.title

    def test_counter_increments(self, factory):
        assert factory.games_manufactured == 0
        factory.manufacture(GameOrder(game_type=GameType.PUZZLE))
        assert factory.games_manufactured == 1
        factory.manufacture(GameOrder(game_type=GameType.TRIVIA))
        assert factory.games_manufactured == 2


class TestManufactureBatch:
    def test_returns_list_of_games(self, factory):
        orders = [
            GameOrder(game_type=GameType.PUZZLE),
            GameOrder(game_type=GameType.STRATEGY),
        ]
        games = factory.manufacture_batch(orders)
        assert len(games) == 2
        assert all(isinstance(g, Game) for g in games)

    def test_types_preserved(self, factory):
        types = [GameType.ADVENTURE, GameType.TRIVIA, GameType.PLATFORMER]
        orders = [GameOrder(game_type=t) for t in types]
        games = factory.manufacture_batch(orders)
        result_types = [g.game_type for g in games]
        assert result_types == types


class TestCatalog:
    def test_returns_one_per_type(self, factory):
        games = factory.catalog()
        assert len(games) == len(GameType)

    def test_all_types_covered(self, factory):
        games = factory.catalog()
        produced_types = {g.game_type for g in games}
        assert produced_types == set(GameType)

    def test_subset_catalog(self, factory):
        subset = [GameType.PUZZLE, GameType.TRIVIA]
        games = factory.catalog(types=subset)
        assert len(games) == 2
        assert {g.game_type for g in games} == set(subset)


class TestQuickMake:
    def test_quick_make_produces_game(self):
        game = GameFactory.quick_make(GameType.PLATFORMER, ai_seed=10)
        assert isinstance(game, Game)
        assert game.game_type == GameType.PLATFORMER

    def test_quick_make_custom_title(self):
        game = GameFactory.quick_make(
            GameType.STRATEGY,
            custom_title="Battle Kings",
            ai_seed=11,
        )
        assert game.title == "Battle Kings"


class TestAllGameTypes:
    @pytest.mark.parametrize("gtype", list(GameType))
    def test_manufacture_all_types(self, gtype):
        factory = GameFactory(ai_seed=42)
        order = GameOrder(game_type=gtype, level_count=2)
        game = factory.manufacture(order)
        assert game.game_type == gtype
        assert game.level_count == 2


class TestAllDifficulties:
    @pytest.mark.parametrize("diff", list(Difficulty))
    def test_manufacture_all_difficulties(self, diff):
        factory = GameFactory(ai_seed=42)
        order = GameOrder(game_type=GameType.PUZZLE, difficulty=diff)
        game = factory.manufacture(order)
        assert game.difficulty == diff
