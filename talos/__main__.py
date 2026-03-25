"""CLI entry point for the Talos Games factory server and demo mode."""

from __future__ import annotations

import argparse
import json
import sys


def _demo() -> None:
    """Print a demo game to stdout without starting a server."""
    from talos.factory import GameFactory
    from talos.models import Difficulty, GameOrder, GameType

    factory = GameFactory(ai_seed=42)
    order = GameOrder(
        game_type=GameType.ADVENTURE,
        difficulty=Difficulty.MEDIUM,
        level_count=3,
        theme="dragon",
    )
    game = factory.manufacture(order)
    print(json.dumps(game.model_dump(mode="json"), indent=2))


def _serve(host: str, port: int) -> None:
    """Start the Uvicorn development server."""
    try:
        import uvicorn
    except ImportError:
        print("uvicorn is not installed. Run: pip install uvicorn", file=sys.stderr)
        sys.exit(1)
    uvicorn.run("talos.api:app", host=host, port=port, reload=False)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="talos-games",
        description="Talos Games – AI-Powered Game Manufacturing Factory",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("demo", help="Print a sample manufactured game to stdout.")

    serve_parser = sub.add_parser("serve", help="Start the REST API server.")
    serve_parser.add_argument("--host", default="0.0.0.0", help="Bind host")
    serve_parser.add_argument("--port", type=int, default=8000, help="Bind port")

    args = parser.parse_args()

    if args.command == "demo":
        _demo()
    elif args.command == "serve":
        _serve(args.host, args.port)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
