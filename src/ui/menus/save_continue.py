"""Continue / New Game selection menu."""

import pygame

from src.core.config import asset
from src.graphics import colors
from src.graphics.fx import FadeOut
from src.ui.widgets import ImageButton

from .base import Menu


class SaveContinueMenu(Menu):
    """Lets the player resume an existing save or start fresh."""

    def __init__(self, game):
        super().__init__(game)
        self.continue_btn = ImageButton(
            game,
            (0, 340),
            text="Continue",
            center=True,
            colors=[colors.rgba(colors.yellow, 255), colors.white],
            wh=(300, 60),
            rounded=True,
        )
        self.new_game_btn = ImageButton(
            game,
            (0, 460),
            text="New Game",
            center=True,
            colors=[colors.yellow, colors.white],
            wh=(250, 60),
        )
        self.comps.add(self.continue_btn, self.new_game_btn)
        for comp in self.comps:
            comp.rect.centerx = game.width() / 2
        self.hudlayer.add([comp for comp in self.comps if comp not in self.hudlayer])

        self.game.p_sprites = pygame.sprite.Group()
        self.title = pygame.image.load(asset("objects/TheCaverns2.png"))
        self.title.set_colorkey((255, 255, 255))
        self.title_rect = self.title.get_rect(y=-80, centerx=game.width() / 2)

        sword_source = pygame.image.load(asset("screens/part_one.png"))
        self.sword_img = pygame.transform.scale(sword_source, (440, 100))
        self.sword_rect = self.sword_img.get_rect(y=170, centerx=game.width() / 2 + 8)
        self.fx = pygame.sprite.Group()
        self.run()

    def update(self):
        """Handle button clicks and update active fade transitions."""
        if self.continue_btn.clicked:
            FadeOut(self.game, on_end=self.turnoff, groups=self.fx, no_kill=True)
        elif self.new_game_btn.clicked:
            self.game.wipe_save()
            FadeOut(self.game, on_end=self.turnoff, groups=self.fx, no_kill=True)

        self.fx.update()

    def turnoff(self):
        """Exit the save selection screen."""
        self.running = False

    def render(self):
        """Draw buttons, logo, subtitle banner, and transition overlay."""
        super().render()
        self.game.fg.blit(self.title, self.title_rect)
        self.game.fg.blit(self.sword_img, self.sword_rect)
        for effect in self.fx:
            effect.draw(self.game.fg, None)
