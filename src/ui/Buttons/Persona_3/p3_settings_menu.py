from PySide6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from .Button_Settings.p3_color_settings import ColorSettings
from .Button_Settings.p3_animation_settings import AnimationSettings
from .Button_Settings.p3_general_settings import GeneralSettings

class ButtonSettingsMenu(QWidget):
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
        self.animation_settings = AnimationSettings(self)
        self.general_settings =  GeneralSettings(self)

        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.color_settings)
        self.stack.addWidget(self.animation_settings)
        self.stack.addWidget(self.general_settings)

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.init_main_page()

    def init_main_page(self):
        layout = QVBoxLayout()

        change_general_button = self.create_custom_button("Change General Settings")
        change_general_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.general_settings))
        layout.addWidget(change_general_button)

        change_colors_button = self.create_custom_button("Change Colors")
        change_colors_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.color_settings))
        layout.addWidget(change_colors_button)

        change_animation_button = self.create_custom_button("Change Animations")
        change_animation_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.animation_settings))
        layout.addWidget(change_animation_button)
        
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