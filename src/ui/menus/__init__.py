"""Full-screen menu screens package."""

from .base import Menu
from .compendium import CompendiumMenu
from .credits import CreditsMenu
from .end_screens import game_over, victory_loop
from .main_menu import main
from .save_continue import SaveContinueMenu
from .settings import SettingsMenu

__all__ = [
    "CompendiumMenu",
    "CreditsMenu",
    "Menu",
    "SaveContinueMenu",
    "SettingsMenu",
    "game_over",
    "main",
    "victory_loop",
]
