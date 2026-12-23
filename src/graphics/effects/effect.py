"""Base class for timed sprite visual effects."""

from src.graphics.sprite import Sprite


class Effect(Sprite):
    """Base Effect class with duration measured in seconds."""

    def __init__(self, game, sprite, **kwargs):
        super().__init__()
        self.game = game
        self.sprite = sprite
        self.duration = 1.0
        self.accumulator = 0.0
        self.over = False
        self.dump(kwargs)

    def update(self):
        """Advance the effect timer."""
        self.accumulator += self.game.dt()

    def check_for_end(self):
        """Mark finished and kill this effect once its duration elapses."""
        if self.accumulator > self.duration:
            self.accumulator = 0.0
            self.over = True
            self.kill()
