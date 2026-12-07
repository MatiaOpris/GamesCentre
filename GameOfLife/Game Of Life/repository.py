import texttable as tt


class Repository:
    def __init__(self):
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

        with open('saved_board.txt', 'w') as file:
            file.write(table.draw())

    def load_filename(self, counter):
        if counter == 0:
            with open('loaded_boards.txt', 'w') as file:
                file.write('')

        table = tt.Texttable()

        for row in self.__board:
            table.add_row(row)

        with open('loaded_boards.txt', 'a') as file:
            file.write(table.draw())
