"""Player statistics HUD panel."""

import pygame

from src.ui.widgets import Text, create_frame

from .base import Hud


class StatHud(Hud):
    """Framed overlay panel showing player health, strength, speed, damage, and crit."""

    def __init__(self, game, **kwargs):
        self.t_width = 11
        self.t_height = 9
        self.tile_size = 32
        self.text = ""
        self.border = True
        self.dump(kwargs)

        super().__init__(game)
        if self.border:
            self.base_image = create_frame(self.t_width, self.t_height, 32, self.border)
        else:
            self.base_image = create_frame(self.t_width, self.t_height)

        self.rect = pygame.Rect(
            self.game.width() - 350,
            40,
            self.t_width * self.tile_size,
            self.t_height * self.tile_size,
        )
        self.render()

    def render(self):
        """Re-render text surface only when displayed stat values change."""
        stats = self.game.player.stats
        health_value = (
            f"RGB(120,20,0){int(stats.health)}"
            if stats.health < stats.health_max / 2.5
            else int(stats.health)
        )
        damage = self.game.player.slot1.damage if self.game.player.slot1 else "N/A"
        character = getattr(self.game, "character", None)
        if character is not None:
            key_status = "Found" if getattr(self.game, "has_cavern_key", False) else "Sealed"
            new_text = (
                f"{character.name}  Lv.{character.level}\n "
                f"Depth {getattr(self.game, 'current_depth', character.depth)}\n"
                f"Health = {health_value}\n"
                f"Hearth = {int(stats.hearth)}\n"
                f"Gold = {character.gold}\n"
                f"XP = {character.xp}/{character.xp_to_next_level}\n"
                f"Strength = {stats.strength}\nDmg = {damage}\nKey: {key_status}\n"
                f"Speed = {round(stats.speed)}\nCrit = {stats.crit}%"
            )
        else:
            new_text = (
                f"Health = {health_value}\n"
                f"Strength = {stats.strength}\n"
                f"Speed = {round(stats.speed)}\n"
                f"Attack Damage = {damage}\n"
                f"Critical = {stats.crit}%"
            )
        if new_text != self.text:
            self.text = new_text
            self.image = self.base_image.copy()
            max_size = (
                (self.t_width - 2) * self.tile_size,
                (self.t_height - 2) * self.tile_size,
            )
            rendered = Text(
                "caption1",
                self.text,
                (105, 125, 128),
                True,
                (self.tile_size, self.tile_size),
                True,
                max_size,
            )
            self.image.blit(rendered.image, rendered.pos)
            self.image.set_alpha(128)
