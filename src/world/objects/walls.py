"""Static wall colliders supporting boxes and arbitrary Tiled polygons."""

import pygame
import pymunk
import pymunk.autogeometry

from src.core import config
from src.core.physics import CollisionType
from src.graphics.sprite import Sprite


def is_clockwise(points):
    """Return True if a closed polygon vertex sequence is wound clockwise."""
    area = 0
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        area += (x2 - x1) * (y2 + y1)
    return area > 0


class Wall(Sprite):
    """Static pymunk wall collider supporting box and decomposed polygon shapes."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        if config.DEBUG:
            self.groups = (game.groups.colliders, game.layer1)
        else:
            self.groups = game.groups.colliders
        super().__init__(self.groups)

        self.obj_t = obj_t
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.shapes = []

        if hasattr(obj_t, "points"):
            points = [tuple(point) for point in obj_t.points]
            if points[0] != points[-1]:
                points.append(points[0])
            if is_clockwise(points):
                points.reverse()

            for part in pymunk.autogeometry.convex_decomposition(points, 0.2):
                shape = pymunk.Poly(game.space.static_body, part)
                shape.friction = 0.5
                shape.collision_type = CollisionType.WALL
                self.game.space.add(shape)
                self.shapes.append(shape)
            self.game.space.add(self.body)
        else:
            self.body.position = self.rect.center
            self.shape = pymunk.Poly.create_box(self.body, (obj_t.width, obj_t.height))
            self.shape.collision_type = CollisionType.WALL
            self.shape.friction = 0.5
            self.game.space.add(self.body, self.shape)
            self.shapes.append(self.shape)

        self.color = (255, 255, 255)
        self.target_obj = "Entrance"
        self.dump(kwargs, obj_t.properties)

    def draw(self, ctx, transform):
        """Walls are invisible geometry."""

    def kill(self):
        """Remove all associated wall shapes from the physics space."""
        for shape in self.shapes:
            if shape in self.game.space.shapes:
                self.game.space.remove(shape)
        if self.body in self.game.space.bodies:
            self.game.space.remove(self.body)
        super().kill()
