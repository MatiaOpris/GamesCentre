class UserInterface:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def get_user_choice():
        while True:
            try:
                user_choice = input("choice -> ")
                if len(user_choice) >= 6:
                    command, distance = user_choice.split()
                    if command == 'move' and int(distance):
                        distance = int(distance)
                        return [command, distance]
                    else:
                        raise ValueError('Invalid input')
                elif len(user_choice) < 6:
                    command = user_choice
                    if command == 'up' or command == 'right' or command == 'down' or command == 'left':
                        return [command]
                    elif command == 'move':
                        return [command, 1]
                    else:
                        raise ValueError('Invalid input')
                break
            except Exception as e:
                print(e)

    def run_program(self):
        self.service.create_board()
        self.service.place_apples()
        self.service.place_snake()
        print(self.service.display_board())
        while True:
            user_choice = self.get_user_choice()
            if user_choice[0] == 'move':
                distance = user_choice[1]
                self.service.move_distance(distance)
                if self.service.check_game_status() == 0:
                    print('Game over')
                    break
                print(self.service.display_board())

            elif user_choice[0] == 'up' or user_choice[0] == 'right' or user_choice[0] == 'down' or user_choice[0] == 'left':
                direction = user_choice[0]
                if self.service.change_direction(direction) == 0:
                    print('You cant turn 180')
                else:
                    self.service.change_direction(direction)
                    print('Direction set')