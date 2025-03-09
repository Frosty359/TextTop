from PySide6.QtWidgets import QApplication
from ui.game_menu import GameMenu

if __name__ == "__main__":
    app = QApplication([])
    menu = GameMenu()
    menu.show()
    app.exec()

"""
things to add

triangle start animations
buttons fading in and out one by one
buttons working
settings GUI
"""