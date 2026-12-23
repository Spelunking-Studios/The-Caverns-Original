"""Primary Grim Quest-style Town Hub menu connecting runs and meta-progression."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .character_view import CharacterView
from .healer_view import HealerView
from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast
from .shop_view import ShopView
from .upgrades_view import UpgradesView


class TownMenu(Menu):
    """UI hub between cavern runs; restores Hearth upon entry."""

    def __init__(self, game, status_message=""):
        super().__init__(game)
        self.action = None
        self.selected_depth = game.character.depth
        self.status_message = status_message or "Your Hearth is restored in the warmth of town."
        game.character.restore_hearth()
        game.save_manager.save(game.character)
        self.rebuild()
        self.run()

    def rebuild(self):
        """Construct the town navigation buttons."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        left_x = width / 2 - 330
        right_x = width / 2 + 50

        # Depth selector + main Enter Caverns call-to-action
        TownButton(
            self.game,
            (width / 2 - 190, 212),
            text="-",
            wh=(52, 48),
            on_click=lambda: self._shift_depth(-1),
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (width / 2 + 138, 212),
            text="+",
            wh=(52, 48),
            on_click=lambda: self._shift_depth(1),
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (width / 2 - 170, 276),
            text=f"Enter Caverns (Depth {self.selected_depth})",
            wh=(340, 62),
            colors=[(46, 22, 24, 215), (74, 30, 32, 235)],
            border_colors=[colors.coral_red, colors.orange_red],
            text_colors=(colors.peach_rose, colors.white),
            on_click=self._enter_cavern,
            groups=[self.comps, self.hudlayer],
        )

        # Town service grid (no blacksmith, cauldron, siege/army, or town council)
        TownButton(
            self.game,
            (left_x, 386),
            text="Supply Shop",
            wh=(280, 60),
            on_click=self._open_shop,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (right_x, 386),
            text="Healer & Hearth",
            wh=(280, 60),
            on_click=self._open_healer,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (left_x, 468),
            text="Guild & Upgrades",
            wh=(280, 60),
            on_click=self._open_upgrades,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (right_x, 468),
            text="Character",
            wh=(280, 60),
            on_click=self._open_character,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (width - 240, height - 74),
            text="Switch Character",
            wh=(204, 48),
            on_click=self._switch_character,
            groups=[self.comps, self.hudlayer],
        )

    def _shift_depth(self, delta):
        max_depth = max(1, self.game.character.depth)
        self.selected_depth = max(1, min(max_depth, self.selected_depth + delta))
        self.rebuild()

    def _enter_cavern(self):
        self.action = ("enter_cavern", self.selected_depth)
        self.running = False

    def _open_shop(self):
        ShopView(self.game)
        self.rebuild()

    def _open_healer(self):
        HealerView(self.game)
        self.rebuild()

    def _open_upgrades(self):
        UpgradesView(self.game)
        self.rebuild()

    def _open_character(self):
        CharacterView(self.game)
        self.rebuild()

    def _switch_character(self):
        self.game.save_manager.save(self.game.character)
        self.action = ("switch_character", None)
        self.running = False

    def render(self):
        """Draw header, mountain cavern entry panel, status toast, and buttons."""
        draw_backdrop(self.game.fg)
        character = self.game.character
        draw_header(
            self.game.fg,
            self.game,
            "Town Square",
            "Rest by the Hearth, gear up, and descend beneath the mountain.",
        )

        cavern_panel = pygame.Rect(self.game.width() / 2 - 260, 146, 520, 214)
        draw_panel(
            self.game.fg,
            cavern_panel,
            bg_color=(30, 22, 26, 225),
            border_color=colors.coral_red,
        )

        cavern_title = fonts["2"].render(
            "The Sealed Mountain Cavern",
            self.game.antialiasing,
            colors.peach_rose,
        )
        depth_label = fonts["caption1"].render(
            f"Depth {self.selected_depth}  /  Unlocked: {character.depth}",
            self.game.antialiasing,
            colors.mist_white,
        )
        self.game.fg.blit(
            cavern_title,
            cavern_title.get_rect(center=(cavern_panel.centerx, cavern_panel.y + 34)),
        )
        self.game.fg.blit(
            depth_label,
            depth_label.get_rect(center=(cavern_panel.centerx, cavern_panel.y + 88)),
        )

        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
