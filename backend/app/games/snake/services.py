import random
import texttable as tt


class Service:
    def __init__(self, repository):
        self.repository = repository
        self.__snake_size = 1
        self.__head_x = 0
        self.__head_y = 0
        self.__last_x = 0
        self.__last_y = 0
        self.__current_direction = 0
        self.__game_status = 1
        self.__count = 0

    def create_board(self):
        self.repository.create_board()

    def place_apples(self):
        apples = self.repository.get_apples()
        board = self.repository.get_board()
        board_size = self.repository.get_board_size()

        while apples > 0:
            x = random.randint(0, board_size - 1)
            y = random.randint(0, board_size - 1)

            if board[x][y] == '' and not (x == board_size // 2 and y == board_size // 2):
                board[x][y] = 'a'
                apples -= 1

        self.repository.set_board(board)

    def place_snake(self):
        board = self.repository.get_board()
        board_size = self.repository.get_board_size()

        x = board_size // 2
        y = board_size // 2
        board[x][y] = '*'
        self.__head_x = x
        self.__head_y = y
        self.__last_x = x
        self.__last_y = y
        self.__snake_size = 1
        self.__current_direction = 0
        self.__game_status = 1
        self.__count = 0

        self.repository.set_board(board)

    def display_board(self):
        board = self.repository.get_board()
        table = tt.Texttable()

        for row in board:
            table.add_row(row)

        return table.draw()

    def move_distance(self, distance):
        if self.__game_status == 0:
            return
        board = self.repository.get_board()
        board_size = self.repository.get_board_size()

        for i in range(distance):
            taken = 0
            directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]

            dx, dy = directions[self.__current_direction]
            next_x = self.__head_x + dx
            next_y = self.__head_y + dy

            # Genuine bug fix: check board bounds before indexing board[next_x][next_y]
            if not (0 <= next_x < board_size and 0 <= next_y < board_size):
                self.__game_status = 0
                break

            if board[next_x][next_y] == '+':
                self.__game_status = 0
                break

            elif board[next_x][next_y] == 'a':
                board[self.__head_x][self.__head_y] = '+'
                board[next_x][next_y] = '*'

                if self.__count == 0:
                    self.__last_x = self.__head_x
                    self.__last_y = self.__head_y

                self.__head_x = next_x
                self.__head_y = next_y
                taken = 1
                self.__snake_size += 1

            elif board[next_x][next_y] == '':
                board[next_x][next_y] = '*'
                if self.__snake_size > 1:
                    board[self.__head_x][self.__head_y] = '+'
                self.__head_x = next_x
                self.__head_y = next_y

                board[self.__last_x][self.__last_y] = ''
                self.__last_x, self.__last_y = self.get_last_position(board, self.__head_x, self.__head_y)

            if taken == 1:
                self.__count += 1
                if any('' in row for row in board):
                    while True:
                        x = random.randint(0, board_size - 1)
                        y = random.randint(0, board_size - 1)

                        if board[x][y] == '':
                            board[x][y] = 'a'
                            break

        self.repository.set_board(board)

    def get_last_position(self, board, head_x, head_y):
        board_size = self.repository.get_board_size()
        directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        last_head_x = -1
        last_head_y = -1

        if self.__snake_size == 1:
            return head_x, head_y
        while True:
            verify = False
            for d in range(len(directions)):
                dx, dy = directions[d]
                if 0 <= head_x + dx <= board_size - 1 and 0 <= head_y + dy <= board_size - 1:
                    if board[head_x + dx][head_y + dy] == '+' and (last_head_x != head_x + dx or last_head_y != head_y + dy):
                        last_head_x = head_x
                        last_head_y = head_y
                        head_x, head_y = head_x + dx, head_y + dy
                        verify = True
                        break
            if not verify:
                return head_x, head_y

    def change_direction(self, direction):
        if direction == 'up':
            if self.__current_direction == 2:
                return 0
            self.__current_direction = 0
        elif direction == 'right':
            if self.__current_direction == 3:
                return 0
            self.__current_direction = 1
        elif direction == 'down':
            if self.__current_direction == 0:
                return 0
            self.__current_direction = 2
        elif direction == 'left':
            if self.__current_direction == 1:
                return 0
            self.__current_direction = 3

    def check_game_status(self):
        return self.__game_status

    def get_state_snapshot(self):
        direction_names = ['up', 'right', 'down', 'left']
        return {
            "board": [list(row) for row in self.repository.get_board()],
            "board_size": self.repository.get_board_size(),
            "score": self.__count,
            "snake_size": self.__snake_size,
            "direction": direction_names[self.__current_direction],
            "game_status": self.__game_status,
            "game_over": self.__game_status == 0,
        }
