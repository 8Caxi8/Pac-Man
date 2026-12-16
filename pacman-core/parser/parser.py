"""Configuration file parser: JSON with comments, validated with defaults."""
import json
import re
import sys

MIN_SIZE = 10
MAX_SIZE = 61
DEFAULT_SIZE = 15

DEFAULTS: dict[str, object] = {
    "highscore_filename": "highscores.json",
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "levels": list(range(1, 11)),
}

# Allowed (minimum, maximum) for each whole-number key.
LIMITS: dict[str, tuple[int, int]] = {
    "lives": (1, 99),
    "pacgum": (0, 100),
    "points_per_pacgum": (0, 10_000),
    "points_per_super_pacgum": (0, 10_000),
    "points_per_ghost": (0, 10_000),
    "seed": (0, 2_000_000_000),
    "level_max_time": (1, 3_600),
}


class ParserError(Exception):
    """Raised when the configuration file cannot be used at all."""


def _remove_comments(content: str) -> str:
    """Remove #, // and /* */ comments that are outside strings."""
    # Strings are matched first and kept, so "a#b" is not changed.
    return re.sub(
        r'("(?:\\.|[^"\\])*")|/\*.*?\*/|(?:#|//)[^\n]*',
        lambda match: match.group(1) or '',
        content,
        flags=re.DOTALL,
    )


def _read_config(path: str) -> dict[str, object]:
    """Read the file and return its JSON object.

    Raises:
        ParserError: If the file is unreadable or is not a JSON object.
    """
    try:
        with open(path, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        raise ParserError(f"Config file not found: {path}")
    except UnicodeDecodeError:
        raise ParserError(f"Config file is not valid UTF-8 text: {path}")
    except OSError as e:
        raise ParserError(f"Cannot read config file {path}: {e.strerror}")

    try:
        data = json.loads(_remove_comments(content))
    except (ValueError, RecursionError) as e:
        raise ParserError(f"Invalid JSON in config: {e}")

    if not isinstance(data, dict):
        raise ParserError("Config must be a JSON object: { ... }")
    return data


def _check_int(name: str, value: object, default: int,
               limits: tuple[int, int]) -> int:
    """Return value if it is an int within limits, otherwise the default."""
    low, high = limits
    if (isinstance(value, int) and not isinstance(value, bool)
            and low <= value <= high):
        return value
    print(f"Invalid value for '{name}' (expected a whole number from "
          f"{low} to {high}), using default: {default}")
    return default


def _check_levels(value: object) -> object:
    """Return the levels with every invalid maze size replaced."""
    default = DEFAULTS["levels"]
    if not isinstance(value, list) or not value:
        print("Invalid value for 'levels' (expected a non-empty list), "
              f"using default: {default}")
        return default

    if len(value) < 10:
        print("Invalid number of 'levels' (expected at least 10 levels), "
              f"using default: {default}")
        return default

    levels: list[dict[str, int]] = []
    for number, level in enumerate(value, start=1):
        if not isinstance(level, dict):
            print(f"Invalid level {number} (expected width and height), "
                  f"using default: {DEFAULT_SIZE}x{DEFAULT_SIZE}")
            level = {"width": DEFAULT_SIZE, "height": DEFAULT_SIZE}
        levels.append({
            side: _check_int(f"level {number} {side}", level.get(side),
                             DEFAULT_SIZE, (MIN_SIZE, MAX_SIZE))
            for side in ("width", "height")
        })
    return levels


def _check_value(key: str, value: object) -> object:
    """Validate one configuration value according to its key."""
    default = DEFAULTS[key]
    if key == "levels":
        return _check_levels(value)
    if isinstance(default, int):
        return _check_int(key, value, default, LIMITS[key])
    if isinstance(value, str) and value.strip():
        return value
    print(f"Invalid value for '{key}' (expected text), "
          f"using default: {default}")
    return default


def parser(path: str | None = None) -> dict[str, object]:
    """Load and validate the configuration file.

    Args:
        path: The config file. If None, it is read from the command line.

    Returns:
        The configuration, with a safe value for every known key.

    Raises:
        ParserError: If the arguments or the file cannot be used.
    """
    if path is None:
        args = sys.argv[1:]
        if len(args) != 1:
            raise ParserError(
                "Exactly one argument expected: the configuration file")
        path = args[0]

    data = _read_config(path)
    config: dict[str, object] = {}
    for key, default in DEFAULTS.items():
        if key in data:
            config[key] = _check_value(key, data[key])
        else:
            print(f"Missing key '{key}', using default: {default}")
            config[key] = default
    return config
