"""Town general shop view for purchasing weapons, shields, and gear."""

import pygame

from src import items
from src.core import balance
from src.core.config import fonts
from src.graphics import colors
from src.items import Inventory
from src.ui.menus.base import Menu
from src.ui.widgets import TownButton

from .helpers import draw_backdrop, draw_header, draw_panel, draw_status_toast


class ShopView(Menu):
    """Displays purchasable weapons and equipment funded by run gold."""

    PAGE_SIZE = 5

    def __init__(self, game):
        super().__init__(game)
        self.page = 0
        self.status_message = ""
        self.rebuild()
        self.run()

    def _stock_entries(self):
        """Return the rotating 3-4 shop entries currently offered to this character."""
        by_class = {entry["item_class"]: entry for entry in balance.SHOP_ITEMS}
        stock_ids = list(getattr(self.game.character, "shop_stock", []))
        entries = [by_class[cid] for cid in stock_ids if cid in by_class]
        if not entries:
            self.game.character.refresh_shop_stock()
            entries = [by_class[cid] for cid in self.game.character.shop_stock if cid in by_class]
        return entries

    def _max_page(self):
        return max(0, (len(self._stock_entries()) - 1) // self.PAGE_SIZE)

    def _owned_classes(self):
        return set(self.game.character.unlocked_gear)

    def rebuild(self):
        """Construct item purchase rows, pagination buttons, and Back button."""
        self.comps.empty()
        self.hudlayer.empty()
        width, height = self.game.width(), self.game.height()

        stock = self._stock_entries()
        start = self.page * self.PAGE_SIZE
        slice_items = stock[start:start + self.PAGE_SIZE]
        owned = self._owned_classes()

        for index, entry in enumerate(slice_items):
            row_y = 148 + index * 86
            is_repeatable = bool(entry.get("repeatable"))
            is_owned = (not is_repeatable) and (entry["item_class"] in owned)
            label = "Owned" if is_owned else f"Buy ({entry['cost']}g)"
            border_colors = (
                [colors.cool_grey, colors.grey]
                if is_owned
                else [colors.amber, colors.wheat_gold]
            )
            text_colors = (
                (colors.stone_grey, colors.light_concrete)
                if is_owned
                else (colors.mist_white, colors.wheat_gold)
            )
            TownButton(
                self.game,
                (width - 236, row_y + 12),
                text=label,
                wh=(170, 50),
                border_colors=border_colors,
                text_colors=text_colors,
                on_click=lambda e=entry: self._buy(e),
                groups=[self.comps, self.hudlayer],
            )

        if self._max_page() > 0:
            TownButton(
                self.game,
                (60, height - 74),
                text="Prev",
                wh=(110, 48),
                on_click=self._prev_page,
                groups=[self.comps, self.hudlayer],
            )
            TownButton(
                self.game,
                (290, height - 74),
                text="Next",
                wh=(110, 48),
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

    def _buy(self, entry):
        character = self.game.character
        item_cls_name = entry["item_class"]
        is_repeatable = bool(entry.get("repeatable"))
        if not is_repeatable and item_cls_name in character.unlocked_gear:
            self.status_message = f"You already own {entry['name']}."
            return
        if not character.spend_gold(entry["cost"]):
            self.status_message = f"Need {entry['cost']} gold for {entry['name']}."
            return

        item_cls = getattr(items, item_cls_name, None)
        if item_cls is None:
            self.status_message = f"Item '{item_cls_name}' is unavailable."
            character.add_gold(entry["cost"])
            return

        inv = Inventory()
        if character.inventory_json:
            inv.deserialize(character.inventory_json)
        else:
            starter = items.Dagger()
            inv.add_item(starter)
            character.equipped_weapon_id = starter.id
        new_item = item_cls()
        inv.add_item(new_item)
        character.inventory_json = inv.serialize()
        if not is_repeatable:
            character.unlock_gear(item_cls_name)
        self.game.save_manager.save(character)
        action_hint = (
            "Click it in inventory to drink."
            if is_repeatable
            else "Equip in Character & Gear or TAB."
        )
        self.status_message = f"Purchased {entry['name']}! {action_hint}"
        self.rebuild()

    def _prev_page(self):
        self.page = max(0, self.page - 1)
        self.rebuild()

    def _next_page(self):
        self.page = min(self._max_page(), self.page + 1)
        self.rebuild()

    def _close(self):
        self.running = False

    def render(self):
        """Render header, shop rows, status toast, and buttons."""
        draw_backdrop(self.game.fg)
        draw_header(
            self.game.fg,
            self.game,
            "Supply Shop",
            "Stock rotates each time you delve into the caverns.",
        )

        stock = self._stock_entries()
        start = self.page * self.PAGE_SIZE
        slice_items = stock[start:start + self.PAGE_SIZE]
        width = self.game.width()
        for index, entry in enumerate(slice_items):
            row_rect = pygame.Rect(46, 144 + index * 86, width - 92, 74)
            draw_panel(self.game.fg, row_rect, bg_color=(28, 25, 34, 220))
            name_surf = fonts["2"].render(entry["name"], self.game.antialiasing, colors.mist_white)
            desc_surf = fonts["caption1"].render(
                entry["description"],
                self.game.antialiasing,
                colors.light_concrete,
            )
            self.game.fg.blit(name_surf, (row_rect.x + 20, row_rect.y + 10))
            self.game.fg.blit(desc_surf, (row_rect.x + 20, row_rect.y + 42))

        if self._max_page() > 0:
            page_label = fonts["caption1"].render(
                f"Page {self.page + 1} / {self._max_page() + 1}",
                self.game.antialiasing,
                colors.wheat_gold,
            )
            self.game.fg.blit(
                page_label,
                page_label.get_rect(center=(230, self.game.height() - 50)),
            )

        draw_status_toast(self.game.fg, self.game, self.status_message)
        super().render()
