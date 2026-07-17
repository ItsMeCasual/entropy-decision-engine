"""Reusable attribute-comparison rules.

A rule compares the value shown by a guess with the value belonging to a
possible target. The returned value must be hashable because complete feedback
signatures are used as dictionary keys when partitioning the candidate set.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Hashable, Protocol


EXACT = "exact"
PARTIAL = "partial"
NONE = "none"
HIGHER = "higher"
LOWER = "lower"


class ComparisonRule(Protocol):
    """Protocol implemented by all attribute-comparison rules."""

    def compare(self, guess_value: Any, target_value: Any) -> Hashable:
        """Return the feedback produced for one attribute."""


def _as_frozenset(value: Any) -> frozenset[str]:
    """Normalize a scalar or collection to an order-independent string set."""
    if value is None:
        return frozenset()
    if isinstance(value, (str, bytes)):
        return frozenset((str(value),))
    try:
        return frozenset(str(item) for item in value)
    except TypeError:
        return frozenset((str(value),))


def _as_scalar(value: Any) -> Any:
    """Accept a scalar or a one-element sequence and return one value."""
    if isinstance(value, (str, bytes)):
        return value
    if isinstance(value, (list, tuple)):
        if len(value) != 1:
            raise ValueError("Ordered and exact scalar rules require one value")
        return value[0]
    return value


@dataclass(frozen=True)
class SetOverlapRule:
    """Return exact, partial, or none for categorical and multi-label fields.

    ``exact`` means both normalized sets are equal. ``partial`` means they
    overlap but differ. ``none`` means there is no overlap.
    """

    def compare(self, guess_value: Any, target_value: Any) -> str:
        guessed = _as_frozenset(guess_value)
        target = _as_frozenset(target_value)
        if guessed == target:
            return EXACT
        if guessed & target:
            return PARTIAL
        return NONE


@dataclass(frozen=True)
class OrderedNumericRule:
    """Compare a target number relative to the guessed number."""

    def compare(self, guess_value: Any, target_value: Any) -> str:
        guessed = float(_as_scalar(guess_value))
        target = float(_as_scalar(target_value))
        if target == guessed:
            return EXACT
        return HIGHER if target > guessed else LOWER


@dataclass(frozen=True)
class ExactRule:
    """Return exact when two scalar values match, otherwise none."""

    def compare(self, guess_value: Any, target_value: Any) -> str:
        return EXACT if _as_scalar(guess_value) == _as_scalar(target_value) else NONE


RULE_TYPES: dict[str, type[ComparisonRule]] = {
    "set_overlap": SetOverlapRule,
    "ordered_numeric": OrderedNumericRule,
    "exact": ExactRule,
}


def rule_from_name(name: str) -> ComparisonRule:
    """Construct a comparison rule from its JSON schema name."""
    try:
        rule_type = RULE_TYPES[name]
    except KeyError as exc:
        supported = ", ".join(sorted(RULE_TYPES))
        raise ValueError(f"Unknown rule '{name}'. Supported rules: {supported}") from exc
    return rule_type()
