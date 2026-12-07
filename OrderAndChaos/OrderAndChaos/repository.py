import copy
import os


class BoardError(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Repository:
    def __init__(self):
        self.__rows = 6
        self.__cols = 6
        self.__board = [['1' for _ in range(self.__cols)] for _ in range(self.__rows)]

    def create_board(self):
        for i in range(self.__rows):
            for j in range(self.__cols):
                self.__board[i][j] = '1'

    def load_board(self, index):
        if os.path.getsize('boards.txt') == 0:
            raise BoardError('There are no games in the current file')

        self.__board = [['1' for _ in range(self.__cols)] for _ in range(self.__rows)]
        with open('boards.txt', 'r') as file:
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
        with open('boards.txt', 'a') as file:
            for row in self.__board:
                file.write(','.join(row) + '\n')
            file.write('\n')

    def get_board(self):
        return self.__board

    def set_board(self, board):
        self.__board = board
