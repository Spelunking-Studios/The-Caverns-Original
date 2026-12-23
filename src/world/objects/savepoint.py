"""Interactive campfire save-point world object."""

import math
import random

import pygame

from src.core.config import asset, now
from src.graphics import LightSource, Sprite, colors
from src.graphics.fx import SlowGlowParticles


class SavePoint(Sprite):
    """Campfire that records the player's checkpoint and lights up when used."""

    quotes = [
        "You light the abandon campfire. Its iridescence feels your soul with determination",
        "You light the abandon campfire. You conclude need a better sword",
        "Sigh...",
        "You stand weary at the hearth and stare at the holes in your armor",
        "You feel a sense of sadness as you read a note given to you by your father",
        "You spot at a drawing on the cave wall but quickly realize it is a figment of your "
        "imagination",
        "You make a sketch of last kill in your notebook",
        "You miss the sunlight",
    ]

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = [game.sprites, game.layer1, game.groups.interactable]
        super().__init__(self.groups)

        self.last_interact = 0
        self.saved = False
        self.id = obj_t.id
        self.dump(kwargs, obj_t.properties)

        self.obj_t = obj_t
        self.rect = pygame.Rect(0, 0, 64, 64)
        self.rect.center = (obj_t.x, obj_t.y)
        self.image = pygame.image.load(asset("objects", "campfire.png"))

        self.smoke_particles = None
        self.light = None
        self.light_flicker_speed = 0.007
        self.light_base_power = 0.94
        self.lit = False
        self.location = "save-room1"

    def get_save_quotes(self):
        """Return a randomly chosen flavor quote."""
        return random.choices(self.quotes)

    def update(self):
        """Flicker the campfire light once lit."""
        if self.light is not None:
            self.light.power = (
                self.light_base_power + math.sin(now() * self.light_flicker_speed) * 0.02
            )

    def interact(self):
        """Save progress and ignite the campfire on first interaction."""
        if now() - self.last_interact <= 900:
            return

        if self.saved:
            self.game.dialogue_screen.dialogue_from_text(self.get_save_quotes())
        else:
            self.game.dialogue_screen.dialogue_from_text("You saved the game")
            self.game.progress["save_point"] = self.location
            self.game.save()
            self.game.load_save()
            self.light = LightSource(
                self.game,
                self.obj_t,
                power=self.light_base_power,
                color=colors.amber,
                radius=800,
            )
            self.smoke_particles = SlowGlowParticles(
                self.game,
                speed=0.8,
                bright=True,
                color=colors.peach_rose,
            )
            self.smoke_particles.position = self.rect.center
            self.saved = True

        self.last_interact = now()
