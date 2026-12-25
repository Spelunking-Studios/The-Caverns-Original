"""Inverse-kinematics legs for segmented beetle enemies."""

import math

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset
from src.util.fabrik import fabrik


class Leg:
    """A procedural two-segment leg driven by FABRIK inverse kinematics."""

    def __init__(self, length, width=3, leg_range=22):
        self.length = length
        self._sign = 1 if length >= 0 else -1
        self._segment_distances = (abs(length), abs(length))
        self.speed = 2
        self.range = leg_range
        self.range_sq = leg_range * leg_range
        self.start = Vec(0, 0)
        self.target = Vec(0, 0)
        self.focus = Vec(150, -200)
        self.return_mode = False
        self.phase = 0
        self.reset = True
        self.color = (255, 255, 255)
        self.width = width
        self.built = False
        self.points = [Vec(0, 0) for _ in range(3)]

    def build(self, start):
        """Initialize leg joint positions relative to `start`."""
        self.start = start
        segment = Vec(self.length, 0)
        self.points = [
            start.copy(),
            start + segment.rotate(self._sign * 45),
            start + Vec(math.sqrt(2) * self.length, 0),
        ]
        self._segment_distances = (
            self.points[1].distance_to(self.points[0]),
            self.points[2].distance_to(self.points[1]),
        )

    def update(self, start, target, direction, phase=0, bend=1):
        """Step IK solver and step the foot back toward `target` when overextended."""
        if not self.built:
            self.build(start)
            self.built = True
        elif self.phase > phase:
            ox = start.x - self.start.x
            oy = start.y - self.start.y
            p0, p1, p2 = self.points[0], self.points[1], self.points[2]
            p0.x += ox
            p0.y += oy
            p1.x += ox
            p1.y += oy
            p2.x += ox
            p2.y += oy
            self.start.x = start.x
            self.start.y = start.y

            fabrik(self.points, self.target, self._segment_distances)
            self.fix_bend()

            dx = target.x - self.target.x
            dy = target.y - self.target.y
            dist_sq = dx * dx + dy * dy
            if self.return_mode:
                if dist_sq < 1.0:
                    self.return_mode = False
                else:
                    inv = self.speed / (dist_sq ** 0.5)
                    self.target.x += dx * inv
                    self.target.y += dy * inv
            elif dist_sq > self.range_sq:
                self.return_mode = True
        else:
            self.target.x = target.x
            self.target.y = target.y
            ox = start.x - self.start.x
            oy = start.y - self.start.y
            for point in self.points:
                point.x += ox
                point.y += oy
            self.start.x = start.x
            self.start.y = start.y
        self.phase += 1

    def fix_bend(self):
        """Reflect the knee joint if it bends toward the wrong side (no numpy overhead)."""
        p0, p1, p2 = self.points[0], self.points[1], self.points[2]
        vx = p0.x - p2.x
        vy = p0.y - p2.y
        # 2D cross product / rotated dot product avoids allocating Vector2 or calling np.sign.
        side_dot = (-vy) * (p0.x - p1.x) + vx * (p0.y - p1.y)
        side_sign = 1 if side_dot > 0 else (-1 if side_dot < 0 else 0)
        if side_sign != self._sign:
            axis_len_sq = vx * vx + vy * vy
            if axis_len_sq > 1e-6:
                kx = p1.x - p0.x
                ky = p1.y - p0.y
                proj = 2.0 * (kx * vx + ky * vy) / axis_len_sq
                p1.x = proj * vx - kx + p0.x
                p1.y = proj * vy - ky + p0.y

    def draw(self, surf, transform=lambda rect: rect):
        """Draw leg segments as solid lines."""
        for i in range(1, len(self.points)):
            prev_rect = pygame.Rect(*self.points[i - 1], 1, 1)
            cur_rect = pygame.Rect(*self.points[i], 1, 1)
            pygame.draw.line(
                surf,
                self.color,
                transform(prev_rect).topleft,
                transform(cur_rect).topleft,
                self.width,
            )


class ImageLeg(Leg):
    """Textured IK leg using a rotated segment image."""

    _image = None

    def __init__(self, length):
        super().__init__(length)
        if ImageLeg._image is None:
            ImageLeg._image = pygame.image.load(asset("enemies/leg.png"))

    def draw(self, surf, transform=lambda rect: rect):
        """Draw each leg segment using the rotated sprite texture."""
        for i in range(1, len(self.points)):
            p1, p2 = self.points[i - 1], self.points[i]
            center = p1.lerp(p2, 0.5)
            angle = (p2 - p1).as_polar()[1]
            rotated = pygame.transform.rotate(self._image, -angle - 90)
            rect = rotated.get_rect(center=tuple(center))
            surf.blit(rotated, transform(rect))
