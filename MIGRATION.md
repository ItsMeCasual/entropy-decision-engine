# Migration from the original prototype

This rewrite keeps the original research question and champion dataset while
replacing the prototype architecture.

| Original file or idea | New location | Reason for the change |
|---|---|---|
| `Probabilities.py` marginal attribute probabilities | `scoring.py` feedback partitions | Complete outcomes are scored directly, so correlated attributes do not need an independence assumption. |
| `Eliminate.py` accumulated green/orange/red constraints | `solver.py::filter_candidates` | Filtering now uses the same exact feedback function as scoring. |
| Attribute rules distributed across modules | `rules.py` and `schema.py` | One source of truth defines all game feedback. |
| Recursive `Guesser.py` | `solver.py::solve` | An iterative solver returns a readable, testable trace. |
| Hard-coded champion attributes | `examples/loldle/schema.json` | The engine can be reused with another JSON schema and dataset. |
| `Evaluate.py` and generated combination files | `evaluation.py` and CLI `evaluate` | Results are generated on demand without committed machine-specific output. |
| `Helper.py` path and JSON utilities | `data.py` | Paths are portable and validation errors are explicit. |
| Root-level scripts | `src/entropy_decision/` package | Standard packaging supports installation, imports, testing, and a console command. |

## What was deliberately not carried over

- Virtual environments, IDE settings, caches, generated result folders, and the
  old `.git` directory
- Hard-coded Windows paths
- Rounded intermediate probabilities
- Incomplete experimental scripts and unrelated exercises
- Historical generated combinations based on the approximate scoring method

## Core conceptual change

The old approach estimated the chance of matching each attribute and multiplied
those probabilities across binary cases. The new approach asks a more direct
question for every proposed guess:

1. What complete feedback would each possible target produce?
2. How many targets fall in each feedback bucket?
3. What is the Shannon entropy of that bucket distribution?
4. After feedback is observed, which targets belong to that exact bucket?

Because steps 1 and 4 use the same function, scoring and elimination are always
consistent.
