"""Audio, display, and input settings menu screen."""

from src.core import config
from src.graphics import colors
from src.ui.widgets import ImageButton, SettingSlider, Text

from .base import Menu


class SettingsMenu(Menu):
    """Interactive settings menu for volume, display resolution, FPS, and AA."""

    def __init__(self, game):
        super().__init__(game)
        self.return_button = self._build_return_button(game)
        self.audio_slider_1 = SettingSlider(
            game,
            (100, 350),
            add_groups=[self.comps, self.hudlayer],
        )
        self.audio_slider_2 = SettingSlider(
            game,
            (100, 500),
            add_groups=[self.comps, self.hudlayer],
        )

        ImageButton(
            game,
            (800, 250),
            text="Toggle FPS",
            on_click=game.toggle_fps,
            groups=[self.comps, self.hudlayer],
        )
        ImageButton(
            game,
            (800, 330),
            text="Toggle Anti - Aliasing",
            on_click=game.toggle_antialiasing,
            groups=[self.comps, self.hudlayer],
        )
        ImageButton(
            game,
            (800, 530),
            text="Joystick Disable",
            on_click=game.disable_joystick,
            groups=[self.comps, self.hudlayer],
        )
        self.hudlayer.add(
            Text("title1", "Audio Control", colors.orange_red, game.antialiasing, (75, 250)),
            Text("caption1", "Music Volume", colors.orange_red, game.antialiasing, (75, 325)),
            Text("caption1", "Fx Volume", colors.orange_red, game.antialiasing, (75, 475)),
            Text("main-title1", config.TITLE, colors.orange_red, game.antialiasing, (30, 30)),
        )

        for index, mode in enumerate(self.game.display.get_modes()):
            ImageButton(
                game,
                (100 + index * 200, 630),
                text=f"Size: {mode}",
                on_click=self._make_mode_setter(mode),
                groups=[self.comps, self.hudlayer],
            )

        self.audio_slider_1.set_ratio(game.mixer.music_volume)
        self.audio_slider_2.set_ratio(game.mixer.fx_volume)
        self.run()

    def _build_return_button(self, game):
        return ImageButton(
            game,
            (game.width() - 240, 70),
            text="Return",
            center=True,
            colors=[colors.yellow, colors.white],
            groups=[self.comps, self.hudlayer],
        )

    def _make_mode_setter(self, mode):
        def set_mode():
            self.game.display.set_mode(mode)
            self.return_button.kill()
            self.return_button = self._build_return_button(self.game)

        return set_mode

    def apply_comps(self):
        """Sync slider positions back to the audio mixer."""
        self.game.mixer.set_music_volume(self.audio_slider_1.get_ratio())
        self.game.mixer.set_fx_volume(self.audio_slider_2.get_ratio())

    def update(self):
        """Apply setting changes and exit when Return is clicked."""
        self.apply_comps()
        if self.return_button.clicked:
            self.running = False
