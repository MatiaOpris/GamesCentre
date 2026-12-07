import copy
import os
from pathlib import Path
from typing import Optional

from app.core.config import settings


class BoardError(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Repository:
    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or (settings.DATA_DIR / "order_and_chaos")
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._boards_path = self._data_dir / "boards.txt"
        self.__rows = 6
        self.__cols = 6
        self.__board = [['1' for _ in range(self.__cols)] for _ in range(self.__rows)]

    def create_board(self):
        for i in range(self.__rows):
            for j in range(self.__cols):
                self.__board[i][j] = '1'

    def count_saved_boards(self) -> int:
        if not self._boards_path.exists() or os.path.getsize(self._boards_path) == 0:
            return 0
        with open(self._boards_path, 'r') as file:
            lines = [line.strip() for line in file if line.strip()]
        return len(lines) // 6

    def load_board(self, index):
        if not self._boards_path.exists() or os.path.getsize(self._boards_path) == 0:
            raise BoardError('There are no games in the current file')

        total_saved = self.count_saved_boards()
        board_num = (index - 1) // 7
        if board_num < 0 or board_num >= total_saved:
            raise BoardError('Board index out of range')

        self.__board = [['1' for _ in range(self.__cols)] for _ in range(self.__rows)]
        with open(self._boards_path, 'r') as file:
            row_index = 0
            line_index = 1
            temporary_i = copy.deepcopy(index) + 6
            for line in file:
                if line_index == index and line_index < temporary_i:
                    if row_index < self.__rows:
                        row = line.strip().split(',')
                        for i in range(len(row)):
                            self.__board[row_index][i] = row[i]
                        row_index += 1
                    index += 1
                line_index += 1

    def save_game(self):
        with open(self._boards_path, 'a') as file:
            for row in self.__board:
                file.write(','.join(row) + '\n')
            file.write('\n')

    def get_board(self):
        return self.__board

    def set_board(self, board):
        self.__board = board
