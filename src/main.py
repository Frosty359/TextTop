from PySide6.QtWidgets import QApplication
from ui.game_menu import GameMenu

if __name__ == "__main__":
    app = QApplication([])
    menu = GameMenu()
    menu.show()
    app.exec()

"""
things to add

swap buttons styles
fix bug when loading large button preset where the button is cut off at bottom
button widget alignemnt (left, right, center)
transparency

"""