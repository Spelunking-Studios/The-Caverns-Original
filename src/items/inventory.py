"""Player inventory container, buff aggregation, and JSON serialization."""

import json

from .item import Item


class Inventory:
    """Tracks owned Item instances and aggregates active equipment buffs."""

    def __init__(self):
        self._registry = {"items": {}}

    def add_item(self, item):
        """Add an Item instance to the inventory and return the stored entry."""
        if isinstance(item, Item):
            self._registry["items"][item.id] = item
            return item

        print(
            "\x1b[93mWARNING:",
            "Item of type",
            item.__class__.__name__,
            "was not added to the inventory because it is not an instance of Item.\x1b[0m",
        )
        return None

    def get_item(self, item_id):
        """Retrieve an item by id, or None if missing."""
        return self._registry["items"].get(item_id)

    def remove_item(self, item_id):
        """Remove and return an item by id, or None if missing."""
        return self._registry["items"].pop(item_id, None)

    def get_items(self):
        """Return the mapping of item ids to Item instances."""
        return self._registry["items"]

    def get_buffs(self, query):
        """Sum all active buff modifiers matching `query` across owned items."""
        total = 0
        for item in self._registry["items"].values():
            if item.stats.get("buffs_active") and query in item.stats.get("buffs", {}):
                total += item.stats["buffs"][query]
        return total

    def serialize(self):
        """Serialize the inventory registry to a JSON string."""
        return json.dumps(self._registry, default=self._serialize_json_default)

    def _serialize_json_default(self, obj):
        if isinstance(obj, Item):
            stats = obj.stats.copy()
            stats.pop("use", None)
            stats["id"] = obj.id
            stats["class"] = obj.__class__.__name__
            return stats
        raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

    def deserialize(self, raw_json):
        """Populate inventory items from a JSON string produced by `serialize`."""
        from src import items as items_module

        allowed_classes = {
            name: getattr(items_module, name)
            for name in items_module.__all__
        }
        data = json.loads(raw_json)

        for entry in data.get("items", {}).values():
            item_class_name = entry.get("class")
            item_cls = allowed_classes.get(item_class_name)
            if item_cls is None:
                print(
                    f"\x1b[93mWarning: item of type '{item_class_name}' "
                    "is not a valid item.\x1b[0m"
                )
                continue

            new_item = item_cls()
            new_item.deserialize(entry)
            self.add_item(new_item)
