import copy
import unittest

from repository import Repository

import texttable as tt


class BoardException(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class TestTick(unittest.TestCase):
    def setUp(self):
        self.repository = Repository()
        self.service = Service(self.repository)

    def test_tick(self):
        generations = 3
        self.assertTrue(self.service.tick_generations(generations))

class Service:
    def __init__(self, repository):
        self.repository = repository

    def create_board(self):
        self.repository.create_board()

    def place_blinker(self, x, y):
        board = self.repository.get_board()

        if board[x][y] == '':
            board[x][y] = 'X'
            self.repository.set_board(board)
        else:
            raise BoardException('Overlap')

    def display_board(self):
        board = self.repository.get_board()
        table = tt.Texttable()

        for row in board:
            table.add_row(row)

        return table.draw()

    def tick_generations(self, generations):
        """
        :param generations: Default = 1 or what the user wants
        :return: I don't return anything
        I have a for in which I calculate how many generations the user wants, but for each generation, I check for every alive and dead current cell
        To see if they respect the needed requirements
        I have cases for all position that a cell can take in order to not calculate indexes out of bounds:
        for top-left, top-right, top-middle, right, left, bottom-left, bottom-right, bottom-middle and middle
        """

        board = self.repository.get_board()

        back_up_board = copy.deepcopy(board)

        for generation in range(generations):
            for i in range(8):
                for j in range(8):
                    alive_cells = 0
                    for x in range(max(0, i - 1), min(8, i + 2)):
                        for y in range(max(0, j - 1), min(8, j + 2)):
                            if (x, y) != (i, j) and board[x][y] == 'X':
                                alive_cells += 1

                    if board[i][j] == 'X':
                        if alive_cells == 2 or alive_cells == 3:
                            back_up_board[i][j] = 'X'
                        elif alive_cells < 2:
                            back_up_board[i][j] = ''
                        elif alive_cells > 3:
                            back_up_board[i][j] = ''
                    elif board[i][j] == '':
                        if alive_cells == 3:
                            back_up_board[i][j] = 'X'


        board = back_up_board
        self.repository.set_board(board)

        table = tt.Texttable()

        for row in board:
            table.add_row(row)

        return table.draw()

    def save_filename(self):
        self.repository.save_filename()

    def load_filename(self, counter):
        self.repository.load_filename(counter)


if __name__ == '__main__':
    test_tick = TestTick()
    test_tick.test_tick()