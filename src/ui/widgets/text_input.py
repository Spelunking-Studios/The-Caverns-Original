"""Single-line keyboard text input widget."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.graphics.sprite import Sprite


class TextInput(Sprite):
    """Focusable text box supporting typing, backspace, and Enter submission."""

    def __init__(
        self,
        game,
        pos,
        width=360,
        height=48,
        placeholder="Enter name...",
        max_length=20,
        font_key="2",
        on_submit=None,
        groups=(),
    ):
        self.game = game
        self.width = width
        self.height = height
        self.placeholder = placeholder
        self.max_length = max_length
        self.font = fonts[font_key]
        self.on_submit = on_submit
        self.text = ""
        self.focused = True
        self.groups = list(groups)
        super().__init__(self.groups)

        self.rect = pygame.Rect(pos[0], pos[1], width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.render()

    def update(self):
        """Process focus clicks and keyboard events from `self.game.events`."""
        mouse_pos = self.game.get_mouse_pos()
        for event in self.game.events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.focused = self.rect.collidepoint(mouse_pos)
            elif event.type == pygame.KEYDOWN and self.focused:
                if event.key == pygame.K_RETURN:
                    if self.on_submit:
                        self.on_submit(self.text)
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.unicode and event.unicode.isprintable():
                    if len(self.text) < self.max_length:
                        self.text += event.unicode
        self.render()

    def render(self):
        """Draw box border, text or placeholder, and active caret."""
        bg_color = (28, 26, 32, 235)
        border_color = colors.wheat_gold if self.focused else colors.cool_grey
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, bg_color, self.image.get_rect(), 0, 8)
        pygame.draw.rect(self.image, border_color, self.image.get_rect(), 2, 8)

        display_text = self.text if self.text else self.placeholder
        text_color = colors.mist_white if self.text else colors.stone_grey
        if self.focused and (pygame.time.get_ticks() // 500) % 2 == 0 and self.text:
            display_text += "|"

        rendered = self.font.render(display_text, self.game.antialiasing, text_color)
        text_rect = rendered.get_rect(midleft=(14, self.height // 2))
        self.image.blit(rendered, text_rect)
