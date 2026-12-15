import os
import pygame


class CyberSounds:
    def __init__(self, enabled=True, volume=0.7):
        self.enabled = enabled
        self.volume = max(0.0, min(1.0, volume))

        self.sound_folder = os.path.join(
            os.path.dirname(__file__), "sounds"
        )

        self.sounds = {}
        self.music_playing = False
        self.static_playing = False

        self.load_sounds()

    def load_sounds(self):
        """Load available sound effects."""
        sound_names = [
            "button",
            "hover",
            "infection",
            "repair",
            "upgrade",
            "wave",
            "database_static"
        ]

        for name in sound_names:
            path = os.path.join(self.sound_folder, name + ".wav")

            if os.path.exists(path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(path)
                except pygame.error as error:
                    print(f"Could not load {name}: {error}")

    def set_enabled(self, enabled):
        self.enabled = enabled

        if not enabled:
            self.stop_all()

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))

        for sound in self.sounds.values():
            sound.set_volume(self.volume)

        if self.music_playing:
            pygame.mixer.music.set_volume(self.volume)

    def play(self, name):
        """Play a named sound effect."""
        if not self.enabled:
            return

        sound = self.sounds.get(name)

        if sound:
            sound.set_volume(self.volume)
            sound.play()

    def play_music(self, filename="game_music.wav", loops=-1):
        """Play background music."""
        if not self.enabled:
            return

        path = os.path.join(self.sound_folder, filename)

        if not os.path.exists(path):
            print(f"Music file not found: {path}")
            return

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play(loops)
            self.music_playing = True
        except pygame.error as error:
            print(f"Could not play music: {error}")

    def start_music(self):
        """Start the game's background music."""
        self.play_music("game_music.wav", loops=-1)

    def stop_music(self):
        pygame.mixer.music.stop()
        self.music_playing = False

    def play_database_static(self):
        """Play database static repeatedly."""
        if not self.enabled or self.static_playing:
            return

        sound = self.sounds.get("database_static")

        if sound:
            sound.set_volume(self.volume)
            sound.play(loops=-1)
            self.static_playing = True

    def stop_database_static(self):
        sound = self.sounds.get("database_static")

        if sound:
            sound.stop()

        self.static_playing = False

    def set_database_static(self, infection_level):
        """Enable or disable static based on database infection."""
        if not self.enabled:
            self.stop_database_static()
            return

        if infection_level > 0:
            self.play_database_static()
        else:
            self.stop_database_static()

    def stop_all(self):
        self.stop_music()
        self.stop_database_static()

        for sound in self.sounds.values():
            sound.stop()
    def set_database_static(self, infection_level):
        """Control static based on database infection."""
        if not self.enabled:
            self.stop_database_static()
            return

        if infection_level > 0:
            self.play_database_static()
        else:
            self.stop_database_static()
