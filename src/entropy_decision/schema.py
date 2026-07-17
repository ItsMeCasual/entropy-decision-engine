"""Schema and exact feedback generation for identification games."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Hashable, Mapping, Sequence

from .rules import ComparisonRule, rule_from_name

Candidate = Mapping[str, Any]
FeedbackSignature = tuple[Hashable, ...]
CORRECT = "correct"


@dataclass(frozen=True)
class AttributeSpec:
    """A candidate field and the comparison rule used for that field."""

    name: str
    rule: ComparisonRule


@dataclass(frozen=True)
class GameSchema:
    """Defines candidate identity and all feedback-producing attributes."""

    identity_field: str
    attributes: tuple[AttributeSpec, ...]

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> "GameSchema":
        """Create and validate a schema loaded from JSON."""
        identity_field = raw.get("identity_field")
        attribute_rows = raw.get("attributes")
        if not isinstance(identity_field, str) or not identity_field.strip():
            raise ValueError("Schema requires a non-empty 'identity_field'")
        if not isinstance(attribute_rows, Sequence) or not attribute_rows:
            raise ValueError("Schema requires a non-empty 'attributes' list")

        attributes: list[AttributeSpec] = []
        seen: set[str] = set()
        for row in attribute_rows:
            if not isinstance(row, Mapping):
                raise ValueError("Every attribute definition must be an object")
            name = row.get("name")
            rule_name = row.get("rule")
            if not isinstance(name, str) or not name:
                raise ValueError("Every attribute requires a non-empty 'name'")
            if name == identity_field:
                raise ValueError("The identity field must not also be an attribute")
            if name in seen:
                raise ValueError(f"Duplicate schema attribute: {name}")
            if not isinstance(rule_name, str):
                raise ValueError(f"Attribute '{name}' requires a rule name")
            attributes.append(AttributeSpec(name=name, rule=rule_from_name(rule_name)))
            seen.add(name)
        return cls(identity_field=identity_field, attributes=tuple(attributes))

    def candidate_id(self, candidate: Candidate) -> str:
        """Return a stable string identifier for a candidate."""
        try:
            value = candidate[self.identity_field]
        except KeyError as exc:
            raise ValueError(
                f"Candidate is missing identity field '{self.identity_field}'"
            ) from exc
        if isinstance(value, (list, tuple)):
            if len(value) != 1:
                raise ValueError("Candidate identity must contain exactly one value")
            value = value[0]
        identity = str(value).strip()
        if not identity:
            raise ValueError("Candidate identity cannot be empty")
        return identity

    def validate_candidate(self, candidate: Candidate) -> None:
        """Check that a candidate contains every field required by the schema."""
        self.candidate_id(candidate)
        missing = [spec.name for spec in self.attributes if spec.name not in candidate]
        if missing:
            raise ValueError(f"Candidate is missing fields: {', '.join(missing)}")

    def feedback(self, guess: Candidate, target: Candidate) -> FeedbackSignature:
        """Return the complete feedback signature for a guess and target.

        A correct identity is a separate outcome. This preserves the distinction
        between candidates that happen to share every displayed attribute.
        """
        if self.candidate_id(guess) == self.candidate_id(target):
            return (CORRECT,)
        self.validate_candidate(guess)
        self.validate_candidate(target)
        return tuple(
            spec.rule.compare(guess[spec.name], target[spec.name])
            for spec in self.attributes
        )
