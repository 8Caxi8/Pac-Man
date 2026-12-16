"""Chase behaviours: how each ghost chooses its next cell."""
from abc import ABC, abstractmethod
from .map import Map


class GhostStrategy(ABC):
    """Base class for every ghost behaviour."""

    def __init__(self, map: Map, home: tuple[int, int]) -> None:
        """Store the maze and the ghost's home cell."""
        self._map = map
        self._home = home

    @abstractmethod
    def move(self, pos: tuple[int, int],
             player_pos: tuple[int, int],
             **kwargs: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell for a ghost standing on pos.

        Args:
            pos: The ghost's current cell.
            player_pos: The player's current cell.
            **kwargs: Extra positions that only some strategies use.
        """

    def return_home(self, pos: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell on the shortest path home."""
        return self._map.next_step_toward(pos, self._home) or pos


class AgressorStrategy(GhostStrategy):
    """Chases the player directly (Blinky)."""

    def move(self, pos: tuple[int, int],
             player_pos: tuple[int, int],
             **kwargs: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell toward the player."""
        return self._map.next_step_toward(pos, player_pos) \
            or self._map.next_step_toward(pos, self._home) \
            or pos


class AmbusherStrategy(GhostStrategy):
    """Aims ahead of the player to cut them off (Pinky)."""

    def move(self, pos: tuple[int, int],
             player_pos: tuple[int, int],
             player_dir: tuple[int, int] = (0, 0),
             **kwargs: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell toward 4 cells ahead of the player."""
        tx = player_pos[0] + player_dir[0] * 4
        ty = player_pos[1] + player_dir[1] * 4
        target = (
            max(0, min(self._map.get_width() - 1, tx)),
            max(0, min(self._map.get_height() - 1, ty)),
        )
        return self._map.next_step_toward(pos, target) \
            or self._map.next_step_toward(pos, self._home) \
            or pos


class UnpredictableStrategy(GhostStrategy):
    """Aims using both the player and the Agressor (Inky)."""

    def move(self, pos: tuple[int, int],
             player_pos: tuple[int, int],
             player_dir: tuple[int, int] = (0, 0),
             blinky_pos: tuple[int, int] = (0, 0),
             **kwargs: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell toward a point opposite the Agressor.

        The target is the Agressor's position mirrored around the cell 2
        steps ahead of the player.
        """
        pivot_x = player_pos[0] + player_dir[0] * 2
        pivot_y = player_pos[1] + player_dir[1] * 2
        target = (
            max(0, min(self._map.get_width() - 1,
                       2 * pivot_x - blinky_pos[0])),
            max(0, min(self._map.get_height() - 1,
                       2 * pivot_y - blinky_pos[1])),
        )
        return self._map.next_step_toward(pos, target) \
            or self._map.next_step_toward(pos, self._home) \
            or pos


class WandererStrategy(GhostStrategy):
    """Chases from far away but goes home when close (Clyde)."""

    CHASE_RADIUS: int = 8

    def move(self, pos: tuple[int, int],
             player_pos: tuple[int, int],
             **kwargs: tuple[int, int]) -> tuple[int, int]:
        """Return the next cell toward the player, or home if close."""
        dist = abs(pos[0] - player_pos[0]) + abs(pos[1] - player_pos[1])
        target = player_pos if dist > self.CHASE_RADIUS else self._home

        return self._map.next_step_toward(pos, target) \
            or self._map.next_step_toward(pos, self._home) \
            or pos
