class UserInterface:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def get_user_choice():
        while True:
            try:
                user_choice = input('choice -> ').split(' -> ')
                if user_choice[0] == 'add':
                    return [user_choice[0], user_choice[1]]
                elif user_choice[0] == 'start':
                    return [user_choice[0]]
                else:
                    raise ValueError('Invalid input')
            except Exception as e:
                print(e)

    def run_program(self):
        self.service.initialise_sentences()

        not_started = True
        while True:
            if not_started:
                user_choice = self.get_user_choice()
            else:
                try:
                    user_choice = input('letter -> ')
                    if len(user_choice) > 1:
                        raise ValueError('Guess only one character')
                except Exception as e:
                    print(e)
                    continue

            if user_choice[0] == 'add' and not_started:
                try:
                    self.service.add_sentence(user_choice[1])
                    print('Added successfully.')
                except Exception as e:
                    print(e)

            elif user_choice[0] == 'add' and not not_started:
                print('You cant add anymore, the game started')

            elif user_choice[0] == 'start' and not_started:
                try:
                    self.service.choose_sentence()
                    print(self.service.print_sentence())
                    not_started = False
                    user_choice = input('letter -> ')
                    if len(user_choice) > 1:
                        raise ValueError('Guess only one character')
                    print(self.service.evaluate_letter(user_choice))
                    if self.service.check_game_status() == 1:
                        print('You won')
                        break
                    elif self.service.check_game_status() == 0:
                        print('You lost')
                        break
                except Exception as e:
                    print(e)

            elif not not_started:
                try:
                    print(self.service.evaluate_letter(user_choice))
                    if self.service.check_game_status() == 1:
                        print('You won')
                        break
                    elif self.service.check_game_status() == 0:
                        print('You lost')
                        break
                except Exception as e:
                    print(e)
