from pathlib import Path
from typing import Optional
import texttable as tt

from app.core.config import settings


class Repository:
    def __init__(self, data_dir: Optional[Path] = None, rows: int = 28, cols: int = 40):
        self._data_dir = data_dir or (settings.DATA_DIR / "game_of_life")
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self.__rows = rows
        self.__cols = cols
        self.__board = [['' for _ in range(self.__cols)] for _ in range(self.__rows)]

    def create_board(self):
        self.__board = [['' for _ in range(self.__cols)] for _ in range(self.__rows)]

    def get_board(self):
        return self.__board

    def set_board(self, board):
        self.__board = board

    def get_rows(self) -> int:
        return self.__rows

    def get_cols(self) -> int:
        return self.__cols

    def save_filename(self):
        table = tt.Texttable(max_width=0)

        for row in self.__board:
            table.add_row(row)

        saved_path = self._data_dir / 'saved_board.txt'
        with open(saved_path, 'w') as file:
            file.write(table.draw())

    def load_filename(self, counter):
        loaded_path = self._data_dir / 'loaded_boards.txt'
        if counter == 0:
            with open(loaded_path, 'w') as file:
                file.write('')

        table = tt.Texttable(max_width=0)

        for row in self.__board:
            table.add_row(row)

        with open(loaded_path, 'a') as file:
            file.write(table.draw())

    def load_saved_board(self):
        saved_path = self._data_dir / 'saved_board.txt'
        if not saved_path.exists():
            return False
        with open(saved_path, 'r') as file:
            lines = [line.strip() for line in file if line.strip().startswith('|')]
        if not lines:
            return False
        new_board = []
        for line in lines:
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            row = ['X' if cell == 'X' else '' for cell in cells]
            new_board.append(row)
        if new_board:
            self.__rows = len(new_board)
            self.__cols = len(new_board[0])
            self.__board = new_board
            return True
        return False
