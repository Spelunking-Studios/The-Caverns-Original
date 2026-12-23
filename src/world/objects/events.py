"""Triggerable map events (dialogue popups, victory checks)."""

import pygame

from src.core.config import now
from src.graphics.sprite import Sprite


class Event(Sprite):
    """Invisible trigger region persisted in `progress['events_triggered']`."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1)
        self.game_id = None
        self.id = obj_t.id
        self.triggered = False
        self.repeatable = False
        self.last_triggered = 0
        super().__init__(self.groups)

        self.dump(kwargs, obj_t.properties)
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)

        if not self.game_id:
            self.game_id = f"{self.game.map.floor.room.get_id()}/{self.id}"
        if self.game_id in game.progress["events_triggered"]:
            self.triggered = True

    def update(self):
        """Fire `trigger()` when the player steps inside the event bounds."""
        if not (self.repeatable or not self.triggered):
            return

        if self.rect.colliderect(self.game.player.rect):
            if not self.triggered:
                self.trigger()
                self.last_triggered = now()
        else:
            self.triggered = False

    def save(self):
        """Record this event id in the player's saved progress."""
        if self.game_id not in self.game.progress["events_triggered"]:
            self.game.progress["events_triggered"].append(self.game_id)

    def trigger(self):
        """Mark the event triggered and persist it."""
        self.triggered = True
        self.save()

    def draw(self, ctx, transform=None):
        """Events are invisible triggers."""


class DialogueEvent(Event):
    """Displays configured text in the dialogue overlay when triggered."""

    text = ""

    def trigger(self):
        """Open dialogue with this event's text."""
        self.game.dialogue_screen.dialogue_from_text(self.text)
        super().trigger()


class VictoryEvent(Event):
    """Ends the main loop once `game.won` is True."""

    def __init__(self, game, obj_t, **kwargs):
        super().__init__(game, obj_t, **kwargs)
        self.repeatable = True

    def trigger(self):
        """Signal loop exit after victory."""
        if self.game.won:
            self.game.end = True
