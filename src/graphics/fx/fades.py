"""Full-screen fade transition effects."""

import pygame

from src.graphics.sprite import Sprite


class FadeOut(Sprite):
    """Fades the screen to a solid color overlay and triggers an optional callback."""

    def __init__(self, game, **kwargs):
        self.game = game
        self.groups = None
        self.alpha = 0
        self.speed = 4
        self.fade_back = False
        self.on_end = None
        self.no_kill = False
        self.ended = False
        self.color = (0, 0, 0)
        self.start_delay = 0

        self.dump(kwargs)
        if self.groups is None:
            if self.on_end:
                self.groups = (game.p_sprites, game.fx_layer)
            else:
                self.groups = (game.sprites, game.fx_layer)
        super().__init__(self.groups)

        self.rect = pygame.Rect(0, 0, self.game.width(), self.game.height())
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.image.fill(self.color)
        self.image.set_alpha(self.alpha)
        self.start_time = pygame.time.get_ticks()

    def update(self):
        """Increment overlay alpha until fully faded, then invoke `on_end`."""
        if pygame.time.get_ticks() - self.start_time >= self.start_delay:
            if self.alpha > 220:
                if self.fade_back:
                    FadeIn(self.game)
                self.end()
                self.ended = True
            else:
                self.alpha += self.speed * self.game.dt2()

        self.image.set_alpha(self.alpha)

    def end(self):
        """Run the completion callback once and kill unless `no_kill` is set."""
        if self.on_end and not self.ended:
            self.on_end()
        if not self.no_kill:
            self.kill()


class FadeIn(Sprite):
    """Fades a solid black overlay away to reveal the scene."""

    def __init__(self, game, **kwargs):
        self.game = game
        self.groups = None
        self.alpha = 255
        self.speed = 5
        self.on_end = None

        self.dump(kwargs)
        if self.groups is None:
            if self.on_end:
                self.groups = (game.p_sprites, game.fx_layer)
            else:
                self.groups = (game.sprites, game.fx_layer)
        super().__init__(self.groups)

        self.rect = pygame.Rect(0, 0, self.game.width(), self.game.height())
        self.image = pygame.Surface(self.rect.size).convert_alpha()
        self.image.fill((0, 0, 0))
        self.image.set_alpha(self.alpha)

    def update(self):
        """Decrement overlay alpha until transparent, then invoke `on_end`."""
        if self.alpha < 2 * self.speed:
            self.end()
        else:
            self.alpha -= self.speed * self.game.dt2()
        self.image.set_alpha(self.alpha)

    def end(self):
        """Run the completion callback and kill this overlay."""
        if self.on_end:
            self.on_end()
        self.kill()
