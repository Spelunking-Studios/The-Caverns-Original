"""SoulDevourer enemy variant."""

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset
from src.core.physics import Chain
from src.graphics import Animator, colors
from src.util import print_stats

from .beetle import Beetle
from .leg import Leg


class SoulDevourer(Beetle):
    """Fast, aggressive segmented beetle variant."""

    challenge_rating = 2
    splatter_asset = "enemies/splat_red.png"

    @print_stats
    def set_stats(self):
        """Configure SoulDevourer stats."""
        self.health = 150
        self.vel = Vec(2, 0)
        self.speed = 1400
        self.rot_speed = 0.03
        self.damage = 4
        self.attack_range = 62500
        self.aggro_range = 75000
        self.attack_delay = 1800
        self.debug_render = []

    def make_body(self):
        """Build 4-segment body chain and sprites."""
        self.angle = -135
        self.chain = Chain(
            self.game,
            self,
            4,
            (self.obj_t.x, self.obj_t.y),
            13,
            19,
            self.head_movement,
        )
        self.chain.pos = self.pos
        self.last_ouch = 0

        names = ["head", "torso1", "torso2", "butt"]
        self.images = [
            pygame.image.load(asset(f"enemies/fire beetle/{name}.png"))
            for name in names
        ]
        self.animations = [Animator({"static": img}) for img in self.images]
        self.rect = pygame.Rect(0, 0, 20, 20)

    def make_legs(self):
        """Build 8 IK legs along the body."""
        self.leg_mounts = [0 for _ in range(8)]
        self.feet = [0 for _ in range(8)]
        self.feet_dist_x = 1
        self.feet_dist_y = 20
        self.leg_length = 22
        self.legs = [Leg(self.leg_length) if i % 2 else Leg(-self.leg_length) for i in range(8)]
        for leg in self.legs:
            leg.color = colors.stone_grey
            leg.speed = self.speed / 300
        self.offset = Vec(-25, 0)
        self.phase_offset = 15
        self.phases = [True, False, False, True, True, False, False, True]
        self.travel = 3.2
