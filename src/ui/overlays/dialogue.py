"""Dialogue box overlay with paginated word-wrapped text."""

import pygame

from src.core import input as game_input
from src.core.config import asset, fonts
from src.graphics import colors
from src.graphics.sprite import Sprite
from src.ui.widgets import create_frame


class DialogueOverlay(Sprite):
    """Manages active Dialogue boxes stacked at the bottom of the screen."""

    def __init__(self, game):
        self.game = game
        self.fade_in_time = 1400
        super().__init__(game.overlayer)
        self.components = pygame.sprite.Group()
        self.text = []
        self.active = False
        self.rect = pygame.Rect(0, 0, self.game.width(), self.game.height())
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA).convert_alpha()
        self.load_components()
        self.render()
        self.last_interact = pygame.time.get_ticks()

    def load_components(self):
        """Initialize the empty dialogue component group."""
        self.components = pygame.sprite.Group()

    def activate(self):
        """Pause gameplay and display active dialogue boxes."""
        self.active = True
        current_ticks = pygame.time.get_ticks()
        self.last_interact = current_ticks
        self.game.pause = True
        self.game.last_pause = current_ticks

    def deactivate(self):
        """Hide dialogue boxes and resume gameplay."""
        self.active = False
        current_ticks = pygame.time.get_ticks()
        self.last_interact = current_ticks
        self.game.pause = False
        self.game.last_pause = current_ticks

    def update(self):
        """Advance or dismiss dialogue boxes when the interact key is pressed."""
        if not self.active:
            return

        current_ticks = pygame.time.get_ticks()
        sprites = self.components.sprites()
        self.render()
        if not sprites:
            self.deactivate()
            return

        self.components.update()
        if game_input.check_key("interact") and current_ticks - self.last_interact > 200:
            if sprites[-1].finished:
                for comp in list(self.components):
                    comp.kill()
                self.deactivate()

    def render(self):
        """Clear overlay and draw all active dialogue boxes."""
        self.image.fill((0, 0, 0, 0))
        for comp in self.components:
            comp.draw(self.image)

    def dialogue_from_npc(self, npc):
        """Open dialogue with an NPC's text attribute."""
        self.activate()
        self.components.add(Dialogue(self.game, npc.text))

    def dialogue_from_text(self, text):
        """Open dialogue for a single string or sequence of strings."""
        self.activate()
        entries = [text] if isinstance(text, str) else text
        for entry in entries:
            self.components.add(Dialogue(self.game, entry))


class Dialogue(Sprite):
    """Individual framed dialogue panel with zoom-in animation and pagination."""

    def __init__(self, game, text, **kwargs):
        self.game = game
        self.groups = game.sprites
        super().__init__(self.groups)
        self.height = 8
        self.tile_size = 32
        self.scale = 0.0
        self.text = text
        self.rect = pygame.Rect(
            0,
            self.game.height() - self.height * self.tile_size,
            self.game.width(),
            self.height * self.tile_size,
        )
        self.fade_in_time = 200
        self.text_color = colors.white
        self.last_interact = pygame.time.get_ticks()
        self.aalias = True
        self.border_palette = asset("objects/dialog-frame.png")
        self.render()
        self.finished = False

    def render(self):
        """Build the 9-slice frame and paginate the dialogue text."""
        panel_size = (self.game.width(), self.height * self.tile_size)
        self.image = pygame.Surface(panel_size, pygame.SRCALPHA)
        self.base_image = create_frame(
            self.game.width() / self.tile_size,
            self.height,
            self.tile_size,
            self.border_palette,
        )
        self.rend_text = DialogueText(
            "dialogue",
            self.text,
            (105, 125, 128),
            False,
            (self.tile_size, self.tile_size),
            (
                int(self.image.get_width() - self.tile_size * 2),
                int(self.image.get_height() - self.tile_size * 2),
            ),
        )
        self.base_image = self.base_image.convert_alpha()
        self.image.blit(self.base_image, (0, 0))
        self.render_text()
        self.image = self.image.convert_alpha()

    def render_text(self):
        """Blit the current text page onto `self.image`."""
        self.image.blit(self.rend_text.get_current(), self.rend_text.pos)

    def refresh(self):
        """Redraw the frame and the active text page."""
        self.image = self.base_image.copy()
        self.render_text()

    def update(self):
        """Animate panel zoom-in and advance pages on interact input."""
        current_ticks = pygame.time.get_ticks()
        elapsed = current_ticks - self.last_interact
        self.scale = round(elapsed / self.fade_in_time, 2) if elapsed < self.fade_in_time else 1.0

        if len(self.rend_text.images) > 1:
            if game_input.check_key("interact") and elapsed > 200:
                if self.rend_text.index + 1 >= len(self.rend_text.images):
                    self.finished = True
                else:
                    self.rend_text.index += 1
                self.refresh()
                self.last_interact = current_ticks
        else:
            self.finished = True

    def draw(self, ctx, transform=None):
        """Draw the dialogue panel with optional zoom scaling."""
        if self.scale != 1.0:
            original = self.image
            scaled = pygame.transform.scale_by(original, max(0.01, self.scale))
            scaled_rect = scaled.get_rect(center=self.rect.center)
            target = transform(scaled_rect) if transform else scaled_rect
            ctx.blit(scaled, target)
        else:
            super().draw(ctx, transform)


class DialogueText:
    """Splits dialogue copy into paginated word-wrapped pygame surfaces."""

    def __init__(
        self,
        font_key,
        text,
        color,
        antialias=True,
        pos=(0, 0),
        size=(900, 600),
        bg_color=(0, 0, 0, 0),
    ):
        self.font_key = font_key
        self.text = text
        self.color = color
        self.aalias = antialias
        self.pos = pygame.Vector2(pos)
        self.size = size
        self.bg_color = bg_color
        self.images = []
        self.index = 0
        self.render()
        self.rect = (self.pos.x, self.pos.y, size[0], size[1])

    def get_current(self):
        """Return the currently visible text page surface."""
        return self.images[self.index]

    def render(self):
        """Wrap text into as many page surfaces as required."""
        self.images = [pygame.Surface(self.size, pygame.SRCALPHA)]
        self.index = 0
        self.images[0].fill(self.bg_color)

        pad_y = 8
        font = fonts[self.font_key]
        lines = [line.split(" ") for line in self.text.splitlines()]
        space_width = font.size(" ")[0]
        max_width, max_height = self.size
        x, y = 0, 0

        for words in lines:
            for word in words:
                if not word:
                    continue
                word_surface = font.render(word, self.aalias, self.color)
                word_width, word_height = word_surface.get_size()
                if x + word_width >= max_width:
                    x = 0
                    y += word_height + pad_y
                if y > max_height - word_height:
                    x, y = 0, 0
                    new_page = pygame.Surface(self.size, pygame.SRCALPHA)
                    new_page.fill(self.bg_color)
                    self.images.append(new_page)
                    self.index += 1
                self.get_current().blit(word_surface, (x, y))
                x += word_width + space_width

        self.images = [img.convert_alpha() for img in self.images]
        self.index = 0

    def __str__(self):
        return self.text
