"""Interactive button widgets."""

import pygame

from src.core.config import asset, fonts
from src.graphics import colors
from src.graphics.sprite import Sprite


class Button(Sprite):
    """Clickable rectangular button with hover state and optional callbacks."""

    def __init__(self, game, pos, **kwargs):
        self.game = game
        self.on_click = None
        self.on_click_context = None
        self.groups = []
        self.wh = (200, 60)
        self.colors = [colors.yellow, colors.white]
        self.sprite_init = False
        self.hover = False
        self.clicked = False
        self.insta_kill = False
        self.text = ""
        self.center = True
        self.rounded = True
        self.text_colors = (colors.black, colors.black)
        self.dump(kwargs)

        # Ensure colors remain mutable for tab-highlight buttons.
        if isinstance(self.colors, tuple):
            self.colors = list(self.colors)

        super().__init__(self.groups)

        self.rect = pygame.Rect(pos[0], pos[1], self.wh[0], self.wh[1])
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        self.set_text(self.text)

    def set_text(self, text, color_index=0):
        """Render the button label using the specified text color index."""
        self.text = text
        self.rend_text = fonts["menu1"].render(
            self.text,
            self.game.antialiasing,
            self.text_colors[color_index],
        )
        self.text_rect = self.rend_text.get_rect()
        if self.center:
            self.text_rect.center = pygame.Rect(0, 0, self.rect.width, self.rect.height).center
        else:
            self.text_rect.x += 2
            self.text_rect.y += 2

    def update(self):
        """Check hover/click events and redraw the button surface."""
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        self.hover = False
        self.clicked = False

        mouse_pos = self.game.get_mouse_pos()
        mouse_rect = pygame.Rect(mouse_pos[0], mouse_pos[1], 1, 1)
        if mouse_rect.colliderect(self.rect):
            self.hover = True
            for event in self.game.events:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.clicked = True
                    self.game.mixer.play_fx("menu1")
                    if self.on_click:
                        self.on_click()
                        if self.insta_kill:
                            self.kill()
                    if self.on_click_context:
                        self.on_click_context(self)
                        if self.insta_kill:
                            self.kill()

        self.draw_bg(int(self.hover))
        self.image.blit(self.rend_text, self.text_rect)

    def draw_bg(self, color_index=0):
        """Draw the solid/rounded background rectangle."""
        border_radius = 15 if self.rounded else 0
        pygame.draw.rect(
            self.image,
            self.colors[color_index],
            self.image.get_rect(),
            0,
            border_radius,
        )
        self.set_text(self.text, color_index)

    def reset(self):
        """Clear the clicked flag."""
        self.clicked = False


class ImageButton(Button):
    """Button styled with normal and hover parchment images."""

    def __init__(self, game, pos, **kwargs):
        super().__init__(game, pos, **kwargs)
        self.images = [
            pygame.image.load(asset("ui/parchment_1.png")),
            pygame.image.load(asset("ui/parchment_0.png")),
        ]
        for i, image in enumerate(self.images):
            image.set_colorkey((0, 0, 0))
            self.images[i] = pygame.transform.scale(image, self.wh)

    def draw_bg(self, hover=0):
        """Draw the normal or hovered parchment texture."""
        self.image = self.images[hover].copy()
        self.set_text(self.text, hover)


class RedButton(Button):
    """Overlay button preset used on the death prompt."""

    def __init__(self, game, pos, text, func):
        super().__init__(
            game,
            pos,
            groups=[game.p_sprites, game.overlayer],
            text=text,
            on_click=func,
            insta_kill=True,
            center=True,
            active=True,
            colors=[colors.orange_red, colors.white],
        )
