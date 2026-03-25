"""AI Engine – generates game content using rule-based heuristics and
   templated language models so the factory works without external API keys."""

from __future__ import annotations

import random
from typing import Any

from talos.models import (
    Difficulty,
    GameAsset,
    GameLevel,
    GameRule,
    GameType,
)

# ---------------------------------------------------------------------------
# Seed vocabulary banks
# ---------------------------------------------------------------------------

_TITLE_PREFIXES: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "Enigma", "Cipher", "Labyrinth", "Mosaic", "Crystal",
        "Fractal", "Prism", "Nexus",
    ],
    GameType.STRATEGY: [
        "Empire", "Command", "Siege", "Dominion", "Vanguard",
        "Bastion", "Conquest", "Alliance",
    ],
    GameType.ADVENTURE: [
        "Lost", "Eternal", "Shadow", "Ancient", "Mystic",
        "Forgotten", "Wandering", "Crimson",
    ],
    GameType.TRIVIA: [
        "Trivia", "Quiz", "Knowledge", "Mind", "Brain",
        "Wisdom", "Scholar", "Champion",
    ],
    GameType.PLATFORMER: [
        "Super", "Hyper", "Turbo", "Pixel", "Neon",
        "Retro", "Swift", "Quantum",
    ],
}

_TITLE_SUFFIXES: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "Chronicles", "Realm", "Odyssey", "Quest", "Codex",
        "Dimensions", "Vortex", "Paradox",
    ],
    GameType.STRATEGY: [
        "Wars", "Age", "Front", "Citadel", "Chronicles",
        "Epoch", "Throne", "Dominion",
    ],
    GameType.ADVENTURE: [
        "Kingdom", "Prophecy", "Legends", "Abyss", "Horizon",
        "Saga", "Frontier", "Eclipse",
    ],
    GameType.TRIVIA: [
        "Showdown", "Challenge", "Masters", "Blitz", "Arena",
        "Battle", "Bonanza", "Fiesta",
    ],
    GameType.PLATFORMER: [
        "Runner", "Jump", "Blitz", "Rush", "Dash",
        "Sprint", "Surge", "Bounce",
    ],
}

_TAGLINES: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "Every piece has its place.",
        "Think deeper. Go further.",
        "Unravel the mystery, one move at a time.",
    ],
    GameType.STRATEGY: [
        "Build your empire. Crush your rivals.",
        "Victory belongs to the bold.",
        "Outwit. Outmaneuver. Outlast.",
    ],
    GameType.ADVENTURE: [
        "The journey is the reward.",
        "Legends are forged in forgotten lands.",
        "Dare to step into the unknown.",
    ],
    GameType.TRIVIA: [
        "Knowledge is your ultimate weapon.",
        "How much do you really know?",
        "Test your limits. Expand your mind.",
    ],
    GameType.PLATFORMER: [
        "Run, jump, and never look back.",
        "Reflexes win. Hesitation loses.",
        "The next platform is always within reach.",
    ],
}

_DESCRIPTIONS: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "A mind-bending puzzle experience that challenges spatial reasoning and "
        "logical deduction across increasingly complex levels.",
        "Rotate, combine, and arrange fragments to reconstruct a shattered world "
        "full of hidden secrets and surprises.",
    ],
    GameType.STRATEGY: [
        "Command armies, manage resources, and forge alliances in an epic "
        "real-time strategy battle for supremacy.",
        "Build, expand, and defend your civilization against relentless enemies "
        "across procedurally generated maps.",
    ],
    GameType.ADVENTURE: [
        "Embark on an epic journey through a richly detailed world filled with "
        "ancient ruins, mythical creatures, and moral choices.",
        "Explore dynamic open worlds, uncover lost histories, and forge bonds with "
        "unforgettable companions.",
    ],
    GameType.TRIVIA: [
        "A fast-paced trivia showdown covering topics from history and science to "
        "pop culture and sports.",
        "Test your knowledge against AI opponents that adapt to your skill level, "
        "keeping every match unpredictable.",
    ],
    GameType.PLATFORMER: [
        "A high-octane side-scrolling platformer with tight controls, hidden "
        "collectibles, and pulse-pounding boss battles.",
        "Dash through procedurally generated levels, master pixel-perfect jumps, "
        "and uncover secret paths to glory.",
    ],
}

_RULES: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "Move pieces only to adjacent empty cells.",
        "Matching three or more identical pieces clears them from the board.",
        "Completing a pattern before time runs out advances the level.",
        "Special pieces trigger chain reactions when activated.",
        "Each level introduces at least one new piece type or mechanic.",
    ],
    GameType.STRATEGY: [
        "Gather resources every turn to fund unit production.",
        "Units can attack enemies within their movement range.",
        "Capturing the opponent's headquarters wins the match.",
        "Technology upgrades permanently improve unit statistics.",
        "Terrain affects movement cost and defensive bonuses.",
        "Allied factions provide passive resource bonuses per turn.",
    ],
    GameType.ADVENTURE: [
        "Interact with NPCs to receive quests and hints.",
        "Defeating enemies grants experience points used for leveling up.",
        "Inventory is limited; choose carried items wisely.",
        "Hidden chests contain rare items and lore fragments.",
        "Boss enemies require specific strategies or item combinations.",
    ],
    GameType.TRIVIA: [
        "Answer correctly within the time limit to score points.",
        "Consecutive correct answers award a streak multiplier.",
        "Using a hint deducts 20% of the round's potential score.",
        "Each match consists of three rounds with increasing difficulty.",
        "The player with the highest cumulative score wins.",
    ],
    GameType.PLATFORMER: [
        "Reach the goal flag at the end of each level.",
        "Collect coins to unlock bonus levels and cosmetics.",
        "Falling into hazards costs one life.",
        "Power-ups grant temporary abilities such as flight or invincibility.",
        "Hidden exits unlock secret world maps.",
        "Enemy contact causes damage unless the enemy is jumped on.",
    ],
}

_LEVEL_NAMES: dict[GameType, list[str]] = {
    GameType.PUZZLE: [
        "The First Fracture", "Tangled Paths", "Mirror Maze",
        "The Broken Clock", "Convergence", "Infinite Loop",
        "The Final Cipher", "Shattered Glass", "Echo Chamber", "Zero Hour",
    ],
    GameType.STRATEGY: [
        "Opening Gambit", "Border Skirmish", "Supply Lines",
        "Siege Warfare", "The Great Offensive", "Behind Enemy Lines",
        "Last Stand", "Total Domination", "Scorched Earth", "Endgame",
    ],
    GameType.ADVENTURE: [
        "Awakening", "The Old Road", "Whispers in the Dark",
        "Across the Divide", "The Forgotten Temple", "Storm Approaching",
        "Heart of the Mountain", "Trial by Fire", "The Final Door", "Homecoming",
    ],
    GameType.TRIVIA: [
        "Warm-Up Round", "General Knowledge", "Science & Nature",
        "History & Geography", "Arts & Culture", "Sports & Games",
        "Lightning Round", "Expert League", "Grand Final", "Champion's Circle",
    ],
    GameType.PLATFORMER: [
        "Grassy Hills", "Mossy Cavern", "Stormy Cliffs",
        "Frozen Tundra", "Lava Fields", "Neon City",
        "Cloud Kingdom", "Haunted Factory", "Crystal Caves", "Final Frontier",
    ],
}

_ASSETS: dict[GameType, list[tuple[str, str, str]]] = {
    # (name, type, description)
    GameType.PUZZLE: [
        ("piece_set_alpha", "sprite", "Core tile set with 16 geometric shapes."),
        ("board_background", "sprite", "Animated star-field board background."),
        ("match_sound", "sound", "Satisfying chime when pieces connect."),
        ("level_complete_fanfare", "sound", "Triumphant jingle for level clears."),
        ("ui_panel", "ui", "HUD panel showing score, moves, and timer."),
    ],
    GameType.STRATEGY: [
        ("infantry_sprite", "sprite", "Foot-soldier unit sprite sheet."),
        ("terrain_tileset", "map", "256-tile terrain atlas including forests and water."),
        ("battle_theme", "sound", "Orchestral battle music loop (120 BPM)."),
        ("resource_icons", "ui", "Icon set for gold, wood, stone, and food."),
        ("minimap_overlay", "ui", "Real-time minimap rendered in the HUD corner."),
    ],
    GameType.ADVENTURE: [
        ("hero_sprite", "sprite", "16-direction hero character animation set."),
        ("world_map", "map", "Hand-painted overworld map with 12 regions."),
        ("ambient_forest", "sound", "Layered forest ambiance with bird calls."),
        ("dialogue_box", "ui", "Stylized dialogue panel with portrait frame."),
        ("item_iconset", "ui", "256-icon set covering weapons, armor, and consumables."),
    ],
    GameType.TRIVIA: [
        ("question_card", "ui", "Animated question card with category badge."),
        ("countdown_timer", "ui", "Circular countdown indicator with color shifts."),
        ("correct_sting", "sound", "Short bright sting for correct answers."),
        ("wrong_buzz", "sound", "Low buzzer for incorrect answers."),
        ("podium_graphic", "sprite", "Three-tier podium illustration for end screen."),
    ],
    GameType.PLATFORMER: [
        ("player_sprite", "sprite", "12-frame run cycle, jump, and idle animations."),
        ("tileset_grassland", "map", "Modular grass-and-earth tile palette."),
        ("jump_sfx", "sound", "Springy boing sound for player jumps."),
        ("coin_pickup", "sound", "Classic coin-collect chime."),
        ("hud_overlay", "ui", "Lives counter, score display, and power-up bar."),
    ],
}


def _difficulty_scale(difficulty: Difficulty) -> dict[str, Any]:
    """Return numeric scaling factors for the given difficulty."""
    return {
        Difficulty.EASY: {
            "rule_count": 3,
            "objective_count": 2,
            "reward_multiplier": 1,
        },
        Difficulty.MEDIUM: {
            "rule_count": 4,
            "objective_count": 3,
            "reward_multiplier": 2,
        },
        Difficulty.HARD: {
            "rule_count": 5,
            "objective_count": 4,
            "reward_multiplier": 3,
        },
    }[difficulty]


class AIEngine:
    """Rule-based AI engine that generates coherent game content.

    All generation is deterministic when *seed* is provided, making
    tests reproducible while still producing varied content in production.
    """

    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)

    # ------------------------------------------------------------------
    # Public generation API
    # ------------------------------------------------------------------

    def generate_title(self, game_type: GameType, theme: str | None = None) -> str:
        prefix = self._rng.choice(_TITLE_PREFIXES[game_type])
        suffix = self._rng.choice(_TITLE_SUFFIXES[game_type])
        if theme:
            return f"{prefix} {theme.title()} {suffix}"
        return f"{prefix} {suffix}"

    def generate_tagline(self, game_type: GameType) -> str:
        return self._rng.choice(_TAGLINES[game_type])

    def generate_description(self, game_type: GameType, theme: str | None = None) -> str:
        base = self._rng.choice(_DESCRIPTIONS[game_type])
        if theme:
            return f"{base} The {theme} theme permeates every corner of the experience."
        return base

    def generate_rules(
        self, game_type: GameType, difficulty: Difficulty
    ) -> list[GameRule]:
        scale = _difficulty_scale(difficulty)
        pool = _RULES[game_type]
        chosen = self._rng.sample(pool, min(scale["rule_count"], len(pool)))
        return [
            GameRule(description=desc, priority=idx)
            for idx, desc in enumerate(chosen)
        ]

    def generate_levels(
        self,
        game_type: GameType,
        difficulty: Difficulty,
        count: int,
    ) -> list[GameLevel]:
        scale = _difficulty_scale(difficulty)
        name_pool = _LEVEL_NAMES[game_type]
        names = [name_pool[i % len(name_pool)] for i in range(count)]
        levels: list[GameLevel] = []
        for i, name in enumerate(names, start=1):
            objectives = self._generate_objectives(
                game_type, i, scale["objective_count"]
            )
            reward = self._generate_reward(game_type, i, scale["reward_multiplier"])
            levels.append(
                GameLevel(
                    number=i,
                    name=name,
                    description=self._generate_level_description(
                        game_type, i, difficulty
                    ),
                    objectives=objectives,
                    reward=reward,
                )
            )
        return levels

    def generate_assets(self, game_type: GameType) -> list[GameAsset]:
        raw = _ASSETS[game_type]
        return [
            GameAsset(name=name, asset_type=atype, description=desc)
            for name, atype, desc in raw
        ]

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _generate_objectives(
        self, game_type: GameType, level_num: int, count: int
    ) -> list[str]:
        templates: dict[GameType, list[str]] = {
            GameType.PUZZLE: [
                f"Clear {level_num * 10} tiles from the board.",
                f"Complete the pattern within {max(30, 90 - level_num * 5)} seconds.",
                f"Use fewer than {max(5, 20 - level_num)} moves.",
                "Achieve a combo of 4 or more pieces.",
            ],
            GameType.STRATEGY: [
                f"Capture {level_num} enemy outposts.",
                f"Produce {level_num * 5} resource units in a single turn.",
                "Defeat the enemy commander.",
                f"Survive for {level_num * 2} turns without losing a unit.",
            ],
            GameType.ADVENTURE: [
                "Reach the level exit.",
                f"Collect {level_num * 3} scattered artifacts.",
                "Defeat the area boss.",
                "Speak to all NPCs in the region.",
            ],
            GameType.TRIVIA: [
                f"Answer {level_num + 4} questions correctly.",
                f"Score at least {level_num * 100} points.",
                "Complete the round without using a hint.",
                "Achieve a streak of 3 correct answers.",
            ],
            GameType.PLATFORMER: [
                "Reach the goal flag.",
                f"Collect {level_num * 5} coins.",
                f"Defeat {level_num * 2} enemies.",
                "Find the hidden star.",
            ],
        }
        pool = templates[game_type]
        return pool[:min(count, len(pool))]

    def _generate_reward(
        self, game_type: GameType, level_num: int, multiplier: int
    ) -> str:
        base_xp = level_num * 50 * multiplier
        bonuses: dict[GameType, str] = {
            GameType.PUZZLE: f"{base_xp} XP + Rare Piece Unlock",
            GameType.STRATEGY: f"{base_xp} XP + Elite Unit Blueprint",
            GameType.ADVENTURE: f"{base_xp} XP + Legendary Equipment",
            GameType.TRIVIA: f"{base_xp} XP + Knowledge Badge",
            GameType.PLATFORMER: f"{base_xp} XP + Secret Costume",
        }
        return bonuses[game_type]

    def _generate_level_description(
        self, game_type: GameType, level_num: int, difficulty: Difficulty
    ) -> str:
        tone = {
            Difficulty.EASY: "accessible and welcoming",
            Difficulty.MEDIUM: "challenging but fair",
            Difficulty.HARD: "relentlessly demanding",
        }[difficulty]
        intros: dict[GameType, str] = {
            GameType.PUZZLE: f"Level {level_num} presents a new spatial arrangement",
            GameType.STRATEGY: f"Level {level_num} places you in a fresh tactical scenario",
            GameType.ADVENTURE: f"Level {level_num} opens a new chapter of the journey",
            GameType.TRIVIA: f"Round {level_num} covers a fresh knowledge domain",
            GameType.PLATFORMER: f"Stage {level_num} introduces new terrain and hazards",
        }
        return f"{intros[game_type]}, {tone} for players at this progression stage."
