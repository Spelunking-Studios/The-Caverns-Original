"""World map overlay toggled via the map hotkey."""

import pygame

from src.core import input as game_input
from src.core.config import asset
from src.graphics.sprite import Sprite


class MapOverlay(Sprite):
    """Full-screen map image overlay."""

    def __init__(self, game):
        self.game = game
        super().__init__(game.overlayer)
        self.components = pygame.sprite.Group()
        self.text = []
        self.active = False
        self.rect = pygame.Rect(0, 0, self.game.width(), self.game.height())
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.load_components()
        self.render()

    def load_components(self):
        """Clear subcomponents and load the scaled world map image."""
        for comp in list(self.components):
            comp.kill()

        map_source = pygame.image.load(asset("gameMap.png"))
        self.map_image = pygame.transform.scale(
            map_source,
            (int(self.game.width()), int(self.game.height())),
        ).convert_alpha()

    def activate(self):
        """Show the map overlay."""
        self.active = True

    def deactivate(self):
        """Hide the map overlay."""
        self.active = False

    def update(self):
        """Toggle map visibility on map hotkey presses past debounce delay."""
        current_ticks = pygame.time.get_ticks()
        if self.active:
            self.render()
            self.components.update()
            if game_input.check_key("map") and current_ticks - self.game.last_pause >= 180:
                self.deactivate()
                self.game.unpause()
                self.game.last_pause = current_ticks
        elif game_input.check_key("map") and current_ticks - self.game.last_pause >= 180:
            self.activate()
            self.game.pause = True
            self.game.last_pause = current_ticks

    def render(self):
        """Draw dark backdrop and map artwork."""
        self.image.fill((0, 0, 0, 190))
        self.image.blit(self.map_image, (0, 0))
