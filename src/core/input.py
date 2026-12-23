"""Keyboard and joystick input helpers."""

import pygame

from src.core import config

joysticks = []
joystick_connected = False
joystick_enabled = False


def init_joysticks():
    """Initialize pygame joysticks and update connection flags."""
    global joysticks, joystick_connected, joystick_enabled
    if not pygame.joystick.get_init():
        pygame.joystick.init()
    joysticks = [pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]
    joystick_connected = len(joysticks) > 0
    joystick_enabled = joystick_connected and not config.joystick_disabled


def refresh_joysticks():
    """Recompute joystick_enabled from connection state and config."""
    global joystick_enabled
    joystick_enabled = joystick_connected and not config.joystick_disabled


def get_primary_joystick():
    """Return the first connected joystick, or None if unavailable."""
    return joysticks[0] if joysticks else None


def check_key(action_or_keys):
    """Return True if the action name, key sequence, or key code is pressed."""
    pressed = pygame.key.get_pressed()

    if isinstance(action_or_keys, str):
        mapping = config.KEY_SET[action_or_keys]
    else:
        mapping = action_or_keys

    if isinstance(mapping, (list, tuple, set)):
        return any(pressed[k] for k in mapping)
    return bool(pressed[mapping])
