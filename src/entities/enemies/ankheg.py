"""Ankheg boss enemy definition."""

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset, now
from src.core.physics import Chain
from src.graphics import Animator, colors
from src.util import distance_squared

from .beetle import Beetle
from .leg import Leg


class Ankheg(Beetle):
    """Boss-tier segmented beetle that fires projectiles and triggers victory on death."""

    challenge_rating = 20
    splatter_asset = "enemies/splat_red.png"

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t)
        self.start()

    def start(self):
        """Initialize wander destination immediately because nests do not start bosses."""
        super().start()
        print("ankheg starting", self.wander_destination)

    def head_movement(self, body, gravity, damping, dt):
        """Move slowly while firing; otherwise delegate to Beetle movement."""
        if self.state == "attack":
            self.state = "aggro"
            original_speed = self.speed
            self.speed = original_speed * 0.3
            super().head_movement(body, gravity, damping, dt)
            self.speed = original_speed
            self.state = "attack"
            super().head_movement(body, gravity, damping, dt)
        else:
            super().head_movement(body, gravity, damping, dt)

    def set_stats(self):
        """Configure Ankheg boss stats."""
        self.health = 500
        self.vel = Vec(2, 0)
        self.speed = 1900
        self.rot_speed = 0.03
        self.damage = 4
        self.collision_radius = 30
        self.attack_range = 62500
        self.aggro_range = 75000
        self.attack_delay = 1000
        self.debug_render = []

    def make_body(self):
        """Build 4-segment Ankheg physics chain and sprites."""
        self.angle = -135
        self.chain = Chain(
            self.game,
            self,
            4,
            (self.obj_t.x, self.obj_t.y),
            20,
            40,
            self.head_movement,
        )
        self.chain.pos = self.pos
        self.last_ouch = 0

        names = ["head", "body", "body2", "butt"]
        self.images = [
            pygame.image.load(asset(f"enemies/ankheg/ankheg-{name}.png"))
            for name in names
        ]
        self.animations = [Animator({"static": img}) for img in self.images]
        self.rect = pygame.Rect(0, 0, 20, 20)

    def make_legs(self):
        """Build 8 large sage-green IK legs."""
        self.leg_mounts = [0 for _ in range(8)]
        self.feet = [0 for _ in range(8)]
        self.feet_dist_x = 1
        self.feet_dist_y = 30
        self.leg_length = 32
        self.legs = [
            Leg(self.leg_length, 10, 36) if i % 2 else Leg(-self.leg_length, 10, 36)
            for i in range(8)
        ]
        for leg in self.legs:
            leg.color = colors.sage_green
            leg.speed = self.speed / 300
        self.offset = Vec(-35, 0)
        self.phase_offset = 15
        self.phases = [True, False, False, True, True, False, False, True]
        self.travel = 5.2

    def get_state(self):
        """Handle boss aggro, searching, and fireball barrage states."""
        pos = self.chain.balls[0].body.position
        match self.state:
            case "aggro":
                if distance_squared(pos, self.game.player.body.position) > 100000:
                    self.state = "searching"
                    for animator in self.animations:
                        animator.clear_fx()
                if distance_squared(pos, self.game.player.rect.center) < self.attack_range:
                    self.state = "attack"
            case "searching":
                if distance_squared(pos, self.game.player.body.position) < self.aggro_range:
                    self.aggravate()
                if (
                    self.pause <= 0
                    and self.wander_destination is not None
                    and distance_squared(pos, self.wander_destination) < 2400
                ):
                    self.pause = 60
                    self.get_wander_destination()
                self.pause -= 1
            case "attack":
                if now() - self.last_attack > self.attack_delay:
                    self.animations[0].set_mode("attack")
                    fireball_cls = self.game.get_prefab("EnemyFireball")
                    if fireball_cls:
                        fireball_cls(self.game, pos, self.game.player.rect.center - pos)
                    self.last_attack = now()
                else:
                    self.animations[0].set_mode("static")

    def death(self):
        """Mark the game won when the Ankheg boss is defeated."""
        self.game.won = True
        super().death()
