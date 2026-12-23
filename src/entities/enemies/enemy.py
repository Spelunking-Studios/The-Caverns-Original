"""Base enemy class shared by all dungeon creatures."""

import pygame

from src.core.config import now
from src.graphics.sprite import Sprite


class SimpleEnemy(Sprite):
    """Base enemy providing health, contact damage timing, and scoring."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.groups.enemies, game.layer2)
        self.particles = None
        self.collision_type = 4

        self.last_hit = 0
        self.last_hit_dealt = 0
        self.time_between_hits = 800

        self.health = 40
        self.damage = 4

        if obj_t is not None:
            self.obj_t = obj_t
            self.lid = obj_t.id
            self.pos = pygame.Vector2(obj_t.x, obj_t.y)
            self.dump(kwargs, obj_t.properties)
        else:
            self.dump(kwargs)

        super().__init__(self.groups)

    def take_damage(self, dmg):
        """Reduce health, record hit timestamp, and play hit audio."""
        self.last_hit = now()
        self.health -= dmg
        self.game.mixer.play_fx("hit1")

    def deal_damage(self):
        """Deal contact damage to the player if past the attack cooldown."""
        if now() - self.last_hit_dealt > self.time_between_hits:
            self.last_hit_dealt = now()
            self.game.player.take_damage(self.damage)

    def update(self):
        """Trigger death once health reaches zero."""
        if self.health <= 0:
            self.death()

    def take_knockback(self, other):
        """Optional hook for applying knockback impulse."""

    def splat(self, pos=None):
        """Optional hook for drawing death splatter onto the room surface."""

    def death(self):
        """Award score points and remove the enemy sprite."""
        if hasattr(self, "challenge_rating"):
            self.game.points += 10 * self.challenge_rating
        else:
            self.game.points += 5
        self.kill()
