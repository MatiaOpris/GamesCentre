from OrderAndChaos.repository import Repository
from OrderAndChaos.services import Service
from OrderAndChaos.ui import UserInterface

if __name__ == '__main__':
    repo = Repository()
    service = Service(repo)
    ui = UserInterface(service)
    ui.run_program()