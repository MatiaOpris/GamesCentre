import copy
import random

class Repository:
    def __init__(self):
        self.__sentences = []
        self.__sentence = ''
        self.__result_sentence = ''
        self.__undo_list = []

    def read_sentence_from_text_file(self):
        with open('input.txt', 'r') as file:
            count = -1
            for line in file:
                count += 1
                line = line.strip()
                self.__sentences.append(line)

        index = random.randint(0, count)
        self.__sentence += self.__sentences[index]
        self.__result_sentence = copy.deepcopy(self.__sentences[index])

    def get_sentence(self):
        return self.__sentence

    def set_sentence(self, sentence):
        self.__sentence = sentence

    def get_undo_list(self):
        return self.__undo_list

    def set_undo_list(self, undo_list):
        self.__undo_list = undo_list

    def get_result_sentence(self):
        return self.__result_sentence