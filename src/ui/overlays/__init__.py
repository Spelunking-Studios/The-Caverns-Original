"""In-game UI overlays package."""

from .dialogue import Dialogue, DialogueOverlay, DialogueText
from .hover import HoverOverlay
from .inventory import InventoryOverlay
from .map import MapOverlay
from .overlay import Overlay, transparent_rect
from .pause import PauseOverlay
from .tooltip import Tooltip

__all__ = [
    "Dialogue",
    "DialogueOverlay",
    "DialogueText",
    "HoverOverlay",
    "InventoryOverlay",
    "MapOverlay",
    "Overlay",
    "PauseOverlay",
    "Tooltip",
    "transparent_rect",
]
