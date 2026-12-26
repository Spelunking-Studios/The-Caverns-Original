"""JSON-based multi-character roguelite save profile and manager."""

import json
import os
import random
import re
import uuid
from datetime import datetime, timezone

from src.core import balance, config
from src.core.persistence import default_progress


def _saves_dir():
    """Return the directory storing character save JSON files."""
    if config.IS_COMPILED:
        base = os.path.dirname(config.SAVE_FILE)
    else:
        base = config.BASE_PATH
    path = os.path.join(base, "saves")
    os.makedirs(path, exist_ok=True)
    return path


def _safe_filename(character_id):
    """Sanitize a character id for safe filesystem usage."""
    return re.sub(r"[^a-zA-Z0-9_-]", "", character_id)


class CharacterSave:
    """Persistent roguelite character profile surviving across cavern runs."""

    def __init__(self, name="Delver", **kwargs):
        self.id = kwargs.get("id") or uuid.uuid4().hex[:10]
        self.name = name.strip() or "Delver"
        self.created_at = kwargs.get("created_at") or datetime.now(timezone.utc).isoformat()
        self.gold = int(kwargs.get("gold", balance.STARTING_GOLD))
        self.level = int(kwargs.get("level", 1))
        self.xp = int(kwargs.get("xp", 0))
        self.skill_points = int(kwargs.get("skill_points", 0))
        self.depth = int(kwargs.get("depth", balance.STARTING_DEPTH))

        default_stats = dict(balance.STARTING_STATS)
        saved_stats = kwargs.get("permanent_stats") or {}
        default_stats.update(saved_stats)
        self.permanent_stats = default_stats

        default_upgrades = {key: 0 for key in balance.TOWN_UPGRADES}
        saved_upgrades = kwargs.get("town_upgrades") or {}
        for key in default_upgrades:
            default_upgrades[key] = int(saved_upgrades.get(key, 0))
        self.town_upgrades = default_upgrades

        self.unlocked_gear = list(kwargs.get("unlocked_gear") or ["Dagger"])
        self.story_events = list(kwargs.get("story_events") or [])
        self.progress = kwargs.get("progress") or default_progress()
        self.inventory_json = kwargs.get("inventory_json")
        self.equipped_weapon_id = kwargs.get("equipped_weapon_id")
        self.equipped_offhand_id = kwargs.get("equipped_offhand_id")
        self.runs_completed = int(kwargs.get("runs_completed", 0))
        self.runs_failed = int(kwargs.get("runs_failed", 0))
        self.current_health = kwargs.get("current_health")
        self.current_hearth = kwargs.get("current_hearth")
        self.shop_stock = list(kwargs.get("shop_stock") or [])
        if not self.shop_stock:
            self.refresh_shop_stock()

        if self.current_hearth is None:
            self.current_hearth = self.effective_hearth_max()
        if self.current_health is None:
            self.current_health = self.effective_health_max()

    @property
    def xp_to_next_level(self):
        """Return XP threshold required for the next level up."""
        return balance.xp_for_level(self.level)

    def effective_health_max(self):
        """Return permanent max HP including town upgrade bonuses."""
        bonus = self.town_upgrades.get("healer_sanctuary", 0) * 5
        return self.permanent_stats["health_max"] + bonus

    def effective_hearth_max(self):
        """Return permanent max Hearth including town upgrade bonuses."""
        bonus = self.town_upgrades.get("hearth_shrine", 0) * 20
        return self.permanent_stats["hearth_max"] + bonus

    def hearth_drain_rate(self):
        """Return Hearth drained per second inside a cavern."""
        shrine_rank = self.town_upgrades.get("hearth_shrine", 0)
        multiplier = max(0.3, 1.0 - 0.1 * shrine_rank)
        return balance.HEARTH_DRAIN_PER_SECOND * multiplier

    def xp_multiplier(self):
        """Return XP gain multiplier from Scholar's Archive upgrades."""
        return 1.0 + 0.15 * self.town_upgrades.get("scholars_archive", 0)

    def gold_multiplier(self):
        """Return gold drop multiplier from Explorer's Guild upgrades."""
        return 1.0 + 0.20 * self.town_upgrades.get("explorers_guild", 0)

    def healing_cost(self):
        """Return gold cost to fully heal in Town."""
        base = balance.HEALER_BASE_COST + balance.HEALER_COST_PER_LEVEL * (self.level - 1)
        sanctuary_rank = self.town_upgrades.get("healer_sanctuary", 0)
        discount = max(0.25, 1.0 - 0.15 * sanctuary_rank)
        return max(5, int(base * discount))

    def restore_hearth(self):
        """Reset Hearth to full (triggered exclusively upon visiting Town)."""
        self.current_hearth = self.effective_hearth_max()

    def restore_health(self):
        """Restore HP to full effective maximum."""
        self.current_health = self.effective_health_max()

    def add_gold(self, amount):
        """Add gold earned from enemies or rewards."""
        self.gold = max(0, self.gold + int(amount))

    def spend_gold(self, amount):
        """Deduct `amount` gold if affordable; return True on success."""
        cost = int(amount)
        if self.gold < cost:
            return False
        self.gold -= cost
        return True

    def gain_xp(self, amount):
        """Add XP and apply any resulting level ups; return levels gained."""
        self.xp += int(amount)
        gained_levels = 0
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            self.skill_points += balance.SKILL_POINTS_PER_LEVEL
            self.permanent_stats["health_max"] += balance.HP_PER_LEVEL
            self.current_health = self.effective_health_max()
            gained_levels += 1
        return gained_levels

    def spend_skill_point(self, stat_key):
        """Spend one skill point to permanently increase `stat_key`."""
        if self.skill_points <= 0 or stat_key not in balance.STAT_UPGRADE_AMOUNTS:
            return False
        self.permanent_stats[stat_key] += balance.STAT_UPGRADE_AMOUNTS[stat_key]
        self.skill_points -= 1
        if stat_key == "health_max":
            self.current_health = self.effective_health_max()
        elif stat_key == "hearth_max":
            self.current_hearth = self.effective_hearth_max()
        return True

    def purchase_upgrade(self, upgrade_key):
        """Upgrade a town building if under max rank and affordable."""
        if upgrade_key not in balance.TOWN_UPGRADES:
            return False
        spec = balance.TOWN_UPGRADES[upgrade_key]
        current = self.town_upgrades.get(upgrade_key, 0)
        if current >= spec["max_level"]:
            return False
        cost = balance.upgrade_cost(upgrade_key, current)
        if not self.spend_gold(cost):
            return False
        self.town_upgrades[upgrade_key] = current + 1
        if upgrade_key == "hearth_shrine":
            self.restore_hearth()
        elif upgrade_key == "healer_sanctuary":
            self.current_health = min(
                self.effective_health_max(),
                self.current_health + 5,
            )
        return True

    def unlock_gear(self, item_class_name):
        """Record an item class name as permanently unlocked."""
        if item_class_name not in self.unlocked_gear:
            self.unlocked_gear.append(item_class_name)

    def apply_run_defeat(self):
        """Apply roguelite defeat penalty while preserving meta-progression."""
        loss = int(self.gold * balance.DEATH_GOLD_LOSS_RATIO)
        self.gold = max(0, self.gold - loss)
        self.runs_failed += 1
        self.restore_health()
        self.restore_hearth()
        return loss

    def apply_run_victory(self):
        """Record a successful cavern clear and advance unlocked depth."""
        self.runs_completed += 1
        self.depth += 1
        self.restore_hearth()
        return self.depth

    def refresh_shop_stock(self, total_slots=4):
        """Rotate shop inventory after each delve: HealingPotion + random gear."""
        repeatable = [
            entry["item_class"]
            for entry in balance.SHOP_ITEMS
            if entry.get("repeatable")
        ]
        gear_entries = [
            entry["item_class"]
            for entry in balance.SHOP_ITEMS
            if not entry.get("repeatable")
        ]
        unowned = [cls_name for cls_name in gear_entries if cls_name not in self.unlocked_gear]
        owned = [cls_name for cls_name in gear_entries if cls_name in self.unlocked_gear]

        chosen = list(repeatable[:1])
        gear_needed = max(0, total_slots - len(chosen))
        random.shuffle(unowned)
        random.shuffle(owned)
        chosen.extend((unowned + owned)[:gear_needed])
        self.shop_stock = chosen
        return self.shop_stock

    def to_dict(self):
        """Convert this character profile into a JSON-serializable dict."""
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at,
            "gold": self.gold,
            "level": self.level,
            "xp": self.xp,
            "skill_points": self.skill_points,
            "depth": self.depth,
            "permanent_stats": dict(self.permanent_stats),
            "town_upgrades": dict(self.town_upgrades),
            "unlocked_gear": list(self.unlocked_gear),
            "story_events": list(self.story_events),
            "progress": dict(self.progress),
            "inventory_json": self.inventory_json,
            "equipped_weapon_id": self.equipped_weapon_id,
            "equipped_offhand_id": self.equipped_offhand_id,
            "runs_completed": self.runs_completed,
            "runs_failed": self.runs_failed,
            "current_health": self.current_health,
            "current_hearth": self.current_hearth,
            "shop_stock": list(self.shop_stock),
        }

    @classmethod
    def from_dict(cls, data):
        """Hydrate a CharacterSave from a dictionary."""
        return cls(**data)


class SaveManager:
    """Loads, lists, saves, and deletes JSON character save files."""

    def __init__(self, directory=None):
        self.directory = directory or _saves_dir()
        os.makedirs(self.directory, exist_ok=True)

    def _path_for(self, character_id):
        safe_id = _safe_filename(character_id)
        return os.path.join(self.directory, f"{safe_id}.json")

    def list_characters(self):
        """Return all valid CharacterSave profiles sorted by creation time."""
        characters = []
        for entry in sorted(os.listdir(self.directory)):
            if not entry.endswith(".json"):
                continue
            file_path = os.path.join(self.directory, entry)
            try:
                with open(file_path, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                characters.append(CharacterSave.from_dict(data))
            except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
                print(f"Skipping invalid save '{entry}': {exc}")
        characters.sort(key=lambda char: char.created_at)
        return characters

    def save(self, character):
        """Persist `character` to disk as JSON."""
        path = self._path_for(character.id)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(character.to_dict(), handle, indent=2)
        return path

    def load(self, character_id):
        """Load a single CharacterSave by id, or None if missing."""
        path = self._path_for(character_id)
        if not os.path.isfile(path):
            return None
        with open(path, "r", encoding="utf-8") as handle:
            return CharacterSave.from_dict(json.load(handle))

    def delete(self, character_id):
        """Delete a character save file if it exists."""
        path = self._path_for(character_id)
        if os.path.isfile(path):
            os.remove(path)
            return True
        return False

    def create(self, name):
        """Create, persist, and return a new CharacterSave."""
        character = CharacterSave(name=name)
        self.save(character)
        return character
