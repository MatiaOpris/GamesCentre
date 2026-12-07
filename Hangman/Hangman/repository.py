class Repository:
    def __init__(self):
        self.__sentences = []
        self.__sentence = ''

    def initialise_sentences(self):
        with open('sentences.txt', 'w') as file:
            file.write('')

        sentences = [
            'The quick brown fox jumps over the lazy dog',
            'A journey of a thousand miles begins with a single step',
            'To be or not to be that is the question',
            'All that glitters is not gold',
            'A picture is worth a thousand words'
        ]

        with open('sentences.txt', 'a') as file:
            for i in range(5):
                file.write(f'{sentences[i]}\n')
                self.__sentences.append(sentences[i])

    def add_sentence(self, sentence):
        with open('sentences.txt', 'a') as file:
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