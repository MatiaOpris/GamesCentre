import random


class SentenceError(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Service:
    def __init__(self, repository):
        self.repository = repository
        self.__words_letters = []
        self.__sentence = ''
        self.__score = 0

    def read_sentence_from_text_file(self):
        self.repository.read_sentence_from_text_file()

    def scramble_sentence(self):
        """
        Build a list of interior letters (excluding first and last letter of each word),
        randomly swap them, and reconstruct the scrambled sentence.
        """
        self.__words_letters = []
        self.__sentence = ''
        words = self.repository.get_sentence().split()
        undo_list = self.repository.get_undo_list()

        for word in words:
            for i in range(1, len(word) - 1):
                self.__words_letters.append(word[i])

        result_sentence = self.repository.get_result_sentence()
        can_differ = len(set(self.__words_letters)) > 1
        for _ in range(25):
            self.__sentence = ''
            letters = list(self.__words_letters)
            scrambles = random.randint(1, len(letters)) if len(letters) > 1 else 0
            while scrambles > 0:
                x = random.randint(0, len(letters) - 1)
                y = random.randint(0, len(letters) - 1)
                if x != y:
                    letters[x], letters[y] = letters[y], letters[x]
                    scrambles -= 1

            count = 0
            for word in words:
                w = ''
                for i in range(len(word)):
                    if i == 0:
                        w += str(word[i])
                    elif i == len(word) - 1:
                        w += str(word[i])
                    else:
                        w += str(letters[count])
                        count += 1
                if word != words[len(words) - 1]:
                    self.__sentence += str(w) + ' '
                else:
                    self.__sentence += str(w)

            if not can_differ or self.__sentence != result_sentence:
                break

        undo_list.append(self.__sentence)

        self.__score = len(self.__sentence)
        self.repository.set_sentence(self.__sentence)
        self.repository.set_undo_list(undo_list)
        self.__sentence = ''

    def print_sentence_and_score(self):
        sentence = self.repository.get_sentence()
        sentence += ' [score is: ' + f'{self.__score}]'
        return sentence

    def swap_letters(self, first_word, first_letter, second_word, second_letter) -> None:
        if first_word == second_word and first_letter == second_letter:
            raise SentenceError('You cant swap same characters')

        sentence = self.repository.get_sentence().split()
        undo_list = self.repository.get_undo_list()

        if len(sentence) - 1 >= first_word >= 0 and len(sentence) - 1 >= second_word >= 0:
            if len(sentence[first_word]) - 2 >= first_letter > 0 and len(
                    sentence[second_word]) - 2 >= second_letter > 0:
                count = 0

                for word in sentence:
                    w = ''
                    for i in range(len(word)):
                        if i == 0:
                            w += str(word[i])
                        elif i == len(word) - 1:
                            w += str(word[i])
                        else:
                            if count == first_word and i == first_letter:
                                w += str(sentence[second_word][second_letter])
                            elif count == second_word and i == second_letter:
                                w += str(sentence[first_word][first_letter])
                            else:
                                w += str(word[i])
                    count += 1
                    if word == sentence[len(sentence) - 1]:
                        self.__sentence += str(w)
                    else:
                        self.__sentence += str(w) + ' '
            else:
                raise SentenceError('Chosen index for letter too large')
        else:
            raise SentenceError('Chosen index for word too large')

        undo_list.append(self.__sentence)

        self.repository.set_sentence(self.__sentence)
        self.repository.set_undo_list(undo_list)
        self.__score -= 1
        self.__sentence = ''

    def undo_last_operation(self):
        undo_list = self.repository.get_undo_list()
        if len(undo_list) > 1:
            undo_list.pop(len(undo_list) - 1)
            self.__sentence = str(undo_list[len(undo_list) - 1])

            self.repository.set_undo_list(undo_list)
            self.repository.set_sentence(self.__sentence)

            self.__sentence = ''
        else:
            raise SentenceError('You cant undo anymore')

    def check_game_status(self):
        result_sentence = self.repository.get_result_sentence()
        sentence = self.repository.get_sentence()

        if sentence == result_sentence:
            return 1
        elif self.__score == 0:
            return 0
        return None

    def get_state_snapshot(self):
        status_code = self.check_game_status()
        sentence = self.repository.get_sentence()
        undo_list = self.repository.get_undo_list()
        return {
            "sentence": sentence,
            "words": sentence.split(),
            "score": self.__score,
            "can_undo": len(undo_list) > 1 and status_code is None,
            "game_status": status_code,
            "game_over": status_code in (0, 1),
            "won": status_code == 1,
            "target_sentence": self.repository.get_result_sentence() if status_code in (0, 1) else None,
        }
