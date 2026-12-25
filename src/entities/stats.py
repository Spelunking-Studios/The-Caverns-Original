"""Entity stat containers and combat damage calculation."""

from random import randint

from src.core import config


class Stats:
    """Generic stat block for entities."""

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    def set_values(self, **kwargs):
        """Update multiple stat attributes at once."""
        for key, value in kwargs.items():
            setattr(self, key, value)

    def attack(self):
        """Roll a randomized attack damage value."""
        low = max(0, self.attack_damage - self.attack_variance)
        high = self.attack_damage + self.attack_variance
        return randint(low, high)

    def is_dead(self):
        """Return True when health is depleted."""
        return self.health <= 0


class PlayerStats(Stats):
    """Player stat block combining base values with equipped inventory buffs."""

    def __init__(self, player):
        if config.DEBUG and config.DebugState.stats:
            super().__init__(
                _health=230,
                _health_max=230,
                _stamina=50,
                _stamina_max=50,
                _hearth=100,
                _hearth_max=100,
                _strength=10,
                _speed=120,
                _attack_variance=1,
                _attack_speed=400,
                _defense=15,
                _crit=5,
                _crit_bonus=200,
                _sprint_multiplier=2,
            )
        else:
            character = getattr(player.game, "character", None)
            if character is not None:
                base_stats = character.permanent_stats
                health_max = character.effective_health_max()
                hearth_max = character.effective_hearth_max()
                current_health = min(health_max, max(1, character.current_health))
                current_hearth = min(hearth_max, max(0, character.current_hearth))
                super().__init__(
                    _health=current_health,
                    _health_max=health_max,
                    _stamina=base_stats["stamina_max"],
                    _stamina_max=base_stats["stamina_max"],
                    _hearth=current_hearth,
                    _hearth_max=hearth_max,
                    _strength=base_stats["strength"],
                    _speed=base_stats["speed"],
                    _attack_variance=1,
                    _attack_speed=400,
                    _defense=15,
                    _crit=base_stats["crit"],
                    _crit_bonus=200,
                    _sprint_multiplier=2,
                )
            else:
                super().__init__(
                    _health=30,
                    _health_max=30,
                    _stamina=50,
                    _stamina_max=50,
                    _hearth=100,
                    _hearth_max=100,
                    _strength=10,
                    _speed=30,
                    _attack_variance=1,
                    _attack_speed=400,
                    _defense=15,
                    _crit=5,
                    _crit_bonus=200,
                    _sprint_multiplier=2,
                )
        self.player = player
        self.inventory = player.inventory
        if getattr(player.game, "character", None) is None:
            self.reset()

    def attack(self, weapon=None):
        """Calculate (damage, is_crit) for the active weapon slot."""
        active_weapon = self.resolve_active_weapon(weapon)
        attack_stats = active_weapon.stats.get("attack", {}) if active_weapon is not None else {}

        base_weapon_dmg = active_weapon.damage if active_weapon is not None else 1
        if attack_stats.get("_no_strength"):
            strength_bonus = 0
        elif attack_stats.get("_agile"):
            # Agile weapons apply half the player's strength bonus rounded down.
            strength_bonus = int((self.strength / 5) // 2)
        else:
            strength_bonus = self.strength / 5

        base_damage = base_weapon_dmg + strength_bonus
        variance = getattr(active_weapon, "_variance", 0)
        atk_var = self.attack_variance + variance

        weapon_crit = attack_stats.get("crit", 0)
        if 0 < weapon_crit < 1:
            weapon_crit *= 100
        total_crit = min(100, self.crit + weapon_crit)

        if randint(1, 100) <= total_crit:
            crit = True
            multiplier = self.crit_bonus / 100
            low = max(0, int((base_damage - atk_var) * multiplier))
            high = max(low, int((base_damage + atk_var) * multiplier))
            damage = randint(low, high)
        else:
            crit = False
            low = max(0, int(base_damage - atk_var))
            high = max(low, int(base_damage + atk_var))
            damage = randint(low, high)

        return damage, crit

    def resolve_active_weapon(self, weapon=None):
        """Return the weapon used for the most recent player attack action."""
        if weapon is not None:
            return weapon
        if (
            self.player.last_action == 2
            and self.player.slot2 is not None
            and hasattr(self.player.slot2, "damage")
        ):
            return self.player.slot2
        if self.player.slot1 is not None and hasattr(self.player.slot1, "damage"):
            return self.player.slot1
        if self.player.slot2 is not None and hasattr(self.player.slot2, "damage"):
            return self.player.slot2
        return None

    def get_defense_piercing(self, weapon=None):
        """Return defense-piercing rating for the active weapon."""
        active_weapon = self.resolve_active_weapon(weapon)
        if active_weapon is None:
            return 0
        return active_weapon.stats.get("attack", {}).get("_defense_piercing", 0)

    def change_health(self, value):
        """Modify current health, clamped between 0 and effective max health."""
        self._health = min(self.health_max, max(0, self._health + value))

    def reset(self):
        """Restore health and stamina to their effective maximum values."""
        self._health = self.health_max
        self._stamina = self.stamina_max

    def drain_hearth(self, amount):
        """Reduce current Hearth (light level), clamped at 0."""
        self._hearth = max(0.0, self._hearth - amount)

    @property
    def hearth(self):
        return self._hearth

    @property
    def hearth_max(self):
        return self._hearth_max

    @property
    def health(self):
        return self._health

    @property
    def health_max(self):
        return self._health_max + self.player.inventory.get_buffs("health_max")

    @property
    def stamina(self):
        return self._stamina

    @property
    def stamina_max(self):
        return self._stamina_max + self.player.inventory.get_buffs("stamina_max")

    @property
    def strength(self):
        return self._strength + self.player.inventory.get_buffs("strength")

    @property
    def speed(self):
        return self._speed + self.player.inventory.get_buffs("speed")

    @property
    def attack_variance(self):
        return self._attack_variance + self.player.inventory.get_buffs("attack_variance")

    @property
    def attack_speed(self):
        return self._attack_speed

    @property
    def defense(self):
        return self._defense + self.player.inventory.get_buffs("defense")

    @property
    def crit(self):
        return self._crit + self.player.inventory.get_buffs("crit")

    @property
    def vision_bonus(self):
        return self.player.inventory.get_buffs("vision_bonus")

    @property
    def poison_resistance(self):
        return self.player.inventory.get_buffs("poison_resistance")

    @property
    def poison_immune(self):
        return self.player.inventory.get_buffs("poison_immune") > 0

    @property
    def condition_resistance(self):
        return self.player.inventory.get_buffs("condition_resistance")

    @property
    def move_slow_resistance(self):
        return self.player.inventory.get_buffs("move_slow_resistance")

    @property
    def move_slow_immune(self):
        return self.player.inventory.get_buffs("move_slow_immune") > 0

    @property
    def crit_bonus(self):
        return self._crit_bonus

    @property
    def sprint_multiplier(self):
        return self._sprint_multiplier
