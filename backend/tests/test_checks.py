import pytest

from dataguard.domain import DEMO_CHECK


@pytest.mark.parametrize(
    ("count", "outcome"),
    [(120, "passed"), (100, "passed"), (82, "failed"), (0, "failed")],
)
def test_minimum_row_count(count: int, outcome: str) -> None:
    assert DEMO_CHECK.evaluate(count) == outcome
