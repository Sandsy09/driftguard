from collections.abc import Mapping
from math import hypot

import pytest

from driftguard.config import PlayerConfig
from driftguard.simulation import MovementIntent, PlayerState, move_player
from driftguard.simulation.movement import UnitMovement

START_X, START_Y = 640.0, 100.0
SPEED = 300.0
SECONDS = 1.0

MOVEMENT_MAPPING: Mapping[str, tuple[tuple[UnitMovement, UnitMovement], tuple[float, float]]] = {
    "stationary": ((0, 0), (640.0, 100.0)),
    "right": ((1, 0), (940.0, 100.0)),
    "up": ((0, 1), (640.0, 400.0)),
    "left": ((-1, 0), (340.0, 100.0)),
    "down": ((0, -1), (640.0, -200.0)),
    "up_right": ((1, 1), (852.132034, 312.132034)),
    "up_left": ((-1, 1), (427.867966, 312.132034)),
    "down_left": ((-1, -1), (427.867966, -112.132034)),
    "down_right": ((1, -1), (852.132034, -112.132034)),
}


@pytest.fixture
def player() -> PlayerState:
    return PlayerState(
        x_position=START_X,
        y_position=START_Y,
    )


@pytest.mark.parametrize(
    ("movement", "expected_x", "expected_y"),
    [
        pytest.param(
            direction,
            expected_x,
            expected_y,
            id=f"move-{direction}",
        )
        for direction, (_, (expected_x, expected_y)) in MOVEMENT_MAPPING.items()
    ],
)
def test_directional_movement_changes_position_as_expected(
    movement: str,
    expected_x: float,
    expected_y: float,
    player: PlayerState,
) -> None:
    movement_intent = MovementIntent(
        dx=MOVEMENT_MAPPING[movement][0][0],
        dy=MOVEMENT_MAPPING[movement][0][1],
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=SPEED, delta_time=1)

    assert player.current_position == pytest.approx((expected_x, expected_y))


@pytest.mark.parametrize(
    ("dx", "dy"),
    [
        pytest.param(
            dx,
            dy,
            id=f"move-{direction}",
        )
        for direction, ((dx, dy), _) in MOVEMENT_MAPPING.items()
        if direction != "stationary"
    ],
)
def test_every_non_zero_direction_produces_equal_displacement(
    dx: UnitMovement,
    dy: UnitMovement,
    player: PlayerState,
) -> None:
    movement_intent = MovementIntent(
        dx=dx,
        dy=dy,
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=SPEED, delta_time=1)

    end_x, end_y = player.current_position
    displacement = hypot(end_x - START_X, end_y - START_Y)

    assert displacement == pytest.approx(SPEED)


def test_zero_elapsed_time_produces_no_movement(player: PlayerState) -> None:
    movement_intent = MovementIntent(
        dx=1,
        dy=1,
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=SPEED, delta_time=0)

    end_x, end_y = player.current_position

    assert (end_x, end_y) == (START_X, START_Y)


def test_zero_speed_produces_no_movement(player: PlayerState) -> None:
    movement_intent = MovementIntent(
        dx=1,
        dy=1,
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=0, delta_time=1)

    end_x, end_y = player.current_position

    assert (end_x, end_y) == (START_X, START_Y)


def test_movement_does_not_modify_original_intent(player: PlayerState) -> None:
    movement_intent = MovementIntent(
        dx=1,
        dy=1,
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=SPEED, delta_time=1)

    assert movement_intent == MovementIntent(
        dx=1,
        dy=1,
    )


def test_moving_one_player_does_not_affect_another() -> None:
    config = PlayerConfig(spawn_position=(START_X, START_Y))
    player1 = PlayerState.from_config(config)
    player2 = PlayerState.from_config(config)

    movement_intent = MovementIntent(
        dx=1,
        dy=0,
    )

    move_player(player_state=player1, movement_intent=movement_intent, speed=SPEED, delta_time=1)

    assert player1.current_position == (940.0, 100.0)
    assert player2.current_position == (640.0, 100.0)


@pytest.mark.parametrize(
    "frequency",
    [
        pytest.param(30, id="30-hertz"),
        pytest.param(60, id="60-hertz"),
        pytest.param(120, id="120-hertz"),
        pytest.param(144, id="144-hertz"),
    ],
)
@pytest.mark.parametrize(
    ("movement", "expected"),
    [
        pytest.param(
            direction,
            expected,
            id=f"move-{direction}",
        )
        for direction, (_, (expected)) in MOVEMENT_MAPPING.items()
        if direction != "stationary"
    ],
)
def test_one_second_of_continuous_movement(
    frequency: int,
    movement: str,
    expected: tuple[float, float],
    player: PlayerState,
) -> None:
    movement_intent = MovementIntent(
        dx=MOVEMENT_MAPPING[movement][0][0],
        dy=MOVEMENT_MAPPING[movement][0][1],
    )

    for _t in range(frequency):
        move_player(
            player_state=player,
            movement_intent=movement_intent,
            speed=SPEED,
            delta_time=1 / frequency,
        )

    end_x, end_y = player.current_position
    displacement = hypot(end_x - START_X, end_y - START_Y)

    assert displacement == pytest.approx(SPEED)
    assert player.current_position == pytest.approx(expected)


@pytest.mark.parametrize(
    ("speed", "delta", "expected"),
    [
        pytest.param(100.0, 1.0, 100.0, id="100-speed-1-second"),
        pytest.param(150.0, 0.5, 75.0, id="150-speed-0.5-second"),
        pytest.param(337.5, 2.0, 675.0, id="337.5-speed-2-second"),
        pytest.param(300.0, 1 / 60, 5.0, id="300-speed-1_60-second"),
        pytest.param(0.5, 0.1, 0.05, id="0_5-speed-0_1-second"),
    ],
)
def test_configurable_movement_speed_and_time_produce_expected(
    speed: float,
    delta: float,
    expected: float,
    player: PlayerState,
) -> None:
    movement_intent = MovementIntent(
        dx=1,
        dy=1,
    )

    move_player(player_state=player, movement_intent=movement_intent, speed=speed, delta_time=delta)

    end_x, end_y = player.current_position
    displacement = hypot(end_x - START_X, end_y - START_Y)

    assert displacement == pytest.approx(expected)
