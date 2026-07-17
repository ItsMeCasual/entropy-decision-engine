"""Candidate filtering and iterative entropy-based solving."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .schema import CORRECT, Candidate, FeedbackSignature, GameSchema
from .scoring import GuessScore, choose_best_guess, score_guess


@dataclass(frozen=True)
class SolveStep:
    """One guess and its effect on the remaining candidate set."""

    number: int
    guess_id: str
    feedback: FeedbackSignature
    remaining_before: int
    remaining_after: int
    score: GuessScore


@dataclass(frozen=True)
class SolveResult:
    """Complete deterministic solution trace."""

    target_id: str
    steps: tuple[SolveStep, ...]

    @property
    def guess_count(self) -> int:
        return len(self.steps)


def filter_candidates(
    schema: GameSchema,
    candidates: Sequence[Candidate],
    guess: Candidate,
    observed_feedback: FeedbackSignature,
) -> list[Candidate]:
    """Keep exactly candidates producing the observed complete feedback."""
    remaining = [
        candidate
        for candidate in candidates
        if schema.feedback(guess, candidate) == observed_feedback
    ]
    if not remaining:
        raise ValueError("Observed feedback is inconsistent with all candidates")
    return remaining


def solve(
    schema: GameSchema,
    candidates: Sequence[Candidate],
    target: Candidate,
    *,
    guess_pool: Sequence[Candidate] | None = None,
    first_guess: Candidate | None = None,
    max_guesses: int | None = None,
) -> SolveResult:
    """Solve for a known target and return an auditable trace.

    Supplying a target simulates feedback and is intended for evaluation or
    demonstration. In an interactive application, call ``filter_candidates``
    with feedback entered by the user after each suggested guess.
    """
    if not candidates:
        raise ValueError("candidates cannot be empty")
    possible = list(candidates)
    pool = list(candidates if guess_pool is None else guess_pool)
    target_id = schema.candidate_id(target)
    candidate_ids = {schema.candidate_id(item) for item in candidates}
    if target_id not in candidate_ids:
        raise ValueError("Target must be part of the candidate set")

    limit = max_guesses if max_guesses is not None else len(pool)
    if limit < 1:
        raise ValueError("max_guesses must be positive")

    guessed_ids: set[str] = set()
    steps: list[SolveStep] = []
    forced = first_guess

    while possible and len(steps) < limit:
        if forced is not None:
            guess = forced
            forced = None
            guess_score = score_guess(schema, guess, possible)
        else:
            ranked = choose_best_guess(
                schema,
                possible,
                guess_pool=pool,
                excluded_ids=guessed_ids,
            )
            guess = ranked.candidate
            guess_score = ranked.score

        guess_id = schema.candidate_id(guess)
        if guess_id in guessed_ids:
            raise RuntimeError(f"Strategy attempted repeat guess: {guess_id}")
        guessed_ids.add(guess_id)

        observed = schema.feedback(guess, target)
        before = len(possible)
        if observed == (CORRECT,):
            after = 1
        else:
            possible = filter_candidates(schema, possible, guess, observed)
            after = len(possible)
            if target_id not in {schema.candidate_id(item) for item in possible}:
                raise AssertionError("Filtering removed the true target")

        steps.append(
            SolveStep(
                number=len(steps) + 1,
                guess_id=guess_id,
                feedback=observed,
                remaining_before=before,
                remaining_after=after,
                score=guess_score,
            )
        )
        if observed == (CORRECT,):
            return SolveResult(target_id=target_id, steps=tuple(steps))

    raise RuntimeError(f"Target '{target_id}' was not found within {limit} guesses")
