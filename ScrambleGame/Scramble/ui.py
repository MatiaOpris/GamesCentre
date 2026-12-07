from itertools import count


class UserInterface:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def get_user_choice():
        while True:
            try:
                user_choice = input('choice -> ')

                if len(user_choice) == 4:
                    if user_choice == 'undo':
                        return [user_choice]
                    else:
                        raise ValueError('Invalid input')
                else:
                    user_choice = user_choice.split()
                    if user_choice[0] == 'swap' and len(user_choice) == 6:
                        if user_choice [1] == user_choice[4] and user_choice[2] == user_choice[5]:
                            raise ValueError('You cant swap same characters')
                        return [user_choice[0], int(user_choice[1]), int(user_choice[2]), int(user_choice[4]), int(user_choice[5])]
                    else:
                        raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    def run_program(self):
        self.service.read_sentence_from_text_file()
        self.service.scramble_sentence()
        while True:
            print(self.service.print_sentence_and_score())

            if self.service.check_game_status() == 1:
                print('Game won')
                break
            elif self.service.check_game_status() == 0:
                print('Game lost')
                break

            user_choice = self.get_user_choice()
            if user_choice[0] == 'swap':
                try:
                    self.service.swap_letters(user_choice[1], user_choice[2], user_choice[3], user_choice[4])
                except Exception as e:
                    print(e)
                    continue
            if user_choice[0] == 'undo':
                try:
                    self.service.undo_last_operation()
                except Exception as e:
                    print(e)
                    continue

