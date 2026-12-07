import copy
import random
import texttable as tt


class CoordinatesError(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Service:
    def __init__(self, repository):
        self.repository = repository

    def start_game(self, type_of_game, index):
        if type_of_game == 0:
            self.repository.create_board()
        else:
            self.repository.load_board(index * 7 + 1)

    def save_game(self):
        self.repository.save_game()

    def print_board(self):
        board = self.repository.get_board()
        temp_board = copy.deepcopy(board)

        for i in range(6):
            for j in range(6):
                if temp_board[i][j] == '1':
                    temp_board[i][j] = ''

        table = tt.Texttable()
        for row in temp_board:
            table.add_row(row)

        return table.draw()

    def human_and_ai_moves(self, x, y, char):
        board = self.repository.get_board()
        if x < 0 or x > 5 or y < 0 or y > 5 or board[x][y] != '1':
            raise CoordinatesError('Your coordinates are not good')
        else:
            board[x][y] = str(char)
            self.repository.set_board(board)

            # If game already ended (Order achieved 5 in a row or board is full), AI does not move
            status, _ = self.check_game_status()
            if status != 'playing':
                return

            blocked = self.check_and_block_four(board, char)

            if not blocked and any('1' in row for row in board):
                found = False
                ai_chars = ['O', 'X']
                while not found:
                    ai_x = random.randint(0, 5)
                    ai_y = random.randint(0, 5)
                    ai_char = random.choice(ai_chars)
                    if board[ai_x][ai_y] == '1':
                        board[ai_x][ai_y] = str(ai_char)
                        found = True
                        self.repository.set_board(board)

    def check_and_block_four(self, board, char):
        blocked = False
        first_i = -1
        first_j = -1
        for row in range(6):
            for col in range(3):
                count = 0
                for i in range(4):
                    if 0 <= row < 6 and 0 <= col + i < 6 and board[row][col + i] == char:
                        if count == 0:
                            first_i = row
                            first_j = col - 1
                        count += 1
                    else:
                        break
                if count == 4:
                    if 0 <= row < 6 and 0 <= col + 4 < 6 and board[row][col + 4] == '1':
                        if char == 'X':
                            board[row][col + 4] = 'O'
                        else:
                            board[row][col + 4] = 'X'
                        blocked = True
                    elif 0 <= first_i < 6 and 0 <= first_j < 6 and board[first_i][first_j] == '1':
                        if char == 'X':
                            board[first_i][first_j] = 'O'
                        else:
                            board[first_i][first_j] = 'X'
                        blocked = True
        for col in range(6):
            for row in range(3):
                count = 0
                for i in range(4):
                    if 0 <= row + i < 6 and 0 <= col < 6 and board[row + i][col] == char:
                        if count == 0:
                            first_i = row - 1
                            first_j = col
                        count += 1
                    else:
                        break
                if count == 4:
                    if 0 <= row + 4 < 6 and 0 <= col < 6 and board[row + 4][col] == '1':
                        if char == 'X':
                            board[row + 4][col] = 'O'
                        else:
                            board[row + 4][col] = 'X'
                        blocked = True
                    elif 0 <= first_i < 6 and 0 <= first_j < 6 and board[first_i][first_j] == '1':
                        if char == 'X':
                            board[first_i][first_j] = 'O'
                        else:
                            board[first_i][first_j] = 'X'
                        blocked = True
        for row in range(3):
            for col in range(3):
                count = 0
                for i in range(4):
                    if 0 <= row + i < 6 and 0 <= col + i < 6 and board[row + i][col + i] == char:
                        if count == 0:
                            first_i = row - 1
                            first_j = col - 1
                        count += 1
                    else:
                        break
                if count == 4:
                    if 0 <= row + 4 < 6 and 0 <= col + 4 < 6 and board[row + 4][col + 4] == '1':
                        if char == 'X':
                            board[row + 4][col + 4] = 'O'
                        else:
                            board[row + 4][col + 4] = 'X'
                        blocked = True
                    elif 0 <= first_i < 6 and 0 <= first_j < 6 and board[first_i][first_j] == '1':
                        if char == 'X':
                            board[first_i][first_j] = 'O'
                        else:
                            board[first_i][first_j] = 'X'
                        blocked = True
        for row in range(3, 6):
            for col in range(3):
                count = 0
                for i in range(4):
                    if 0 <= row - i < 6 and 0 <= col + i < 6 and board[row - i][col + i] == char:
                        if count == 0:
                            first_i = row + 1
                            first_j = col - 1
                        count += 1
                    else:
                        break
                if count == 4:
                    if 0 <= row - 4 < 6 and 0 <= col + 4 < 6 and board[row - 4][col + 4] == '1':
                        if char == 'X':
                            board[row - 4][col + 4] = 'O'
                        else:
                            board[row - 4][col + 4] = 'X'
                        blocked = True
                    elif 0 <= first_i < 6 and 0 <= first_j < 6 and board[first_i][first_j] == '1':
                        if char == 'X':
                            board[first_i][first_j] = 'O'
                        else:
                            board[first_i][first_j] = 'X'
                        blocked = True
        if blocked:
            self.repository.set_board(board)
            return True
        return False

    def check_game_status(self):
        """Returns ('order_wins', symbol), ('chaos_wins', None), or ('playing', None)."""
        board = self.repository.get_board()
        for symbol in ('X', 'O'):
            # Horizontal
            for r in range(6):
                for c in range(2):
                    if all(board[r][c + i] == symbol for i in range(5)):
                        return 'order_wins', symbol
            # Vertical
            for c in range(6):
                for r in range(2):
                    if all(board[r + i][c] == symbol for i in range(5)):
                        return 'order_wins', symbol
            # Main diagonal
            for r in range(2):
                for c in range(2):
                    if all(board[r + i][c + i] == symbol for i in range(5)):
                        return 'order_wins', symbol
            # Anti-diagonal
            for r in range(4, 6):
                for c in range(2):
                    if all(board[r - i][c + i] == symbol for i in range(5)):
                        return 'order_wins', symbol
        if not any('1' in row for row in board):
            return 'chaos_wins', None
        return 'playing', None
