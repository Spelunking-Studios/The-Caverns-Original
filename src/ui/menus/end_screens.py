"""Game-over and victory end screens."""

import pygame

from src.core import config
from src.core.config import fonts
from src.graphics import colors
from src.ui.widgets import ImageButton


def game_over(game):
    """Display the game over screen with score and restart button."""
    restart_button = ImageButton(
        game,
        (game.width() / 2, game.height() / 2),
        text="Back to Menu",
        center=True,
        colors=[colors.yellow, colors.white],
    )
    buttons = pygame.sprite.Group(restart_button)
    title_text = fonts["gameover"].render(
        "Game Over",
        game.antialiasing,
        colors.dark(colors.orange_red, 20),
    )

    while True:
        dt_ms = game.clock.tick(config.FPS)
        game.record_dt(dt_ms)
        game.window_events()
        game.refresh()

        buttons.update()
        for button in buttons:
            game.fg.blit(button.image, button.rect)

        if restart_button.clicked:
            game.reset()
            break

        score_text = fonts["title1"].render(
            f"Score: {game.points}",
            game.antialiasing,
            colors.yellow,
        )
        game.fg.blit(title_text, (50, 50))
        game.fg.blit(score_text, score_text.get_rect(topright=(game.width() - 50, 62)))
        game.display.update(None, game.fg)


def victory_loop(game):
    """Display the victory screen after defeating the final boss."""
    title_text = fonts["victory"].render("You Win", game.antialiasing, colors.yellow, 20)
    subtitle_text = fonts["title1"].render(
        "To be continued...",
        game.antialiasing,
        colors.yellow,
    )
    game.mixer.play_fx("yay")

    while True:
        dt_ms = game.clock.tick(config.FPS)
        game.record_dt(dt_ms)
        game.window_events()
        game.refresh()

        cx = game.width() / 2
        game.fg.blit(title_text, title_text.get_rect(midtop=(cx, 30)))
        game.fg.blit(subtitle_text, subtitle_text.get_rect(center=(cx, game.height() * 0.52)))
        game.display.update(game.bg, game.fg)
