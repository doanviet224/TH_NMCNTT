import json
from datetime import datetime
from pathlib import Path

HISTORY_PATH = Path(__file__).resolve().parents[2] / "saves" / "history.json"
STATS_PATH = Path(__file__).resolve().parents[2] / "saves" / "statistics.json"


class HistoryManager:
    """Ghi nhận lịch sử thắng/thua/hòa vào saves/history.json và thống kê vào saves/statistics.json."""

    def __init__(self, history_path=HISTORY_PATH, stats_path=STATS_PATH):
        self.history_path = Path(history_path)
        self.stats_path = Path(stats_path)

    def load_history(self):
        if not self.history_path.is_file():
            return []
        try:
            with open(self.history_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError, ValueError, TypeError):
            return []

    def load_statistics(self):
        if not self.stats_path.is_file():
            return {}
        try:
            with open(self.stats_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError, ValueError, TypeError):
            return {}

    def _save_json(self, path, data):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except OSError as err:
            print(f"Khong the ghi {path.name}:", err)

    @staticmethod
    def _ensure_player(stats, name):
        if name not in stats or not isinstance(stats[name], dict):
            stats[name] = {"wins": 0, "losses": 0, "draws": 0}

    def record_match(self, config, win_status, turns):
        """Ghi lại kết quả một ván đấu đã kết thúc (win_status: 1, 2 hoặc 'draw')."""
        if win_status not in (1, 2, "draw"):
            return None

        config = config or {}
        name1 = config.get("name1", "Player 1")
        name2 = config.get("name2", "Player 2")

        if win_status == "draw":
            winner_name = "draw"
            result_label = "draw"
        elif win_status == 1:
            winner_name = name1
            result_label = "player1_win"
        else:
            winner_name = name2
            result_label = "player2_win"

        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "opponent": config.get("opponent", "PVP"),
            "mode": config.get("mode", "classic"),
            "player1": name1,
            "player2": name2,
            "winner": winner_name,
            "result": result_label,
            "turns": int(turns),
        }

        history = self.load_history()
        history.append(record)
        self._save_json(self.history_path, history)

        stats = self.load_statistics()
        self._ensure_player(stats, name1)
        self._ensure_player(stats, name2)

        if win_status == "draw":
            stats[name1]["draws"] += 1
            stats[name2]["draws"] += 1
        elif win_status == 1:
            stats[name1]["wins"] += 1
            stats[name2]["losses"] += 1
        else:
            stats[name2]["wins"] += 1
            stats[name1]["losses"] += 1

        self._save_json(self.stats_path, stats)
        return record
