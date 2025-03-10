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
seperate game menu
settings GUI
buttons working
"""