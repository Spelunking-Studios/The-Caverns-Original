"""Character creation and multi-slot save selection menu."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.ui.widgets import TextInput, TownButton

from .base import Menu


class CharacterSelectMenu(Menu):
    """Lets the player choose an existing character save or create a new one."""

    def __init__(self, game):
        super().__init__(game)
        self.selected_character = None
        self.creating = False
        self.status_message = ""
        self.name_input = None
        self.rebuild()
        self.run()

    def rebuild(self):
        """Clear and rebuild widgets for either list mode or create mode."""
        self.comps.empty()
        self.hudlayer.empty()
        self.name_input = None

        center_x = self.game.width() / 2
        if self.creating:
            self._build_create_view(center_x)
        else:
            self._build_list_view(center_x)

    def _build_create_view(self, center_x):
        self.name_input = TextInput(
            self.game,
            (center_x - 190, 270),
            width=380,
            height=50,
            placeholder="Enter hero name...",
            on_submit=self._create_character,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (center_x - 190, 350),
            text="Create",
            wh=(180, 52),
            on_click=lambda: self._create_character(self.name_input.text),
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (center_x + 10, 350),
            text="Cancel",
            wh=(180, 52),
            on_click=self._cancel_create,
            groups=[self.comps, self.hudlayer],
        )

    def _build_list_view(self, center_x):
        characters = self.game.save_manager.list_characters()
        start_y = 175
        row_step = 76

        for index, character in enumerate(characters[:6]):
            row_y = start_y + index * row_step
            label = f"{character.name}  (Lv.{character.level}  Depth {character.depth})"
            TownButton(
                self.game,
                (center_x - 270, row_y),
                text=label,
                wh=(410, 58),
                on_click=lambda c=character: self._select_character(c),
                groups=[self.comps, self.hudlayer],
            )
            TownButton(
                self.game,
                (center_x + 155, row_y),
                text="Delete",
                wh=(115, 58),
                border_colors=[colors.coral_red, colors.orange_red],
                text_colors=(colors.peach_rose, colors.white),
                on_click=lambda cid=character.id: self._delete_character(cid),
                groups=[self.comps, self.hudlayer],
            )

        create_y = min(
            self.game.height() - 120,
            start_y + max(1, len(characters[:6])) * row_step + 12,
        )
        TownButton(
            self.game,
            (center_x - 140, create_y),
            text="New Character",
            wh=(280, 58),
            on_click=self._open_create,
            groups=[self.comps, self.hudlayer],
        )

    def _open_create(self):
        self.creating = True
        self.status_message = ""
        self.rebuild()

    def _cancel_create(self):
        self.creating = False
        self.status_message = ""
        self.rebuild()

    def _create_character(self, raw_name):
        name = raw_name.strip()
        if not name:
            self.status_message = "Please enter a name."
            return
        character = self.game.save_manager.create(name)
        self.selected_character = character
        self.running = False

    def _select_character(self, character):
        self.selected_character = character
        self.running = False

    def _delete_character(self, character_id):
        self.game.save_manager.delete(character_id)
        self.status_message = "Character deleted."
        self.rebuild()

    def render(self):
        """Draw header, empty-state hint, status message, and interactive widgets."""
        center_x = self.game.width() / 2
        overlay = pygame.Surface(self.game.size(), pygame.SRCALPHA)
        overlay.fill((12, 10, 18, 175))
        self.game.fg.blit(overlay, (0, 0))

        title = "Create Character" if self.creating else "Choose Your Delver"
        title_surf = fonts["title1"].render(title, self.game.antialiasing, colors.wheat_gold)
        self.game.fg.blit(title_surf, title_surf.get_rect(center=(center_x, 90)))

        if not self.creating and not self.game.save_manager.list_characters():
            hint = fonts["caption1"].render(
                "No saved characters yet. Create one to begin your descent.",
                self.game.antialiasing,
                colors.light_concrete,
            )
            self.game.fg.blit(hint, hint.get_rect(center=(center_x, 145)))

        if self.status_message:
            msg_surf = fonts["caption1"].render(
                self.status_message,
                self.game.antialiasing,
                colors.orange_red,
            )
            self.game.fg.blit(msg_surf, msg_surf.get_rect(center=(center_x, 440)))

        super().render()
