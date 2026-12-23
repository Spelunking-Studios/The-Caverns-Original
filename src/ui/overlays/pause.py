"""Pause screen overlay with audio sliders and display toggles."""

import pygame

from src.graphics import colors
from src.graphics.sprite import Sprite
from src.ui.widgets import ImageButton, SettingSlider, Text


class PauseOverlay(Sprite):
    """Translucent pause overlay offering audio controls and quick toggles."""

    def __init__(self, game):
        self.game = game
        super().__init__(game.overlayer)
        self.components = pygame.sprite.Group()
        self.text = []
        self.active = False
        self.rect = pygame.Rect(0, 0, self.game.width(), self.game.height())
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA).convert_alpha()
        self.load_components()
        self.render()

    def load_components(self):
        """Rebuild interactive widgets and labels for the pause screen."""
        for comp in list(self.components):
            comp.kill()

        self.audio_slider_1 = SettingSlider(
            self.game,
            (100, 350),
            add_groups=[self.components],
        )
        self.audio_slider_2 = SettingSlider(
            self.game,
            (100, 500),
            add_groups=[self.components],
        )
        self.audio_slider_1.image.set_colorkey((0, 0, 0))
        self.audio_slider_2.image.set_colorkey((0, 0, 0))

        self.fps_button = ImageButton(
            self.game,
            (800, 250),
            text="Toggle FPS",
            on_click=self.game.toggle_fps,
            groups=[self.components],
            center=True,
            colors=[colors.yellow, colors.white],
        )
        self.antialiasing_button = ImageButton(
            self.game,
            (800, 330),
            text="Toggle Anti - Aliasing",
            on_click=self.game.toggle_antialiasing,
            groups=[self.components],
            center=True,
            colors=[colors.yellow, colors.white],
        )
        ImageButton(
            self.game,
            (350, 550),
            groups=[self.components],
            text="Return to Town",
            on_click=self.game.return_to_town,
            center=True,
            colors=[colors.yellow, colors.white],
        )

        self.text = [
            Text(
                "title2",
                "Paused",
                colors.orange_red,
                self.game.antialiasing,
                (self.rect.width / 2.3, 15),
            ),
            Text("title1", "Audio Control", colors.orange_red, self.game.antialiasing, (75, 250)),
            Text("caption1", "Music Volume", colors.orange_red, self.game.antialiasing, (75, 325)),
            Text("caption1", "Fx Volume", colors.orange_red, self.game.antialiasing, (75, 475)),
        ]
        self._sync_sliders_from_mixer()

    def _sync_sliders_from_mixer(self):
        self.audio_slider_1.set_ratio(self.game.mixer.music_volume)
        self.audio_slider_2.set_ratio(self.game.mixer.fx_volume)

    def apply_components(self):
        """Write current slider ratios back to the audio mixer."""
        self.game.mixer.set_music_volume(self.audio_slider_1.get_ratio())
        self.game.mixer.set_fx_volume(self.audio_slider_2.get_ratio())

    def activate(self):
        """Display the pause overlay and refresh slider positions."""
        self.active = True
        self._sync_sliders_from_mixer()

    def deactivate(self):
        """Hide the pause overlay."""
        self.active = False

    def update(self):
        """Update widgets and apply volume adjustments while active."""
        if not self.active:
            return
        self.render()
        self.components.update()
        self.apply_components()

    def render(self):
        """Draw translucent backdrop, controls, and labels."""
        self.image.fill((0, 0, 0, 190))
        for comp in self.components:
            self.image.blit(comp.image, comp.rect)
        for label in self.text:
            self.image.blit(label.image, label.pos)
