"""Town character sheet view with skill-point allocation and live inventory."""

import pygame

from src import items
from src.core import balance
from src.core.config import fonts
from src.graphics import colors
from src.items import Inventory
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast


class CharacterView(Menu):
    """Displays persistent hero stats, skill-point allocation, and Town inventory."""

    COLS = 5
    SLOT_SIZE = 54
    SLOT_GAP = 10

    def __init__(self, game):
        super().__init__(game)
        self.status_message = ""
        self.inventory = self._load_inventory()
        self.selected_item_id = None
        self.item_rects = []
        self.page = 0
        self.rebuild()
        self.run()

    def _load_inventory(self):
        character = self.game.character
        inv = Inventory()
        if character.inventory_json:
            inv.deserialize(character.inventory_json)
        else:
            starter = items.Dagger()
            inv.add_item(starter)
            character.equipped_weapon_id = starter.id
            character.inventory_json = inv.serialize()
            self.game.save_manager.save(character)
        return inv

    def _save_inventory(self):
        character = self.game.character
        character.inventory_json = self.inventory.serialize()
        self.game.save_manager.save(character)

    def _layout(self):
        width, height = self.game.width(), self.game.height()
        stats_rect = pygame.Rect(34, 128, min(400, int(width * 0.37)), height - 216)
        inv_rect = pygame.Rect(
            stats_rect.right + 24,
            128,
            width - stats_rect.right - 58,
            height - 216,
        )
        return stats_rect, inv_rect

    def _items_per_page(self):
        _stats, inv_rect = self._layout()
        grid_h = max(self.SLOT_SIZE, inv_rect.height - 210)
        rows = max(2, grid_h // (self.SLOT_SIZE + self.SLOT_GAP))
        return self.COLS * rows

    def _item_list(self):
        return list(self.inventory.get_items().values())

    def _max_page(self):
        total = len(self._item_list())
        per_page = self._items_per_page()
        return max(0, (total - 1) // per_page)

    def rebuild(self):
        """Construct stat allocation buttons, inventory paging, and Back button."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()
        character = self.game.character
        stats_rect, inv_rect = self._layout()

        for index, (stat_key, increment) in enumerate(balance.STAT_UPGRADE_AMOUNTS.items()):
            row_y = stats_rect.y + 58 + index * 56
            if row_y + 44 > stats_rect.bottom - 14:
                break
            has_points = character.skill_points > 0
            border_colors = (
                [colors.amber, colors.wheat_gold]
                if has_points
                else [colors.cool_grey, colors.grey]
            )
            text_colors = (
                (colors.mist_white, colors.wheat_gold)
                if has_points
                else (colors.stone_grey, colors.light_concrete)
            )
            TownButton(
                self.game,
                (stats_rect.right - 116, row_y),
                text=f"+{increment}",
                wh=(92, 40),
                border_colors=border_colors,
                text_colors=text_colors,
                on_click=lambda key=stat_key: self._spend_point(key),
                groups=[self.comps, self.hudlayer],
            )

        if self._max_page() > 0:
            TownButton(
                self.game,
                (inv_rect.x + 18, inv_rect.bottom - 52),
                text="Prev",
                wh=(86, 36),
                on_click=self._prev_page,
                groups=[self.comps, self.hudlayer],
            )
            TownButton(
                self.game,
                (inv_rect.x + 114, inv_rect.bottom - 52),
                text="Next",
                wh=(86, 36),
                on_click=self._next_page,
                groups=[self.comps, self.hudlayer],
            )

        TownButton(
            self.game,
            (width - 230, height - 74),
            text="Back to Town",
            wh=(190, 48),
            on_click=self._close,
            groups=[self.comps, self.hudlayer],
        )

    def _prev_page(self):
        self.page = max(0, self.page - 1)
        self.rebuild()

    def _next_page(self):
        self.page = min(self._max_page(), self.page + 1)
        self.rebuild()

    def _spend_point(self, stat_key):
        character = self.game.character
        if not character.spend_skill_point(stat_key):
            self.status_message = "No unspent skill points remaining."
            return
        self.game.save_manager.save(character)
        label = balance.STAT_LABELS[stat_key]
        amount = balance.STAT_UPGRADE_AMOUNTS[stat_key]
        self.status_message = f"{label} permanently increased by +{amount}."
        self.rebuild()

    def _close(self):
        self.running = False

    def _handle_inventory_click(self, item, button):
        character = self.game.character
        cats = item.get_categories()
        self.selected_item_id = item.id

        if button == 3 and ("weapon" in cats or "shield" in cats):
            if character.equipped_offhand_id == item.id:
                character.equipped_offhand_id = None
                self.status_message = f"Unequipped {item.kind} from Slot 2."
            else:
                if character.equipped_weapon_id == item.id:
                    character.equipped_weapon_id = None
                character.equipped_offhand_id = item.id
                self.status_message = f"Equipped {item.kind} to Slot 2."
            self._save_inventory()
            return

        if "weapon" in cats:
            if character.equipped_offhand_id == item.id:
                character.equipped_offhand_id = None
            character.equipped_weapon_id = item.id
            self.status_message = f"Equipped {item.kind} to Slot 1."
            self._save_inventory()
        elif "shield" in cats:
            if character.equipped_offhand_id == item.id:
                character.equipped_offhand_id = None
                self.status_message = f"Unequipped {item.kind}."
            else:
                character.equipped_offhand_id = item.id
                self.status_message = f"Equipped {item.kind} to Slot 2."
            self._save_inventory()
        elif "consumable" in cats and hasattr(item, "consume"):
            heal_amt = int(item.stats.get("heal_amount", 25))
            character.current_health = min(
                character.effective_health_max(),
                character.current_health + heal_amt,
            )
            self.inventory.remove_item(item.id)
            self.selected_item_id = None
            self.status_message = f"Used {item.kind} (+{heal_amt} HP)."
            self._save_inventory()
        elif "wearable" in cats:
            slot_tags = ("necklace", "gloves", "boots")
            tag = next((t for t in slot_tags if t in cats), None)
            if item.stats.get("equipped"):
                item.stats["equipped"] = False
                item.stats["buffs_active"] = False
                self.status_message = f"Unequipped {item.kind}."
            else:
                if tag is not None:
                    for other in self._item_list():
                        if tag in other.get_categories() and other.id != item.id:
                            other.stats["equipped"] = False
                            other.stats["buffs_active"] = False
                item.stats["equipped"] = True
                item.stats["buffs_active"] = True
                self.status_message = f"Equipped {item.kind}."
            self._save_inventory()

    def update(self):
        """Handle clicking inventory items inside the Character tab."""
        mouse_pos = self.game.get_mouse_pos()
        hovered_id = None
        for rect, item in self.item_rects:
            if rect.collidepoint(mouse_pos):
                hovered_id = item.id
                break
        if hovered_id is not None:
            self.selected_item_id = hovered_id

        for event in list(self.game.events):
            if event.type != pygame.MOUSEBUTTONDOWN or event.button not in (1, 3):
                continue
            for rect, item in self.item_rects:
                if rect.collidepoint(mouse_pos):
                    self._handle_inventory_click(item, event.button)
                    break

    def _draw_inventory_panel(self, surface, rect):
        """Draw equipped slot summary, paged item grid, and clear stat details."""
        draw_panel(surface, rect, bg_color=(24, 21, 30, 225), border_color=colors.amber)
        aa = self.game.antialiasing
        character = self.game.character

        title = fonts["caption1"].render(
            "Inventory  (LMB: Equip  |  RMB: Slot 2)",
            aa,
            colors.wheat_gold,
        )
        surface.blit(title, (rect.x + 20, rect.y + 16))

        slot1_item = self.inventory.get_item(character.equipped_weapon_id)
        slot2_item = self.inventory.get_item(character.equipped_offhand_id)
        slot1_name = slot1_item.kind if slot1_item else "Empty"
        slot2_name = slot2_item.kind if slot2_item else "Empty"
        slots_surf = fonts["hover"].render(
            f"Slot 1: {slot1_name}    |    Slot 2: {slot2_name}",
            aa,
            colors.mist_white,
        )
        surface.blit(slots_surf, (rect.x + 20, rect.y + 44))

        all_items = self._item_list()
        per_page = self._items_per_page()
        start = self.page * per_page
        visible = all_items[start:start + per_page]

        self.item_rects = []
        grid_x = rect.x + 20
        grid_y = rect.y + 70
        for idx, item in enumerate(visible):
            col = idx % self.COLS
            row = idx // self.COLS
            sx = grid_x + col * (self.SLOT_SIZE + self.SLOT_GAP)
            sy = grid_y + row * (self.SLOT_SIZE + self.SLOT_GAP)
            slot_rect = pygame.Rect(sx, sy, self.SLOT_SIZE, self.SLOT_SIZE)

            is_equipped = (
                item.id == character.equipped_weapon_id
                or item.id == character.equipped_offhand_id
                or bool(item.stats.get("equipped"))
            )
            is_selected = item.id == self.selected_item_id
            bg = (48, 42, 60) if is_selected else (32, 28, 38)
            border = (
                colors.wheat_gold
                if is_equipped
                else (colors.amber if is_selected else colors.cool_grey)
            )
            pygame.draw.rect(surface, bg, slot_rect, 0, 6)
            pygame.draw.rect(surface, border, slot_rect, 2, 6)

            if item.renderable is not None:
                icon = pygame.transform.scale(
                    item.renderable,
                    (self.SLOT_SIZE - 12, self.SLOT_SIZE - 12),
                )
                surface.blit(icon, icon.get_rect(center=slot_rect.center))

            tag = None
            if item.id == character.equipped_weapon_id:
                tag = "1"
            elif item.id == character.equipped_offhand_id:
                tag = "2"
            elif item.stats.get("equipped"):
                tag = "E"
            if tag is not None:
                tag_surf = fonts["hover"].render(tag, aa, colors.wheat_gold)
                surface.blit(tag_surf, (slot_rect.right - 12, slot_rect.y + 3))

            self.item_rects.append((slot_rect, item))

        # Details box showing clear item stat buffs at bottom of inventory panel
        selected = self.inventory.get_item(self.selected_item_id) if self.selected_item_id else None
        if selected is None and visible:
            selected = visible[0]
        detail_rect = pygame.Rect(rect.x + 18, rect.bottom - 144, rect.width - 36, 86)
        pygame.draw.rect(surface, (18, 16, 24), detail_rect, 0, 6)
        pygame.draw.rect(surface, colors.cool_grey, detail_rect, 1, 6)
        if selected is not None:
            name_surf = fonts["caption1"].render(selected.kind, aa, colors.wheat_gold)
            surface.blit(name_surf, (detail_rect.x + 12, detail_rect.y + 8))
            stat_lines = selected.format_stat_lines()
            if "attack" in selected.stats and "weapon" in selected.get_categories():
                atk = selected.stats["attack"]
                atk_line = (
                    f"DMG {atk.get('damage', 1)}   "
                    f"CD {atk.get('cooldown', 1)}s   "
                    f"Crit {atk.get('crit', 0)}%"
                )
                stat_lines = [atk_line] + stat_lines
            summary = (
                "   |   ".join(stat_lines)
                if stat_lines
                else selected.stats.get("description", "")
            )
            info_surf = fonts["hover"].render(summary[:68], aa, colors.mist_white)
            surface.blit(info_surf, (detail_rect.x + 12, detail_rect.y + 38))
            if len(summary) > 68:
                info2 = fonts["hover"].render(summary[68:136], aa, colors.light_concrete)
                surface.blit(info2, (detail_rect.x + 12, detail_rect.y + 58))

        if self._max_page() > 0:
            page_surf = fonts["hover"].render(
                f"Page {self.page + 1} / {self._max_page() + 1}",
                aa,
                colors.wheat_gold,
            )
            surface.blit(page_surf, (rect.x + 216, rect.bottom - 40))

    def render(self):
        """Draw permanent stats, skill buttons, and live Town inventory panel."""
        draw_backdrop(self.game.fg)
        character = self.game.character
        draw_header(
            self.game.fg,
            self.game,
            character.name,
            (
                f"XP: {character.xp}/{character.xp_to_next_level}   "
                f"Skill Points: {character.skill_points}   "
                f"Clears: {character.runs_completed}   "
                f"Defeats: {character.runs_failed}"
            ),
        )

        stats_rect, inv_rect = self._layout()
        draw_panel(self.game.fg, stats_rect)
        header = fonts["caption1"].render(
            f"Permanent Stats  (Pts: {character.skill_points})",
            self.game.antialiasing,
            colors.wheat_gold,
        )
        self.game.fg.blit(header, (stats_rect.x + 20, stats_rect.y + 18))

        for index, (stat_key, label) in enumerate(balance.STAT_LABELS.items()):
            value = character.permanent_stats[stat_key]
            row_y = stats_rect.y + 64 + index * 56
            if row_y + 28 > stats_rect.bottom - 14:
                break
            stat_surf = fonts["caption1"].render(
                f"{label}: {value}",
                self.game.antialiasing,
                colors.mist_white,
            )
            self.game.fg.blit(stat_surf, (stats_rect.x + 20, row_y))

        self._draw_inventory_panel(self.game.fg, inv_rect)
        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
