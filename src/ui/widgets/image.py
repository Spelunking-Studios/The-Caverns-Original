"""Clickable image widget used inside inventory and equipment grids."""

import pygame


class Image(pygame.sprite.Sprite):
    """Displays an image surface with hover background and optional click callback."""

    def __init__(self, image, game, pos, **kwargs):
        self.colors = [(50, 50, 50), (40, 40, 40)]
        self.x, self.y = pos
        self.width = 64
        self.height = 64
        self.hover = False
        self.clicked = False
        self.on_click = None
        self.groups = []
        self.border_radius = 0
        self.game = game

        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(self.groups)
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

        if image is not None:
            self.true_image = image.copy().convert_alpha()
        else:
            self.true_image = pygame.Surface((1, 1), pygame.SRCALPHA)
            self.true_image.fill((0, 0, 0, 0))
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA).convert_alpha()
        self.render()

    def draw_bg(self, color_index=0):
        """Fill the widget background according to hover state index."""
        self.image.fill(self.colors[color_index])

    def update(self):
        """Detect hover/click events and redraw."""
        self.hover = False
        self.clicked = False
        mouse_pos = self.game.get_mouse_pos()
        mouse_rect = pygame.Rect(mouse_pos[0], mouse_pos[1], 1, 1)

        if mouse_rect.colliderect(self.rect):
            self.hover = True
            for event in self.game.events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                    self.clicked = True
                    if self.on_click:
                        self.on_click(self, event.button)
        self.render()

    def render(self):
        """Composite background color and image surface."""
        self.draw_bg(int(self.hover))
        self.image.blit(self.true_image, (0, 0))

    def set_click_handler(self, handler):
        """Register a callback invoked with this widget when clicked."""
        self.on_click = handler
