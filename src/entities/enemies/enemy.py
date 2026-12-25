"""Base enemy class shared by all dungeon creatures."""

import pygame

from src.core import balance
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
        self.defense = 0

        if obj_t is not None:
            self.obj_t = obj_t
            self.lid = obj_t.id
            self.pos = pygame.Vector2(obj_t.x, obj_t.y)
            self.dump(kwargs, obj_t.properties)
        else:
            self.dump(kwargs)

        super().__init__(self.groups)

    def take_damage(self, dmg, pierce=0):
        """Reduce health after applying enemy defense minus weapon piercing."""
        self.last_hit = now()
        effective_defense = max(0, getattr(self, "defense", 0) - pierce)
        final_damage = max(1, dmg - effective_defense) if dmg > 0 else 0
        self.health -= final_damage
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

    drops_gold_pickup = False

    def death(self):
        """Award score, XP, and gold (scaled by depth and upgrades), then remove enemy."""
        rating = getattr(self, "challenge_rating", 1)
        self.game.points += 10 * rating if hasattr(self, "challenge_rating") else 5

        depth = getattr(self.game, "current_depth", 1)
        depth_mult = 1.0 + balance.DEPTH_REWARD_MULTIPLIER * max(0, depth - 1)
        xp_reward = int(rating * balance.XP_PER_CHALLENGE_RATING * depth_mult)
        gold_reward = int(rating * balance.GOLD_PER_CHALLENGE_RATING * depth_mult)

        if self.drops_gold_pickup:
            self.drop_gold(gold_reward)
            if hasattr(self.game, "award_enemy_rewards"):
                self.game.award_enemy_rewards(xp_reward, 0)
        elif hasattr(self.game, "award_enemy_rewards"):
            self.game.award_enemy_rewards(xp_reward, gold_reward)

        self.kill()

    def drop_gold(self, amount):
        """Spawn a physical GoldCoin pickup at this enemy's position."""
        if amount <= 0:
            return
        coin_cls = self.game.get_prefab("GoldCoin")
        if coin_cls is None:
            return
        from src.util import ObjT

        center = self.rect.center
        coin_cls(self.game, ObjT(x=center[0], y=center[1]), amount=amount)
