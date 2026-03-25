"""Tests for the AI engine."""

import pytest

from talos.ai_engine import AIEngine
from talos.models import Difficulty, GameType


@pytest.fixture()
def engine() -> AIEngine:
    return AIEngine(seed=0)


class TestGenerateTitle:
    def test_returns_string(self, engine):
        title = engine.generate_title(GameType.PUZZLE)
        assert isinstance(title, str)
        assert len(title) > 0

    def test_includes_theme_when_provided(self, engine):
        title = engine.generate_title(GameType.ADVENTURE, theme="dragon")
        assert "Dragon" in title

    @pytest.mark.parametrize("gtype", list(GameType))
    def test_all_types_produce_titles(self, gtype):
        eng = AIEngine(seed=1)
        title = eng.generate_title(gtype)
        assert title


class TestGenerateTagline:
    @pytest.mark.parametrize("gtype", list(GameType))
    def test_returns_non_empty_string(self, gtype):
        eng = AIEngine(seed=2)
        tagline = eng.generate_tagline(gtype)
        assert isinstance(tagline, str)
        assert len(tagline) > 5


class TestGenerateDescription:
    def test_without_theme(self, engine):
        desc = engine.generate_description(GameType.STRATEGY)
        assert isinstance(desc, str)
        assert len(desc) > 10

    def test_with_theme_appended(self, engine):
        desc = engine.generate_description(GameType.TRIVIA, theme="space")
        assert "space" in desc.lower()


class TestGenerateRules:
    @pytest.mark.parametrize(
        "difficulty,expected_count",
        [
            (Difficulty.EASY, 3),
            (Difficulty.MEDIUM, 4),
            (Difficulty.HARD, 5),
        ],
    )
    def test_rule_count_matches_difficulty(self, difficulty, expected_count):
        eng = AIEngine(seed=3)
        rules = eng.generate_rules(GameType.PUZZLE, difficulty)
        assert len(rules) == expected_count

    def test_rules_have_descriptions(self, engine):
        rules = engine.generate_rules(GameType.ADVENTURE, Difficulty.MEDIUM)
        for rule in rules:
            assert rule.description

    def test_rules_have_unique_priorities(self, engine):
        rules = engine.generate_rules(GameType.STRATEGY, Difficulty.HARD)
        priorities = [r.priority for r in rules]
        assert len(priorities) == len(set(priorities))


class TestGenerateLevels:
    def test_correct_count(self, engine):
        levels = engine.generate_levels(GameType.PLATFORMER, Difficulty.MEDIUM, 7)
        assert len(levels) == 7

    def test_level_numbers_sequential(self, engine):
        levels = engine.generate_levels(GameType.TRIVIA, Difficulty.EASY, 4)
        for i, lvl in enumerate(levels, start=1):
            assert lvl.number == i

    def test_levels_have_objectives(self, engine):
        levels = engine.generate_levels(GameType.ADVENTURE, Difficulty.HARD, 3)
        for lvl in levels:
            assert len(lvl.objectives) >= 1

    def test_levels_have_rewards(self, engine):
        levels = engine.generate_levels(GameType.PUZZLE, Difficulty.MEDIUM, 3)
        for lvl in levels:
            assert lvl.reward


class TestGenerateAssets:
    @pytest.mark.parametrize("gtype", list(GameType))
    def test_returns_non_empty_list(self, gtype):
        eng = AIEngine(seed=4)
        assets = eng.generate_assets(gtype)
        assert len(assets) > 0

    def test_assets_have_required_fields(self, engine):
        assets = engine.generate_assets(GameType.STRATEGY)
        for asset in assets:
            assert asset.name
            assert asset.asset_type
            assert asset.description


class TestDeterminism:
    def test_same_seed_produces_same_title(self):
        t1 = AIEngine(seed=99).generate_title(GameType.PUZZLE)
        t2 = AIEngine(seed=99).generate_title(GameType.PUZZLE)
        assert t1 == t2

    def test_different_seeds_may_differ(self):
        titles = {AIEngine(seed=i).generate_title(GameType.PUZZLE) for i in range(10)}
        # With 10 seeds there should be more than one unique title
        assert len(titles) > 1
