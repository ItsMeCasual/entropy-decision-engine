"""Exact entropy scoring over complete feedback partitions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
from typing import Iterable, Sequence

from .schema import Candidate, FeedbackSignature, GameSchema


@dataclass(frozen=True)
class GuessScore:
    """Information and candidate-reduction diagnostics for one guess."""

    entropy: float
    expected_remaining: float
    worst_case_remaining: int
    outcome_count: int


@dataclass(frozen=True)
class RankedGuess:
    """A candidate paired with its score."""

    candidate: Candidate
    score: GuessScore


def feedback_distribution(
    schema: GameSchema,
    guess: Candidate,
    possible_targets: Sequence[Candidate],
) -> Counter[FeedbackSignature]:
    """Count targets in every complete feedback bucket."""
    if not possible_targets:
        raise ValueError("possible_targets cannot be empty")
    return Counter(schema.feedback(guess, target) for target in possible_targets)


def score_guess(
    schema: GameSchema,
    guess: Candidate,
    possible_targets: Sequence[Candidate],
) -> GuessScore:
    """Calculate Shannon entropy and remaining-set diagnostics exactly."""
    distribution = feedback_distribution(schema, guess, possible_targets)
    total = len(possible_targets)

    entropy = 0.0
    squared_bucket_total = 0
    worst_case = 0
    for bucket_size in distribution.values():
        probability = bucket_size / total
        entropy -= probability * math.log2(probability)
        squared_bucket_total += bucket_size * bucket_size
        worst_case = max(worst_case, bucket_size)

    return GuessScore(
        entropy=entropy,
        expected_remaining=squared_bucket_total / total,
        worst_case_remaining=worst_case,
        outcome_count=len(distribution),
    )


def rank_guesses(
    schema: GameSchema,
    possible_targets: Sequence[Candidate],
    guess_pool: Sequence[Candidate] | None = None,
    excluded_ids: Iterable[str] = (),
) -> list[RankedGuess]:
    """Rank guesses with deterministic, practical tie-breaking.

    Ranking order:
      1. higher entropy;
      2. lower expected remaining set;
      3. lower worst-case remaining set;
      4. prefer a currently possible target;
      5. alphabetical identity.
    """
    if not possible_targets:
        raise ValueError("possible_targets cannot be empty")
    pool = list(possible_targets if guess_pool is None else guess_pool)
    excluded = set(excluded_ids)
    possible_ids = {schema.candidate_id(item) for item in possible_targets}

    ranked = [
        RankedGuess(candidate=guess, score=score_guess(schema, guess, possible_targets))
        for guess in pool
        if schema.candidate_id(guess) not in excluded
    ]
    if not ranked:
        raise ValueError("No eligible guesses remain")

    ranked.sort(
        key=lambda item: (
            -item.score.entropy,
            item.score.expected_remaining,
            item.score.worst_case_remaining,
            0 if schema.candidate_id(item.candidate) in possible_ids else 1,
            schema.candidate_id(item.candidate).casefold(),
        )
    )
    return ranked


def choose_best_guess(
    schema: GameSchema,
    possible_targets: Sequence[Candidate],
    guess_pool: Sequence[Candidate] | None = None,
    excluded_ids: Iterable[str] = (),
) -> RankedGuess:
    """Return the highest-ranked eligible guess."""
    if len(possible_targets) == 1:
        only = possible_targets[0]
        if schema.candidate_id(only) not in set(excluded_ids):
            return RankedGuess(only, score_guess(schema, only, possible_targets))
    return rank_guesses(schema, possible_targets, guess_pool, excluded_ids)[0]
