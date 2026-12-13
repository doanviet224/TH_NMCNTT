import json
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[2] / "saves" / "settings.json"
VALID_TURN_TIMES = (30, 60, 90, 120, None)
DEFAULT_SETTINGS = {
    "sound_on": True,
    "sfx_volume": 0.5,
    "music_on": True,
    "music_volume": 0.3,
    "turn_time": 30,
}


class SettingsManager:
    """Đọc và lưu cài đặt vào saves/settings.json an toàn."""

    def __init__(self, path=SETTINGS_PATH):
        self.path = Path(path)

    @staticmethod
    def _normalize_turn_time(raw):
        if "turn_time" not in raw:
            return DEFAULT_SETTINGS["turn_time"]
        val = raw["turn_time"]
        if val is None:
            return None
        if isinstance(val, str):
            cleaned = val.strip().lower()
            if cleaned == "none":
                return None
            val = cleaned.rstrip("s")
        if isinstance(val, bool):
            return DEFAULT_SETTINGS["turn_time"]
        try:
            num = int(float(val))
            return num if num in (30, 60, 90, 120) else DEFAULT_SETTINGS["turn_time"]
        except (TypeError, ValueError):
            return DEFAULT_SETTINGS["turn_time"]

    @staticmethod
    def _normalize(raw):
        if not isinstance(raw, dict):
            return dict(DEFAULT_SETTINGS)

        def clamp_vol(val, fallback):
            try:
                v = float(val)
                return round(max(0.0, min(1.0, v)), 2)
            except (TypeError, ValueError):
                return fallback

        return {
            "sound_on": bool(raw.get("sound_on", DEFAULT_SETTINGS["sound_on"])),
            "sfx_volume": clamp_vol(raw.get("sfx_volume"), DEFAULT_SETTINGS["sfx_volume"]),
            "music_on": bool(raw.get("music_on", DEFAULT_SETTINGS["music_on"])),
            "music_volume": clamp_vol(raw.get("music_volume"), DEFAULT_SETTINGS["music_volume"]),
            "turn_time": SettingsManager._normalize_turn_time(raw),
        }

    def load_settings(self):
        """Đọc settings.json; nếu thiếu file, rỗng hoặc lỗi JSON thì trả mặc định và tạo lại."""
        if not self.path.is_file():
            defaults = dict(DEFAULT_SETTINGS)
            self.save_settings(defaults)
            return defaults

        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return self._normalize(data)
        except (json.JSONDecodeError, OSError, ValueError, TypeError):
            defaults = dict(DEFAULT_SETTINGS)
            self.save_settings(defaults)
            return defaults

    def save_settings(self, settings):
        """Ghi settings đã chuẩn hóa xuống saves/settings.json."""
        payload = self._normalize(settings)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except OSError as err:
            print("Khong the luu settings.json:", err)
        return payload
