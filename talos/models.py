"""Data models for Talos Games."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class GameType(str, Enum):
    """Supported game genres produced by the factory."""

    PUZZLE = "puzzle"
    STRATEGY = "strategy"
    ADVENTURE = "adventure"
    TRIVIA = "trivia"
    PLATFORMER = "platformer"


class Difficulty(str, Enum):
    """Game difficulty tiers."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class GameRule(BaseModel):
    """A single rule belonging to a game."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    priority: int = 0


class GameLevel(BaseModel):
    """One level or stage within a game."""

    number: int
    name: str
    description: str
    objectives: list[str] = Field(default_factory=list)
    reward: str = ""


class GameAsset(BaseModel):
    """A named asset (sprite, sound, map, …) belonging to a game."""

    name: str
    asset_type: str  # e.g. "sprite", "sound", "map", "ui"
    description: str


class Game(BaseModel):
    """A fully manufactured game produced by the factory."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    game_type: GameType
    difficulty: Difficulty
    description: str
    tagline: str = ""
    rules: list[GameRule] = Field(default_factory=list)
    levels: list[GameLevel] = Field(default_factory=list)
    assets: list[GameAsset] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def level_count(self) -> int:
        return len(self.levels)

    @property
    def rule_count(self) -> int:
        return len(self.rules)

    def summary(self) -> str:
        return (
            f"[{self.game_type.value.upper()}] {self.title} "
            f"({self.difficulty.value}) – {self.level_count} levels, "
            f"{self.rule_count} rules"
        )


class GameOrder(BaseModel):
    """A manufacturing order submitted to the factory."""

    game_type: GameType
    difficulty: Difficulty = Difficulty.MEDIUM
    level_count: int = Field(default=5, ge=1, le=50)
    custom_title: str | None = None
    theme: str | None = None


class FactoryStatus(BaseModel):
    """Live status of the game factory."""

    version: str
    games_manufactured: int
    supported_types: list[str]
    supported_difficulties: list[str]
