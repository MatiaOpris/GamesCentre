from Hangman.repository import Repository
from Hangman.service import Service
from Hangman.ui import UserInterface

if __name__ == '__main__':
    repo = Repository()
    service = Service(repo)
    ui = UserInterface(service)
    ui.run_program()