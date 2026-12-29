from dataclasses import dataclass
from typing import Self

from ..config import PlayerConfig


@dataclass(slots=True)
class PlayerState:
    x_position: float
    y_position: float

    @classmethod
    def from_config(cls, config: PlayerConfig) -> Self:
        x_position, y_position = config.spawn_position

        return cls(
            x_position=x_position,
            y_position=y_position,
        )

    @property
    def current_position(self) -> tuple[float, float]:
        return (self.x_position, self.y_position)
