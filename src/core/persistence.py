"""Save-file persistence with backward compatibility for legacy save keys."""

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

DEFAULT_PROGRESS = {
    "save_point": None,
    "chests_opened": [],
    "notes_collected": [],
    "events_triggered": [],
}


def default_progress():
    """Return a fresh copy of the default game progress dictionary."""
    return {
        "save_point": None,
        "chests_opened": [],
        "notes_collected": [],
        "events_triggered": [],
    }


def load_save(file_path=None):
    """Load persisted settings and game state from disk into config."""
    target = file_path or config.SAVE_FILE
    print("Loading save file...")

    try:
        if config.DEBUG and not config.DebugState.load_save:
            raise FileNotFoundError

        with open(target, "rb") as save_handle:
            data = pickle.load(save_handle)

        for key, value in data.items():
            normalized_key = _LEGACY_KEY_MAP.get(key, key)
            if normalized_key in (
                "music_volume",
                "fx_volume",
                "aalias",
                "SHOW_FPS",
                "joystick_disabled",
                "LOADING_SCREEN_SHOWN_BEFORE",
                "GAME_STATE",
                "SETTINGS",
            ):
                setattr(config, normalized_key, value)

        game_input.refresh_joysticks()
        return data
    except FileNotFoundError:
        print("No Save File")
        config.GAME_STATE = {}
        config.SETTINGS = {}
        return {}


def save_data(file_path, game, wipe=False):
    """Persist current settings and player progress to disk."""
    save_dict = {
        "music_volume": game.mixer.music_volume,
        "fx_volume": game.mixer.fx_volume,
        "aalias": game.antialiasing,
        "SHOW_FPS": game.show_fps,
        "joystick_disabled": game.joystick_disabled,
        "LOADING_SCREEN_SHOWN_BEFORE": game.loading_screen_shown_before,
        "GAME_STATE": {},
        "SETTINGS": {"display_mode": game.display.get_mode()},
    }

    if not wipe and getattr(game, "player", None) is not None:
        player = game.player
        save_dict["GAME_STATE"] = {
            "progress": game.progress,
            "player_inventory": player.inventory.serialize(),
            "player_equipped_weapon": getattr(player.slot1, "id", None),
            "player_equipped_weapon2": getattr(player.slot2, "id", None),
            "player_equipped_equipment": getattr(player.slot2, "id", None),
        }
    elif wipe:
        print("Wiping the save")

    with open(file_path, "wb") as save_handle:
        pickle.dump(save_dict, save_handle)
