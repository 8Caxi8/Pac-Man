"""The maze: walls, pacgums and shortest paths."""
from collections import deque


class MapError(Exception):
    """Raised when the maze is empty or not rectangular."""


class Map:
    """A maze stored as rows of wall values.

    Each cell is a number whose bits say which sides have a wall:
    N=1, E=2, S=4, W=8. A value of 15 is a solid block.
    """

    N: int = 0
    E: int = 1
    S: int = 2
    W: int = 3

    DIRS: list[tuple[int, int, int]] = [
        (0, -1, N),
        (1,  0, E),
        (0,  1, S),
        (-1, 0, W),
    ]

    def __init__(self, maze: list[list[int]]) -> None:
        """Validate the maze and place the pacgums.

        Args:
            maze: The wall values, read as maze[y][x].

        Raises:
            MapError: If the maze is empty or not rectangular.
        """
        if not maze or not maze[0]:
            raise MapError("Maze cannot be empty!")

        self._check_maze(maze)
        self.generate_pacgums()

    def _check_maze(self, maze: list[list[int]]) -> None:
        """Store the maze and its size if every row has the same width.

        Raises:
            MapError: If a row has a different width.
        """
        self._width = len(maze[0])
        self._height = len(maze)
        for row in maze:
            if len(row) != self._width:
                raise MapError("Every Row should have the same width: found "
                               f"{len(row)} for a maze with "
                               f"width={self._width}")
        self._maze = maze

    def generate_pacgums(self) -> None:
        """Put super-pacgums in the corners, pacgums in other open cells."""
        self._pacgums = set()
        self._superpacgums = set()
        corners = {
            (0, 0),
            (self._width - 1, 0),
            (0, self._height - 1),
            (self._width - 1, self._height - 1)
        }

        for x in range(self._width):
            for y in range(self._height):
                if self._maze[y][x] == 15:
                    continue

                if (x, y) in corners:
                    self._superpacgums.add((x, y))
                    continue

                self._pacgums.add((x, y))

    def shortest_path(self,
                      pos: tuple[int, int],
                      target: tuple[int, int]) -> list[tuple[int, int]]:
        """Find the shortest path between two cells (breadth-first search).

        Args:
            pos: The starting cell.
            target: The cell to reach.

        Returns:
            The cells to walk through, without pos and ending with target.
            Empty if already there or if target cannot be reached.
        """
        queue: deque[tuple[int, int]] = deque([pos])
        parent: dict[tuple[int, int], tuple[int, int] | None] = {pos: None}

        while queue:
            cell = queue.popleft()

            if cell == target:
                path: list[tuple[int, int]] = []
                current: tuple[int, int] | None = cell
                while current is not None:
                    path.append(current)
                    current = parent[current]
                path.reverse()
                return path[1:]

            for neighbor in self.neighbors(cell):
                if neighbor not in parent:
                    parent[neighbor] = cell
                    queue.append(neighbor)

        return []

    def next_step_toward(self,
                         pos: tuple[int, int],
                         target: tuple[int, int]) -> tuple[int, int] | None:
        """Find the first step of the shortest path to target.

        Args:
            pos: The starting cell.
            target: The cell to reach.

        Returns:
            The next cell, pos itself if already there, or None if the
            target cannot be reached.
        """
        if pos == target:
            return pos

        path = self.shortest_path(pos, target)
        return path[0] if path else None

    def is_wall(self, pos: tuple[int, int], direction: int) -> bool:
        """Return True if the cell has a wall on that side (N, E, S or W)."""
        x, y = pos
        return bool(self._maze[y][x] & (1 << direction))

    def in_bounds(self, pos: tuple[int, int]) -> bool:
        """Return True if the cell is inside the maze."""
        x, y = pos
        return 0 <= x < self._width and 0 <= y < self._height

    def neighbors(self, pos: tuple[int, int]) -> list[tuple[int, int]]:
        """Return the cells reachable in one step from pos."""
        result = []
        for dx, dy, direction in self.DIRS:
            nx, ny = dx + pos[0], dy + pos[1]
            if self.in_bounds((nx, ny)) and not self.is_wall(pos, direction):
                result.append((nx, ny))
        return result

    def get_width(self) -> int:
        """Return the number of columns."""
        return self._width

    def get_height(self) -> int:
        """Return the number of rows."""
        return self._height

    def get_pacgums(self) -> set[tuple[int, int]]:
        """Return every open cell that is not a corner."""
        return self._pacgums

    def get_superpacgums(self) -> set[tuple[int, int]]:
        """Return the open corner cells."""
        return self._superpacgums
