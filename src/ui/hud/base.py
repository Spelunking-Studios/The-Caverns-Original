"""Base class for in-game HUD elements."""

from src.graphics.sprite import Sprite


class Hud(Sprite):
    """Base HUD sprite registered on game.sprites and game.hud_layer."""

    def __init__(self, game):
        self.game = game
        self.groups = (game.sprites, game.hud_layer)
        super().__init__(self.groups)
        self.active = True

    def activate(self):
        """Show/enable this HUD element."""
        self.active = True

    def deactivate(self):
        """Hide/disable this HUD element."""
        self.active = False

    def render(self):
        """Subclasses override to refresh `self.image`."""

    def update(self):
        """Refresh the HUD graphic each frame."""
        self.render()
