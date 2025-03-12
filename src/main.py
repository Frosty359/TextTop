from PySide6.QtWidgets import QApplication
from ui.game_menu import GameMenu

if __name__ == "__main__":
    app = QApplication([])
    menu = GameMenu()
    menu.show()
    app.exec()

"""
things to add

Full Transperancy
Multiple button menus for categories
move layout settings
change button settings/ buttons working
"""