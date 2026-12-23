"""Camera tracking and world-to-screen coordinate conversion."""

import pygame

from src.core import config


class Camera:
    """Tracks a target sprite and shifts world coordinates into viewport space."""

    def __init__(self, game, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height
        self.limit = config.CAM_LIMIT
        self.game = game
        self.target = game.player

    def apply(self, entity):
        """Return an entity's rect shifted by the camera offset."""
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect):
        """Return a rect shifted by the camera offset."""
        return rect.move(self.camera.topleft)

    def apply_vec(self, vec):
        """Return a vector shifted by the camera offset."""
        return vec + self.camera.topleft

    def apply_tuple(self, point):
        """Return an (x, y) tuple shifted by the camera offset."""
        return point[0] + self.camera.topleft[0], point[1] + self.camera.topleft[1]

    def toggle_target(self):
        """Toggle camera focus between the player and the current room's door if present."""
        if self.target == self.game.player:
            room = self.game.map.get_room() if getattr(self.game, "map", None) else None
            door = getattr(room, "door", None)
            if door is not None:
                self.target = door
        else:
            self.target = self.game.player

    def update(self):
        """Recalculate camera offset around the target and clamp to room bounds."""
        room = self.game.map.floor.room
        self.width, self.height = room.width, room.height
        x = -self.target.rect.centerx + int(self.game.width() / 2)
        y = -self.target.rect.centery + int(self.game.height() / 2)

        if self.limit:
            x = min(0, x)
            y = min(0, y)
            x = max(-(self.width - self.game.width()), x)
            y = max(-(self.height - self.game.height()), y)

        if self.width < self.game.width():
            x = self.game.width() / 2 - self.width / 2
        if self.height < self.game.height():
            y = self.game.height() / 2 - self.height / 2

        self.camera = pygame.Rect(x, y, self.width, self.height)
