"""Town upgrades view (excludes blacksmith, cauldron, siege/army, and town council)."""

import pygame

from src.core import balance
from src.core.config import fonts
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast


class UpgradesView(Menu):
    """Lets the player invest gold into persistent town building ranks."""

    def __init__(self, game):
        super().__init__(game)
        self.status_message = ""
        self.rebuild()
        self.run()

    def rebuild(self):
        """Construct upgrade cards and Back button."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        character = self.game.character

        for index, (key, spec) in enumerate(balance.TOWN_UPGRADES.items()):
            rank = character.town_upgrades.get(key, 0)
            row_y = 152 + index * 102
            if rank >= spec["max_level"]:
                label = "MAX"
                border_colors = [colors.cool_grey, colors.grey]
                text_colors = (colors.stone_grey, colors.light_concrete)
            else:
                cost = balance.upgrade_cost(key, rank)
                label = f"Upgrade ({cost}g)"
                border_colors = [colors.amber, colors.wheat_gold]
                text_colors = (colors.mist_white, colors.wheat_gold)
            TownButton(
                self.game,
                (width - 260, row_y + 18),
                text=label,
                wh=(196, 50),
                border_colors=border_colors,
                text_colors=text_colors,
                on_click=lambda k=key: self._upgrade(k),
                groups=[self.comps, self.hudlayer],
            )

        TownButton(
            self.game,
            (width - 230, height - 74),
            text="Back to Town",
            wh=(190, 48),
            on_click=self._close,
            groups=[self.comps, self.hudlayer],
        )

    def _upgrade(self, upgrade_key):
        character = self.game.character
        spec = balance.TOWN_UPGRADES[upgrade_key]
        current = character.town_upgrades.get(upgrade_key, 0)
        if current >= spec["max_level"]:
            self.status_message = f"{spec['name']} is already at max rank."
            return
        cost = balance.upgrade_cost(upgrade_key, current)
        if not character.purchase_upgrade(upgrade_key):
            self.status_message = f"Need {cost} gold to upgrade {spec['name']}."
            return
        self.game.save_manager.save(character)
        self.status_message = f"{spec['name']} upgraded to Rank {current + 1}!"
        self.rebuild()

    def _close(self):
        self.running = False

    def render(self):
        """Draw upgrade panels with current ranks and effects."""
        draw_backdrop(self.game.fg)
        draw_header(
            self.game.fg,
            self.game,
            "Town Guild & Upgrades",
            "Permanent investments shared across all future cavern runs.",
        )

        width = self.game.width()
        character = self.game.character
        for index, (key, spec) in enumerate(balance.TOWN_UPGRADES.items()):
            rank = character.town_upgrades.get(key, 0)
            row_rect = pygame.Rect(46, 148 + index * 102, width - 92, 86)
            draw_panel(self.game.fg, row_rect, bg_color=(28, 25, 34, 220))
            title = f"{spec['name']}   [Rank {rank}/{spec['max_level']}]"
            title_surf = fonts["2"].render(title, self.game.antialiasing, colors.wheat_gold)
            desc_surf = fonts["caption1"].render(
                spec["description"],
                self.game.antialiasing,
                colors.light_concrete,
            )
            self.game.fg.blit(title_surf, (row_rect.x + 20, row_rect.y + 12))
            self.game.fg.blit(desc_surf, (row_rect.x + 20, row_rect.y + 48))

        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
