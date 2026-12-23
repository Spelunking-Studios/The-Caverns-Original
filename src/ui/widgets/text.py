"""Single-line and multiline text rendering widget."""

import pygame

from src.core.config import fonts


class Text(pygame.sprite.Sprite):
    """Renders text with optional word wrapping and inline RGB(r,g,b)word tags."""

    def __init__(
        self,
        font_or_key,
        text,
        color,
        antialias=True,
        pos=(0, 0),
        multiline=False,
        size=(900, 600),
        bg_color=(0, 0, 0, 0),
        **kwargs,
    ):
        self.font = fonts[font_or_key] if isinstance(font_or_key, str) else font_or_key
        self.size = size
        self.color = color
        self.bg_color = bg_color
        self.pos = pygame.Vector2(pos)
        self.aalias = antialias
        self.groups = []
        self.last_rendered_y = 0

        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(self.groups)
        self.set_text(text, multiline)

    def set_text(self, text, multiline=False):
        """Render `text` onto `self.image` and update `self.rect`."""
        if multiline:
            self.image = pygame.Surface(self.size, pygame.SRCALPHA)
            self.image.fill(self.bg_color)
            lines = [line.split(" ") for line in text.splitlines()]
            space_width = self.font.size(" ")[0]
            max_width, _ = self.size
            x, y = 0, 0
            line_height = self.font.get_linesize()

            for words in lines:
                word_height = line_height
                for word in words:
                    if not word:
                        continue
                    word_color = self.color
                    if word.startswith("RGB(") and ")" in word:
                        color_spec, word = word[4:].split(")", 1)
                        word_color = tuple(int(part) for part in color_spec.split(","))
                    word_surface = self.font.render(word, self.aalias, word_color)
                    word_width, word_height = word_surface.get_size()
                    if x + word_width >= max_width:
                        x = 0
                        y += word_height
                    self.image.blit(word_surface, (x, y))
                    x += word_width + space_width
                x = 0
                y += word_height

            self.last_rendered_y = y
        else:
            self.image = self.font.render(text, self.aalias, self.color)

        self.rect = pygame.Rect(
            self.pos.x,
            self.pos.y,
            self.image.get_width(),
            self.image.get_height(),
        )
        self.image = self.image.convert_alpha()
