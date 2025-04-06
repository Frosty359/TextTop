from PySide6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from .settings.button_style_settings import ButtonStyleSettings
from .settings.move_layout_settings import MoveSettings
from .settings.add_buttons_settings import AddButtonSettings
from .settings.preset_settings import PresetSettings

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

        self.style_settings = ButtonStyleSettings(self)
        self.move_settings = MoveSettings(self)
        self.add_button_settings = AddButtonSettings(self)

        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.style_settings)
        self.stack.addWidget(self.move_settings)
        self.stack.addWidget(self.add_button_settings)

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.init_main_page()

    def init_main_page(self):
        layout = QVBoxLayout()

        change_style_button = self.create_custom_button("Change Button Style")
        change_style_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.style_settings))
        layout.addWidget(change_style_button)

        move_layout_button = self.create_custom_button("Move Text Location")
        move_layout_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.move_settings))
        layout.addWidget(move_layout_button)

        add_buttons_button = self.create_custom_button("Add Buttons")
        add_buttons_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.add_button_settings))
        layout.addWidget(add_buttons_button)
        
        self.preset_settings = PresetSettings(self)
        layout.addWidget(self.preset_settings)
        
        self.main_page.setLayout(layout)
    
    def reload_settings_menu(self):
        """Reloads the settings menu with updated presets/settings."""
        
        # Clear stacked widgets
        while self.stack.count():
            widget = self.stack.widget(0)
            self.stack.removeWidget(widget)
            widget.deleteLater()

        # Recreate main_page and settings
        self.main_page = QWidget()
        self.style_settings = ButtonStyleSettings(self)
        self.move_settings = MoveSettings(self)
        self.add_button_settings = AddButtonSettings(self)
        self.preset_settings = PresetSettings(self)

        # Re-add widgets to stack
        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.style_settings)
        self.stack.addWidget(self.move_settings)
        self.stack.addWidget(self.add_button_settings)

        # Rebuild layout with buttons and preset widget
        self.init_main_page()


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