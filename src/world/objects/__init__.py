"""World objects registered for Tiled auto-instantiation."""

from .chest import Chest
from .consumables import Consumable, Fungus, NoteConsumable
from .doors import Door, Entrance, Entrance1, Entrance2, Entrance3, Entrance4, Exit, Teleporter
from .doors import Victory
from .events import DialogueEvent, Event, VictoryEvent
from .keys import Key, Key1
from .nests import Nest
from .projectiles import EnemyDart, EnemyFireball, Fireball, Projectile, ThrowingKnife
from .savepoint import SavePoint
from .shield import Shield
from .walls import Wall
from .zones import Zone

__all__ = [
    "Chest",
    "Consumable",
    "DialogueEvent",
    "Door",
    "EnemyDart",
    "EnemyFireball",
    "Entrance",
    "Entrance1",
    "Entrance2",
    "Entrance3",
    "Entrance4",
    "Event",
    "Exit",
    "Fireball",
    "Fungus",
    "Key",
    "Key1",
    "Nest",
    "NoteConsumable",
    "Projectile",
    "SavePoint",
    "Shield",
    "Teleporter",
    "ThrowingKnife",
    "Victory",
    "VictoryEvent",
    "Wall",
    "Zone",
]
