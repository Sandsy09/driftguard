from dataclasses import dataclass

import pytest

from driftguard.geometry import Bounds2D, get_coordinate_boundaries


@dataclass(frozen=True)
class FakeDimensions2D:
    width: float
    height: float


@pytest.mark.parametrize(
    ("x_range", "y_range"),
    [
        pytest.param((100, 90), (90, 100), id="invalid-x-range"),
        pytest.param((90, 100), (100, 90), id="invalid-y-range"),
        pytest.param((100, 90), (100, 90), id="invalid-both-range"),
    ],
)
def test_invalid_bounds_raises(
    x_range: tuple[float, float],
    y_range: tuple[float, float],
) -> None:
    with pytest.raises(ValueError, match="Invalid boundary coordinates"):
        Bounds2D(
            min_x=x_range[0],
            min_y=y_range[0],
            max_x=x_range[1],
            max_y=y_range[1],
        )


def test_coordinate_boundaries_accepts_and_calculates_bounds() -> None:
    area = FakeDimensions2D(width=150, height=150)
    entity = FakeDimensions2D(width=100, height=100)

    bounds = get_coordinate_boundaries(area=area, entity=entity)

    assert bounds == Bounds2D(
        min_x=50,
        min_y=50,
        max_x=100,
        max_y=100,
    )
