"""Enemy hover nameplate overlay."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.graphics.sprite import Sprite


class HoverOverlay(Sprite):
    """Displays the hovered enemy's name above its sprite."""

    def __init__(self, game):
        self.game = game
        super().__init__(game.overlayer)
        self.components = pygame.sprite.Group()
        self.target_enemy = None
        self.rendered_label = None
        self.active = True
        self.color = colors.white

    def deactivate(self):
        """Disable hover labels."""
        self.active = False

    def update(self):
        """Check whether the mouse cursor hovers over a nearby enemy."""
        self.target_enemy = None
        mouse_pos = self.game.get_mouse_pos()
        mouse_rect = pygame.Rect(mouse_pos[0], mouse_pos[1], 1, 1)
        enemies = self.game.groups.get_proximity_sprites(
            self.game.player,
            800,
            groups=[self.game.groups.enemies],
        )
        for enemy in enemies:
            if mouse_rect.colliderect(self.game.cam.apply_rect(enemy.rect)):
                self.target_enemy = enemy
                break

    def draw(self, ctx, transform=None):
        """Blit the hovered enemy's nameplate above its bounding box."""
        cam_transform = transform if transform else self.game.cam.apply_rect
        if self.target_enemy is not None:
            if self.rendered_label is None:
                label = getattr(
                    self.target_enemy,
                    "name",
                    self.target_enemy.__class__.__name__,
                )
                self.rendered_label = fonts["hover"].render(
                    label,
                    self.game.antialiasing,
                    self.color,
                )
            ctx.blit(self.rendered_label, cam_transform(self.target_enemy.rect).midtop)
        else:
            self.rendered_label = None
