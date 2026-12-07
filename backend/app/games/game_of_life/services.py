import copy
import texttable as tt


class BoardException(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


# Hardcoded classic Conway's Game of Life Lexicon shapes ('.' = dead, 'O' = alive)
PRESET_SHAPES: dict[str, dict] = {
    "101": {
        "label": "101 (Oscillator)",
        "description": "Period-5 oscillator from the Life Lexicon.",
        "pattern": [
            "....OO......OO....",
            "...O.O......O.O...",
            "...O..........O...",
            "OO.O..........O.OO",
            "OO.O.O..OO..O.O.OO",
            "...O.O.O..O.O.O...",
            "...O.O.O..O.O.O...",
            "OO.O.O..OO..O.O.OO",
            "OO.O..........O.OO",
            "...O..........O...",
            "...O.O......O.O...",
            "....OO......OO....",
        ],
    },
    "glider": {
        "label": "Glider",
        "description": "Classic spaceship that travels diagonally across the grid.",
        "pattern": [
            ".O.",
            "..O",
            "OOO",
        ],
    },
    "blinker": {
        "label": "Blinker",
        "description": "Simplest period-2 oscillator.",
        "pattern": [
            "OOO",
        ],
    },
    "pulsar": {
        "label": "Pulsar",
        "description": "Symmetric period-3 oscillator.",
        "pattern": [
            "..OOO...OOO..",
            ".............",
            "O....O.O....O",
            "O....O.O....O",
            "O....O.O....O",
            "..OOO...OOO..",
            ".............",
            "..OOO...OOO..",
            "O....O.O....O",
            "O....O.O....O",
            "O....O.O....O",
            ".............",
            "..OOO...OOO..",
        ],
    },
    "pentadecathlon": {
        "label": "Pentadecathlon",
        "description": "Period-15 oscillator.",
        "pattern": [
            "..O....O..",
            "OO.OOOO.OO",
            "..O....O..",
        ],
    },
    "gosper_glider_gun": {
        "label": "Gosper Glider Gun",
        "description": "Emits a new glider every 30 generations.",
        "pattern": [
            "........................O...........",
            "......................O.O...........",
            "............OO......OO............OO",
            "...........O...O....OO............OO",
            "OO........O.....O...OO..............",
            "OO........O...O.OO....O.O...........",
            "..........O.....O.......O...........",
            "...........O...O....................",
            "............OO......................",
        ],
    },
}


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

    def load_preset(self, preset_name: str):
        if preset_name not in PRESET_SHAPES:
            raise BoardException(f"Unknown preset '{preset_name}'")
        self.create_board()
        board = self.repository.get_board()
        rows = len(board)
        cols = len(board[0])
        pattern = PRESET_SHAPES[preset_name]["pattern"]
        p_rows = len(pattern)
        p_cols = len(pattern[0])
        start_r = max(0, (rows - p_rows) // 2)
        start_c = max(0, (cols - p_cols) // 2)
        for r_idx, line in enumerate(pattern):
            for c_idx, ch in enumerate(line):
                if ch == 'O' and start_r + r_idx < rows and start_c + c_idx < cols:
                    board[start_r + r_idx][start_c + c_idx] = 'X'
        self.repository.set_board(board)

    def display_board(self):
        board = self.repository.get_board()
        table = tt.Texttable(max_width=0)

        for row in board:
            table.add_row(row)

        return table.draw()

    def tick_generations(self, generations):
        """
        Compute `generations` steps of Conway's Game of Life simultaneously
        on a backup board using the 8-neighbor Moore neighborhood.
        """
        board = self.repository.get_board()
        rows = len(board)
        cols = len(board[0])
        back_up_board = copy.deepcopy(board)

        for generation in range(generations):
            for i in range(rows):
                for j in range(cols):
                    alive_cells = 0
                    for x in range(max(0, i - 1), min(rows, i + 2)):
                        for y in range(max(0, j - 1), min(cols, j + 2)):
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
            board = copy.deepcopy(back_up_board)

        self.generation_count += generations
        self.repository.set_board(board)

        table = tt.Texttable(max_width=0)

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
