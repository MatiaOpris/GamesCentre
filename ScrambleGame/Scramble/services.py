"""
    d*rea*m w*ithou*t f*ea*r
"""
import random
import unittest

from Scramble.repository import Repository


class TestFunctions(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.service = Service(self.repo)

    def test_print_sentence(self):
        self.service.read_sentence_from_text_file()
        self.service.scramble_sentence()
        self.assertTrue(self.service.print_sentence_and_score())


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
        In this function I build a list of letters that are from the chosen sentence without the first and last letter of the word
        Then I will choose how many changes I want to do randomly and then choose randomly the letters I'm swapping from the words list
        After I shuffler randomly, I will construct every word with the first_letter + n - 2 letters from the letters list + last_letter ( n = word length)
        !!! The words list contains all the letters from all the words from the sentences that are not first or last letter from each word
        After I constructed my self.__sentence, I will update it in the repository, where I have a changed sentence and the result sentence for game status verification
        :return:
        """
        words = self.repository.get_sentence().split()
        undo_list = self.repository.get_undo_list()

        for word in words:
            for i in range(1, len(word) - 1):
                self.__words_letters.append(word[i])

        scrambles = random.randint(0, len(self.__words_letters))
        while scrambles > 0:
            x = random.randint(0, len(self.__words_letters) - 1)
            y = random.randint(0, len(self.__words_letters) - 1)
            if x != y:
                self.__words_letters[x], self.__words_letters[y] = self.__words_letters[y], self.__words_letters[x]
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
                    w += str(self.__words_letters[count])
                    count += 1
            if word != words[len(words) - 1]:
                self.__sentence += str(w) + ' '
            else:
                self.__sentence += str(w)

        undo_list.append(self.__sentence)

        self.__score = len(self.__sentence)
        self.repository.set_sentence(self.__sentence)
        self.repository.set_undo_list(undo_list)
        self.__sentence = ''

    def print_sentence_and_score(self):
        """
        I get the current changed sentence from the repository then add the score and print it
        :return: The current sentence
        """
        sentence = self.repository.get_sentence()
        sentence += ' [score is: ' + f'{self.__score}]'

        return sentence

    def swap_letters(self, first_word, first_letter, second_word, second_letter) -> None:
        """
        Here I change swap the letters if they complete the required needs, or raise sentence errors if they don't complete them
        :param first_word: first word index
        :param first_letter: letter chosen from first word index
        :param second_word: second word index
        :param second_letter: letter chosen from second word index
        :return: I don't return anything, just update the current sentence with the repository temporary sentence
        """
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
        """
        In the undo_list from repository I have all the temporary sentences that are not equal with the result_sentence
        I pop the last one when undoing and update the temporary sentence from repository with the last sentence from undo_list that will now be the temporary sentence from repository
        :return: I don't return anything, I'm just updating the temporary sentence from the repository with the penultimate one from the undo_list of sentences
        """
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
        """
        The game is lost if the score if 0, but firstly I check if the current temporary sentence from repository is equal to the result sentence from input.txt
        :return: I return 0 or 1, 0 if the game is lost, 1 is the game is won
        """
        result_sentence = self.repository.get_result_sentence()
        sentence = self.repository.get_sentence()

        if sentence == result_sentence:
            return 1
        elif self.__score == 0:
            return 0
        return