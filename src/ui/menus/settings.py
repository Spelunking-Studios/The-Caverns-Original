"""Audio, display, and input settings menu screen."""

from src.core import config
from src.graphics import colors
from src.ui.widgets import ImageButton, SettingSlider, Text

from .base import Menu


class SettingsMenu(Menu):
    """Interactive settings menu for volume, display resolution, FPS, and AA."""

    def __init__(self, game):
        super().__init__(game)
        self.audio_slider_1 = None
        self.audio_slider_2 = None
        self.return_button = None
        self.rebuild(
            music_ratio=game.mixer.music_volume,
            fx_ratio=game.mixer.fx_volume,
        )
        self.run()

    def rebuild(self, music_ratio=None, fx_ratio=None):
        """Lay out all settings controls relative to the current display size."""
        if music_ratio is None and self.audio_slider_1 is not None:
            music_ratio = self.audio_slider_1.get_ratio()
        if fx_ratio is None and self.audio_slider_2 is not None:
            fx_ratio = self.audio_slider_2.get_ratio()
        music_ratio = self.game.mixer.music_volume if music_ratio is None else music_ratio
        fx_ratio = self.game.mixer.fx_volume if fx_ratio is None else fx_ratio

        self.comps.empty()
        self.hudlayer.empty()

        game = self.game
        width, height = game.width(), game.height()
        left_x = max(40, int(width * 0.08))
        right_x = max(left_x + 360, int(width * 0.56))
        top_y = max(140, int(height * 0.24))

        self.return_button = ImageButton(
            game,
            (width - 236, 36),
            text="Return",
            wh=(200, 56),
            colors=[colors.yellow, colors.white],
            groups=[self.comps, self.hudlayer],
        )

        self.hudlayer.add(
            Text("main-title1", config.TITLE, colors.orange_red, game.antialiasing, (30, 26)),
            Text("title1", "Audio Control", colors.orange_red, game.antialiasing, (left_x, top_y)),
            Text(
                "caption1",
                "Music Volume",
                colors.orange_red,
                game.antialiasing,
                (left_x, top_y + 72),
            ),
            Text(
                "caption1",
                "Fx Volume",
                colors.orange_red,
                game.antialiasing,
                (left_x, top_y + 168),
            ),
        )

        self.audio_slider_1 = SettingSlider(
            game,
            (left_x + 12, top_y + 104),
            add_groups=[self.comps, self.hudlayer],
        )
        self.audio_slider_2 = SettingSlider(
            game,
            (left_x + 12, top_y + 200),
            add_groups=[self.comps, self.hudlayer],
        )
        self.audio_slider_1.set_ratio(music_ratio)
        self.audio_slider_2.set_ratio(fx_ratio)

        toggle_w = min(280, max(200, width - right_x - 40))
        ImageButton(
            game,
            (right_x, top_y + 16),
            text="Toggle FPS",
            wh=(toggle_w, 54),
            on_click=game.toggle_fps,
            groups=[self.comps, self.hudlayer],
        )
        ImageButton(
            game,
            (right_x, top_y + 92),
            text="Toggle Anti - Aliasing",
            wh=(toggle_w, 54),
            on_click=game.toggle_antialiasing,
            groups=[self.comps, self.hudlayer],
        )
        ImageButton(
            game,
            (right_x, top_y + 168),
            text="Joystick Disable",
            wh=(toggle_w, 54),
            on_click=game.disable_joystick,
            groups=[self.comps, self.hudlayer],
        )

        # Wrap resolution buttons cleanly inside the viewport so none overflow off-screen.
        modes = self.game.display.get_modes()
        btn_w = 210
        btn_h = 48
        gap_x = 16
        gap_y = 14
        usable_w = max(btn_w, width - left_x * 2)
        cols = max(1, (usable_w + gap_x) // (btn_w + gap_x))
        rows = (len(modes) + cols - 1) // cols
        grid_h = rows * btn_h + max(0, rows - 1) * gap_y
        res_start_y = max(top_y + 260, height - grid_h - 42)

        for index, mode in enumerate(modes):
            col = index % cols
            row = index // cols
            bx = left_x + col * (btn_w + gap_x)
            by = res_start_y + row * (btn_h + gap_y)
            ImageButton(
                game,
                (bx, by),
                text=f"{mode[0]} x {mode[1]}",
                wh=(btn_w, btn_h),
                on_click=self._make_mode_setter(mode),
                groups=[self.comps, self.hudlayer],
            )

    def _make_mode_setter(self, mode):
        def set_mode():
            music_ratio = self.audio_slider_1.get_ratio()
            fx_ratio = self.audio_slider_2.get_ratio()
            self.game.display.set_mode(mode)
            self.rebuild(music_ratio=music_ratio, fx_ratio=fx_ratio)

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
