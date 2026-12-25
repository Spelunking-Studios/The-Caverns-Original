"""Door, entrance, teleporter, victory, and floor-exit world objects."""

import math

import pygame

from src.core.config import now
from src.graphics import LightSource, colors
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
        full_rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.rect = pygame.Rect(0, 0, min(24, int(full_rect.width)), min(24, int(full_rect.height)))
        self.rect.center = full_rect.center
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
        full_rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        self.rect = pygame.Rect(0, 0, min(24, int(full_rect.width)), min(24, int(full_rect.height)))
        self.rect.center = full_rect.center
        self.dump(kwargs, obj_t.properties)

    def update(self):
        """Fade out and advance to the next floor when colliding with the player."""
        if self.rect.colliderect(self.game.player.move_rect):
            self.game.pause = True

            def advance():
                self.game.unpause()
                self.game.map.next_floor()

            FadeOut(self.game, on_end=advance)


class CavernExit(Sprite):
    """Arcane cavern exit portal sealed until the player finds the Seal Key."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1)
        super().__init__(self.groups)
        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)
        # Keep the visual portal large while using a tight center hitbox.
        self.trigger_rect = pygame.Rect(0, 0, 24, 24)
        self.trigger_rect.center = self.rect.center
        self.dump(kwargs, getattr(obj_t, "properties", {}))
        self._unlocked_visual = None
        self._prompted_sealed = False
        self._leaving = False
        self.image = self._make_portal_surface(False)
        self.light = LightSource(
            game,
            self.rect.copy(),
            power=0.55,
            radius=160,
            color=colors.coral_red,
        )

    def _make_portal_surface(self, unlocked):
        size = max(32, int(min(self.rect.width, self.rect.height)))
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        outer = colors.cyan if unlocked else colors.coral_red
        inner = colors.light_teal1 if unlocked else colors.vintage_wine
        pygame.draw.circle(surface, (outer[0], outer[1], outer[2], 120), center, size // 2 - 2, 4)
        pygame.draw.circle(surface, (inner[0], inner[1], inner[2], 70), center, size // 3)
        pygame.draw.circle(surface, outer, center, size // 5, 2)
        return surface

    def update(self):
        """Sync portal glow with key status and trigger victory exit when unlocked."""
        unlocked = bool(getattr(self.game, "has_cavern_key", False))
        if unlocked != self._unlocked_visual:
            self._unlocked_visual = unlocked
            self.image = self._make_portal_surface(unlocked)
            if self.light is not None:
                glow = colors.cyan if unlocked else colors.coral_red
                self.light.point_light.set_color(*glow)

        if self.light is not None:
            self.light.pos = pygame.Vector2(self.rect.center)
            base_power = 0.75 if unlocked else 0.48
            self.light.power = base_power + math.sin(now() * 0.004) * 0.08

        colliding = self.trigger_rect.colliderect(self.game.player.rect)
        if not colliding:
            self._prompted_sealed = False
            return

        if unlocked and not self._leaving:
            self._leaving = True
            self.game.pause = True

            def finish():
                self.game.unpause()
                self.game.won = True
                self.game.end = True

            FadeOut(self.game, on_end=finish)
        elif not unlocked and not self._prompted_sealed:
            character = getattr(self.game, "character", None)
            seen = (
                "seen_seal_intro" in character.story_events
                if character is not None
                else bool(getattr(self.game, "_seal_prompt_shown", False))
            )
            if not seen:
                self._prompted_sealed = True
                if character is not None:
                    character.story_events.append("seen_seal_intro")
                else:
                    self.game._seal_prompt_shown = True
                self.game.dialogue_screen.dialogue_from_text(
                    "The cavern exit is magically sealed. Find the Seal Key deeper inside!"
                )

    def kill(self):
        """Detach portal glow light when killed."""
        if getattr(self, "light", None) is not None:
            self.light.kill()
        super().kill()
