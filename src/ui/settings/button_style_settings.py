from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from ui.Buttons.Persona_3.p3_settings_menu import ButtonSettingsMenu
import os
import json

SETTINGS_FILE = "C:/Users/max03/Downloads/VS Programs/TextTop/config/texttop_settings.json"
BUTTONS_FOLDER = "C:/Users/max03/Downloads/VS Programs/TextTop/src/ui/Buttons/"

class ButtonStyleSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.initUI()
    
    def initUI(self):
        layout = QVBoxLayout()

         # Create horizontal layout for label + dropdown
        style_layout = QHBoxLayout()

        # Label for current style
        self.style_label = QLabel("Change Current Style:", self)
        self.style_label.setStyleSheet("color: white; font-size: 14px;")

        # Dropdown for selecting styles
        self.style_dropdown = QComboBox(self)
        self.style_dropdown.setStyleSheet("""
            QComboBox {
                background-color: rgba(50, 50, 50, 1);;
                color: solid white;
                border: 1px solid white;
                padding: 5px;
                border-radius: 1px;
            }
            QComboBox::drop-down {
                border-left: 1px solid white;
                width: 20px;
                background: solid transparent;
            }
            QComboBox::down-arrow {
                width: 0;
                height: 0;
                border-left: 4px solid rgba(50, 50, 50, 1);  /* Creates the left side of triangle */
                border-right: 4px solid rgba(50, 50, 50, 1); /* Creates the right side of triangle */
                border-top: 5px solid white; /* Creates the downward-pointing triangle */
                margin-right: 1px;
            }
        """)

        # Load available styles (folders) and populate the dropdown
        self.load_styles()

        # Load and set the current style from settings
        self.load_current_style()

        # Connect dropdown change event
        self.style_dropdown.currentIndexChanged.connect(self.change_style)

        # Add widgets to horizontal layout
        style_layout.addWidget(self.style_label)
        style_layout.addWidget(self.style_dropdown)

        # Add style layout to main layout
        layout.addLayout(style_layout)


        # button settings
        self.button_settings = ButtonSettingsMenu(self)
        layout.addWidget(self.button_settings.stack)

        self.button_settings.stack.setCurrentWidget(self.button_settings.main_page)
        
        back_button = self.parent.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.parent.stack.setCurrentWidget(self.parent.main_page))
        layout.addWidget(back_button)
        
        # Set the layout to the current widget
        self.setLayout(layout)
    
    def load_styles(self):
        """Loads all folders from the Buttons directory and populates the dropdown."""
        if os.path.exists(BUTTONS_FOLDER):
            folders = [f for f in os.listdir(BUTTONS_FOLDER) if os.path.isdir(os.path.join(BUTTONS_FOLDER, f))]
            self.style_dropdown.addItems(folders)
        else:
            print("Error: Buttons folder not found!")

    def load_current_style(self):
        """Loads the current selected style from the settings."""
        settings = self.load_settings()
        current_style = settings.get("current_style", "")
        if current_style in [self.style_dropdown.itemText(i) for i in range(self.style_dropdown.count())]:
            index = self.style_dropdown.findText(current_style)
            self.style_dropdown.setCurrentIndex(index)
        else:
            self.style_dropdown.setCurrentIndex(0)

    def change_style(self, index):
        """Handles changing the style when a new folder is selected."""
        selected_style = self.style_dropdown.currentText()
        self.save_setting("current_style", selected_style)
        print(f"Style changed to: {selected_style}")

    def load_settings(self):
        """Loads settings from JSON file, returns an empty dict if file does not exist."""
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                print("Error: Corrupted settings file, resetting...")
                return {}
        return {}

    def save_setting(self, key, value):
        """Updates a single setting in the JSON file."""
        settings = self.load_settings()
        settings[key] = value
        with open(SETTINGS_FILE, "w") as file:
            json.dump(settings, file, indent=4)

