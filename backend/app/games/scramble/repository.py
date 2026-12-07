from collections import deque
import copy
from pathlib import Path
import random
import threading
from typing import Dict, Optional

from app.core.config import settings


class SentenceSelector:
    """
    Thread-safe O(1) time, O(N) space anti-repeat random sentence selector.

    Maintains an `active` pool of eligible integer indices and a FIFO `cooldown`
    ring buffer of size K = floor(N / 2). Each draw swaps-and-pops an active
    index in O(1) and releases the oldest cooled-down index back in O(1),
    guaranteeing no sentence repeats within K consecutive games.
    """

    def __init__(self, sentences: tuple[str, ...], cooldown_size: Optional[int] = None) -> None:
        if not sentences:
            raise ValueError("Sentence list cannot be empty")
        self.sentences = sentences
        n = len(sentences)
        if cooldown_size is None:
            self.cooldown_size = min(n // 2, max(0, n - 1))
        else:
            self.cooldown_size = max(0, min(cooldown_size, n - 1))
        self._active: list[int] = list(range(n))
        self._cooldown: deque[int] = deque()
        self._lock = threading.Lock()

    def next_sentence(self) -> str:
        with self._lock:
            pos = random.randrange(len(self._active))
            chosen_idx = self._active[pos]
            self._active[pos] = self._active[-1]
            self._active.pop()

            if self.cooldown_size > 0:
                self._cooldown.append(chosen_idx)
                if len(self._cooldown) > self.cooldown_size:
                    released_idx = self._cooldown.popleft()
                    self._active.append(released_idx)
            else:
                self._active.append(chosen_idx)

            return self.sentences[chosen_idx]


_SELECTOR_CACHE: Dict[Path, SentenceSelector] = {}
_CACHE_LOCK = threading.Lock()


def get_sentence_selector(input_path: Path) -> SentenceSelector:
    resolved = input_path.resolve()
    with _CACHE_LOCK:
        selector = _SELECTOR_CACHE.get(resolved)
        if selector is None:
            with open(resolved, 'r', encoding='utf-8') as file:
                loaded = tuple(line.strip() for line in file if line.strip())
            selector = SentenceSelector(loaded)
            _SELECTOR_CACHE[resolved] = selector
        return selector


class Repository:
    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or (settings.DATA_DIR / "scramble")
        self._input_path = self._data_dir / "input.txt"
        self.__sentence = ''
        self.__result_sentence = ''
        self.__undo_list = []

    def read_sentence_from_text_file(self):
        self.__sentence = ''
        self.__result_sentence = ''
        self.__undo_list = []
        selector = get_sentence_selector(self._input_path)
        chosen = selector.next_sentence()
        self.__sentence = chosen
        self.__result_sentence = copy.deepcopy(chosen)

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
