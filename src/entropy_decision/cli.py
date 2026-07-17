"""Command-line interface for ranking, solving, and evaluation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .data import find_candidate, load_candidates, load_schema
from .evaluation import evaluate_all
from .scoring import rank_guesses
from .solver import solve


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="entropy-decision",
        description="Exact entropy-based decision engine for finite candidate sets.",
    )
    parser.add_argument("--schema", required=True, help="Path to schema JSON")
    parser.add_argument("--data", required=True, help="Path to candidate JSON")
    subparsers = parser.add_subparsers(dest="command", required=True)

    rank = subparsers.add_parser("rank", help="Rank possible opening guesses")
    rank.add_argument("--top", type=int, default=10, help="Number of guesses to show")

    solve_parser = subparsers.add_parser("solve", help="Simulate solving one target")
    solve_parser.add_argument("--target", required=True, help="Target identity")
    solve_parser.add_argument("--first-guess", help="Optional forced opening guess")

    evaluate = subparsers.add_parser("evaluate", help="Evaluate every target")
    evaluate.add_argument("--first-guess", help="Optional forced opening guess")
    evaluate.add_argument("--output", help="Optional path for full JSON results")
    return parser


def _print_rank(schema, ranked, top: int) -> None:
    print(f"{'Rank':>4}  {'Guess':<22} {'Entropy':>9} {'Expected':>10} {'Worst':>7}")
    for index, item in enumerate(ranked[:top], start=1):
        print(
            f"{index:>4}  {schema.candidate_id(item.candidate):<22} "
            f"{item.score.entropy:>9.4f} "
            f"{item.score.expected_remaining:>10.2f} "
            f"{item.score.worst_case_remaining:>7}"
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    args = _parser().parse_args(argv)
    try:
        schema = load_schema(args.schema)
        candidates = load_candidates(args.data, schema)

        if args.command == "rank":
            if args.top < 1:
                raise ValueError("--top must be positive")
            _print_rank(schema, rank_guesses(schema, candidates), args.top)
            return 0

        first_guess = (
            find_candidate(candidates, schema, args.first_guess)
            if getattr(args, "first_guess", None)
            else None
        )

        if args.command == "solve":
            target = find_candidate(candidates, schema, args.target)
            result = solve(schema, candidates, target, first_guess=first_guess)
            print(f"Target: {result.target_id}")
            for step in result.steps:
                feedback = ", ".join(str(value) for value in step.feedback)
                print(
                    f"{step.number}. {step.guess_id} | {feedback} | "
                    f"remaining {step.remaining_before} -> {step.remaining_after}"
                )
            print(f"Solved in {result.guess_count} guesses")
            return 0

        summary = evaluate_all(schema, candidates, first_guess=first_guess)
        print(f"Targets: {summary.target_count}")
        print(f"Mean guesses: {summary.mean_guesses:.3f}")
        print(f"Median guesses: {summary.median_guesses:g}")
        print(f"Maximum guesses: {summary.maximum_guesses}")
        print(f"Distribution: {summary.distribution}")
        if args.output:
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "target_count": summary.target_count,
                "mean_guesses": summary.mean_guesses,
                "median_guesses": summary.median_guesses,
                "maximum_guesses": summary.maximum_guesses,
                "distribution": summary.distribution,
                "by_target": summary.by_target,
            }
            output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(f"Wrote: {output}")
        return 0
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}")
        return 2
