"""Town Healer & Hearth Sanctuary view."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast


class HealerView(Menu):
    """Restores HP for gold and reminds the player that Hearth resets automatically."""

    def __init__(self, game):
        super().__init__(game)
        self.status_message = "Your Hearth burns bright again simply by returning to town."
        self.rebuild()
        self.run()

    def rebuild(self):
        """Construct heal and back buttons."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        character = self.game.character
        heal_cost = character.healing_cost()
        needs_heal = character.current_health < character.effective_health_max()

        label = f"Mend Wounds ({heal_cost}g)" if needs_heal else "Already at Full HP"
        border_colors = (
            [colors.amber, colors.wheat_gold]
            if needs_heal
            else [colors.cool_grey, colors.grey]
        )
        text_colors = (
            (colors.mist_white, colors.wheat_gold)
            if needs_heal
            else (colors.stone_grey, colors.light_concrete)
        )
        TownButton(
            self.game,
            (width / 2 - 150, 340),
            text=label,
            wh=(300, 58),
            border_colors=border_colors,
            text_colors=text_colors,
            on_click=self._heal,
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

    def _heal(self):
        character = self.game.character
        if character.current_health >= character.effective_health_max():
            self.status_message = "Your wounds are already mended."
            return
        cost = character.healing_cost()
        if not character.spend_gold(cost):
            self.status_message = f"You need {cost} gold for healing."
            return
        character.restore_health()
        self.game.save_manager.save(character)
        self.status_message = "The sanctuary restores your vitality completely."
        self.rebuild()

    def _close(self):
        self.running = False

    def render(self):
        """Draw sanctuary info panel, status toast, and controls."""
        draw_backdrop(self.game.fg)
        draw_header(
            self.game.fg,
            self.game,
            "Healer's Sanctuary",
            "Tend your wounds and rekindle your Hearth before the next descent.",
        )
        panel_rect = pygame.Rect(self.game.width() / 2 - 300, 175, 600, 130)
        draw_panel(self.game.fg, panel_rect)

        character = self.game.character
        hp_line = (
            f"Health: {int(character.current_health)} / {character.effective_health_max()}"
        )
        hearth_line = (
            f"Hearth: {int(character.current_hearth)} / {character.effective_hearth_max()} "
            "(Reset in town)"
        )
        hp_surf = fonts["2"].render(hp_line, self.game.antialiasing, colors.mist_white)
        hearth_surf = fonts["caption1"].render(hearth_line, self.game.antialiasing, colors.amber)
        self.game.fg.blit(
            hp_surf,
            hp_surf.get_rect(center=(panel_rect.centerx, panel_rect.y + 42)),
        )
        self.game.fg.blit(
            hearth_surf,
            hearth_surf.get_rect(center=(panel_rect.centerx, panel_rect.y + 88)),
        )

        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
