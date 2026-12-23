"""Enemy classes registered for Tiled auto-spawning and programmatic use."""

from .ankheg import Ankheg
from .bat import Bat, DemonBat
from .beetle import Beetle
from .boombug import BoomBug
from .enemy import SimpleEnemy
from .fire_beetle import FireBeetle
from .glow_tick import GlowTick
from .grab_plant import GrabPlant
from .image_sheet import BossImageSheet, ImageSheet
from .rock_creature import RockCreature
from .silver_beetle import SilverBeetle
from .soul_devourer import SoulDevourer

__all__ = [
    "Ankheg",
    "Bat",
    "Beetle",
    "BoomBug",
    "BossImageSheet",
    "DemonBat",
    "FireBeetle",
    "GlowTick",
    "GrabPlant",
    "ImageSheet",
    "RockCreature",
    "SilverBeetle",
    "SimpleEnemy",
    "SoulDevourer",
]
