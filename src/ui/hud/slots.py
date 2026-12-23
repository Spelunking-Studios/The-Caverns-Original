"""Equipped weapon/offhand hotbar slots HUD."""

import pygame

from src.core.config import asset
from src.graphics.sprite import Sprite

from .bars import HealthHud, HearthHud, StaminaHud
from .base import Hud


class SlotHud(Sprite):
    """Visual frame for a single equipped item slot."""

    def __init__(self, pos, **kwargs):
        super().__init__()
        self.img_path = asset("ui/armor_slot.png")
        self.scale = 1.0
        self.dump(kwargs)
        self.pos = pos

        raw_img = pygame.image.load(self.img_path)
        self.slot_size = pygame.Vector2(raw_img.get_size()) * self.scale
        scaled_size = (int(self.slot_size.x), int(self.slot_size.y))
        self.slot_img = pygame.transform.scale(raw_img, scaled_size)
        self.image = self.render_base()
        self.rect = pygame.Rect(pos[0], pos[1], self.image.get_width(), self.image.get_height())

    def render_base(self):
        """Return a surface holding the scaled slot frame."""
        surface = pygame.Surface(self.slot_size, pygame.SRCALPHA)
        surface.blit(self.slot_img, (0, 0))
        return surface

    def update(self):
        """Slot frames are static."""


class SlotsHud(Hud):
    """Manages equipped item slots alongside the health and stamina bars."""

    def __init__(self, game, **kwargs):
        self.slots = pygame.sprite.Group()
        super().__init__(game)

        self.slot1 = SlotHud((10, 610), scale=0.6)
        self.slot2 = SlotHud((118, 610), scale=0.6)
        self.health_hud = HealthHud(game)
        self.stamina_hud = StaminaHud(game)
        self.hearth_hud = HearthHud(game)

        self.health_hud.rect.right = self.game.width() - 10
        self.stamina_hud.rect.right = self.game.width() - 10
        self.hearth_hud.rect.right = self.game.width() - 10
        self.stamina_hud.rect.bottom = self.game.height() - 25
        self.health_hud.rect.bottom = self.stamina_hud.rect.top - 12
        self.hearth_hud.rect.bottom = self.health_hud.rect.top - 12
        self.slot1.rect.bottom = self.game.height() - 10
        self.slot2.rect.bottom = self.game.height() - 10

        self.slots.add(self.slot1, self.slot2)

    def update(self):
        """Update child slot sprites."""
        self.slots.update()

    def draw(self, ctx, transform=None):
        """Draw slot frames and any currently equipped item icons."""
        for slot_hud in self.slots:
            ctx.blit(slot_hud.image, slot_hud.rect)

        slot_size = pygame.Vector2(self.slot1.rect.size)
        for item, slot_hud in (
            (self.game.player.slot1, self.slot1),
            (self.game.player.slot2, self.slot2),
        ):
            if item is not None and item.renderable is not None:
                ctx.blit(
                    item.renderable,
                    (
                        slot_hud.rect.left + slot_size[0] * 0.18,
                        slot_hud.rect.top + slot_size[1] * 0.17,
                    ),
                )
