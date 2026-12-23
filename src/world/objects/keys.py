"""Collectible key world objects."""

import pygame

from src.core.config import asset
from src.graphics.sprite import Sprite


class Key(Sprite):
    """World key pickup."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, image_path, **kwargs):
        self.game = game
        self.groups = game.sprites
        super().__init__(self.groups)
        self.dump(kwargs)

        self.image = pygame.image.load(image_path)
        self.pos = pygame.Vector2(obj_t.x, obj_t.y)
        self.rect = self.image.get_rect(topleft=self.pos)


class Key1(Key):
    """Decryptor key variant."""

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t, asset("objects/decryptor.png"))


class CavernKey(Key):
    """Magic seal key required to exit a procedurally generated cavern run."""

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t, asset("objects/decryptor.png"))
        game.groups.interactable.add(self)

    def interact(self):
        """Grant the cavern exit key to the player."""
        self.game.has_cavern_key = True
        self.game.dialogue_screen.dialogue_from_text(
            "You found the Seal Key! Return to the exit to escape the cavern."
        )
        self.kill()
