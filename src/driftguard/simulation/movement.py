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
    player_state.x_position += speed * delta_time * movement_intent.normalised_direction[0]
    player_state.y_position += speed * delta_time * movement_intent.normalised_direction[1]
