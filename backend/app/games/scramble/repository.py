import copy
import random
from pathlib import Path
from typing import Optional

from app.core.config import settings


class Repository:
    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or (settings.DATA_DIR / "scramble")
        self._input_path = self._data_dir / "input.txt"
        self.__sentences = []
        self.__sentence = ''
        self.__result_sentence = ''
        self.__undo_list = []

    def read_sentence_from_text_file(self):
        self.__sentences = []
        self.__sentence = ''
        self.__result_sentence = ''
        self.__undo_list = []
        with open(self._input_path, 'r') as file:
            count = -1
            for line in file:
                line = line.strip()
                if line:
                    count += 1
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
