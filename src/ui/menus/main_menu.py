"""Main menu and intro loading-crawl loop."""

import math

import pygame

from src.core import config
from src.core import input as game_input
from src.core.config import asset, now
from src.graphics import colors
from src.ui.widgets import ImageButton, Text

from .compendium import CompendiumMenu
from .credits import CreditsMenu
from .settings import SettingsMenu


def _build_loading_lines(game):
    """Build initially transparent intro crawl text sprites."""
    lines = []
    for index, line in enumerate(config.LOADING_TEXT):
        text = Text(
            "2",
            line,
            colors.rgba(colors.orange_red, 50),
            game.antialiasing,
            (10, 10 * (1 + index * 4)),
        )
        text.image.set_alpha(0)
        text.rect.centerx = game.width() / 2
        lines.append(text)
    return lines


def main(game, loading_screen_on=False):
    """Run the optional intro story crawl followed by the main menu."""
    shown_before = game.loading_screen_shown_before
    bg_surface = pygame.image.load(asset("loading screen (blur+noise).jpeg")).convert_alpha()
    bg_surface.fill((50, 50, 50), bg_surface.get_rect(), special_flags=pygame.BLEND_RGBA_MIN)

    loading_text = []
    loading_lines_shown = 0.0
    show_menu = not loading_screen_on
    skip_button = None

    if loading_screen_on:
        game.loading_screen_shown_before = True
        loading_text = _build_loading_lines(game)
        loading_lines_shown = 1.0
        button_label = "Continue" if not shown_before else "Skip"
        skip_button = ImageButton(
            game,
            (0, game.height() - 100),
            text=button_label,
            center=True,
            colors=[colors.yellow, colors.white],
        )
        skip_button.rect.centerx = game.width() / 2

    start_button = ImageButton(
        game,
        (0, 340),
        text="Start",
        center=True,
        colors=[colors.rgba(colors.yellow, 255), colors.white],
        wh=(300, 60),
        rounded=True,
    )
    settings_button = ImageButton(
        game,
        (0, 580),
        text="Settings",
        center=True,
        colors=[colors.yellow, colors.white],
    )
    instructions_button = ImageButton(
        game,
        (0, 460),
        text="Instructions",
        center=True,
        colors=[colors.yellow, colors.white],
        wh=(250, 60),
    )
    credits_button = ImageButton(
        game,
        (200, 580),
        text="Credits",
        center=True,
        colors=[colors.yellow, colors.white],
    )

    center_x = game.width() / 2
    settings_button.rect.centerx = center_x - settings_button.rect.width / 2 - 10
    credits_button.rect.centerx = center_x + credits_button.rect.width / 2 + 10
    primary_comps = pygame.sprite.Group(start_button, instructions_button)
    for comp in primary_comps:
        comp.rect.centerx = center_x

    sword_img = pygame.transform.scale(pygame.image.load(asset("screens/part_one.png")), (440, 100))
    sword_rect = sword_img.get_rect(y=170, centerx=center_x + 8)
    title = pygame.image.load(asset("objects/TheCaverns2.png"))
    title.set_colorkey((255, 255, 255))
    title_rect = title.get_rect(y=-80, centerx=center_x)

    transition_speed = 0.001
    while True:
        game.clock.tick(config.FPS)
        game.window_events()
        game.refresh(bg_surface)

        phase = now() * transition_speed
        game.display.set_ambient(
            220,
            200 + 40 * math.sin(phase),
            200 + 40 * math.sin(phase + 1.5),
        )

        if show_menu:
            primary_comps.update()
            credits_button.update()
            settings_button.update()

            for comp in primary_comps:
                game.fg.blit(comp.image, comp.rect)
            game.fg.blit(credits_button.image, credits_button.rect)
            game.fg.blit(settings_button.image, settings_button.rect)
            game.fg.blit(title, title_rect)
            game.fg.blit(sword_img, sword_rect)

            if start_button.clicked or game_input.check_key(config.KEY_SET["start"]):
                break
            if settings_button.clicked:
                SettingsMenu(game)
                settings_button.reset()
            if instructions_button.clicked:
                CompendiumMenu(game)
                instructions_button.reset()
            if credits_button.clicked:
                CreditsMenu(game)
                credits_button.reset()
        else:
            count = min(int(loading_lines_shown), len(loading_text))
            for i in range(count):
                line = loading_text[i]
                game.fg.blit(line.image, line)
                line.image.set_alpha(min(255, line.image.get_alpha() + 1))

            if loading_lines_shown < len(loading_text):
                loading_lines_shown += 0.005

            skip_button.update()
            if int(loading_lines_shown) >= len(loading_text) and skip_button.text != "Continue":
                skip_button.set_text("Continue")
            game.fg.blit(skip_button.image, skip_button.rect)
            if skip_button.clicked:
                show_menu = True

        game.display.update(game.bg, game.fg)
