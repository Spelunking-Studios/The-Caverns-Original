"""Credits menu screen."""

from src.core import config
from src.core import input as game_input
from src.graphics import colors
from src.ui.widgets import ImageButton, Text

from .base import Menu


class CreditsMenu(Menu):
    """Displays project contributors and roles."""

    def __init__(self, game):
        super().__init__(game)
        self.return_button = ImageButton(
            game,
            (game.width() / 2 - 100, game.height() - 100),
            text="Return",
            wh=(200, 56),
            colors=[colors.yellow, colors.white],
            groups=[self.comps, self.hudlayer],
        )
        entries = [
            Text("title1", "─────Credits─────", colors.orange_red, game.antialiasing, (0, 50)),
            Text(
                "credits-names",
                "Benjamin Landon                                             Code",
                colors.orange_red,
                game.antialiasing,
                (0, 225),
            ),
            Text(
                "credits-names",
                "Luke Gonsalves        Code, Design, Graphics",
                colors.orange_red,
                game.antialiasing,
                (0, 300),
            ),
            Text(
                "credits-names",
                "Matthew Hosier                     Design, Graphics",
                colors.orange_red,
                game.antialiasing,
                (0, 375),
            ),
        ]
        half_width = game.width() / 2
        for entry in entries:
            entry.rect.centerx = half_width

        self.hudlayer.add(entries)
        self.run()

    def update(self):
        """Close credits on Return click or start hotkey."""
        if self.return_button.clicked or game_input.check_key(config.KEY_SET["start"]):
            self.running = False
