from dataclasses import dataclass, field

WORLD_WIDTH, WORLD_HEIGHT = 1280, 720


@dataclass(frozen=True, slots=True)
class WorldConfig:
    width: int = WORLD_WIDTH
    height: int = WORLD_HEIGHT


@dataclass(frozen=True, slots=True)
class PlayerConfig:
    width: int = 48
    height: int = 48
    speed: float = 300.0

    spawn_position: tuple[float, float] = (WORLD_WIDTH / 2, 100.0)


@dataclass(frozen=True, slots=True)
class GameConfig:
    world_config: WorldConfig = field(default_factory=WorldConfig)
    player_config: PlayerConfig = field(default_factory=PlayerConfig)

    simulation_frequency: int = 60
