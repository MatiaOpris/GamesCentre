from repository import Repository
from services import Service
from ui import UserInterface

if __name__ == '__main__':
    repository = Repository()
    service = Service(repository)
    ui = UserInterface(service)
    ui.run_program()