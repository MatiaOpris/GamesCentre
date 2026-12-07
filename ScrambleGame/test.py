class MyClass:
    def __init__(self):
        self.data = 1
        self.__data = 2
        self._data = 3

obj = MyClass()
print(obj.data)