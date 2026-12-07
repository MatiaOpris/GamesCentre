import copy
import random


class SentenceError(Exception):
    def __init__(self, message):
        self.__message = message

    def __str__(self):
        return self.__message


class Service:
    def __init__(self, repository):
        self.repository = repository
        self.__hangman = 'hangman'
        self.__built_hangman = ''
        self.__count = 0
        self.__sentence = ''
        self.__game_status = -1

    def initialise_sentences(self):
        self.repository.initialise_sentences()

    def add_sentence(self, sentence):
        sentence = sentence.split()
        sentences = self.repository.get_sentences()

        resulted_s = ''

        for word in sentence:
            if len(word) < 3:
                raise SentenceError('The words in the sentence are not big enough')

        for s in sentences:
            if s == sentence:
                raise SentenceError('We cant have duplicate sentences')

        for word in sentence:
            if word == sentence[len(sentence) - 1]:
                resulted_s += word
            else:
                resulted_s += word + ' '

        sentences.append(resulted_s)
        self.repository.set_sentences(sentences)
        self.repository.add_sentence(resulted_s)

    def choose_sentence(self):
        sentences = self.repository.get_sentences()
        index = random.randint(0, len(sentences) - 1)

        sentence = str(sentences[index])
        self.repository.set_sentence(sentence)
        words = sentence.split()

        s = ''
        for word in words:
            for i in range(len(word)):
                if i == 0:
                    s += word[i]
                elif i == len(word) - 1:
                    s += word[i]
                else:
                    s += '_'
            if word != words[len(words) - 1]:
                s += ' '
        self.__sentence = s

    def evaluate_letter(self, letter):
        sentence = self.repository.get_sentence()

        found = False
        words = sentence.split()
        s = ''
        count = 0
        for word in words:
            for i in range(len(word)):
                if i == 0:
                    s += word[i]
                elif i == len(word) - 1:
                    s += word[i]
                else:
                    if word[i] == letter:
                        if self.__sentence[count] == '_':
                            found = True
                            s += word[i]
                        else:
                            s += self.__sentence[count]
                    else:
                        s += self.__sentence[count]
                count += 1
            if word != words[len(words) - 1]:
                count += 1
                s += ' '
        self.__sentence = s

        if not found:
            self.__count += 1
            self.__built_hangman = ''
            for i in range(self.__count):
                self.__built_hangman += str(self.__hangman[i])
            if self.__built_hangman == self.__hangman:
                self.__game_status = 0
            return f'"{s}" - "{self.__built_hangman}"'
        else:
            if s == sentence:
                self.__game_status = 1
            return f'"{s}" - "{self.__built_hangman}"'

    def check_game_status(self):
        return self.__game_status

    def print_sentence(self):
        return f'"{self.__sentence}" - "{self.__built_hangman}"'
