class Services:
    def __init__(self, board_repository):
        self.board_repository = board_repository

    def is_game_over(self):
        return self.board_repository.is_game_over()

    def add_move_on_board(self, player, type_finder):
        self.board_repository.add_move_on_board(player, type_finder)

    def computer_move(self, computer_difficulty):
        self.board_repository.computer_move(computer_difficulty)

    def restart_game(self):
        return self.board_repository.restart_game()

    def display_board(self):
        return self.board_repository.display_board()

    def get_board(self):
        return self.board_repository.get_board()
