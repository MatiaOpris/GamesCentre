class UserInterface:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def get_user_choice():
        while True:
            try:
                user_choice = input('choice -> ')

                if user_choice == 'load':
                    return user_choice
                elif user_choice == 'start':
                    return user_choice
                else:
                    raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    @staticmethod
    def get_user_move():
        while True:
            try:
                user_move = input('move -> ').split(',')

                if user_move[0] == 'save':
                    return [user_move[0]]
                elif user_move[2] == 'X' or user_move[2] == 'O':
                    return [int(user_move[0]), int(user_move[1]), user_move[2]]
                else:
                    raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    def run_program(self):
        started = False
        while True:
            if not started:
                user_choice = self.get_user_choice()
                if user_choice == 'start':
                    try:
                        started = True
                        self.service.start_game(0, 0)
                        print(self.service.print_board())
                    except Exception as e:
                        print(e)
                elif user_choice == 'load':
                    try:
                        index = int(input('board_index -> '))
                        self.service.start_game(1, index)
                        started = True
                        print(self.service.print_board())
                    except Exception as e:
                        print(e)
                else:
                    print('You cant do this command')
            else:
                user_move = self.get_user_move()
                if user_move[0] == 'save':
                    try:
                        self.service.save_game()
                    except Exception as e:
                        print(e)
                else:
                    try:
                        x = user_move[0]
                        y = user_move[1]
                        char = user_move[2]
                        self.service.human_and_ai_moves(x, y, char)
                        print(self.service.print_board())
                    except Exception as e:
                        print(e)