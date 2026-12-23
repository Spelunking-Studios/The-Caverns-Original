"""Shared layout and panel rendering helpers for Town hub screens."""

import pygame

from src.core.config import fonts
from src.graphics import colors


def draw_backdrop(surface, alpha=185):
    """Darken the background slightly for crisp town panel readability."""
    backdrop = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    backdrop.fill((14, 12, 20, alpha))
    surface.blit(backdrop, (0, 0))


def draw_panel(surface, rect, bg_color=(24, 21, 30, 225), border_color=colors.amber):
    """Draw a rounded bordered panel rectangle."""
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(panel, bg_color, panel.get_rect(), 0, 10)
    pygame.draw.rect(panel, border_color, panel.get_rect(), 2, 10)
    surface.blit(panel, rect.topleft)


def draw_header(surface, game, title, subtitle=""):
    """Draw the shared top header banner displaying title and live character status."""
    width = game.width()
    header_rect = pygame.Rect(30, 20, width - 60, 88)
    draw_panel(surface, header_rect, bg_color=(26, 22, 30, 235), border_color=colors.amber)

    title_surf = fonts["title1"].render(title, game.antialiasing, colors.wheat_gold)
    surface.blit(title_surf, (header_rect.x + 24, header_rect.y + 12))

    if subtitle:
        sub_surf = fonts["caption1"].render(subtitle, game.antialiasing, colors.light_concrete)
        surface.blit(sub_surf, (header_rect.x + 26, header_rect.y + 60))

    character = game.character
    if character is not None:
        line1 = f"{character.name}  |  Lv.{character.level}  |  Depth {character.depth}"
        line2 = (
            f"Gold: {character.gold}   "
            f"HP: {int(character.current_health)}/{character.effective_health_max()}   "
            f"Hearth: {int(character.current_hearth)}/{character.effective_hearth_max()}"
        )
        surf1 = fonts["caption1"].render(line1, game.antialiasing, colors.mist_white)
        surf2 = fonts["caption1"].render(line2, game.antialiasing, colors.amber)
        surface.blit(surf1, surf1.get_rect(topright=(header_rect.right - 24, header_rect.y + 18)))
        surface.blit(surf2, surf2.get_rect(topright=(header_rect.right - 24, header_rect.y + 50)))


def draw_status_toast(surface, game, message, color=colors.pale_pear):
    """Draw a feedback status line near the bottom of the screen."""
    if not message:
        return
    msg_surf = fonts["caption1"].render(message, game.antialiasing, color)
    surface.blit(msg_surf, msg_surf.get_rect(center=(game.width() / 2, game.height() - 96)))
