"""Collectible key world objects."""

import math

import pygame

from src.core.config import now
from src.graphics import LightSource, colors
from src.graphics.sprite import Sprite


def _make_seal_key_surface(size=34):
    """Draw a glowing golden Seal Key sprite when no key image asset is configured."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center_x = size // 2
    # Bow (ring)
    pygame.draw.circle(surface, colors.amber, (center_x, 10), 7, 3)
    pygame.draw.circle(surface, colors.yellow, (center_x, 10), 5, 1)
    # Shaft
    pygame.draw.line(surface, colors.wheat_gold, (center_x, 16), (center_x, size - 5), 4)
    # Teeth
    pygame.draw.line(
        surface,
        colors.wheat_gold,
        (center_x, size - 10),
        (center_x + 6, size - 10),
        3,
    )
    pygame.draw.line(surface, colors.yellow, (center_x, size - 6), (center_x + 5, size - 6), 3)
    return surface


class Key(Sprite):
    """World key pickup."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, image_path=None, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1)
        super().__init__(self.groups)
        self.dump(kwargs)

        if image_path is not None:
            self.image = pygame.image.load(image_path)
        else:
            self.image = _make_seal_key_surface()
        self.pos = pygame.Vector2(obj_t.x, obj_t.y)
        self.rect = self.image.get_rect(center=self.pos)


class Key1(Key):
    """Decryptor key variant."""

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t, None)


class CavernKey(Key):
    """Glowing Seal Key required to escape a procedurally generated cavern run."""

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t, None)
        game.groups.interactable.add(self)
        self.pickup_radius = 48
        self.light = LightSource(
            game,
            self.rect.copy(),
            power=0.85,
            radius=180,
            color=colors.wheat_gold,
        )

    def update(self):
        """Pulse the golden glow and auto-collect when the player gets close."""
        if self.light is not None:
            self.light.pos = pygame.Vector2(self.rect.center)
            self.light.power = 0.78 + math.sin(now() * 0.006) * 0.14
        player_center = pygame.Vector2(self.game.player.rect.center)
        if player_center.distance_to(pygame.Vector2(self.rect.center)) <= self.pickup_radius:
            self.interact()

    def interact(self):
        """Grant the cavern exit key and notify the player."""
        if getattr(self.game, "has_cavern_key", False):
            return
        self.game.has_cavern_key = True
        self.game.mixer.play_fx("yay")
        self.game.dialogue_screen.dialogue_from_text(
            "You found the Seal Key! Return to the glowing exit portal to escape."
        )
        self.kill()

    def kill(self):
        """Remove attached golden light when killed."""
        if getattr(self, "light", None) is not None:
            self.light.kill()
        super().kill()
