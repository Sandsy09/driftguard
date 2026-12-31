import math
from dataclasses import dataclass
from typing import Protocol


class Dimensions2D(Protocol):
    @property
    def width(self) -> float: ...

    @property
    def height(self) -> float: ...


@dataclass(frozen=True, slots=True)
class Bounds2D:
    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def __post_init__(self) -> None:
        if self.min_x > self.max_x or self.min_y > self.max_y:
            raise ValueError(
                "Invalid boundary coordinates. Minimum values cannot be "
                "greater than maximum boundary. "
                f"Received: ({self.min_x, self.max_x}, {self.min_y, self.max_y})"
            )

        if not (
            math.isfinite(self.min_x)
            and math.isfinite(self.max_x)
            and math.isfinite(self.min_y)
            and math.isfinite(self.max_y)
        ):
            raise ValueError(
                "Boundaries must only contain finite positive values. "
                f"Received ({(self.min_x, self.max_x), (self.min_y, self.max_y)})"
            )


def clamp(value: float, lower: float, upper: float) -> float:
    return min(max(value, lower), upper)


def get_coordinate_boundaries(*, area: Dimensions2D, entity: Dimensions2D) -> Bounds2D:
    for name, obj in (("area", area), ("entity", entity)):
        if obj.width <= 0:
            raise ValueError(
                f"Invalid object dimensions provided for {name}. Objects must have positive width. "
                f"Received {obj.width}"
            )

    half_width = entity.width / 2
    half_height = entity.height / 2

    return Bounds2D(
        min_x=half_width,
        min_y=half_height,
        max_x=area.width - half_width,
        max_y=area.height - half_height,
    )
