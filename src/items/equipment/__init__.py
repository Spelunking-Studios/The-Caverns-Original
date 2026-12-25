"""Wearable equipment item definitions."""

from .boots import (
    ALL_BOOTS,
    AdventurerBoots,
    AgileBoots,
    BootsOfMobility,
    BootsOfPersistence,
    BootsOfSpeed,
    BootsSpeed,
    ReinforcedBoots,
    SturdyBoots,
    SwiftstepSandals,
)
from .gloves import (
    ALL_GLOVES,
    BracersOfSavagery,
    BracersOfStone,
    BracersOfTheGiants,
    DraconicVambrace,
    GamblersGauntlet,
    GlovesOfDefense,
    GlovesOfFerocity,
    GlovesOfStrength,
    GlovesStrength,
)
from .necklace import (
    ALL_NECKLACES,
    AmuletOfLife,
    AmuletOfPurity,
    AmuletOfTheOdds,
    NecklaceAlerting,
    NecklaceOfChance,
    NecklaceOfHealth,
    NecklaceOfResistance,
    TalismanOfProtection,
    ThuribleOfTerra,
)

__all__ = [
    *ALL_BOOTS,
    *ALL_GLOVES,
    *ALL_NECKLACES,
]

_UNUSED_EXPORTS = (
    AdventurerBoots,
    AgileBoots,
    AmuletOfLife,
    AmuletOfPurity,
    AmuletOfTheOdds,
    BootsOfMobility,
    BootsOfPersistence,
    BootsOfSpeed,
    BootsSpeed,
    BracersOfSavagery,
    BracersOfStone,
    BracersOfTheGiants,
    DraconicVambrace,
    GamblersGauntlet,
    GlovesOfDefense,
    GlovesOfFerocity,
    GlovesOfStrength,
    GlovesStrength,
    NecklaceAlerting,
    NecklaceOfChance,
    NecklaceOfHealth,
    NecklaceOfResistance,
    ReinforcedBoots,
    SturdyBoots,
    SwiftstepSandals,
    TalismanOfProtection,
    ThuribleOfTerra,
)
