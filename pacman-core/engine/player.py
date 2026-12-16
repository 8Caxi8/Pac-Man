"""The player: position, direction, score and lives."""
from .map import Map


class PlayerError(Exception):
    """Raised when the player gets an invalid position or value."""


class Player:
    """Pac-Man, moving one cell at a time through the maze."""

    def __init__(self, pos: tuple[int, int], map: Map) -> None:
        """Create a player that is standing still.

        Args:
            pos: The starting (x, y) cell.
            map: The maze the player moves in.

        Raises:
            ValueError: If map is not a Map.
            PlayerError: If pos is not a valid open cell.
        """
        self._score = 0
        self._lives = 3

        if not isinstance(map, Map):
            raise ValueError(f"Wrong map type: {map.__class__}")
        self._map = map

        if len(pos) != 2:
            raise PlayerError("Position must have exactly 2 values, "
                              f"got {pos}")
        self.set_position(*pos, map)

        self.set_direction()

    def set_direction(self, direction: tuple[int, int] | None = None) -> None:
        """Set the direction as (dx, dy), or None to stop."""
        self._direction = direction

    def set_position(self, x: int, y: int, map: Map) -> None:
        """Place the player on a cell.

        Raises:
            PlayerError: If the cell is outside the maze or closed off.
        """
        mx = map.get_width()
        my = map.get_height()

        try:

            if not map.in_bounds((x, y)) or not map.neighbors((x, y)):
                raise ValueError

        except ValueError:
            raise PlayerError(f"Invalid player coordinates ({x}, {y}) "
                              f"to map ({mx}, {my})")

        self._position = (x, y)

    def move(self) -> None:
        """Move one step in the current direction, or stop at a wall."""
        if not self._direction:
            return

        neighbors = self._map.neighbors(self._position)
        target = (
            self._position[0] + self._direction[0],
            self._position[1] + self._direction[1],
        )

        if target not in neighbors:
            self.set_direction()
            return

        self._position = target

    def add_score(self, points: int) -> None:
        """Add points to the score.

        Raises:
            ValueError: If points is negative.
        """
        if points < 0:
            raise PlayerError(f"Points cannot be negative: {points}")
        self._score += points

    def add_lives(self, change: int) -> None:
        """Add lives, or remove them with a negative number.

        Raises:
            PlayerError: If change is not a whole number.
        """
        if not isinstance(change, int):
            raise PlayerError(f"Value {change} not a valid integer number.")

        self._lives += change

    def get_position(self) -> tuple[int, int]:
        """Return the current (x, y) cell."""
        return self._position

    def get_direction(self) -> tuple[int, int] | None:
        """Return the current (dx, dy) direction, or None if stopped."""
        return self._direction

    def get_score(self) -> int:
        """Return the score."""
        return self._score

    def get_lives(self) -> int:
        """Return the number of lives left."""
        return self._lives

    def is_alive(self) -> bool:
        """Return True while the player has lives left."""
        return self._lives > 0
