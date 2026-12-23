"""Player health and stamina HUD bar widgets."""

from math import sin

import pygame

from src.graphics import colors

from .base import Hud


class HealthHud(Hud):
    """Animated health bar that shifts to crimson and pulses when low."""

    def __init__(self, game, **kwargs):
        self.x = 400
        self.y = 640
        self.dump(kwargs)

        self.pos = (self.x, self.y)
        super().__init__(game)
        self.rect = pygame.Rect(*self.pos, 450, 20)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.bg_color = colors.deep_slate
        self.pad_x = 4
        self.pad_y = 3
        self.render()

    def render(self):
        """Redraw the health bar fill proportionally to player health."""
        self.image.fill(self.bg_color)
        stats = self.game.player.stats
        percent = max(0.0, min(1.0, stats.health / max(1, stats.health_max)))
        bar_color = colors.moss_green
        glow_range = 5
        if percent < 0.3:
            bar_color = colors.vintage_wine
            glow_range = 30

        animated_color = colors.light(bar_color, sin(pygame.time.get_ticks() / 100) * glow_range)
        inner_rect = (
            self.pad_x,
            self.pad_y,
            (self.rect.width - self.pad_x * 2) * percent,
            self.rect.height - self.pad_y * 2,
        )
        pygame.draw.rect(self.image, animated_color, inner_rect, 0, 5)


class StaminaHud(Hud):
    """Stamina bar drawn directly onto the target foreground surface."""

    def __init__(self, game, **kwargs):
        self.x = 400
        self.y = 680
        self.dump(kwargs)
        self.pos = (self.x, self.y)
        super().__init__(game)
        self.rect = pygame.Rect(*self.pos, 450, 20)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.bg_color = colors.dark(colors.grey, 70)
        self.pad_x = 4
        self.pad_y = 3

    def draw(self, ctx, transform=lambda rect: rect):
        """Draw the stamina bar background and current fill."""
        pygame.draw.rect(ctx, self.bg_color, transform(self.rect))
        stats = self.game.player.stats
        percent = max(0.0, min(1.0, stats.stamina / max(1, stats.stamina_max)))
        x, y = self.rect.topleft
        fill_rect = pygame.Rect(
            x + self.pad_x,
            y + self.pad_y,
            (self.rect.width - self.pad_x * 2) * percent,
            self.rect.height - self.pad_y * 2,
        )
        pygame.draw.rect(ctx, colors.white, transform(fill_rect), 0, 5)


class HearthHud(Hud):
    """Amber Hearth bar indicating remaining cavern light before returning to town."""

    def __init__(self, game, **kwargs):
        self.x = 400
        self.y = 600
        self.dump(kwargs)
        self.pos = (self.x, self.y)
        super().__init__(game)
        self.rect = pygame.Rect(*self.pos, 450, 16)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.bg_color = colors.dark(colors.black_purple, 10)
        self.pad_x = 4
        self.pad_y = 3
        self.render()

    def render(self):
        """Redraw the Hearth bar proportionally to remaining light."""
        self.image.fill(self.bg_color)
        stats = self.game.player.stats
        percent = max(0.0, min(1.0, stats.hearth / max(1, stats.hearth_max)))
        color = colors.amber if percent > 0.25 else colors.orange_red
        glow = 10 if percent > 0.25 else 30
        animated = colors.light(color, sin(pygame.time.get_ticks() / 180) * glow)
        inner_rect = (
            self.pad_x,
            self.pad_y,
            (self.rect.width - self.pad_x * 2) * percent,
            self.rect.height - self.pad_y * 2,
        )
        pygame.draw.rect(self.image, animated, inner_rect, 0, 5)
