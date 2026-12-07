from pathlib import Path
from typing import Optional
import texttable as tt

from app.core.config import settings


class Repository:
    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or (settings.DATA_DIR / "game_of_life")
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self.__rows = 8
        self.__cols = 8
        self.__board = [['' for _ in range(self.__cols)] for _ in range(self.__rows)]

    def create_board(self):
        for i in range(self.__rows):
            for j in range(self.__cols):
                self.__board[i][j] = ''

    def get_board(self):
        return self.__board

    def set_board(self, board):
        self.__board = board

    def save_filename(self):
        table = tt.Texttable()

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

        table = tt.Texttable()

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
        if len(lines) != 8:
            return False
        new_board = []
        for line in lines:
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            row = ['X' if cell == 'X' else '' for cell in cells[:8]]
            if len(row) == 8:
                new_board.append(row)
        if len(new_board) == 8:
            self.__board = new_board
            return True
        return False
