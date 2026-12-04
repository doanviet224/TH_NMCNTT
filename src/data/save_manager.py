import json
from pathlib import Path
SAVE_GAME_PATH = Path(__file__).resolve().parents[2] / "saves" / "savegame.json"
REQUIRED_KEYS = {"config", "board", "current_turn", "turn_count"}
class SaveManager:
    def __init__(self):     
        pass
    def save_game(self, data):
        payload = dict(data)
        new_board = []
        
        for keys, val in payload["board"].items():
            tmp = [keys[0], keys[1], val]
            new_board.append(tmp)
            
        payload["board"] = new_board
        
        SAVE_GAME_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        with open(SAVE_GAME_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            
    def load_game(self):
        is_load = True
        if not SAVE_GAME_PATH.is_file(): 
            return None
        try:
            with open(SAVE_GAME_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict): # check if data type == dict ?
                return None
            else :
                for keys in REQUIRED_KEYS:
                    if data.get(keys) == None:
                        is_load = False
            if not is_load:
                return None
            new_board = {}
            if not isinstance(data["config"], dict) or not isinstance(data["board"], list): 
                return None
            if isinstance(data["config"], dict) : 
                for i in data.get("board"):
                    if isinstance(i, list) and len(i) == 3:
                        new_board[(int(i[0]),int(i[1]))] = int(i[2])
                    else: 
                        return None
                data["board"] = new_board
            return data  
            
        except json.JSONDecodeError as err:
            print("File bi rong hoac sua sai cu phap JSON ", err)
        except OSError as err:
            print("Loi he thong file khong doc duoc ", err)
        except (ValueError, TypeError) as err:
            print(err)
            

    def has_save(self):
        return self.load_game() is not None

    def delete_save(self):
        try:
            SAVE_GAME_PATH.unlink(missing_ok=True)
        except OSError as err:
            print("khong the xoa file save:", err)
            
if __name__ == "__main__":
    sm = SaveManager()

    # 1. Chưa có file save
    sm.delete_save()
    assert sm.has_save() is False
    assert sm.load_game() is None
    sm.delete_save()  # Gọi xóa khi chưa có file vẫn phải an toàn

    # 2. Lưu & Đọc dữ liệu chuẩn (có tiếng Việt + dict (row, col))
    sample = {
        "config": {
            "opponent": "PVP",
            "name1": "Minh Anh",
            "name2": "Bảo",
            "mode": "classic",
            "size": 15,
            "win": 5,
            "first": "black",
            "infinite": False,
            "block_ends": False,
        },
        "board": {(7, 7): 1, (7, 8): 2, (6, 7): 1},
        "current_turn": 2,
        "turn_count": 3,
    }
    sm.save_game(sample)
    assert isinstance(sample["board"], dict)  # Đảm bảo dict gốc không bị đổi thành list
    assert sm.has_save() is True

    loaded = sm.load_game()
    assert loaded == sample
    assert isinstance(loaded["board"], dict)

    # 3. File rỗng
    SAVE_GAME_PATH.write_text("", encoding="utf-8")
    assert sm.load_game() is None
    assert sm.has_save() is False

    # 4. File JSON sai cú pháp
    SAVE_GAME_PATH.write_text("{json bi hong", encoding="utf-8")
    assert sm.load_game() is None

    # 5. JSON hợp lệ nhưng thiếu key bắt buộc
    SAVE_GAME_PATH.write_text('{"config": {}}', encoding="utf-8")
    assert sm.load_game() is None

    # 6. Sai kiểu config hoặc sai cấu trúc board
    SAVE_GAME_PATH.write_text(
        '{"config": 123, "board": [[1, 1, 1]], "current_turn": 1, "turn_count": 1}',
        encoding="utf-8",
    )
    assert sm.load_game() is None

    SAVE_GAME_PATH.write_text(
        '{"config": {}, "board": [[3, 4]], "current_turn": 1, "turn_count": 1}',
        encoding="utf-8",
    )
    assert sm.load_game() is None

    SAVE_GAME_PATH.write_text(
        '{"config": {}, "board": [["a", 4, 1]], "current_turn": 1, "turn_count": 1}',
        encoding="utf-8",
    )
    assert sm.load_game() is None

    # 7. Xóa save
    sm.delete_save()
    assert sm.has_save() is False
    assert not SAVE_GAME_PATH.exists()

    print("All SaveManager tests passed!")