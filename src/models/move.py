def make_cell(row, col, symbol):
    """Một ô có quân trên board."""
    return {"row": row, "col": col, "symbol": symbol}


def make_move(number, row, col, symbol):
    """Một nước đi trong lịch sử (number là thứ tự nước đi, bắt đầu từ 1)."""
    return {"number": number, "row": row, "col": col, "symbol": symbol}


def find_cell(board, row, col):
    """Trả về dict của ô (row, col) nếu đã có quân, ngược lại None."""
    for cell in board:
        if cell["row"] == row and cell["col"] == col:
            return cell
    return None
