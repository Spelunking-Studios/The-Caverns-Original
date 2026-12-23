"""Door, entrance, teleporter, victory, and floor-exit world objects."""

import pygame

from src.graphics.fx import FadeIn, FadeOut
from src.graphics.sprite import Sprite


class Door(Sprite):
    """Transitions the player to another room inside the current floor."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = game.sprites
        super().__init__(self.groups)
        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.target_room = "room1-floor1"
        self.target_obj = "entrance"
        self.dump(kwargs, obj_t.properties)

    def update(self):
        """Trigger room transition when colliding with the player."""
        if self.rect.colliderect(self.game.player.rect):
            self.on_collide()

    def on_collide(self):
        """Fade out, switch rooms, and fade back in."""
        self.game.pause = True

        def switch():
            self.game.unpause()
            self.game.map.switch_room(self.target_room, self.target_obj)
            FadeIn(self.game)

        FadeOut(self.game, on_end=switch)


class Victory(Door):
    """Door object that ends the run in victory when entered."""

    def on_collide(self):
        """Fade out and flag the game as won."""
        self.game.pause = True

        def finish():
            self.game.unpause()
            self.game.end = True
            self.game.won = True
            FadeIn(self.game)

        FadeOut(self.game, on_end=finish)


class Entrance(Sprite):
    """Spawn marker placed in Tiled rooms."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, **kwargs):
        self.groups = game.sprites
        super().__init__(self.groups)
        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.dump(kwargs, obj_t.properties)


# Factory aliases kept in PascalCase to match Tiled `.tmx` object names.
def Entrance1(game, obj_t):  # noqa: N802
    """Create a generic Entrance marker."""
    return Entrance(game, obj_t)


def Entrance2(game, obj_t):  # noqa: N802
    """Create a generic Entrance marker."""
    return Entrance(game, obj_t)


def Entrance3(game, obj_t):  # noqa: N802
    """Create a generic Entrance marker."""
    return Entrance(game, obj_t)


def Entrance4(game, obj_t):  # noqa: N802
    """Create a generic Entrance marker."""
    return Entrance(game, obj_t)


class Teleporter(Sprite):
    """Moves the player to another object within the same room."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = game.sprites
        super().__init__(self.groups)
        self.level = self.game.map.get_room()
        self.lid = obj_t.id
        self.target = 0
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.dump(kwargs, obj_t.properties)

        self.dest = self.level.get_obj_by_id(self.target)
        self.target_pos = pygame.Vector2(self.dest.x, self.dest.y) if self.dest else None

    def update(self):
        """Fade and relocate the player when touching the teleporter."""
        if self.target_pos is not None and self.game.player.move_rect.colliderect(self.rect):
            self.game.pause = True

            def teleport():
                self.game.unpause()
                self.game.player.set_position((self.target_pos.x, self.target_pos.y), True)
                FadeIn(self.game)

            FadeOut(self.game, on_end=teleport)


class Exit(Sprite):
    """Advances the game map to the next floor."""

    color = (255, 255, 255)

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = game.sprites
        super().__init__(self.groups)
        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.dump(kwargs, obj_t.properties)

    def update(self):
        """Fade out and advance to the next floor when colliding with the player."""
        if self.rect.colliderect(self.game.player.move_rect):
            self.game.pause = True

            def advance():
                self.game.unpause()
                self.game.map.next_floor()

            FadeOut(self.game, on_end=advance)
