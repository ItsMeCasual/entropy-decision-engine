from pathlib import Path

from entropy_decision.data import load_candidates, load_schema
from entropy_decision.evaluation import evaluate_all

ROOT = Path(__file__).resolve().parents[1]


def test_every_supplied_champion_is_solved() -> None:
    schema = load_schema(ROOT / "examples/loldle/schema.json")
    champions = load_candidates(ROOT / "examples/loldle/champions.json", schema)
    summary = evaluate_all(schema, champions)
    assert summary.target_count == 162
    assert summary.maximum_guesses <= 5
