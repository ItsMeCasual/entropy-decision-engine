from entropy_decision.rules import OrderedNumericRule, SetOverlapRule
from entropy_decision.schema import AttributeSpec, CORRECT, GameSchema
from entropy_decision.scoring import feedback_distribution, score_guess
from entropy_decision.solver import filter_candidates, solve


SCHEMA = GameSchema(
    identity_field="name",
    attributes=(
        AttributeSpec("tags", SetOverlapRule()),
        AttributeSpec("year", OrderedNumericRule()),
    ),
)
CANDIDATES = [
    {"name": "Alpha", "tags": ["red", "round"], "year": 2020},
    {"name": "Beta", "tags": ["blue", "round"], "year": 2021},
    {"name": "Gamma", "tags": ["blue", "square"], "year": 2022},
]


def test_correct_is_distinct() -> None:
    assert SCHEMA.feedback(CANDIDATES[0], CANDIDATES[0]) == (CORRECT,)


def test_filtering_recreates_feedback_partition() -> None:
    guess = CANDIDATES[0]
    target = CANDIDATES[1]
    observed = SCHEMA.feedback(guess, target)
    remaining = filter_candidates(SCHEMA, CANDIDATES, guess, observed)
    assert target in remaining
    assert all(SCHEMA.feedback(guess, item) == observed for item in remaining)


def test_entropy_uses_complete_partition() -> None:
    distribution = feedback_distribution(SCHEMA, CANDIDATES[0], CANDIDATES)
    score = score_guess(SCHEMA, CANDIDATES[0], CANDIDATES)
    assert sum(distribution.values()) == len(CANDIDATES)
    assert score.outcome_count == len(distribution)
    assert score.entropy > 0
    assert 1 <= score.expected_remaining <= len(CANDIDATES)


def test_solver_finds_target() -> None:
    result = solve(SCHEMA, CANDIDATES, CANDIDATES[2])
    assert result.target_id == "Gamma"
    assert result.steps[-1].feedback == (CORRECT,)
