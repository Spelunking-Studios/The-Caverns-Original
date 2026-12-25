"""Instructions / controls menu screen."""

from src.core import config
from src.core import input as game_input
from src.graphics import colors
from src.ui.widgets import ImageButton, Text

from .base import Menu

INSTRUCTIONS_TEXT = (
    "use your mouse to aim the player \n"
    "Click to attack\n"
    " WASD to move\n"
    "TAB for inventory\n"
    "P for pause menu\n"
    "SPACE to end dialogue\n"
    "F for fullscreen"
)


class CompendiumMenu(Menu):
    """Displays game controls and instructions."""

    def __init__(self, game):
        super().__init__(game)
        self.return_button = ImageButton(
            game,
            (game.width() - 236, 36),
            text="Return",
            wh=(200, 56),
            groups=[self.comps, self.hudlayer],
        )
        self.comps.add(
            Text(
                "instruction-text",
                INSTRUCTIONS_TEXT,
                colors.orange_red,
                game.antialiasing,
                (80, 160),
                True,
            ),
            Text(
                "main-title1",
                config.TITLE,
                colors.orange_red,
                game.antialiasing,
                (30, game.height() - 70),
                False,
            ),
        )
        self.hudlayer.add([comp for comp in self.comps if comp not in self.hudlayer])
        self.run()

    def update(self):
        """Close the screen on Return click or start hotkey."""
        if self.return_button.clicked or game_input.check_key(config.KEY_SET["start"]):
            self.running = False
