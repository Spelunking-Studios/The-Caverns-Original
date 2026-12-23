"""Town character sheet view for viewing progression and spending skill points."""

import pygame

from src.core import balance
from src.core.config import fonts
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast


class CharacterView(Menu):
    """Displays persistent hero stats, run record, and skill-point allocation."""

    def __init__(self, game):
        super().__init__(game)
        self.status_message = ""
        self.rebuild()
        self.run()

    def rebuild(self):
        """Construct stat allocation buttons and Back button."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        character = self.game.character

        for index, (stat_key, increment) in enumerate(balance.STAT_UPGRADE_AMOUNTS.items()):
            row_y = 198 + index * 60
            has_points = character.skill_points > 0
            border_colors = (
                [colors.amber, colors.wheat_gold]
                if has_points
                else [colors.cool_grey, colors.grey]
            )
            text_colors = (
                (colors.mist_white, colors.wheat_gold)
                if has_points
                else (colors.stone_grey, colors.light_concrete)
            )
            TownButton(
                self.game,
                (width / 2 + 120, row_y),
                text=f"+{increment}",
                wh=(104, 44),
                border_colors=border_colors,
                text_colors=text_colors,
                on_click=lambda key=stat_key: self._spend_point(key),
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

    def _spend_point(self, stat_key):
        character = self.game.character
        if not character.spend_skill_point(stat_key):
            self.status_message = "No unspent skill points remaining."
            return
        self.game.save_manager.save(character)
        label = balance.STAT_LABELS[stat_key]
        amount = balance.STAT_UPGRADE_AMOUNTS[stat_key]
        self.status_message = f"{label} permanently increased by +{amount}."
        self.rebuild()

    def _close(self):
        self.running = False

    def render(self):
        """Draw permanent stats, XP bar text, run record, and skill buttons."""
        draw_backdrop(self.game.fg)
        character = self.game.character
        draw_header(
            self.game.fg,
            self.game,
            character.name,
            (
                f"XP: {character.xp}/{character.xp_to_next_level}   "
                f"Skill Points: {character.skill_points}   "
                f"Clears: {character.runs_completed}   "
                f"Defeats: {character.runs_failed}"
            ),
        )

        panel_rect = pygame.Rect(self.game.width() / 2 - 260, 145, 520, 425)
        draw_panel(self.game.fg, panel_rect)

        header = fonts["caption1"].render(
            f"Permanent Stats  (Unspent Points: {character.skill_points})",
            self.game.antialiasing,
            colors.wheat_gold,
        )
        self.game.fg.blit(header, (panel_rect.x + 28, panel_rect.y + 18))

        for index, (stat_key, label) in enumerate(balance.STAT_LABELS.items()):
            value = character.permanent_stats[stat_key]
            row_y = 205 + index * 60
            stat_surf = fonts["2"].render(
                f"{label}: {value}",
                self.game.antialiasing,
                colors.mist_white,
            )
            self.game.fg.blit(stat_surf, (panel_rect.x + 32, row_y))

        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
