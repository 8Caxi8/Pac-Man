"""Ghosts: their states, timers and movement."""
import random
from enum import Enum
from .strategies import (GhostStrategy, AgressorStrategy, AmbusherStrategy,
                         WandererStrategy, UnpredictableStrategy)
from .map import Map

RESPAWN_TICKS = 25
MAX_SCALED_LEVEL = 10
CHASE_TICKS = (8, 16)
SCATTER_TICKS = (30, 40)
FLEE_CHOICES = 5


class GhostError(Exception):
    """Raised when a ghost gets an invalid state, strategy or cell."""


class Strategy(Enum):
    """The four ghost personalities."""

    AGRESSOR = "Agressor"
    AMBUSHER = "Ambusher"
    UNPREDICTABLE = "Unpredictable"
    WANDERER = "Wanderer"


class State(Enum):
    """What a ghost is currently doing."""

    CHASE = "Chase"
    SCATTER = "Scatter"
    FRIGHTENED = "Frightened"
    EATEN = "Eaten"


class Ghost():
    """A ghost that moves one cell at a time through the maze."""

    def __init__(self, strategy: Strategy,
                 home: tuple[int, int],
                 map: Map,
                 level: int = 1) -> None:
        """Create a ghost on its home cell, in the CHASE state.

        Args:
            strategy: The personality used while chasing.
            home: The (x, y) cell where the ghost starts and respawns.
            map: The maze the ghost moves in.
            level: The current level, starting at 1. Higher levels chase
                for longer and scatter for less time.
        """
        self._strategy = strategy
        self._home = home
        self._position = self._home
        self._map = map
        self._level: int = min(level, MAX_SCALED_LEVEL)
        self._rng = random.Random()
        self._respawn_ticks = 0
        self._mode_ticks = 0
        self._scatter_target = home
        self._flee_target: tuple[int, int] | None = None
        self._set_strategy(strategy)
        self.change_state(State.CHASE)

    def _set_strategy(self, strategy: Strategy) -> None:
        """Create the chase behaviour that matches the strategy.

        Raises:
            GhostError: If the strategy is unknown.
        """
        self._behaviour: GhostStrategy

        match strategy:
            case Strategy.AGRESSOR:
                self._behaviour = AgressorStrategy(self._map, self._home)
            case Strategy.AMBUSHER:
                self._behaviour = AmbusherStrategy(self._map, self._home)
            case Strategy.UNPREDICTABLE:
                self._behaviour = UnpredictableStrategy(self._map, self._home)
            case Strategy.WANDERER:
                self._behaviour = WandererStrategy(self._map, self._home)
            case _:
                raise GhostError(f"Unknown strategy: {strategy}")

    def move(self, game_state: dict[str, tuple[int, int]]) -> None:
        """Move one step according to the current state.

        Args:
            game_state: Positions used by the strategies: pos, player_pos,
                player_dir and blinky_pos.
        """
        match self._state:
            case State.EATEN:
                if self._position == self._home and self._respawn_ticks <= 0:
                    self.change_state(State.CHASE)
                    return self.move(game_state)

                self._position = self._behaviour.return_home(self._position)
                self._respawn_ticks -= 1

            case State.SCATTER:
                if self._position == self._scatter_target:
                    self._scatter_target = self._pick_scatter_target()

                self._position = self._map.next_step_toward(
                    self._position, self._scatter_target) or self._position

                self._mode_ticks -= 1
                if self._mode_ticks <= 0:
                    self.change_state(State.CHASE)

            case State.FRIGHTENED:
                self._flee(game_state["player_pos"])

            case State.CHASE:
                self._position = self._behaviour.move(**game_state)

                self._mode_ticks -= 1
                if self._mode_ticks <= 0:
                    self.change_state(State.SCATTER)

    def _pick_scatter_target(self) -> tuple[int, int]:
        """Return a random open cell that is not a corner."""
        cells = self._map.get_pacgums() - {self._position}
        return self._rng.choice(list(cells)) if cells else self._position

    def _flee(self, player_pos: tuple[int, int]) -> None:
        """Take one step away from the player, or toward home if trapped."""
        path: list[tuple[int, int]] = []
        if self._flee_target is not None:
            path = self._map.shortest_path(self._position, self._flee_target)

        # Choose again on arrival, or if the player is now in the way.
        if not path or player_pos in path:
            self._flee_target = self._pick_flee_target(player_pos)
            if self._flee_target is None:
                self._position = self._behaviour.return_home(self._position)
                return
            path = self._map.shortest_path(self._position, self._flee_target)

        self._position = path[0]

    def _pick_flee_target(
            self, player_pos: tuple[int, int]) -> tuple[int, int] | None:
        """Return the farthest of a few random cells with a safe path.

        Args:
            player_pos: The player's current cell.

        Returns:
            The chosen cell, or None if the player blocks every path.
        """
        cells = list(self._map.get_pacgums() - {self._position})
        choices = self._rng.sample(cells, min(FLEE_CHOICES, len(cells)))
        choices.sort(
            key=lambda cell: abs(cell[0] - player_pos[0]) +
            abs(cell[1] - player_pos[1]),
            reverse=True,
        )
        for cell in choices:
            path = self._map.shortest_path(self._position, cell)
            if path and player_pos not in path:
                return cell
        return None

    def change_state(self, state: State) -> None:
        """Switch to a new state and start its timer.

        Args:
            state: The state to switch to.

        Raises:
            GhostError: If state is not a State.
        """
        if not isinstance(state, State):
            raise GhostError(f"Unknown state: {state}")

        if state is State.EATEN:
            self._respawn_ticks = RESPAWN_TICKS

        elif state is State.CHASE:
            low, high = CHASE_TICKS
            self._mode_ticks = self._rng.randint(low + 2 * self._level,
                                                 high + 2 * self._level)

        elif state is State.SCATTER:
            low, high = SCATTER_TICKS
            self._mode_ticks = self._rng.randint(low - 2 * self._level,
                                                 high - 2 * self._level)
            self._scatter_target = self._pick_scatter_target()

        elif state is State.FRIGHTENED:
            self._flee_target = None

        self._state = state

    def get_state(self) -> State:
        """Return the current state."""
        return self._state

    def get_position(self) -> tuple[int, int]:
        """Return the current (x, y) cell."""
        return self._position
