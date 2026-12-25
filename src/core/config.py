"""Global configuration, asset path helpers, key bindings, and font loading."""

import os
import platform
import sys

import pygame

TITLE = "The Caverns"
LOADING_TEXT = [
    "A darkness has fallen upon this once beautiful land.",
    "What was once full of life is now permeated with the stench of death and decay",
    "Lake crystal clear and sky pure blue turned red by the smoke that chokes the air.",
    "Where there were once animals and people living in harmony,",
    "There are now only creatures of darkness infecting their forgotten home.",
    "Where there was once a great kingdon of dwarves, their halls filled with splendor,",
    "There is now only the remains of their dark and dusty halls...",
]
LOADING_SCREEN_SHOWN_BEFORE = False

DEBUG = False
DEBUG_PHYSICS = False
DEBUG_RENDER = False
USE_PROCEDURAL_CAVERNS = True
USE_CAVERN_SHADER = True
CAVERN_PIXEL_SCALE = 2.0


class DebugState:
    """Defines game behavior overrides when DEBUG mode is enabled."""

    stats = True
    all_items = False
    default_inventory = False
    load_save = True
    room = "room9"


IS_COMPILED = False
if "__nuitka_binary_dir" in globals():
    BASE_PATH = os.path.normpath(globals()["__nuitka_binary_dir"])
    IS_COMPILED = True
elif getattr(sys, "frozen", False):
    BASE_PATH = os.path.normpath(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)))
    IS_COMPILED = True
else:
    BASE_PATH = os.path.normpath(
        os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..")
    )

ASSETS_PATH = os.path.join(BASE_PATH, "assets")


def _resolve_save_file():
    """Return the platform-appropriate path for the save store."""
    if not IS_COMPILED:
        return os.path.join(BASE_PATH, "game.store")

    system = platform.system()
    if system == "Darwin":
        directory = os.path.join(
            os.path.expanduser("~"),
            "Library",
            "Application Support",
            "The Caverns",
        )
    elif system == "Linux":
        config_root = os.environ.get(
            "XDG_CONFIG_HOME",
            os.environ.get(
                "XDG_CONFIG_DIR",
                os.path.join(os.path.expanduser("~"), ".config"),
            ),
        )
        directory = os.path.join(config_root, "The Caverns")
    else:
        directory = os.path.join(os.getenv("APPDATA", os.path.expanduser("~")), "theCaverns")

    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "game.store")


SAVE_FILE = _resolve_save_file()
SETTINGS_FILE = os.path.join(os.path.dirname(SAVE_FILE), "settings.json")

CAM_LIMIT = False
SHOW_FPS = False
FPS = 60

DEFAULT_MUSIC_VOLUME = 1.0
DEFAULT_FX_VOLUME = 1.0
DEFAULT_ANTIALIASING = True

WIN_WIDTH, WIN_HEIGHT = 1024, 768
WIN_FLAGS = pygame.OPENGL | pygame.HWSURFACE | pygame.DOUBLEBUF

KEY_SET = {
    "start": pygame.K_s,
    "retry": [pygame.K_r],
    "toggle_cam": pygame.K_o,
    "map": pygame.K_m,
    "interact": pygame.K_SPACE,
    "right": [pygame.K_RIGHT, pygame.K_d],
    "left": [pygame.K_LEFT, pygame.K_a],
    "up": [pygame.K_UP, pygame.K_w],
    "down": [pygame.K_DOWN, pygame.K_s],
    "sprint": [pygame.K_RSHIFT, pygame.K_LSHIFT, pygame.K_SPACE],
    "fullscreen": pygame.K_f,
    "pause": pygame.K_p,
    "inventory": pygame.K_TAB,
}

# Defaults that may be overridden when a save file is loaded.
music_volume = DEFAULT_MUSIC_VOLUME
fx_volume = DEFAULT_FX_VOLUME
aalias = DEFAULT_ANTIALIASING
joystick_disabled = True
platformer = True

GAME_STATE = {}
SETTINGS = {}


def asset(*parts):
    """Return a path inside the assets directory."""
    return os.path.join(ASSETS_PATH, *parts)


def sound_asset(asset_name):
    """Return a path inside assets/sounds."""
    return os.path.join(ASSETS_PATH, "sounds", asset_name)


def font_asset(asset_name):
    """Return a path inside assets/fonts."""
    return os.path.join(ASSETS_PATH, "fonts", asset_name)


def tiled_asset(asset_name):
    """Return a path inside assets/Tiled."""
    return os.path.join(ASSETS_PATH, "Tiled", asset_name)


ICON_PATH = asset("logo.jpeg")
CURSOR_PATH = asset("ui/cursor-3.png")

_FONT_SPECS = {
    "title1": ("YuseiMagic-Regular.ttf", 42),
    "main-title1": ("gothic-pixel-font.ttf", 68),
    "subtitle1": ("YuseiMagic-Regular.ttf", 37),
    "2": ("YuseiMagic-Regular.ttf", 25),
    "credits-names": ("gothic-pixel-font.ttf", 32),
    "instruction-text": ("Darinia.ttf", 42),
    "3": ("gothic-pixel-font.ttf", 28),
    "title2": ("gothic-pixel-font.ttf", 52),
    "title3": ("gothic-pixel-font.ttf", 20),
    "menu1": ("YuseiMagic-Regular.ttf", 15),
    "menu2": ("Darinia.ttf", 15),
    "town-button": ("YuseiMagic-Regular.ttf", 21),
    "caption1": ("Darinia.ttf", 20),
    "effect1": ("YuseiMagic-Regular.ttf", 18),
    "effect2": ("Darinia.ttf", 18),
    "hover": ("YuseiMagic-Regular.ttf", 12),
    "gameover": ("gothic-pixel-font.ttf", 60),
    "victory": ("gothic-pixel-font.ttf", 72),
    "dialogue": ("gothic-pixel-font.ttf", 52),
    "tooltip": ("Darinia.ttf", 12),
    "label": ("Darinia.ttf", 12),
    "label+": ("Darinia.ttf", 14),
}


class FontRegistry:
    """Lazy-loading font cache that behaves like a read-only dictionary."""

    def __init__(self, specs):
        self._specs = specs
        self._loaded = {}
        self._custom = {}

    def _ensure_font_init(self):
        if not pygame.font.get_init():
            pygame.font.init()

    def get_custom(self, filename, size):
        """Return a cached pygame.font.Font for the given filename and size."""
        self._ensure_font_init()
        key = f"{filename}-{size}"
        if key not in self._custom:
            self._custom[key] = pygame.font.Font(font_asset(filename), size)
        return self._custom[key]

    def __getitem__(self, key):
        if key not in self._loaded:
            filename, size = self._specs[key]
            self._loaded[key] = self.get_custom(filename, size)
        return self._loaded[key]

    def get(self, key, default=None):
        if key in self._specs:
            return self[key]
        return default


fonts = FontRegistry(_FONT_SPECS)


def fgen(filename, size):
    """Generate or fetch a cached custom font."""
    return fonts.get_custom(filename, size)


def now():
    """Return elapsed milliseconds since pygame initialization."""
    return pygame.time.get_ticks()
