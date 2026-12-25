"""World objects registered for Tiled auto-instantiation."""

from .chest import Chest
from .consumables import Consumable, Fungus, GoldCoin, NoteConsumable
from .doors import (
    CavernExit,
    Door,
    Entrance,
    Entrance1,
    Entrance2,
    Entrance3,
    Entrance4,
    Exit,
    Teleporter,
    Victory,
)
from .events import DialogueEvent, Event, VictoryEvent
from .keys import CavernKey, Key, Key1
from .projectiles import Arrow, EnemyDart, EnemyFireball, Fireball, Projectile, ThrowingKnife
from .savepoint import SavePoint
from .shield import Shield
from .walls import Wall
from .zones import Zone
from .nests import Nest

__all__ = [
    "Arrow",
    "CavernExit",
    "CavernKey",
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
    "GoldCoin",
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
