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
            super().__init__(
                _health=30,
                _health_max=30,
                _stamina=50,
                _stamina_max=50,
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
        self.reset()

    def attack(self, weapon=None):
        """Calculate (damage, is_crit) for the active weapon slot."""
        active_weapon = (
            self.player.slot1
            if self.player.last_action == 1 or self.player.slot2 is None
            else self.player.slot2
        )
        base_damage = active_weapon.damage + self.strength / 5
        variance = getattr(active_weapon, "_variance", 0)
        atk_var = self.attack_variance + variance

        if randint(0, 100) <= self.crit:
            crit = True
            multiplier = self.crit_bonus / 100
            low = max(0, int((base_damage - atk_var) * multiplier))
            high = max(low, int((base_damage + atk_var) * multiplier))
            damage = randint(low, high)
            print("DAMN YOU HIT A CRITICAL")
        else:
            crit = False
            low = max(0, int(base_damage - atk_var))
            high = max(low, int(base_damage + atk_var))
            damage = randint(low, high)

        return damage, crit

    def change_health(self, value):
        """Modify current health, clamped between 0 and effective max health."""
        self._health = min(self.health_max, max(0, self._health + value))

    def reset(self):
        """Restore health and stamina to their effective maximum values."""
        self._health = self.health_max
        self._stamina = self.stamina_max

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
        return self._attack_variance

    @property
    def attack_speed(self):
        return self._attack_speed

    @property
    def defense(self):
        return self._defense

    @property
    def crit(self):
        return self._crit

    @property
    def crit_bonus(self):
        return self._crit_bonus

    @property
    def sprint_multiplier(self):
        return self._sprint_multiplier
