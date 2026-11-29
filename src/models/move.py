from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Move:
    """Một nước đi đã được thực hiện (không sửa được sau khi tạo)."""
    row: int
    col: int
    symbol: int     # quân đã đặt: X hoặc O
    number: int     # thứ tự nước đi trong ván, bắt đầu từ 1

    def to_dict(self):
        """{"row": 7, "col": 7, "symbol": 1, "number": 1}, dùng khi lưu ván ra file/JSON."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
