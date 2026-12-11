from pathlib import Path

import pygame

SOUNDS_DIR = Path(__file__).resolve().parents[2] / "assets" / "sounds"
SFX_FILES = {
    "click": "click.wav",
    "place": "place.wav",
    "win": "win.wav",
    "lose": "lose.wav",
    "draw": "draw.wav",
}
BGM_FILE = "bgm.wav"


class SoundManager:
    """Quản lý hiệu ứng âm thanh (SFX) và nhạc nền (BGM) cho toàn game."""

    def __init__(self, settings=None):
        settings = settings or {}
        self.sound_on = bool(settings.get("sound_on", True))
        self.sfx_volume = self._clamp_vol(settings.get("sfx_volume", 0.5))
        self.music_on = bool(settings.get("music_on", True))
        self.music_volume = self._clamp_vol(settings.get("music_volume", 0.3))

        self.mixer_ready = False
        self.sounds = {}
        self._bgm_loaded = False
        self._bgm_playing = False

        self._init_mixer()
        self._load_sfx()
        self._load_bgm()
        self._apply_volumes()

    @staticmethod
    def _clamp_vol(value):
        try:
            return max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return 0.5

    def _init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.mixer_ready = True
        except pygame.error:
            self.mixer_ready = False

    def _load_sfx(self):
        if not self.mixer_ready:
            return
        for name, filename in SFX_FILES.items():
            path = SOUNDS_DIR / filename
            if not path.is_file():
                self.sounds[name] = None
                continue
            try:
                self.sounds[name] = pygame.mixer.Sound(str(path))
            except pygame.error:
                self.sounds[name] = None

    def _load_bgm(self):
        if not self.mixer_ready:
            return
        path = SOUNDS_DIR / BGM_FILE
        if not path.is_file():
            return
        try:
            pygame.mixer.music.load(str(path))
            self._bgm_loaded = True
        except pygame.error:
            self._bgm_loaded = False

    def _apply_volumes(self):
        if not self.mixer_ready:
            return
        effective_sfx = self.sfx_volume if self.sound_on else 0.0
        for snd in self.sounds.values():
            if snd is not None:
                snd.set_volume(effective_sfx)

        effective_music = self.music_volume if self.music_on else 0.0
        pygame.mixer.music.set_volume(effective_music)

    def apply_settings(self, settings):
        """Đồng bộ toàn bộ thiết lập âm thanh từ dict settings."""
        self.sound_on = bool(settings.get("sound_on", self.sound_on))
        self.sfx_volume = self._clamp_vol(settings.get("sfx_volume", self.sfx_volume))
        self.music_on = bool(settings.get("music_on", self.music_on))
        self.music_volume = self._clamp_vol(settings.get("music_volume", self.music_volume))
        self._apply_volumes()
        if self.music_on:
            self.start_bgm()
        else:
            self.stop_bgm()

    def get_sound(self, name):
        """Trả về đối tượng pygame.mixer.Sound (dùng cho Button/Dialog)."""
        return self.sounds.get(name)

    def play(self, name):
        """Phát hiệu ứng âm thanh theo tên nếu đang bật Sound."""
        if not self.mixer_ready or not self.sound_on:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def start_bgm(self):
        """Bắt đầu hoặc tiếp tục phát nhạc nền lặp vô hạn."""
        if not self.mixer_ready or not self._bgm_loaded or not self.music_on:
            return
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)
        self._bgm_playing = True

    def stop_bgm(self):
        """Dừng nhạc nền."""
        if not self.mixer_ready:
            return
        if self._bgm_loaded and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        self._bgm_playing = False

    def set_sound_enabled(self, enabled):
        self.sound_on = bool(enabled)
        self._apply_volumes()

    def set_sfx_volume(self, volume):
        self.sfx_volume = self._clamp_vol(volume)
        self._apply_volumes()

    def set_music_enabled(self, enabled):
        self.music_on = bool(enabled)
        self._apply_volumes()
        if self.music_on:
            self.start_bgm()
        else:
            self.stop_bgm()

    def set_music_volume(self, volume):
        self.music_volume = self._clamp_vol(volume)
        self._apply_volumes()
