"""Enemy spawner nest triggered once per room entry."""

import random

import pygame

from src.entities import enemies
from src.graphics.sprite import Sprite
from src.util import ObjT
from src.world.spawning import get_random_zone_position


class Nest(Sprite):
    """Populates a room with enemies up to a configured challenge rating."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.groups.zones)
        super().__init__(self.groups)

        self.creatures = []
        self.challenge_rating = 10
        self.include_standard = True
        self.include_bat = True
        self.include_demon_bat = False
        self.include_silver = False
        self.include_red = False
        self.include_boom = False
        self.include_rock = False
        self.max_silver = 5

        self.dump(kwargs, obj_t.properties)

        if self.include_standard:
            self.creatures.append(enemies.Beetle)
        if self.include_bat:
            self.creatures.append(enemies.Bat)
        if self.include_demon_bat:
            self.creatures.append(enemies.DemonBat)
        if self.include_silver:
            self.creatures.append(enemies.SilverBeetle)
        if self.include_red:
            self.creatures.append(enemies.FireBeetle)
        if self.include_boom:
            self.creatures.append(enemies.BoomBug)

        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.loaded = False

    def update(self):
        """Spawn enemies once on the first active frame."""
        if not self.loaded:
            self.spawn()
            self.loaded = True

    def spawn(self):
        """Randomly spawn enemies until the challenge rating budget is exhausted."""
        pool = list(self.creatures)
        remaining = self.challenge_rating
        silver_count = 0

        while remaining > 0 and pool:
            creature_cls = random.choice(pool)
            if creature_cls == enemies.SilverBeetle:
                silver_count += 1
                if silver_count >= self.max_silver and creature_cls in pool:
                    pool.remove(creature_cls)
            x, y = get_random_zone_position(self.game)
            creature = creature_cls(self.game, ObjT(x=x, y=y))
            creature.start()
            remaining -= creature_cls.challenge_rating
