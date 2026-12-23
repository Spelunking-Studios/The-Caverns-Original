"""Between-run random town event narrative view."""

import pygame

from src.core.config import fonts
from src.core.events import resolve_event_choice
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import Text, TownButton

from .helpers import draw_backdrop, draw_header, draw_panel


class EventView(Menu):
    """Displays a Grim Quest-style random town event with choices and outcome."""

    def __init__(self, game, event):
        super().__init__(game)
        self.event = event
        self.outcome_text = None
        self.rebuild()
        self.run()

    def rebuild(self):
        """Construct choice buttons or the Continue to Town button."""
        self.comps.empty()
        self.hudlayer.empty()
        width = self.game.width()
        center_x = width / 2

        if self.outcome_text is None:
            for index, choice in enumerate(self.event["choices"]):
                TownButton(
                    self.game,
                    (center_x - 290, 390 + index * 72),
                    text=choice["label"],
                    wh=(580, 56),
                    on_click=lambda idx=index: self._choose(idx),
                    groups=[self.comps, self.hudlayer],
                )
        else:
            TownButton(
                self.game,
                (center_x - 150, 440),
                text="Continue to Town",
                wh=(300, 58),
                on_click=self._close,
                groups=[self.comps, self.hudlayer],
            )

    def _choose(self, choice_index):
        self.outcome_text = resolve_event_choice(
            self.game.character,
            self.event,
            choice_index,
        )
        self.game.save_manager.save(self.game.character)
        self.rebuild()

    def _close(self):
        self.running = False

    def render(self):
        """Render the event card, wrapped prose, outcome text, and choice buttons."""
        draw_backdrop(self.game.fg, alpha=205)
        draw_header(
            self.game.fg,
            self.game,
            self.event["title"],
            "Between-Run Event",
        )

        panel_rect = pygame.Rect(self.game.width() / 2 - 360, 148, 720, 210)
        draw_panel(self.game.fg, panel_rect, bg_color=(28, 24, 34, 232), border_color=colors.amber)

        body_text = self.outcome_text if self.outcome_text is not None else self.event["text"]
        body_color = colors.pale_pear if self.outcome_text is not None else colors.mist_white
        wrapped = Text(
            fonts["caption1"],
            body_text,
            body_color,
            self.game.antialiasing,
            multiline=True,
            size=(panel_rect.width - 56, panel_rect.height - 40),
        )
        self.game.fg.blit(wrapped.image, (panel_rect.x + 28, panel_rect.y + 24))
        super().render()
