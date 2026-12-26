"""Tabbed inventory and player statistics overlay."""

from time import time

import pygame

from src.core import config
from src.core.config import fonts
from src.graphics import colors
from src.ui.overlays.overlay import Overlay
from src.ui.overlays.tooltip import Tooltip
from src.ui.widgets import Button, Image, Text

from .item_cache import ItemIconCache


class InventoryOverlay(Overlay):
    """Displays owned items, equipped gear slots, hover tooltips, and live stats."""

    ITEMS_TAB = 0
    STATS_TAB = 1

    SLOT_WIDTH = 80
    SLOT_HEIGHT = 90
    SLOT_IMG_WIDTH = 64
    SLOT_IMG_HEIGHT = 64
    SLOT_OFFSET_X = 10
    SLOT_OFFSET_Y = 30
    SLOT_LABEL_PADDING = 2
    SLOT_WRAP_LIMIT = 5
    EQUIPMENT_ZONE_WIDTH = SLOT_WIDTH * 3
    EQUIPMENT_LABELS = ("Neck", "Bracers", "Boots")

    def __init__(self, game):
        super().__init__(game)
        self.width = self.game.width()
        self.height = self.game.height()
        self.panel_width = 800
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA).convert_alpha()
        self.base_image = pygame.Surface((self.width, self.height), pygame.SRCALPHA).convert_alpha()
        self.rect = pygame.Rect(0, 0, self.width, self.height)

        self.last_poll_time = 0.0
        self.inventory_poll_delay = 100
        self.just_active = False
        self.iitems = {}
        self.last_change_time = 0.0
        self.change_delay = 0.12

        self.item_comps = pygame.sprite.Group()
        self.equipment_comps = pygame.sprite.Group()
        self.equipment_comp_bases = []
        self.stats_comps = pygame.sprite.Group()
        self.icon_cache = ItemIconCache(self.SLOT_IMG_WIDTH, self.SLOT_IMG_HEIGHT)

        self.tooltip_last = None
        self.tooltip_ac = 0.0
        self.tooltip_id = None

        self.tabs = ["items_btn", "stats_btn"]
        self.current_tab = self.ITEMS_TAB
        self.max_tooltip_size = 300
        self.padding = 8

        self.load_comps()

    def load_comps(self):
        """Construct tab buttons, close button, equipment frames, and stat labels."""
        offset_x, offset_y = self.get_offset()
        self.exit_btn = Button(
            self.game,
            (offset_x + self.panel_width - 20, offset_y - 20),
            text="X",
            groups=[self.comps],
            center=True,
            rounded=False,
            colors=[(20, 20, 20), (50, 50, 50)],
            text_colors=((100, 100, 100), (100, 100, 100)),
            wh=(20, 20),
        )
        self.items_btn = Button(
            self.game,
            (offset_x, offset_y - 20),
            center=True,
            text="Items",
            groups=[self.comps],
            colors=[(20, 20, 20), (50, 50, 50)],
            text_colors=((100, 100, 100), (100, 100, 100)),
            wh=(80, 20),
            rounded=False,
            active_tab_color=(30, 30, 30),
            inactive_tab_color=(20, 20, 20),
            on_click_context=self.tab_btn_click_handler,
        )
        self.stats_btn = Button(
            self.game,
            (offset_x + 80, offset_y - 20),
            center=True,
            text="Stats",
            groups=[self.comps],
            colors=[(20, 20, 20), (50, 50, 50)],
            text_colors=((100, 100, 100), (100, 100, 100)),
            wh=(80, 20),
            rounded=False,
            active_tab_color=(30, 30, 30),
            inactive_tab_color=(20, 20, 20),
            on_click_context=self.tab_btn_click_handler,
        )

        self.equipment_comp_bases = [
            pygame.Surface((64, 64), pygame.SRCALPHA)
            for _ in range(len(self.EQUIPMENT_LABELS))
        ]
        self.regenerate_equipment_comps()
        self._load_stats_comps()
        self.set_current_tab(self.ITEMS_TAB)

    def _load_stats_comps(self):
        """Create static and live-updating text rows for the Stats tab."""
        Text(
            "3",
            "Statistics",
            colors.white,
            config.aalias,
            pos=(100, 100),
            groups=[self.stats_comps],
        )
        Text(
            "menu2",
            "Health: -1",
            colors.white,
            config.aalias,
            pos=(100, 150),
            groups=[self.stats_comps],
            update_hook=lambda: (
                f"Health: {self.game.player.stats.health} / {self.game.player.stats.health_max}"
            ),
        )
        Text(
            "menu2",
            "Strength: -1",
            colors.white,
            config.aalias,
            pos=(100, 175),
            groups=[self.stats_comps],
            update_hook=lambda: f"Strength: {self.game.player.stats.strength}",
        )
        Text(
            "menu2",
            "Speed: -1",
            colors.white,
            config.aalias,
            pos=(100, 200),
            groups=[self.stats_comps],
            update_hook=lambda: f"Speed: {self.game.player.stats.speed}",
        )
        Text(
            "menu2",
            "Armor: Placeholder",
            colors.white,
            config.aalias,
            pos=(100, 225),
            groups=[self.stats_comps],
        )
        Text(
            "menu2",
            "Critical Hit Chance: +0% (Placeholder)",
            colors.white,
            config.aalias,
            pos=(100, 250),
            groups=[self.stats_comps],
        )

    def set_current_tab(self, tab_index):
        """Switch the active inventory tab and highlight its tab button."""
        previous_btn = getattr(self, self.tabs[self.current_tab], None)
        if previous_btn is not None:
            previous_btn.colors[0] = previous_btn.inactive_tab_color

        self.current_tab = tab_index
        active_btn = getattr(self, self.tabs[self.current_tab], None)
        if active_btn is not None:
            active_btn.colors[0] = active_btn.active_tab_color

    def tab_btn_click_handler(self, btn):
        """Activate the tab matching the clicked button label."""
        tab_index = self.tabs.index(f"{btn.text.lower()}_btn")
        self.set_current_tab(tab_index)

    def regenerate_equipment_comps(self):
        """Rebuild equipment slot icons and centered labels."""
        for comp in list(self.equipment_comps):
            comp.kill()

        offset_x, offset_y = self.get_offset()
        slot_left = offset_x + self.SLOT_OFFSET_X + self.SLOT_WIDTH
        for i, base_surface in enumerate(self.equipment_comp_bases):
            pos = (
                slot_left,
                offset_y + self.SLOT_OFFSET_Y + (self.SLOT_HEIGHT * i),
            )
            Image(base_surface, self.game, pos, groups=[self.equipment_comps])
            label_text = self.EQUIPMENT_LABELS[i]
            label = Text(
                fonts["label+"],
                label_text,
                colors.white,
                config.aalias,
                (pos[0], pos[1] + self.SLOT_LABEL_PADDING + self.SLOT_IMG_WIDTH),
                groups=[self.equipment_comps],
            )
            label.pos.x = pos[0] + (self.SLOT_IMG_WIDTH / 2) - (label.image.get_width() / 2)
            label.set_text(label_text)

    def poll_inventory(self):
        """Rebuild item grid widgets from the player's current inventory."""
        inventory = self.game.player.inventory
        self.iitems = inventory.get_items()

        for comp in list(self.item_comps):
            comp.kill()

        equipped_weapon_id = getattr(self.game.player.slot1, "id", None)
        equipped_offhand_id = getattr(self.game.player.slot2, "id", None)
        offset_x, offset_y = self.get_offset()
        col = 0
        row = 0

        for item_id in self.iitems:
            item = inventory.get_item(item_id)
            icon_surface = self.icon_cache.get(item_id, item)

            pos = (
                offset_x + self.EQUIPMENT_ZONE_WIDTH + self.SLOT_OFFSET_X + (self.SLOT_WIDTH * col),
                offset_y + self.SLOT_OFFSET_Y + (self.SLOT_HEIGHT * row),
            )
            widget = Image(
                icon_surface,
                self.game,
                pos,
                groups=[self.item_comps],
                iitem=item_id,
                tooltip=(item.kind, item.get_display_description()),
                ukey=item_id,
            )
            widget.set_click_handler(self.handle_item_click)

            slot_label = None
            if item_id == equipped_weapon_id:
                slot_label = "Slot 1"
            elif item_id == equipped_offhand_id:
                slot_label = "Slot 2"

            if slot_label is not None:
                label = Text(
                    fonts["label"],
                    slot_label,
                    colors.wheat_gold if slot_label == "Slot 2" else colors.white,
                    pos=(pos[0], pos[1] + self.SLOT_LABEL_PADDING + self.SLOT_IMG_HEIGHT),
                    groups=[self.item_comps],
                )
                label.pos.x = pos[0] + (self.SLOT_IMG_WIDTH / 2) - (label.image.get_width() / 2)
                label.set_text(slot_label)

            categories = item.get_categories()
            if "wearable" in categories and item.stats.get("equipped"):
                self._assign_equipment_preview(categories, item.renderable)

            if col + 1 > self.SLOT_WRAP_LIMIT:
                col = 0
                row += 1
            else:
                col += 1

        self.render_base()
        self.regenerate_equipment_comps()

    def _assign_equipment_preview(self, categories, surface):
        """Update the appropriate equipment slot preview surface."""
        if surface is None:
            return
        if "necklace" in categories:
            self.equipment_comp_bases[0] = surface
        elif "gloves" in categories:
            self.equipment_comp_bases[1] = surface
        elif "boots" in categories:
            self.equipment_comp_bases[2] = surface

    def handle_item_click(self, caller, click_type=1):
        """Left-click equips slot 1 / wearables / reads notes; right-click equips slot 2."""
        item_id = caller.iitem
        entry = self.game.player.inventory.get_item(item_id)
        if entry is None:
            print(
                f"\x1b[93mWarning: could not find inventory entry for '{item_id}'.\x1b[0m"
            )
            return

        categories = entry.get_categories()
        player = self.game.player

        # Right-click equips or unequips offhand Slot 2 (weapons, shields, wands).
        if click_type == 3:
            if "weapon" in categories or "shield" in categories:
                if getattr(player.slot2, "id", None) == item_id:
                    player.slot2 = None
                    print(f"Unequipped '{item_id}' from Slot 2.")
                else:
                    if getattr(player.slot1, "id", None) == item_id:
                        player.slot1 = None
                    player.slot2 = entry
                    print(f"Equipped '{item_id}' to Slot 2.")
                self._refresh_after_equip()
            return

        # Left-click behavior
        if "weapon" in categories:
            if getattr(player.slot1, "id", None) == item_id:
                print(f"The player already has '{item_id}' equipped in Slot 1.")
                return
            if getattr(player.slot2, "id", None) == item_id:
                player.slot2 = None
            player.slot1 = entry
            print(f"Changed the player's equipped weapon (Slot 1) to '{item_id}'.")
            self._refresh_after_equip()
        elif "shield" in categories:
            # Allow left-clicking a shield to toggle Slot 2 convenience-wise as well.
            if getattr(player.slot2, "id", None) == item_id:
                player.slot2 = None
            else:
                player.slot2 = entry
            self._refresh_after_equip()
        elif "wearable" in categories:
            entry.equip(self.game)
            self._assign_equipment_preview(categories, entry.renderable)
            self.regenerate_equipment_comps()
        elif "consumable" in categories and hasattr(entry, "consume"):
            if entry.consume(player):
                player.inventory.remove_item(item_id)
                self._refresh_after_equip()
        elif "note" in categories:
            self.game.dialogue_screen.dialogue_from_text(entry.get_text())

    def _refresh_after_equip(self):
        """Re-poll inventory visuals and sync equipped slots back to character save."""
        if hasattr(self.game, "sync_character_from_run"):
            self.game.sync_character_from_run()
        self.poll_inventory()
        self.render()

    def update(self):
        """Poll inventory periodically, update widgets, and redraw while active."""
        if not self.active:
            return

        if time() - self.last_poll_time >= self.inventory_poll_delay or self.just_active:
            self.poll_inventory()
            self.last_poll_time = time()

        self.comps.update()
        if self.exit_btn.clicked:
            self.exit_btn.reset()
            self.deactivate()
            return

        self.item_comps.update()
        self.equipment_comps.update()
        self.stats_comps.update()

        if self.current_tab == self.STATS_TAB:
            for comp in self.stats_comps:
                hook = getattr(comp, "update_hook", None)
                if hook is not None:
                    comp.set_text(hook())

        self.render()
        self.just_active = False

    def _sync_size(self):
        """Recreate overlay surfaces if the display resolution changed."""
        new_w, new_h = self.game.width(), self.game.height()
        if (new_w, new_h) != (self.width, self.height):
            self.width = new_w
            self.height = new_h
            self.image = pygame.Surface((new_w, new_h), pygame.SRCALPHA).convert_alpha()
            self.base_image = pygame.Surface((new_w, new_h), pygame.SRCALPHA).convert_alpha()
            self.rect = pygame.Rect(0, 0, new_w, new_h)
            for comp in list(self.comps):
                comp.kill()
            self.load_comps()

    def can_activate(self):
        """Return True if the open/close cooldown delay has elapsed."""
        return time() - self.last_change_time >= self.change_delay

    def activate(self):
        """Open the inventory overlay and keep game state synchronized."""
        self._sync_size()
        if hasattr(self, "exit_btn") and self.exit_btn is not None:
            self.exit_btn.reset()
        self.last_change_time = time()
        super().activate()
        self.game.in_inventory = True
        self.just_active = True
        self.render_base()

    def deactivate(self):
        """Close the inventory overlay and keep game state synchronized."""
        super().deactivate()
        if hasattr(self, "exit_btn") and self.exit_btn is not None:
            self.exit_btn.reset()
        self.last_change_time = time()
        self.game.in_inventory = False

    def render(self):
        """Composite the base panel and any hovered item tooltip."""
        self.render_base()
        self.image.blit(self.base_image, (0, 0))

        current_time = time()
        if self.tooltip_last is None:
            self.tooltip_last = current_time

        mouse_pos = self.game.get_mouse_pos()
        found = False

        if self.current_tab == self.ITEMS_TAB:
            for item_comp in self.item_comps:
                if not isinstance(item_comp, Image):
                    continue
                if not item_comp.rect.collidepoint(mouse_pos):
                    continue

                if self.tooltip_id == item_comp.ukey or not self.tooltip_id:
                    self.tooltip_ac += current_time - self.tooltip_last
                    self.tooltip_last = current_time
                    found = True

                    if self.tooltip_ac >= 0.25:
                        tooltip = Tooltip(*item_comp.tooltip, self.padding)
                        tooltip.render(
                            self.image,
                            item_comp.rect.x + item_comp.rect.width + 5,
                            item_comp.rect.y,
                        )

                self.tooltip_id = item_comp.ukey
                break

        if not found:
            self.tooltip_ac = 0.0
            self.tooltip_last = current_time

    def render_base(self):
        """Draw the static panel backdrop, tabs, and active tab contents."""
        offset_x, offset_y = self.get_offset()
        self.base_image.fill((0, 0, 0, 127))
        pygame.draw.rect(
            self.base_image,
            (15, 15, 15),
            (offset_x, offset_y, self.panel_width, 600),
        )

        for comp in self.comps:
            self.base_image.blit(comp.image, comp.rect)

        if self.current_tab == self.ITEMS_TAB:
            for item_comp in self.item_comps:
                self.base_image.blit(item_comp.image, item_comp.rect)
            for eq_slot in self.equipment_comps:
                self.base_image.blit(eq_slot.image, eq_slot.rect)
        elif self.current_tab == self.STATS_TAB:
            for comp in self.stats_comps:
                self.base_image.blit(comp.image, comp.rect.move(offset_x, offset_y))

    def get_offset(self):
        """Return the top-left (x, y) corner of the centered inventory panel."""
        return (self.width / 2 - 400, self.height / 2 - 300)
