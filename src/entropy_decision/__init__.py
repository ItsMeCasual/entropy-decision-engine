"""Exact entropy-based decision engine."""

from .evaluation import EvaluationSummary, evaluate_all
from .schema import CORRECT, AttributeSpec, GameSchema
from .scoring import GuessScore, RankedGuess, rank_guesses, score_guess
from .solver import SolveResult, SolveStep, filter_candidates, solve

__all__ = [
    "AttributeSpec",
    "CORRECT",
    "EvaluationSummary",
    "GameSchema",
    "GuessScore",
    "RankedGuess",
    "SolveResult",
    "SolveStep",
    "evaluate_all",
    "filter_candidates",
    "rank_guesses",
    "score_guess",
    "solve",
]
