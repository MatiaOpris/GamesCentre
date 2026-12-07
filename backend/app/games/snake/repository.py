from pathlib import Path
from typing import Optional

from app.core.config import settings


class Repository:
    def __init__(self, settings_path: Optional[Path] = None):
        self._settings_path = settings_path or (settings.DATA_DIR / "snake" / "settings.properties")
        size_and_apples = self.get_size_and_apples(self._settings_path)
        self.__cols = size_and_apples[0]
        self.__rows = size_and_apples[0]
        self.__apples = size_and_apples[1]
        self.__board_size = size_and_apples[0]
        self.__board = [['' for _ in range(self.__cols)] for _ in range(self.__rows)]

    @staticmethod
    def get_size_and_apples(settings_path: Optional[Path] = None):
        path = settings_path or (settings.DATA_DIR / "snake" / "settings.properties")
        with open(path, 'r') as file:
            n, apples = file.read().split()
        n = int(n)
        apples = int(apples)
        return [n, apples]

    def create_board(self):
        for i in range(self.__rows):
            for j in range(self.__cols):
                self.__board[i][j] = ''

    def get_board(self):
        return self.__board

    def set_board(self, board):
        self.__board = board

    def get_apples(self):
        return self.__apples

    def get_board_size(self):
        return self.__board_size
