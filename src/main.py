from PySide6.QtWidgets import QApplication
from ui.game_menu import GameMenu

if __name__ == "__main__":
    app = QApplication([])
    menu = GameMenu()
    menu.show()
    app.exec()

"""
things to add

make and load Presets
animation and general text in button folder
swap buttons styles
button widget alignemnt (left, right, center)
transparency

"""