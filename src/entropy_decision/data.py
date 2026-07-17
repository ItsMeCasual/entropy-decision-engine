"""JSON loading and validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schema import Candidate, GameSchema


def load_json(path: str | Path) -> Any:
    """Load UTF-8 JSON from disk."""
    source = Path(path)
    try:
        with source.open(encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise ValueError(f"File not found: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {source}: {exc}") from exc


def load_schema(path: str | Path) -> GameSchema:
    """Load a game schema from JSON."""
    raw = load_json(path)
    if not isinstance(raw, dict):
        raise ValueError("Schema JSON must contain an object")
    return GameSchema.from_dict(raw)


def load_candidates(path: str | Path, schema: GameSchema) -> list[Candidate]:
    """Load candidates, validate fields, and enforce unique identities."""
    raw = load_json(path)
    if not isinstance(raw, list) or not raw:
        raise ValueError("Candidate JSON must contain a non-empty list")

    candidates: list[Candidate] = []
    identities: set[str] = set()
    for index, candidate in enumerate(raw):
        if not isinstance(candidate, dict):
            raise ValueError(f"Candidate at index {index} must be an object")
        schema.validate_candidate(candidate)
        identity = schema.candidate_id(candidate)
        if identity in identities:
            raise ValueError(f"Duplicate candidate identity: {identity}")
        identities.add(identity)
        candidates.append(candidate)
    return candidates


def find_candidate(
    candidates: list[Candidate], schema: GameSchema, identity: str
) -> Candidate:
    """Find one candidate by case-insensitive identity."""
    wanted = identity.casefold()
    matches = [
        candidate
        for candidate in candidates
        if schema.candidate_id(candidate).casefold() == wanted
    ]
    if not matches:
        raise ValueError(f"Unknown candidate: {identity}")
    return matches[0]
