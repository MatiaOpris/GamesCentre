import copy
import texttable as tt


class BoardException(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Service:
    def __init__(self, repository):
        self.repository = repository
        self.generation_count = 0
        self.load_counter = 0

    def create_board(self):
        self.repository.create_board()
        self.generation_count = 0

    def place_blinker(self, x, y):
        board = self.repository.get_board()

        if board[x][y] == '':
            board[x][y] = 'X'
            self.repository.set_board(board)
        else:
            raise BoardException('Overlap')

    def toggle_cell(self, x, y):
        board = self.repository.get_board()
        board[x][y] = '' if board[x][y] == 'X' else 'X'
        self.repository.set_board(board)

    def display_board(self):
        board = self.repository.get_board()
        table = tt.Texttable()

        for row in board:
            table.add_row(row)

        return table.draw()

    def tick_generations(self, generations):
        """
        :param generations: Default = 1 or what the user wants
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
            # Genuine bug fix: advance board to the newly computed generation
            board = copy.deepcopy(back_up_board)

        self.generation_count += generations
        self.repository.set_board(board)

        table = tt.Texttable()

        for row in board:
            table.add_row(row)

        return table.draw()

    def save_filename(self):
        self.repository.save_filename()

    def load_filename(self, counter):
        self.repository.load_filename(counter)
        self.load_counter += 1

    def load_saved_board(self):
        return self.repository.load_saved_board()
