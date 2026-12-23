"""Tendril-like GrabPlant enemy driven by FABRIK inverse kinematics."""

import pygame
from pygame.math import Vector2 as Vec

from src.core.config import asset, now
from src.graphics import Animator
from src.util import distance, fabrik, print_stats

from .enemy import SimpleEnemy


class GrabPlant(SimpleEnemy):
    """Ambush tentacle enemy that grabs and reels in the player."""

    challenge_rating = 1
    _head_surface = None

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t)
        if GrabPlant._head_surface is None:
            GrabPlant._head_surface = pygame.image.load(asset("enemies/grab_plant.png"))

        self.state = "hide"
        self.last_attack = 0
        self.pause = 0

        self.pos = Vec(obj_t.x, obj_t.y)
        self.set_stats()
        self.make_body()

        for point in self.points:
            point += self.pos

        self.rect.center = (obj_t.x, obj_t.y)
        self.animation = Animator(
            {"open": self._head_surface, "closed": self._head_surface},
            90,
            mode="open",
        )
        self.hidden = False
        self.thickness_delta = (self.thickness_max - self.thickness_min) / (len(self.points) - 1)

    @print_stats
    def set_stats(self):
        """Configure GrabPlant stats."""
        self.length = 20
        self.segment_length = 10
        self.speed = 11
        self.chomp_dist = 10
        self.pull_speed = 30000
        self.damage = 3
        self.health = 200
        self.attack_delay = 300

    def make_body(self):
        """Create tendril segment chain and physics body for the head."""
        self.color = (0, 0, 0)
        self.thickness_min = 5
        self.thickness_max = 15
        self.points = [Vec(0, self.segment_length * i) for i in range(self.length + 1)]
        self.rect = self._head_surface.get_rect()
        self.create_physics(2, self.chomp_dist, self.move_physics_body)

    def update(self):
        """Update head animation, AI state, and collision ownership."""
        super().update()
        self.animation.update()
        self.check_state()
        self.body.owner = None if self.hidden else self

    def check_state(self):
        """Handle searching, chasing, hiding, and grabbing states."""
        origin = tuple(self.points[0])
        head = tuple(self.points[-1])
        player_center = self.game.player.rect.center
        max_reach = self.length * self.segment_length

        match self.state:
            case "searching":
                if distance(origin, player_center) < max_reach - self.chomp_dist:
                    self.state = "chase"
            case "chase":
                self.hidden = False
                if distance(origin, player_center) > max_reach:
                    self.state = "hide"
                elif distance(head, player_center) <= self.chomp_dist:
                    self.state = "grabbed"
                else:
                    self.move_to_position(player_center)
            case "hide":
                if distance(origin, head) < self.speed + 0.2:
                    self.hidden = True
                    self.state = "searching"
                else:
                    self.hide_in_hole()
            case "grabbed":
                if distance(head, player_center) > self.chomp_dist:
                    self.state = "chase"
                else:
                    self.pull_player()
                    self.attack()

    def move_to_position(self, position):
        """Reach the tendril head toward `position` using FABRIK."""
        head_position = self.points[-1].copy()
        diff = Vec(position) - head_position
        diff.clamp_magnitude_ip(0, self.speed)
        fabrik(self.points, head_position + diff)

    def hide_in_hole(self):
        """Retract the tendril back to its base origin."""
        self.move_to_position(self.points[0].copy())

    def pull_player(self):
        """Reel the grabbed player toward the plant's anchor point."""
        target = self.game.player.body
        diff = self.points[0] - Vec(target.position)
        diff.clamp_magnitude_ip(self.pull_speed, self.pull_speed + 10)
        target.apply_impulse_at_local_point(tuple(diff), (0, 0))
        target.apply_force_at_local_point(tuple(diff), (0, 0))

    def attack(self):
        """Bite the player if outside the attack cooldown."""
        if now() - self.last_attack > self.attack_delay:
            self.game.player.take_damage(self.damage)
            self.last_attack = now()

    def rotated_head(self):
        """Return the head image rotated to face the player."""
        angle_vec = self.points[-1] - self.game.player.rect.center
        img = pygame.transform.rotate(self.animation.get_image(), -angle_vec.angle - 90)
        self.rect = img.get_rect(center=self.points[-1].copy())
        self.image = img
        return img

    def move_physics_body(self, body, *args):
        """Keep the physics body aligned with the tendril head rect."""
        body.position = self.rect.center

    def draw(self, ctx, transform=None):
        """Draw tapered tendril segments and head sprite when unhidden."""
        if self.hidden:
            return

        thickness = self.thickness_max
        for i in range(1, len(self.points)):
            prev_rect = pygame.Rect(*self.points[i - 1], 1, 1)
            cur_rect = pygame.Rect(*self.points[i], 1, 1)
            pygame.draw.line(
                ctx,
                self.color,
                transform(prev_rect).topleft,
                transform(cur_rect).topleft,
                int(thickness),
            )
            thickness -= self.thickness_delta

        ctx.blit(self.rotated_head(), transform(self.rect))
