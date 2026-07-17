from entropy_decision.rules import (
    EXACT,
    HIGHER,
    LOWER,
    NONE,
    PARTIAL,
    ExactRule,
    OrderedNumericRule,
    SetOverlapRule,
)


def test_set_overlap_rule() -> None:
    rule = SetOverlapRule()
    assert rule.compare("Top", ["Top"]) == EXACT
    assert rule.compare(["Top", "Jungle"], ["Jungle"]) == PARTIAL
    assert rule.compare("Top", "Support") == NONE


def test_ordered_numeric_rule() -> None:
    rule = OrderedNumericRule()
    assert rule.compare("2013", 2013) == EXACT
    assert rule.compare(2013, 2016) == HIGHER
    assert rule.compare(2013, 2010) == LOWER


def test_exact_rule() -> None:
    rule = ExactRule()
    assert rule.compare("A", "A") == EXACT
    assert rule.compare("A", "B") == NONE
