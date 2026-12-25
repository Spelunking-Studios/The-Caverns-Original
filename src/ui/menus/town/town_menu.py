"""Primary Grim Quest-style Town Hub menu connecting runs and meta-progression."""

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .character_view import CharacterView
from .healer_view import HealerView
from .helpers import draw_backdrop, draw_header, draw_panel
from .shop_view import ShopView
from .upgrades_view import UpgradesView


class TownMenu(Menu):
    """UI hub between cavern runs; restores Hearth upon entry."""

    def __init__(self, game, status_message=""):
        super().__init__(game)
        self.action = None
        self.selected_depth = game.character.depth
        self._entering_fade = None
        self.status_message = status_message or "Your Hearth is restored in the warmth of town."
        game.character.restore_hearth()
        game.save_manager.save(game.character)
        self.rebuild()
        self.run()

    def _layout(self):
        """Compute responsive rects for the left stats panel and right hub area."""
        width, height = self.game.width(), self.game.height()
        stats_w = min(300, max(250, int(width * 0.24)))
        stats_rect = pygame.Rect(30, 128, stats_w, height - 246)
        right_x = stats_rect.right + 28
        right_w = width - right_x - 30
        right_cx = right_x + right_w / 2
        cavern_w = min(520, right_w)
        cavern_rect = pygame.Rect(int(right_cx - cavern_w / 2), 146, cavern_w, 214)
        return stats_rect, right_cx, cavern_rect

    def rebuild(self):
        """Construct the town navigation buttons."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        _stats_rect, right_cx, cavern_rect = self._layout()
        btn_gap = 28
        btn_w = min(280, (cavern_rect.width - btn_gap) // 2 + 40)
        left_x = int(right_cx - btn_w - btn_gap / 2)
        right_x = int(right_cx + btn_gap / 2)
        enter_w = min(340, cavern_rect.width - 40)

        # Depth selector + main Enter Caverns call-to-action
        btn_offset = min(210, cavern_rect.width // 2 - 44)
        TownButton(
            self.game,
            (int(right_cx - btn_offset - 26), cavern_rect.y + 66),
            text="-",
            wh=(52, 48),
            on_click=lambda: self._shift_depth(-1),
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (int(right_cx + btn_offset - 26), cavern_rect.y + 66),
            text="+",
            wh=(52, 48),
            on_click=lambda: self._shift_depth(1),
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (int(right_cx - enter_w / 2), cavern_rect.y + 130),
            text=f"Enter Caverns (Depth {self.selected_depth})",
            wh=(enter_w, 62),
            colors=[(46, 22, 24, 215), (74, 30, 32, 235)],
            border_colors=[colors.coral_red, colors.orange_red],
            text_colors=(colors.peach_rose, colors.white),
            on_click=self._enter_cavern,
            groups=[self.comps, self.hudlayer],
        )

        # Town service grid (no blacksmith, cauldron, siege/army, or town council)
        row1_y = cavern_rect.bottom + 28
        row2_y = row1_y + 82
        TownButton(
            self.game,
            (left_x, row1_y),
            text="Supply Shop",
            wh=(btn_w, 60),
            on_click=self._open_shop,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (right_x, row1_y),
            text="Healer & Hearth",
            wh=(btn_w, 60),
            on_click=self._open_healer,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (left_x, row2_y),
            text="Guild & Upgrades",
            wh=(btn_w, 60),
            on_click=self._open_upgrades,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (right_x, row2_y),
            text="Character",
            wh=(btn_w, 60),
            on_click=self._open_character,
            groups=[self.comps, self.hudlayer],
        )
        TownButton(
            self.game,
            (width - 240, height - 74),
            text="Switch Character",
            wh=(204, 48),
            on_click=self._switch_character,
            groups=[self.comps, self.hudlayer],
        )

    def _draw_stats_panel(self, surface, rect, character):
        """Render persistent character stats, XP progress, and run record on the left."""
        draw_panel(surface, rect, bg_color=(24, 20, 28, 230), border_color=colors.amber)
        pad_x = rect.x + 20
        y = rect.y + 18
        aa = self.game.antialiasing

        title = fonts["2"].render(character.name, aa, colors.wheat_gold)
        surface.blit(title, (pad_x, y))
        y += 34

        level_surf = fonts["caption1"].render(f"Lv. {character.level}", aa, colors.amber)
        gold_surf = fonts["caption1"].render(f"{character.gold}g", aa, colors.wheat_gold)
        surface.blit(level_surf, (pad_x, y))
        surface.blit(gold_surf, gold_surf.get_rect(topright=(rect.right - 20, y)))
        y += 28

        # Compact XP progress bar
        xp_need = max(1, character.xp_to_next_level)
        xp_ratio = max(0.0, min(1.0, character.xp / xp_need))
        bar_rect = pygame.Rect(pad_x, y, rect.width - 40, 10)
        pygame.draw.rect(surface, (48, 42, 54), bar_rect, 0, 5)
        if xp_ratio > 0:
            fill_rect = pygame.Rect(bar_rect.x, bar_rect.y, int(bar_rect.width * xp_ratio), 10)
            pygame.draw.rect(surface, colors.wheat_gold, fill_rect, 0, 5)
        y += 16

        xp_text = fonts["hover"].render(
            f"XP {character.xp} / {xp_need}",
            aa,
            colors.light_concrete,
        )
        surface.blit(xp_text, (pad_x, y))
        y += 28

        pygame.draw.line(surface, (74, 62, 52), (pad_x, y), (rect.right - 20, y), 1)
        y += 16

        stats = character.permanent_stats
        stat_rows = [
            ("Health", f"{int(character.current_health)} / {character.effective_health_max()}"),
            ("Hearth", f"{int(character.current_hearth)} / {character.effective_hearth_max()}"),
            ("Stamina", f"{stats['stamina_max']}"),
            ("Strength", f"{stats['strength']}"),
            ("Speed", f"{stats['speed']}"),
            ("Crit Chance", f"{stats['crit']}%"),
        ]
        for label, value in stat_rows:
            if y + 26 > rect.bottom - 110:
                break
            lbl_s = fonts["caption1"].render(label, aa, colors.light_concrete)
            val_s = fonts["caption1"].render(value, aa, colors.mist_white)
            surface.blit(lbl_s, (pad_x, y))
            surface.blit(val_s, val_s.get_rect(topright=(rect.right - 20, y)))
            y += 28

        if character.skill_points > 0 and y + 28 < rect.bottom - 86:
            sp_surf = fonts["caption1"].render(
                f"Skill Points: {character.skill_points}!",
                aa,
                colors.pale_pear,
            )
            surface.blit(sp_surf, (pad_x, y + 6))

        # Run record footer pinned near bottom of left panel
        footer_y = rect.bottom - 88
        pygame.draw.line(surface, (74, 62, 52), (pad_x, footer_y), (rect.right - 20, footer_y), 1)
        footer_y += 14
        upgrades_total = sum(character.town_upgrades.values())
        record_rows = [
            ("Unlocked Depth", f"{character.depth}"),
            ("Clears / Defeats", f"{character.runs_completed} / {character.runs_failed}"),
            ("Town Upgrades", f"{upgrades_total}"),
        ]
        for label, value in record_rows:
            lbl_s = fonts["hover"].render(label, aa, colors.stone_grey)
            val_s = fonts["hover"].render(value, aa, colors.mist_white)
            surface.blit(lbl_s, (pad_x, footer_y))
            surface.blit(val_s, val_s.get_rect(topright=(rect.right - 20, footer_y)))
            footer_y += 22

    def _shift_depth(self, delta):
        max_depth = max(1, self.game.character.depth)
        self.selected_depth = max(1, min(max_depth, self.selected_depth + delta))
        self.rebuild()

    def _enter_cavern(self):
        if self._entering_fade is None:
            self._entering_fade = 0.0

    def update(self):
        """Fade smoothly to black when descending into the caverns."""
        if self._entering_fade is None:
            return
        self._entering_fade += 520.0 * self.game.dt()
        if self._entering_fade >= 255.0:
            self.action = ("enter_cavern", self.selected_depth)
            self.running = False

    def _open_shop(self):
        ShopView(self.game)
        self.rebuild()

    def _open_healer(self):
        HealerView(self.game)
        self.rebuild()

    def _open_upgrades(self):
        UpgradesView(self.game)
        self.rebuild()

    def _open_character(self):
        CharacterView(self.game)
        self.rebuild()

    def _switch_character(self):
        self.game.save_manager.save(self.game.character)
        self.action = ("switch_character", None)
        self.running = False

    def render(self):
        """Draw header, left player stats panel, mountain cavern panel, toast, and buttons."""
        draw_backdrop(self.game.fg)
        character = self.game.character
        draw_header(
            self.game.fg,
            self.game,
            "Town Square",
            "Prepare for the descent.",
        )

        stats_rect, _right_cx, cavern_panel = self._layout()
        self._draw_stats_panel(self.game.fg, stats_rect, character)

        draw_panel(
            self.game.fg,
            cavern_panel,
            bg_color=(30, 22, 26, 225),
            border_color=colors.coral_red,
        )

        cavern_title = fonts["2"].render(
            "The Sealed Mountain Cavern",
            self.game.antialiasing,
            colors.peach_rose,
        )
        depth_label = fonts["caption1"].render(
            f"Depth {self.selected_depth}  (Max {character.depth})",
            self.game.antialiasing,
            colors.mist_white,
        )
        self.game.fg.blit(
            cavern_title,
            cavern_title.get_rect(center=(cavern_panel.centerx, cavern_panel.y + 34)),
        )
        self.game.fg.blit(
            depth_label,
            depth_label.get_rect(center=(cavern_panel.centerx, cavern_panel.y + 88)),
        )

        # Keep status toast centered beneath the right cavern/services area.
        if self.status_message:
            msg_surf = fonts["caption1"].render(
                self.status_message,
                self.game.antialiasing,
                colors.pale_pear,
            )
            self.game.fg.blit(
                msg_surf,
                msg_surf.get_rect(center=(_right_cx, self.game.height() - 100)),
            )
        super().render()
        if self._entering_fade is not None:
            veil = pygame.Surface(self.game.size())
            veil.fill((0, 0, 0))
            veil.set_alpha(min(255, int(self._entering_fade)))
            self.game.fg.blit(veil, (0, 0))
