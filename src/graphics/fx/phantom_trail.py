"""Afterimage trail effect for fast-moving enemies."""

import pygame

from src.core.config import now
from src.graphics.sprite import Sprite


class PhantomTrail(Sprite):
    """Records tinted snapshots of a sprite and fades them out over time."""

    def __init__(self, game, **kwargs):
        self.game = game
        super().__init__(game.layer2)

        self.last_ghost = 0
        self.frequency = 80
        self.color = (255, 0, 0)
        self.length = 20
        self.fade = 8
        self.dump(kwargs)

        self.ghosts = []

    def update(self, image, rect):
        """Capture a new afterimage when past `frequency` and fade existing ones."""
        if now() - self.last_ghost > self.frequency:
            ghost = image.copy()
            ghost.fill(self.color, special_flags=pygame.BLEND_MULT)
            self.ghosts.append((ghost, rect))
            if len(self.ghosts) > self.length:
                del self.ghosts[0]
            self.last_ghost = now()

        remaining = []
        for ghost_img, ghost_rect in self.ghosts:
            current_alpha = ghost_img.get_alpha()
            if current_alpha is None:
                current_alpha = 255
            new_alpha = max(0, current_alpha - self.fade)
            if new_alpha > 0:
                ghost_img.set_alpha(new_alpha)
                remaining.append((ghost_img, ghost_rect))
        self.ghosts = remaining

    def draw(self, ctx, transform=None):
        """Draw all active afterimage snapshots."""
        for ghost_img, ghost_rect in self.ghosts:
            target_rect = transform(ghost_rect) if transform else ghost_rect
            ctx.blit(ghost_img, target_rect)
