from ..config import PlayerConfig, WorldConfig
from ..geometry import Bounds2D, clamp, get_coordinate_boundaries
from .player import PlayerState


def get_player_movement_bounds(world_config: WorldConfig, player_config: PlayerConfig) -> Bounds2D:
    return get_coordinate_boundaries(area=world_config, entity=player_config)


def enforce_boundary_constraints(state: PlayerState, bounds: Bounds2D) -> None:
    current_x, current_y = state.current_position

    new_x = clamp(current_x, bounds.min_x, bounds.max_x)
    new_y = clamp(current_y, bounds.min_y, bounds.max_y)

    state.x_position, state.y_position = new_x, new_y
