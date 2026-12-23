"""Tooltip popup box renderer."""

import pygame

from src.core import config
from src.core.config import fonts
from src.graphics import colors
from src.ui.widgets import Text


class Tooltip:
    """Renders a titled, word-wrapped tooltip rectangle."""

    def __init__(self, title, desc, padding, title_font=None):
        self.title = title
        self.desc = desc
        self.title_font = title_font if title_font is not None else fonts["title3"]
        self.desc_font = fonts["tooltip"]
        self.padding = padding
        self.max_tooltip_size = 300

    def render(self, target, offset_x, offset_y):
        """Draw the tooltip box, title, and description onto `target`."""
        title_surf = self.title_font.render(self.title, config.aalias, colors.white)
        desc_widget = Text(
            self.desc_font,
            self.desc,
            colors.white,
            config.aalias,
            multiline=True,
            size=(self.max_tooltip_size - self.padding * 2, 900),
        )

        width = self.max_tooltip_size
        height = title_surf.get_height() + desc_widget.last_rendered_y + self.padding * 3

        pygame.draw.rect(target, (40, 40, 40), (offset_x, offset_y, width, height))
        target.blit(title_surf, (offset_x + self.padding, offset_y + self.padding))
        target.blit(
            desc_widget.image,
            (offset_x + self.padding, offset_y + title_surf.get_height() + self.padding),
        )
