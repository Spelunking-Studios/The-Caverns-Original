"""Centralized roguelite balance knobs, town upgrade definitions, and shop catalog."""

# Starting values for newly created characters
STARTING_GOLD = 50
STARTING_DEPTH = 1
STARTING_STATS = {
    "health_max": 30,
    "stamina_max": 35,
    "strength": 10,
    "speed": 30,
    "hearth_max": 100,
    "crit": 5,
}

# Leveling & rewards
BASE_XP_TO_LEVEL = 40
XP_LEVEL_GROWTH = 1.4
SKILL_POINTS_PER_LEVEL = 2
HP_PER_LEVEL = 5
XP_PER_CHALLENGE_RATING = 12
GOLD_PER_CHALLENGE_RATING = 6
DEPTH_REWARD_MULTIPLIER = 0.2

# Death / retreat stakes (roguelite: lose all gold on defeat)
DEATH_GOLD_LOSS_RATIO = 1.0

# Random town event chance upon returning from a cavern run
TOWN_EVENT_CHANCE = 0.55

# Hearth (light) mechanics inside caverns
HEARTH_DRAIN_PER_SECOND = 0.1
MIN_LIGHT_RADIUS = 140
MAX_LIGHT_RADIUS = 560
MIN_LIGHT_POWER = 0.25
MAX_LIGHT_POWER = 0.95

# Town services
HEALER_BASE_COST = 15
HEALER_COST_PER_LEVEL = 5

# Permanent stat point allocation increments
STAT_UPGRADE_AMOUNTS = {
    "health_max": 10,
    "stamina_max": 10,
    "strength": 2,
    "speed": 2,
    "hearth_max": 20,
    "crit": 2,
}

STAT_LABELS = {
    "health_max": "Max Health",
    "stamina_max": "Max Stamina",
    "strength": "Strength",
    "speed": "Speed",
    "hearth_max": "Max Hearth",
    "crit": "Crit Chance %",
}

# Town upgrades (intentionally excludes blacksmith, cauldron, siege/army, and town council).
TOWN_UPGRADES = {
    "hearth_shrine": {
        "name": "Hearth Shrine",
        "description": "Raises max Hearth by +20 and slows cavern light drain by 10% per rank.",
        "base_cost": 40,
        "cost_step": 45,
        "max_level": 5,
    },
    "healer_sanctuary": {
        "name": "Healer Sanctuary",
        "description": "Reduces healing cost by 15% and grants +5 max Health per rank.",
        "base_cost": 35,
        "cost_step": 40,
        "max_level": 5,
    },
    "scholars_archive": {
        "name": "Scholar's Archive",
        "description": "Increases XP earned in the caverns by +15% per rank.",
        "base_cost": 45,
        "cost_step": 50,
        "max_level": 5,
    },
    "explorers_guild": {
        "name": "Explorer's Guild",
        "description": "Increases gold dropped by enemies by +20% per rank.",
        "base_cost": 50,
        "cost_step": 55,
        "max_level": 5,
    },
}

# Purchasable items mapped to class names exported by `src.items`.
SHOP_ITEMS = [
    {
        "item_class": "HealingPotion",
        "name": "Healing Potion",
        "cost": 20,
        "repeatable": True,
        "description": "Consumable tonic. Click in inventory to restore +25 HP.",
    },
    {
        "item_class": "Sword",
        "name": "Sword",
        "cost": 45,
        "description": "Balanced blade (9 dmg, quick swing).",
    },
    {
        "item_class": "Axe",
        "name": "Axe",
        "cost": 80,
        "description": "Heavy cleaving axe (20 dmg).",
    },
    {
        "item_class": "Mace",
        "name": "Mace",
        "cost": 70,
        "description": "Spiked mace with bonus crit chance.",
    },
    {
        "item_class": "ThrowingKnives",
        "name": "Throwing Knives",
        "cost": 65,
        "description": "Fast ranged throwing knives.",
    },
    {
        "item_class": "Wand",
        "name": "Wand",
        "cost": 110,
        "description": "Launches fiery bolts from afar.",
    },
    {
        "item_class": "Shield",
        "name": "Shield",
        "cost": 60,
        "description": "Off-hand shield that blocks enemy projectiles.",
    },
    {
        "item_class": "NecklaceAlerting",
        "name": "Necklace of Alerting",
        "cost": 75,
        "description": "+10 Max Health and warns of charging bats.",
    },
    {
        "item_class": "GlovesStrength",
        "name": "Gloves of Strength",
        "cost": 90,
        "description": "+10 Strength, +20 Max Stamina, +10 Max Health.",
    },
    {
        "item_class": "BootsSpeed",
        "name": "Boots of Speed",
        "cost": 85,
        "description": "+10 Speed, +10 Max Stamina.",
    },
]

# Procedural cavern settings & depth scaling
CAVERN_TILE_SIZE = 48
CAVERN_COLLIDER_MODE = "segments"  # "segments" (marching-squares w/ diagonals) or "rects"
CAVERN_MIN_WIDTH = 48
CAVERN_MIN_HEIGHT = 36
CAVERN_MAX_WIDTH = 96
CAVERN_MAX_HEIGHT = 72
CAVERN_WIDTH_STEP = 4
CAVERN_HEIGHT_STEP = 3

# Depth challenge rating budget controlling how many enemies spawn per cavern
BASE_CAVERN_CHALLENGE_RATING = 8
CHALLENGE_RATING_PER_DEPTH = 6
MAX_CAVERN_CHALLENGE_RATING = 80

# Temporary mapping from cavern depth to existing Tiled rooms when procedural mode is disabled.
DEPTH_TO_ROOM = {
    1: "room1",
    2: "room2",
    3: "room3",
    4: "room4",
    5: "room5",
    6: "room7",
    7: "room8",
    8: "room9",
}


def upgrade_cost(upgrade_key, current_level):
    """Return the gold cost to advance `upgrade_key` from `current_level`."""
    spec = TOWN_UPGRADES[upgrade_key]
    return spec["base_cost"] + spec["cost_step"] * current_level


def xp_for_level(level):
    """Return total XP needed to advance from `level` to `level + 1`."""
    return int(BASE_XP_TO_LEVEL * (XP_LEVEL_GROWTH ** (level - 1)))


def cavern_size_for_depth(depth):
    """Return monotonically growing (width, height) tile dimensions for `depth`."""
    growth = max(0, int(depth) - 1)
    width = min(CAVERN_MAX_WIDTH, CAVERN_MIN_WIDTH + growth * CAVERN_WIDTH_STEP)
    height = min(CAVERN_MAX_HEIGHT, CAVERN_MIN_HEIGHT + growth * CAVERN_HEIGHT_STEP)
    return width, height


def challenge_rating_for_depth(depth):
    """Return the enemy challenge rating budget allocated for a cavern at `depth`."""
    growth = max(0, int(depth) - 1)
    return min(
        MAX_CAVERN_CHALLENGE_RATING,
        BASE_CAVERN_CHALLENGE_RATING + growth * CHALLENGE_RATING_PER_DEPTH,
    )


def hearth_light_factor(ratio):
    """Return nonlinear light intensity [0, 1] from linear Hearth ratio [0, 1].

    Keeps the player's light bright and steady until Hearth falls to 25% or lower,
    then sharply dims toward minimum visibility as the flame gutters out.
    """
    ratio = max(0.0, min(1.0, float(ratio)))
    threshold = 0.25
    steady_floor = 0.82
    if ratio >= threshold:
        t = (ratio - threshold) / (1.0 - threshold)
        return steady_floor + (1.0 - steady_floor) * t
    return steady_floor * ((ratio / threshold) ** 1.6)


def room_for_depth(depth):
    """Return a room name for the given cavern depth (fallback seam for procgen)."""
    if depth in DEPTH_TO_ROOM:
        return DEPTH_TO_ROOM[depth]
    cycle = ["room1", "room2", "room3", "room4", "room5", "room7", "room8", "room9"]
    return cycle[(depth - 1) % len(cycle)]
