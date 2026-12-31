import pytest

from driftguard.config import GameConfig, PlayerConfig, WorldConfig
from driftguard.geometry import Bounds2D
from driftguard.simulation.boundaries import (
    enforce_boundary_constraints,
    get_player_movement_bounds,
)
from driftguard.simulation.movement import MovementIntent, move_player
from driftguard.simulation.player import PlayerState


@pytest.fixture
def player_config() -> PlayerConfig:
    return PlayerConfig(width=48, height=48, speed=300, spawn_position=(640, 100))


@pytest.fixture
def world_config() -> WorldConfig:
    return WorldConfig(
        width=1280,
        height=720,
    )


@pytest.fixture
def bounds(world_config: WorldConfig, player_config: PlayerConfig) -> Bounds2D:
    return get_player_movement_bounds(
        world_config=world_config,
        player_config=player_config,
    )


@pytest.mark.parametrize(
    ("start", "expected"),
    [
        pytest.param((640, 360), (640, 360), id="valid-start"),
        pytest.param((-100, 360), (24, 360), id="negative-x"),
        pytest.param((1500, 360), (1256, 360), id="over-x"),
        pytest.param((640, -100), (640, 24), id="negative-y"),
        pytest.param((640, 800), (640, 696), id="over-y"),
        pytest.param((-500, -500), (24, 24), id="negative-x-and-y"),
        pytest.param((2000, 2000), (1256, 696), id="over-x-and-y"),
        pytest.param((24, 696), (24, 696), id="bounded-top-left"),
        pytest.param((1256, 696), (1256, 696), id="bounded-top-right"),
        pytest.param((24, 24), (24, 24), id="bounded-bottom-left"),
        pytest.param((1256, 24), (1256, 24), id="bounded-bottom-right"),
        pytest.param((100.75, 250.25), (100.75, 250.25), id="preserve-fractional"),
    ],
)
def test_boundaries_are_enforced_appropriately(
    start: tuple[float, float],
    expected: tuple[float, float],
    player_config: PlayerConfig,
    bounds: Bounds2D,
) -> None:
    player = PlayerState.from_config(player_config)
    player.x_position, player.y_position = start

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == expected


@pytest.mark.parametrize(
    ("start", "expected"),
    [
        pytest.param((1080, 520), (1080, 520), id="valid-start"),
        pytest.param((-100, 560), (24, 560), id="negative-x"),
        pytest.param((2500, 560), (1896, 560), id="over-x"),
        pytest.param((960, -100), (960, 24), id="negative-y"),
        pytest.param((960, 1500), (960, 1056), id="over-y"),
    ],
)
def test_custom_world_dimensions(
    start: tuple[float, float],
    expected: tuple[float, float],
    player_config: PlayerConfig,
) -> None:
    bounds = get_player_movement_bounds(
        world_config=WorldConfig(
            width=1920,
            height=1080,
        ),
        player_config=player_config,
    )

    player = PlayerState.from_config(player_config)
    player.x_position, player.y_position = start

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == expected


def test_non_square_player_dimensions(
    world_config: WorldConfig,
) -> None:
    player_config = PlayerConfig(
        width=64,
        height=38,
    )

    bounds = get_player_movement_bounds(
        world_config=world_config,
        player_config=player_config,
    )

    player = PlayerState.from_config(player_config)
    player.x_position, player.y_position = (10, 10)

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == (32, 19)


def test_odd_player_dimensions_produce_fractional_boundaries(
    world_config: WorldConfig,
) -> None:
    player_config = PlayerConfig(
        width=45,
        height=45,
    )

    bounds = get_player_movement_bounds(
        world_config=world_config,
        player_config=player_config,
    )

    player = PlayerState.from_config(player_config)
    player.x_position, player.y_position = (10, 10)

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == (22.5, 22.5)


def test_player_exact_same_size_as_world() -> None:
    bounds = get_player_movement_bounds(
        world_config=WorldConfig(
            width=50,
            height=50,
        ),
        player_config=PlayerConfig(
            width=50,
            height=50,
        ),
    )

    player = PlayerState.from_config(
        PlayerConfig(
            width=50,
            height=50,
        )
    )
    player.x_position, player.y_position = (10, 10)

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == (25, 25)


def test_game_configuration_validates_with_equal_sized_world_and_ship() -> None:
    world_config = WorldConfig(
        width=50,
        height=50,
    )
    player_config = PlayerConfig(width=50, height=50, spawn_position=(25, 25))

    game_config = GameConfig(
        world_config=world_config,
        player_config=player_config,
    )

    assert game_config.player_config.spawn_position == (25, 25)


def test_player_stays_inside_on_repeated_attempts(
    player_config: PlayerConfig, bounds: Bounds2D
) -> None:
    player = PlayerState.from_config(player_config)

    movement_intent = MovementIntent(dx=1, dy=0)

    for _ in range(10):
        move_player(player, movement_intent, speed=300, delta_time=1)
        enforce_boundary_constraints(player, bounds)

    assert player.current_position == (1256, 100)


def test_player_stays_inside_diagonally_moving_on_unrestricted_edge(
    world_config: WorldConfig,
) -> None:
    player_config = PlayerConfig(width=48, height=48, speed=50, spawn_position=(1200, 100))
    player = PlayerState.from_config(player_config)

    bounds = get_player_movement_bounds(
        world_config,
        player_config,
    )

    movement_intent = MovementIntent(dx=1, dy=1)

    for _ in range(10):
        move_player(player, movement_intent, speed=50, delta_time=1)
        enforce_boundary_constraints(player, bounds)

        assert 24 <= player.x_position <= 1256
        assert 24 <= player.y_position <= 696

    assert player.current_position == pytest.approx((1256, 453.55339059))


@pytest.mark.parametrize(
    ("position", "expected"),
    [
        pytest.param((640, 300), (640, 300), id="valid-position"),
        pytest.param((-100, 300), (24, 300), id="x-axis-violation"),
        pytest.param((640, 900), (640, 696), id="y-axis-violation"),
        pytest.param((2000, 2000), (1256, 696), id="corner-violation"),
        pytest.param((337.25, 200.75), (337.25, 200.75), id="fractional-position"),
        pytest.param((24, 24), (24, 24), id="exact-boundary-position"),
    ],
)
def test_enforcement_produces_idempotence_result(
    position: tuple[float, float],
    expected: tuple[float, float],
    player_config: PlayerConfig,
    bounds: Bounds2D,
) -> None:
    player = PlayerState.from_config(player_config)
    player.x_position, player.y_position = position

    enforce_boundary_constraints(player, bounds)
    updated = player.current_position

    enforce_boundary_constraints(player, bounds)

    assert player.current_position == updated
    assert player.current_position == expected
