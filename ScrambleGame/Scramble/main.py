from Scramble.repository import Repository
from Scramble.services import Service
from Scramble.ui import UserInterface

if __name__ == '__main__':
    repo = Repository()
    service = Service(repo)
    ui = UserInterface(service)
    ui.run_program()