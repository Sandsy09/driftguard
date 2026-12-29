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
