"""Audio mixer wrapper and sound-effect registry."""

import pygame

from src.core.config import sound_asset

# Map effect names to [file_path, volume_modifier].
# Positive modifiers multiply fx_volume; non-positive modifiers offset it.
SFX_REGISTRY = {
    "launch1": (sound_asset("random5.wav"), 0),
    "hit1": (sound_asset("random3.wav"), 0),
    "hit2": (sound_asset("random2.wav"), 0.2),
    "pHit": (sound_asset("Hit_02.mp3"), 0.2),
    "menu1": (sound_asset("switch10.wav"), 0),
    "menu2": (sound_asset("mouseclick1.wav"), 0),
    "menu3": (sound_asset("misc_menu_3.wav"), 0.1),
    "yay": (sound_asset("yay.wav"), 0.6),
    "swing": (sound_asset("swing.wav"), 0),
    "bat_squeak": (sound_asset("bat_squeak.ogg"), 0.2),
}


def _init_mixer():
    """Attempt to initialize the pygame audio mixer."""
    try:
        pygame.mixer.pre_init(44100, -16, 2, 2048)
        pygame.mixer.init()
        return True
    except pygame.error:
        return False


def get_driver():
    """Return a working GameMixer instance, or DummyDriver if audio is unavailable."""
    if _init_mixer():
        return GameMixer()
    return DummyDriver()


class DummyDriver:
    """No-op audio driver used when no audio device is available."""

    def __init__(self):
        self.fx_volume = 1.0
        self.music_volume = 1.0

    def set_music_volume(self, volume):
        """No-op music volume setter."""

    def set_fx_volume(self, volume):
        """No-op sound effect volume setter."""

    def play_fx_file(self, sound_file, *args):
        """No-op sound file player."""

    def play_fx(self, key):
        """No-op registered sound effect player."""

    def play_music(self, sound_file):
        """No-op music player."""

    def stop(self):
        """No-op stop method."""


class GameMixer:
    """Manages background music and sound effect playback."""

    def __init__(self):
        self.fx = SFX_REGISTRY
        self.fx_volume = 1.0
        self.music_volume = 0.0
        self.music_channel = pygame.mixer.Channel(0)

    def set_music_volume(self, volume):
        """Set background music volume between 0 and 1."""
        if not isinstance(volume, str):
            self.music_volume = volume
        self.music_channel.set_volume(self.music_volume)

    def set_fx_volume(self, volume):
        """Set sound effect volume between 0 and 1."""
        if not isinstance(volume, str):
            self.fx_volume = volume

    def play_fx_file(self, sound_file, *args):
        """Play a sound effect directly from a file path."""
        sound = pygame.mixer.Sound(sound_file)
        if args:
            sound.set_volume(args[0] / 100)
        sound.play()

    def play_fx(self, key):
        """Play a registered sound effect by key."""
        if self.fx_volume == 0:
            return

        entry = self.fx.get(key)
        if entry is None:
            print(f"Sound '{key}' is not registered. Maybe you meant play_fx_file(file)?")
            return

        path, modifier = entry
        sound = pygame.mixer.Sound(path)
        if modifier > 0:
            volume = min(self.fx_volume * modifier, 1.0)
        else:
            volume = max(self.fx_volume + modifier, 0.0)
        sound.set_volume(volume)
        sound.play()

    def play_music(self, sound_file):
        """Loop a music track on the dedicated music channel."""
        sound = pygame.mixer.Sound(sound_file)
        self.music_channel.play(sound, -1)

    def stop(self):
        """Stop all currently playing audio."""
        pygame.mixer.stop()
