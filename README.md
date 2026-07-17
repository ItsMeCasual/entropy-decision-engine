# Entropy Decision Engine

A configurable Python solver that chooses questions or guesses by maximizing
**exact expected information gain** over a finite set of candidates.

The project began as a solver for LoLdle, a champion-identification game based on the video game "League of Legends". The
original prototype estimated attribute probabilities independently and then
used separate hand-written elimination rules. This rewrite uses one complete
feedback function for both scoring and filtering, so the two operations cannot
disagree about the rules of the game.

## Why this is statistically correct

For a proposed guess, every possible target produces a complete feedback
signature. These signatures partition the current candidate set into mutually
exclusive outcomes. If outcome `r` occurs with probability `p(r)`, the guess is
scored using Shannon entropy:

```text
H(guess) = -sum(p(r) * log2(p(r)))
```

The same signature is used after feedback is observed:

```text
remaining = {candidate: feedback(guess, candidate) == observed_feedback}
```

This avoids independence assumptions between attributes and correctly handles
categorical, multi-label, and ordered fields.

## Features

- Exact feedback-partition entropy in bits
- Expected and worst-case remaining-candidate diagnostics
- Configurable rules through a small JSON schema
- Categorical/multi-label overlap, ordered numeric, and exact matching rules
- Deterministic tie-breaking and auditable solution traces
- CLI commands for ranking guesses, solving a target, and evaluating all targets
- Standard Python package layout, tests, linting, and GitHub Actions
- No runtime dependencies outside the Python standard library

## Project structure

```text
entropy-decision-engine/
├── src/entropy_decision/       # reusable engine
├── examples/loldle/            # original use case and data snapshot
├── tests/                      # unit and end-to-end tests
├── .github/workflows/tests.yml
├── pyproject.toml
└── README.md
```

## Installation

Python 3.10 or newer is required.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
python -m pip install -e ".[dev]"
```

## Try the LoLdle example

Rank the most informative opening guesses:

```bash
entropy-decision \
  --schema examples/loldle/schema.json \
  --data examples/loldle/champions.json \
  rank --top 10
```

Simulate solving for one champion:

```bash
entropy-decision \
  --schema examples/loldle/schema.json \
  --data examples/loldle/champions.json \
  solve --target Ahri
```

Evaluate every champion and save detailed results:

```bash
entropy-decision \
  --schema examples/loldle/schema.json \
  --data examples/loldle/champions.json \
  evaluate --output results/loldle.json
```

You can also run the package without installing the console script:

```bash
PYTHONPATH=src python -m entropy_decision \
  --schema examples/loldle/schema.json \
  --data examples/loldle/champions.json \
  rank --top 5
```

## Define another identification problem

Candidate data is a JSON list. Fields may be scalars or lists:

```json
[
  {
    "name": "Candidate A",
    "category": "Group 1",
    "tags": ["Tag A", "Tag B"],
    "year": 2022
  }
]
```

A separate schema identifies the name field and comparison rule for every
feedback-producing attribute:

```json
{
  "identity_field": "name",
  "attributes": [
    {"name": "category", "rule": "exact"},
    {"name": "tags", "rule": "set_overlap"},
    {"name": "year", "rule": "ordered_numeric"}
  ]
}
```

Available rules:

| Rule | Feedback |
|---|---|
| `exact` | `exact` or `none` |
| `set_overlap` | `exact`, `partial`, or `none` |
| `ordered_numeric` | `exact`, `higher`, or `lower` from the target's perspective |

## Tests

```bash
pytest
ruff check src tests
```

The end-to-end test verifies that every candidate in the supplied 162-champion
snapshot can be identified. With the default deterministic strategy, the current
snapshot produces:

- 162 of 162 targets solved
- 2.457 mean guesses
- 2 median guesses
- 3 maximum guesses

These values are reproducible with the `evaluate` command and are descriptive of
this historical dataset and feedback schema, not a guarantee for other datasets.

## Design notes

- A correct identity is represented as a special feedback outcome even when two
  candidates share all displayed attributes.
- Guess ranking maximizes entropy, then minimizes expected remaining candidates,
  then minimizes the worst feedback bucket.
- The engine currently assumes a uniform prior over possible targets. Supporting
  non-uniform priors is a natural future extension.
- The CLI simulates feedback because it knows the target. A future interactive UI
  can call `filter_candidates()` after a user enters observed feedback.

## Data and trademark note

The LoLdle example is an educational snapshot inherited from the original
project. Its source and collection date were not recorded, so it should not be
presented as current or authoritative until provenance is added. This repository
contains no Riot Games assets and is not affiliated with Riot Games or LoLdle.

## License

MIT. See [LICENSE](LICENSE).
