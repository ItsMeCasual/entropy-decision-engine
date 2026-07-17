"""Strategy evaluation over every possible target."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from statistics import mean, median
from typing import Sequence

from .schema import Candidate, GameSchema
from .solver import solve


@dataclass(frozen=True)
class EvaluationSummary:
    """Aggregate solver performance and per-target guess counts."""

    target_count: int
    mean_guesses: float
    median_guesses: float
    maximum_guesses: int
    distribution: dict[int, int]
    by_target: dict[str, int]


def evaluate_all(
    schema: GameSchema,
    candidates: Sequence[Candidate],
    *,
    first_guess: Candidate | None = None,
) -> EvaluationSummary:
    """Run the strategy once for every candidate as target."""
    by_target = {
        schema.candidate_id(target): solve(
            schema,
            candidates,
            target,
            first_guess=first_guess,
        ).guess_count
        for target in candidates
    }
    counts = list(by_target.values())
    distribution = dict(sorted(Counter(counts).items()))
    return EvaluationSummary(
        target_count=len(counts),
        mean_guesses=mean(counts),
        median_guesses=median(counts),
        maximum_guesses=max(counts),
        distribution=distribution,
        by_target=by_target,
    )
