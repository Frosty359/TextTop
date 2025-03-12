from PySide6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from .color_settings import ColorSettings
from .move_layout_settings import MoveSettings
from .change_buttons_settings import ButtonSettings

class SettingsMenu(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.initUI()

    def initUI(self):
        self.setWindowTitle("TextTop Settings Menu")
        self.setGeometry(100, 100, 400, 300)
        self.setWindowFlags(Qt.Window)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background-color: rgba(50, 50, 50, 1);")

        self.stack = QStackedWidget(self)
        self.main_page = QWidget()

        self.color_settings = ColorSettings(self)
        self.move_settings = MoveSettings(self)
        self.button_settings = ButtonSettings(self)

        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.color_settings)
        self.stack.addWidget(self.move_settings)
        self.stack.addWidget(self.button_settings)

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.init_main_page()

    def init_main_page(self):
        layout = QVBoxLayout()

        change_colors_button = self.create_custom_button("Change Colors")
        change_colors_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.color_settings))
        layout.addWidget(change_colors_button)

        move_layout_button = self.create_custom_button("Move Text Location")
        move_layout_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.move_settings))
        layout.addWidget(move_layout_button)

        add_buttons_button = self.create_custom_button("Add Buttons")
        add_buttons_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.button_settings))
        layout.addWidget(add_buttons_button)

        self.main_page.setLayout(layout)

    def create_custom_button(self, text):
        button = QPushButton(text, self)
        button.setFont(QFont("Arial", 14, QFont.Bold))
        button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: white;
                border: 2px solid white;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: grey;
            }
            QPushButton:pressed {
                background-color: black;
            }
        """)
        return button