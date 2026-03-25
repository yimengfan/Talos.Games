"""Game Factory – the manufacturing pipeline that assembles games using the
AI engine.

Pipeline stages
---------------
1. **Design**   – choose title, tagline, and description via the AI engine.
2. **Generate** – produce rules, levels, and assets.
3. **Validate** – check that the game meets quality constraints.
4. **Package**  – stamp metadata and return the finished :class:`Game`.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from talos.ai_engine import AIEngine
from talos.models import (
    Difficulty,
    Game,
    GameOrder,
    GameType,
)

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Raised when a game fails the factory's quality-gate checks."""


class GameFactory:
    """Central orchestrator: accepts :class:`GameOrder` objects and returns
    fully manufactured :class:`Game` instances.

    Parameters
    ----------
    ai_seed:
        Optional integer seed forwarded to the :class:`AIEngine`.  When
        provided the output is reproducible across runs, which is useful for
        testing.
    """

    _MINIMUM_LEVELS = 1
    _MAXIMUM_LEVELS = 50
    _MINIMUM_RULES = 1

    def __init__(self, ai_seed: int | None = None) -> None:
        self._engine = AIEngine(seed=ai_seed)
        self._manufactured: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def games_manufactured(self) -> int:
        """Running count of games produced by this factory instance."""
        return self._manufactured

    def manufacture(self, order: GameOrder) -> Game:
        """Execute the full manufacturing pipeline for *order*.

        Parameters
        ----------
        order:
            A :class:`GameOrder` describing what to build.

        Returns
        -------
        Game
            The finished, validated game.

        Raises
        ------
        ValidationError
            If the generated game fails the quality gate.
        """
        start = time.monotonic()
        logger.info(
            "Factory starting: type=%s difficulty=%s levels=%d",
            order.game_type.value,
            order.difficulty.value,
            order.level_count,
        )

        game = self._design(order)
        game = self._generate(game, order)
        self._validate(game)
        game = self._package(game, order)

        elapsed = time.monotonic() - start
        self._manufactured += 1
        logger.info(
            "Factory finished '%s' in %.3fs  (total manufactured: %d)",
            game.title,
            elapsed,
            self._manufactured,
        )
        return game

    def manufacture_batch(self, orders: list[GameOrder]) -> list[Game]:
        """Manufacture multiple games sequentially and return them as a list."""
        return [self.manufacture(order) for order in orders]

    # ------------------------------------------------------------------
    # Pipeline stages (private)
    # ------------------------------------------------------------------

    def _design(self, order: GameOrder) -> Game:
        """Stage 1 – AI-generated narrative identity."""
        title = (
            order.custom_title
            if order.custom_title
            else self._engine.generate_title(order.game_type, order.theme)
        )
        tagline = self._engine.generate_tagline(order.game_type)
        description = self._engine.generate_description(order.game_type, order.theme)

        return Game(
            title=title,
            game_type=order.game_type,
            difficulty=order.difficulty,
            description=description,
            tagline=tagline,
        )

    def _generate(self, game: Game, order: GameOrder) -> Game:
        """Stage 2 – AI-generated rules, levels, and assets."""
        game.rules = self._engine.generate_rules(order.game_type, order.difficulty)
        game.levels = self._engine.generate_levels(
            order.game_type, order.difficulty, order.level_count
        )
        game.assets = self._engine.generate_assets(order.game_type)
        return game

    def _validate(self, game: Game) -> None:
        """Stage 3 – quality-gate checks."""
        if not game.title.strip():
            raise ValidationError("Game title must not be empty.")
        if game.level_count < self._MINIMUM_LEVELS:
            raise ValidationError(
                f"Game must have at least {self._MINIMUM_LEVELS} level(s); "
                f"got {game.level_count}."
            )
        if game.level_count > self._MAXIMUM_LEVELS:
            raise ValidationError(
                f"Game must have at most {self._MAXIMUM_LEVELS} levels; "
                f"got {game.level_count}."
            )
        if game.rule_count < self._MINIMUM_RULES:
            raise ValidationError(
                f"Game must have at least {self._MINIMUM_RULES} rule(s); "
                f"got {game.rule_count}."
            )

    def _package(self, game: Game, order: GameOrder) -> Game:
        """Stage 4 – stamp final metadata."""
        game.metadata = {
            "factory_version": "0.1.0",
            "order": order.model_dump(),
            "asset_count": len(game.assets),
        }
        return game

    # ------------------------------------------------------------------
    # Convenience builders
    # ------------------------------------------------------------------

    @classmethod
    def quick_make(
        cls,
        game_type: GameType,
        difficulty: Difficulty = Difficulty.MEDIUM,
        level_count: int = 5,
        theme: str | None = None,
        custom_title: str | None = None,
        ai_seed: int | None = None,
    ) -> Game:
        """One-liner helper for single-game manufacturing.

        Example
        -------
        >>> game = GameFactory.quick_make(GameType.PUZZLE, Difficulty.EASY)
        """
        factory = cls(ai_seed=ai_seed)
        order = GameOrder(
            game_type=game_type,
            difficulty=difficulty,
            level_count=level_count,
            theme=theme,
            custom_title=custom_title,
        )
        return factory.manufacture(order)

    def catalog(self, types: list[GameType] | None = None) -> list[Game]:
        """Produce one game of each requested type at MEDIUM difficulty.

        Useful for generating a starter catalog of diverse titles.
        """
        targets = types or list(GameType)
        orders = [
            GameOrder(game_type=t, difficulty=Difficulty.MEDIUM, level_count=5)
            for t in targets
        ]
        return self.manufacture_batch(orders)
