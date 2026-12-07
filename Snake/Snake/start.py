from Snake.repository import Repository
from Snake.services import Service
from Snake.ui import UserInterface

if __name__ == '__main__':
    repository = Repository()
    service = Service(repository)
    ui = UserInterface(service)

    ui.run_program()
