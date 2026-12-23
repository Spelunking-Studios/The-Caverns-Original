"""Readable Note item definition."""

from src.core.config import asset

from .item import Item


class Note(Item):
    """Inventory note displaying lore or clue text when opened."""

    kind = "Note"

    def __init__(self, text="The note is blank"):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["note"]
        self.stats["description"] = text
        self.stats["text"] = text
        self.set_image(asset("items", "note.png"))

    def get_text(self, cipher=False):
        """Return the note's text content."""
        return self.stats["text"]
