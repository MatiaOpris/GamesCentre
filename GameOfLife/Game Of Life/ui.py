class UserInterface:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def get_user_choice():
        while True:
            try:
                user_choice = input("choice -> ")
                if len(user_choice) == 17:
                    command, pattern, coord = user_choice.split()
                    x, y = coord.split(',')

                    if command == 'place' and pattern == 'blinker' and 1 <= int(x) <= 8 and 1 <= int(y) <= 8:
                        x, y = int(x) - 1, int(y) - 1
                        return [command, pattern, x, y]
                    else:
                        raise ValueError('Invalid input')

                elif len(user_choice) == 13:
                    command, filename = user_choice.split()
                    if command == 'save' or command == 'load' and filename == 'filename':
                        return [command, filename]
                    else:
                        raise ValueError('Invalid input')

                elif len(user_choice) == 4:
                    command = user_choice
                    if command == 'tick':
                        return [command, 1]
                    else:
                        raise ValueError('Invalid input')

                elif len(user_choice) >= 6:
                    command, generations = user_choice.split()
                    if command == 'tick' and int(generations):
                        return [command, int(generations)]
                    else:
                        raise ValueError('Invalid input')

                else:
                    raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    @staticmethod
    def get_coordinates():
        while True:
            try:
                coord = input('valid coordinates -> ')
                x, y = coord.split(',')
                if 1 <= int(x) <= 8 and 1 <= int(y) <= 8:
                    x, y = int(x) - 1, int(y) - 1
                    return x, y
                else:
                    raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    def run_program(self):
        self.service.create_board()
        print(self.service.display_board())
        counter = 0
        while True:
            user_choice = self.get_user_choice()
            if user_choice[0] == 'place':
                count = 0
                while True:
                    try:
                        if count == 0:
                            x, y = user_choice[2], user_choice[3]
                        else:
                            x, y = self.get_coordinates()
                        count += 1
                        self.service.place_blinker(x, y)
                        break
                    except Exception as e:
                        print(e)
                print(self.service.display_board())

            elif user_choice[0] == 'tick':
                generations = user_choice[1]
                print(self.service.tick_generations(generations))

            elif user_choice[0] == 'save':
                self.service.save_filename()

            elif user_choice[0] == 'load':
                self.service.load_filename(counter)
                counter += 1

