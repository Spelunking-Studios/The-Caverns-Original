"""Inverse-kinematics legs for segmented beetle enemies."""

import math

import numpy as np
import pygame
from pygame import Vector2 as Vec

from src.core.config import asset
from src.util.fabrik import fabrik


class Leg:
    """A procedural two-segment leg driven by FABRIK inverse kinematics."""

    def __init__(self, length, width=3, leg_range=22):
        self.length = length
        self.speed = 2
        self.range = leg_range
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
            start,
            start + segment.rotate(np.sign(self.length) * 45),
            start + Vec(math.sqrt(2) * self.length, 0),
        ]

    def update(self, start, target, direction, phase=0, bend=1):
        """Step IK solver and step the foot back toward `target` when overextended."""
        if not self.built:
            self.build(start)
            self.built = True
        elif self.phase > phase:
            offset = start - self.start
            for point in self.points:
                point += offset
            self.start = start

            fabrik(self.points, self.target)
            self.fix_bend()

            if self.return_mode:
                delta = target - self.target
                if delta.length() > 0:
                    self.target += delta.normalize() * self.speed
                if self.target.distance_to(target) < 1:
                    self.return_mode = False
            elif self.target.distance_to(target) > self.range:
                self.return_mode = True
        else:
            self.target = target
            offset = start - self.start
            for point in self.points:
                point += offset
            self.start = start
        self.phase += 1

    def fix_bend(self):
        """Reflect the knee joint if it bends toward the wrong side."""
        perpendicular = (self.points[0] - self.points[2]).rotate(90)
        if np.sign(perpendicular.dot(self.points[0] - self.points[1])) != np.sign(self.length):
            knee = self.points[1] - self.points[0]
            axis = (self.points[0] - self.points[2]).normalize()
            axis_dot = axis.dot(axis)
            if axis_dot != 0:
                self.points[1] = 2 * (knee.dot(axis) / axis_dot) * axis - knee + self.points[0]

    def draw(self, surf, transform=lambda rect: rect):
        """Draw leg segments as anti-aliased lines."""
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
