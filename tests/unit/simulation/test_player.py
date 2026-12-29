from driftguard import PlayerConfig
from driftguard.simulation import PlayerState


def test_player_defaults_from_config() -> None:
    config = PlayerConfig()
    player = PlayerState.from_config(config)

    assert player.current_position == (1280 / 2, 100)


def test_player_custom_configuration() -> None:
    config = PlayerConfig(spawn_position=(350, 150))
    player = PlayerState.from_config(config)

    assert player.current_position == (350, 150)


def test_player_positions_remain_independent_from_each_other() -> None:
    config = PlayerConfig()
    player_1 = PlayerState.from_config(config)
    player_2 = PlayerState.from_config(config)

    player_2.x_position = 750
    player_2.y_position = 200

    assert player_1.current_position == (1280 / 2, 100)
    assert player_2.current_position == (750, 200)


def test_configuration_remains_unchanged_after_state_change() -> None:
    config = PlayerConfig()
    player = PlayerState.from_config(config)

    player.x_position = 450

    assert player.current_position == (450, 100)
    assert config.spawn_position == (1280 / 2, 100)
