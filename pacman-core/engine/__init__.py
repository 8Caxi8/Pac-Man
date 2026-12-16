"""Pac-Man engine: maze, player, ghosts and ghost strategies."""
__version__ = 1.4
from .ghost import Ghost # noqa
from .map import Map # noqa
from .strategies import ( # noqa
    GhostStrategy,
    AgressorStrategy,
    AmbusherStrategy,
    UnpredictableStrategy,
    WandererStrategy,
)
