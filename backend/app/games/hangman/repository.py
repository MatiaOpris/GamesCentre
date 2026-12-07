from pathlib import Path
from typing import Optional

from app.core.config import settings


DEFAULT_SENTENCES = [
    'The quick brown fox jumps over the lazy dog',
    'A journey of a thousand miles begins with a single step',
    'To be or not to be that is the question',
    'All that glitters is not gold',
    'A picture is worth a thousand words',
]


class Repository:
    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or (settings.DATA_DIR / "hangman")
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._sentences_path = self._data_dir / "sentences.txt"
        self.__sentences = []
        self.__sentence = ''

    def initialise_sentences(self):
        self.__sentences = []
        if self._sentences_path.exists():
            with open(self._sentences_path, 'r') as file:
                loaded = [line.strip() for line in file if line.strip()]
            if loaded:
                self.__sentences = loaded
                return

        with open(self._sentences_path, 'w') as file:
            for s in DEFAULT_SENTENCES:
                file.write(f'{s}\n')
                self.__sentences.append(s)

    def add_sentence(self, sentence):
        with open(self._sentences_path, 'a') as file:
            file.write(f'{sentence}\n')
            self.__sentences.append(sentence)

    def get_sentences(self):
        return self.__sentences

    def set_sentences(self, sentences):
        self.__sentences = sentences

    def get_sentence(self):
        return self.__sentence

    def set_sentence(self, sentence):
        self.__sentence = sentence
