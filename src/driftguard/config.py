import math
from dataclasses import dataclass, field

from .geometry import get_coordinate_boundaries

WORLD_WIDTH, WORLD_HEIGHT = 1280, 720


@dataclass(frozen=True, slots=True)
class WorldConfig:
    width: int = WORLD_WIDTH
    height: int = WORLD_HEIGHT

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError(
                f"World width and height must both be positive. Received: {self.width, self.height}"
            )


@dataclass(frozen=True, slots=True)
class PlayerConfig:
    width: int = 48
    height: int = 48
    speed: float = 300.0

    spawn_position: tuple[float, float] = (WORLD_WIDTH / 2, 100.0)

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError(
                "Player width and height must both be positive. "
                f"Received: {self.width, self.height}"
            )

        if not math.isfinite(self.speed):
            raise ValueError(f"Player speed must be finite and real. Received: {self.speed}")

        if self.speed < 0:
            raise ValueError(f"Player speed must be non-negative. Received: {self.speed}")


@dataclass(frozen=True, slots=True)
class GameConfig:
    world_config: WorldConfig = field(default_factory=WorldConfig)
    player_config: PlayerConfig = field(default_factory=PlayerConfig)

    simulation_frequency: int = 60

    def __post_init__(self) -> None:
        if self.simulation_frequency <= 0:
            raise ValueError(
                f"simulation_frequency must be positive. Received: {self.simulation_frequency}"
            )

        if (
            self.player_config.width > self.world_config.width
            or self.player_config.height > self.world_config.height
        ):
            raise ValueError(
                "Player width and height must fit inside world size. "
                f"Player size: {self.player_config.width, self.player_config.height} "
                f"World size: {self.world_config.width, self.world_config.height}"
            )

        spawn_x, spawn_y = self.player_config.spawn_position

        bounds = get_coordinate_boundaries(
            area=self.world_config,
            entity=self.player_config,
        )

        if (
            not bounds.min_x <= spawn_x <= bounds.max_x
            or not bounds.min_y <= spawn_y <= bounds.max_y
        ):
            raise ValueError("Player spawn position must fit whole ship inside the world bounds")
