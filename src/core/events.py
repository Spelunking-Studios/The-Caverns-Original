"""Grim Quest-style random story and town events triggered between cavern runs."""

import random

from src.core import balance


def _apply_effects(character, effects):
    """Apply a dict of minor town/character effects and return a summary string."""
    parts = []
    if "gold" in effects:
        delta = effects["gold"]
        if delta >= 0:
            character.add_gold(delta)
            parts.append(f"+{delta} gold")
        else:
            loss = min(character.gold, abs(delta))
            character.gold -= loss
            parts.append(f"-{loss} gold")

    if "xp" in effects:
        xp = effects["xp"]
        levels = character.gain_xp(xp)
        note = f"+{xp} XP"
        if levels > 0:
            note += f" (Level up! +{levels})"
        parts.append(note)

    if "heal_full" in effects and effects["heal_full"]:
        character.restore_health()
        parts.append("Health fully restored")

    if "heal_amount" in effects:
        heal = effects["heal_amount"]
        max_hp = character.effective_health_max()
        character.current_health = min(max_hp, character.current_health + heal)
        parts.append(f"+{heal} HP")

    if "stat" in effects:
        stat_key, amount = effects["stat"]
        character.permanent_stats[stat_key] += amount
        label = balance.STAT_LABELS.get(stat_key, stat_key)
        parts.append(f"{label} +{amount}")

    return ", ".join(parts) if parts else "No immediate effect"


# Plot events advance the dwarf cavern narrative once; town events may repeat.
TOWN_EVENTS = [
    {
        "id": "plot_whispering_talisman",
        "title": "Ash on the Wind",
        "text": (
            "As you step through the town gate, an old mason pulls you aside. "
            "\"The smoke rising from the mountain smells of iron and old bone,\" he mutters. "
            "\"Before the dwarves sealed the lower halls, their watchmen carried bronze charms "
            "that pulsed with the Hearth's flame.\""
        ),
        "repeatable": False,
        "choices": [
            {
                "label": "Accept his old lantern oil (+20 XP, +15g)",
                "outcome": "You listen closely and salvage a few coins hidden in the flask.",
                "effects": {"xp": 20, "gold": 15},
            },
            {
                "label": "Leave it at the Hearth Shrine (+10 Max Hearth)",
                "outcome": "The shrine flares briefly with warm gold light.",
                "effects": {"stat": ("hearth_max", 10)},
            },
        ],
    },
    {
        "id": "plot_dwarven_ledger",
        "title": "Pages from the Deep",
        "text": (
            "A merchant shows you a charred ledger washed down the mountain stream. "
            "Half the pages speak of mining quotas; the rest are frantic warnings about "
            "burrowing horrors drawn to the Hearth's glow."
        ),
        "repeatable": False,
        "choices": [
            {
                "label": "Study the warnings (+35 XP)",
                "outcome": "You memorize the weak points sketched in the margins.",
                "effects": {"xp": 35},
            },
            {
                "label": "Sell the relic to a collector (+45g)",
                "outcome": "The collector pays handsomely and slips the book beneath his cloak.",
                "effects": {"gold": 45},
            },
        ],
    },
    {
        "id": "town_travelling_peddler",
        "title": "The Night Peddler",
        "text": (
            "A hooded traveler warms their hands by the square. "
            "\"You look worn thin from the dark below, delver. Care to trade coin for vigor?\""
        ),
        "repeatable": True,
        "choices": [
            {
                "label": "Buy a bitter tonic (-20g, Full Heal)",
                "outcome": "The tonic burns going down, yet every bruise fades.",
                "effects": {"gold": -20, "heal_full": True},
            },
            {
                "label": "Share stories by the fire (+15 XP)",
                "outcome": "The traveler shares rumors of the deeper tunnels before vanishing.",
                "effects": {"xp": 15},
            },
        ],
    },
    {
        "id": "town_hearth_vigil",
        "title": "A Quiet Vigil",
        "text": (
            "The townsfolk gather around the central Hearth after sundown, grateful that "
            "someone still braves the sealed mountain. A baker presses warm bread into your hand."
        ),
        "repeatable": True,
        "choices": [
            {
                "label": "Rest with the town (+15 HP, +10g)",
                "outcome": (
                    "You feel steadier, and neighbors leave a small purse for your next run."
                ),
                "effects": {"heal_amount": 15, "gold": 10},
            },
            {
                "label": "Train the watch (+20 XP)",
                "outcome": "Sparring with the town guard sharpens your footing.",
                "effects": {"xp": 20},
            },
        ],
    },
    {
        "id": "town_stray_coin_purse",
        "title": "Lost Beneath the Rubble",
        "text": (
            "While cleaning soot from your boots at the gate, you spot a half-buried "
            "dwarven pouch lodged between the cobblestones near the mountain path."
        ),
        "repeatable": True,
        "choices": [
            {
                "label": "Pocket the pouch (+30g)",
                "outcome": "Heavy tarnished coins clink softly inside.",
                "effects": {"gold": 30},
            },
            {
                "label": "Donate it to the sanctuary (+25 XP, +10 HP)",
                "outcome": "The healer blesses your cloak with quiet gratitude.",
                "effects": {"xp": 25, "heal_amount": 10},
            },
        ],
    },
]


def roll_town_event(character, chance=None):
    """Return a random eligible town event, or None if no event triggers."""
    trigger_chance = balance.TOWN_EVENT_CHANCE if chance is None else chance
    if random.random() > trigger_chance:
        return None

    seen = set(character.story_events)
    eligible = [
        event for event in TOWN_EVENTS
        if event.get("repeatable", False) or event["id"] not in seen
    ]
    if not eligible:
        return None

    # Slightly favor unseen plot events when available.
    plot_events = [event for event in eligible if not event.get("repeatable", False)]
    pool = plot_events if plot_events and random.random() < 0.65 else eligible
    return random.choice(pool)


def resolve_event_choice(character, event, choice_index):
    """Apply the chosen event outcome, record story progress, and return summary text."""
    choice = event["choices"][choice_index]
    effect_summary = _apply_effects(character, choice.get("effects", {}))
    if not event.get("repeatable", False) and event["id"] not in character.story_events:
        character.story_events.append(event["id"])
    return f"{choice['outcome']} ({effect_summary})"
