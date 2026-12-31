import math
from collections.abc import Callable
from dataclasses import FrozenInstanceError

import pytest

from driftguard import GameConfig, PlayerConfig, WorldConfig


def test_default_game_configuration() -> None:
    config = GameConfig()

    assert config == GameConfig(
        world_config=WorldConfig(
            width=1280,
            height=720,
        ),
        player_config=PlayerConfig(
            width=48,
            height=48,
            speed=300,
            spawn_position=(1280 / 2, 100),
        ),
        simulation_frequency=60,
    )


def test_custom_game_configuration_is_kept() -> None:
    config = GameConfig(
        world_config=WorldConfig(
            width=700,
        ),
        player_config=PlayerConfig(
            height=60,
            speed=400,
        ),
        simulation_frequency=75,
    )

    assert config.world_config.width == 700
    assert config.player_config.height == 60
    assert config.player_config.speed == 400
    assert config.simulation_frequency == 75


@pytest.mark.parametrize(
    ("obj", "field", "value"),
    [
        pytest.param(GameConfig().player_config, "width", 60, id="assign-player-width"),
        pytest.param(GameConfig().player_config, "speed", 120, id="assign-player-speed"),
        pytest.param(GameConfig().world_config, "height", 500, id="assign-world-height"),
        pytest.param(GameConfig(), "simulation_frequency", 75, id="assign-frequency"),
    ],
)
def test_immutable_configuration_raises_reassigned(obj: object, field: str, value: int) -> None:
    with pytest.raises(FrozenInstanceError):
        setattr(obj, field, value)


def test_configuration_accepts_zero_speed() -> None:
    player_config = PlayerConfig(
        width=48,
        height=48,
        speed=0,
        spawn_position=(100, 100),
    )

    assert player_config.speed == 0


def test_player_larger_than_world_raises() -> None:
    player_config = PlayerConfig(
        width=150,
        height=150,
    )
    world_config = WorldConfig(
        width=100,
        height=100,
    )

    with pytest.raises(ValueError, match="width and height must fit"):
        GameConfig(world_config, player_config)


@pytest.mark.parametrize(
    ("make_config", "message"),
    [
        pytest.param(
            lambda: PlayerConfig(width=0),
            "Player width and height must both be positive",
            id="invalid-player-zero-width",
        ),
        pytest.param(
            lambda: PlayerConfig(width=-1),
            "Player width and height must both be positive",
            id="invalid-player-width",
        ),
        pytest.param(
            lambda: PlayerConfig(height=0),
            "Player width and height must both be positive",
            id="invalid-player-zero-height",
        ),
        pytest.param(
            lambda: PlayerConfig(height=-1),
            "Player width and height must both be positive",
            id="invalid-player-height",
        ),
        pytest.param(
            lambda: PlayerConfig(speed=-1),
            "Player speed must be non-negative",
            id="invalid-player-speed-negative",
        ),
        pytest.param(
            lambda: PlayerConfig(speed=math.nan),
            "Player speed must be finite and real",
            id="invalid-player-speed-nan",
        ),
        pytest.param(
            lambda: PlayerConfig(speed=math.inf),
            "Player speed must be finite and real",
            id="invalid-player-pos-inf",
        ),
        pytest.param(
            lambda: PlayerConfig(speed=-math.inf),
            "Player speed must be finite and real",
            id="invalid-player-speed-neg-inf",
        ),
        pytest.param(
            lambda: WorldConfig(width=0),
            "World width and height must both be positive",
            id="invalid-world-zero-width",
        ),
        pytest.param(
            lambda: WorldConfig(width=-1),
            "World width and height must both be positive",
            id="invalid-world-width",
        ),
        pytest.param(
            lambda: WorldConfig(height=0),
            "World width and height must both be positive",
            id="invalid-world-zero-height",
        ),
        pytest.param(
            lambda: WorldConfig(height=-1),
            "World width and height must both be positive",
            id="invalid-world-width",
        ),
        pytest.param(
            lambda: GameConfig(simulation_frequency=0),
            "simulation_frequency must be positive",
            id="invalid-game-zero-frequency",
        ),
        pytest.param(
            lambda: GameConfig(simulation_frequency=-1),
            "simulation_frequency must be positive",
            id="invalid-game-frequency",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(10, 10))),
            "spawn position must fit whole ship",
            id="invalid-player-spawn",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(math.nan, math.nan))),
            "spawn position must fit whole ship",
            id="invalid-player-nan-spawn",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(math.nan, 100))),
            "spawn position must fit whole ship",
            id="invalid-player-nan-spawn-x",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(640, math.nan))),
            "spawn position must fit whole ship",
            id="invalid-player-nan-spawn-y",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(math.inf, math.inf))),
            "spawn position must fit whole ship",
            id="invalid-player-inf-spawn",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(math.inf, 100))),
            "spawn position must fit whole ship",
            id="invalid-player-inf-spawn-x",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(640, math.inf))),
            "spawn position must fit whole ship",
            id="invalid-player-inf-spawn-y",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(-math.inf, -math.inf))),
            "spawn position must fit whole ship",
            id="invalid-player-neg-inf-spawn",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(-math.inf, 100))),
            "spawn position must fit whole ship",
            id="invalid-player-neg-inf-spawn-x",
        ),
        pytest.param(
            lambda: GameConfig(player_config=PlayerConfig(spawn_position=(640, -math.inf))),
            "spawn position must fit whole ship",
            id="invalid-player-neg-inf-spawn-y",
        ),
    ],
)
def test_invalid_configuration_raises_value_error(
    make_config: Callable[..., object], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        make_config()


@pytest.mark.parametrize(
    ("make_config", "should_raise"),
    [
        pytest.param(
            lambda: PlayerConfig(spawn_position=(24, 100)), False, id="valid-min-x-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(23.99, 100)), True, id="invalid-min-x-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(1256, 100)), False, id="valid-max-x-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(1256.01, 100)), True, id="invalid-max-x-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(640, 24)), False, id="valid-min-y-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(640, 23.99)), True, id="invalid-min-y-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(640, 696)), False, id="valid-max-y-boundary"
        ),
        pytest.param(
            lambda: PlayerConfig(spawn_position=(640, 696.01)), True, id="invalid-max-y-boundary"
        ),
    ],
)
def test_spawn_configurations_validation(
    make_config: Callable[..., PlayerConfig],
    should_raise: bool,
) -> None:
    if should_raise:
        with pytest.raises(ValueError, match="spawn position must fit whole ship"):
            GameConfig(player_config=make_config())
    else:
        GameConfig(player_config=make_config())
