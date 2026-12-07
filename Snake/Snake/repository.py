import random


class Repository:
    def __init__(self):
        self.__cols = self.get_size_and_apples()[0]
        self.__rows = self.get_size_and_apples()[0]
        self.__apples = self.get_size_and_apples()[1]
        self.__board_size = self.get_size_and_apples()[0]
        self.__board = [['' for _ in range(self.__cols)] for _ in range(self.__rows)]

    @staticmethod
    def get_size_and_apples():
        with open('settings.properties', 'r') as file:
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
