"""FastAPI REST API for the Talos Games factory."""

from __future__ import annotations

from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from talos.factory import GameFactory, ValidationError
from talos.models import (
    Difficulty,
    FactoryStatus,
    Game,
    GameOrder,
    GameType,
)

# A single shared factory instance for the lifetime of the server.
_factory = GameFactory()

app = FastAPI(
    title="Talos Games – AI-Powered Game Manufacturing Factory",
    description=(
        "Submit manufacturing orders to produce AI-generated games. "
        "Each game includes a title, tagline, description, rules, levels, and assets."
    ),
    version="0.1.0",
)


@app.get("/", response_model=FactoryStatus, summary="Factory status")
def factory_status() -> FactoryStatus:
    """Return the current status of the Talos Games factory."""
    return FactoryStatus(
        version="0.1.0",
        games_manufactured=_factory.games_manufactured,
        supported_types=[t.value for t in GameType],
        supported_difficulties=[d.value for d in Difficulty],
    )


@app.post(
    "/manufacture",
    response_model=Game,
    status_code=201,
    summary="Manufacture a game",
)
def manufacture_game(
    order: Annotated[GameOrder, Body(description="Manufacturing order")],
) -> Game:
    """Submit an order to the AI factory and receive a fully manufactured game."""
    try:
        return _factory.manufacture(order)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post(
    "/manufacture/batch",
    response_model=list[Game],
    status_code=201,
    summary="Manufacture multiple games",
)
def manufacture_batch(
    orders: Annotated[list[GameOrder], Body(description="List of manufacturing orders")],
) -> list[Game]:
    """Submit multiple orders in one call and receive a list of games."""
    if not orders:
        raise HTTPException(status_code=400, detail="Order list must not be empty.")
    try:
        return _factory.manufacture_batch(orders)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get(
    "/catalog",
    response_model=list[Game],
    summary="Generate a full catalog",
)
def generate_catalog() -> list[Game]:
    """Manufacture one game per supported type and return the complete catalog."""
    return _factory.catalog()


@app.get(
    "/game-types",
    summary="List supported game types",
)
def list_game_types() -> dict[str, list[str]]:
    return {"game_types": [t.value for t in GameType]}


@app.get(
    "/difficulties",
    summary="List supported difficulties",
)
def list_difficulties() -> dict[str, list[str]]:
    return {"difficulties": [d.value for d in Difficulty]}
