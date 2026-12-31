from dataclasses import dataclass
from math import hypot
from typing import Literal

from .player import PlayerState

type UnitMovement = Literal[-1, 0, 1]


@dataclass(frozen=True, slots=True)
class MovementIntent:
    dx: UnitMovement = 0
    dy: UnitMovement = 0

    @property
    def normalised_direction(self) -> tuple[float, float]:
        if self.is_stationary:
            return (0.0, 0.0)

        magnitude = hypot(self.dx, self.dy)
        return (self.dx / magnitude, self.dy / magnitude)

    @property
    def is_stationary(self) -> bool:
        return self.dx == self.dy == 0


def move_player(
    player_state: PlayerState, movement_intent: MovementIntent, speed: float, delta_time: float
) -> None:
    travel_distance = speed * delta_time
    normalised_x, normalised_y = movement_intent.normalised_direction

    player_state.x_position += travel_distance * normalised_x
    player_state.y_position += travel_distance * normalised_y
