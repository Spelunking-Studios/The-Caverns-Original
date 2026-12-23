"""JSON settings persistence with one-time migration from legacy pickle saves."""

import json
import os
import pickle

from src.core import config
from src.core import input as game_input

# Map legacy camelCase/SCREAMING_CASE keys to current snake_case config fields.
_LEGACY_KEY_MAP = {
    "musicVolume": "music_volume",
    "fxVolume": "fx_volume",
    "SHOWFPS": "SHOW_FPS",
    "joystickDisabled": "joystick_disabled",
    "LOADING_SCREEN_SHOWN_BEFORE": "LOADING_SCREEN_SHOWN_BEFORE",
}

_ALLOWED_FIELDS = (
    "music_volume",
    "fx_volume",
    "aalias",
    "SHOW_FPS",
    "joystick_disabled",
    "LOADING_SCREEN_SHOWN_BEFORE",
    "GAME_STATE",
    "SETTINGS",
)


def default_progress():
    """Return a fresh copy of the default game progress dictionary."""
    return {
        "save_point": None,
        "chests_opened": [],
        "notes_collected": [],
        "events_triggered": [],
    }


def _apply_data(data):
    """Apply normalized settings keys onto `src.core.config`."""
    for key, value in data.items():
        normalized = _LEGACY_KEY_MAP.get(key, key)
        if normalized in _ALLOWED_FIELDS:
            if normalized == "SETTINGS" and isinstance(value, dict):
                mode = value.get("display_mode")
                if isinstance(mode, list) and len(mode) == 2:
                    value = dict(value)
                    value["display_mode"] = tuple(mode)
            setattr(config, normalized, value)


def _read_legacy_pickle(path):
    """Read legacy `game.store` pickle file if present."""
    if not path or not os.path.isfile(path):
        return {}
    try:
        with open(path, "rb") as save_handle:
            data = pickle.load(save_handle)
        return data if isinstance(data, dict) else {}
    except (OSError, pickle.PickleError, ValueError, EOFError):
        return {}


def load_save(file_path=None):
    """Load persisted settings from JSON, migrating legacy `game.store` once."""
    json_path = (
        config.SETTINGS_FILE
        if file_path is None or file_path == config.SAVE_FILE
        else file_path
    )
    print("Loading settings...")

    if config.DEBUG and not config.DebugState.load_save:
        config.GAME_STATE = {}
        config.SETTINGS = {}
        return {}

    if os.path.isfile(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            _apply_data(data)
            game_input.refresh_joysticks()
            return data
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"Failed to read settings JSON ({exc}); using defaults.")

    # Fall back to one-time migration from legacy game.store pickle.
    legacy = _read_legacy_pickle(config.SAVE_FILE)
    if legacy:
        _apply_data(legacy)
        game_input.refresh_joysticks()
        return legacy

    print("No Settings File")
    config.GAME_STATE = {}
    config.SETTINGS = {}
    return {}


def save_data(file_path, game, wipe=False):
    """Persist display, audio, and input settings to JSON."""
    json_path = (
        config.SETTINGS_FILE
        if file_path is None or file_path == config.SAVE_FILE
        else file_path
    )
    mode = game.display.get_mode()
    payload = {
        "music_volume": game.mixer.music_volume,
        "fx_volume": game.mixer.fx_volume,
        "aalias": game.antialiasing,
        "SHOW_FPS": game.show_fps,
        "joystick_disabled": game.joystick_disabled,
        "LOADING_SCREEN_SHOWN_BEFORE": game.loading_screen_shown_before,
        "SETTINGS": {"display_mode": list(mode) if mode else None},
    }

    if wipe:
        print("Wiping settings game state")

    with open(json_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
