from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QColorDialog, QLabel, QStackedWidget, QSlider, QLineEdit, QSpinBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from pathlib import Path
import json
import os

# Define the path to the settings file in the user's home directory
SETTINGS_FILE = Path("C:/Users/max03/Downloads/VS Programs/TextTop/texttop_settings.json")

class SettingsMenu(QWidget):
    def __init__(self, parent=None):
        self.parent = parent
        super().__init__(parent)
        self.initUI()
        self.load_settings() # Load settings when the settings menu is created

    def initUI(self):
        """creates the settings UI"""

        self.setWindowTitle("TextTop Settings Menu")
        self.setGeometry(100, 100, 400, 300)
        self.setWindowFlags(Qt.Window)
        self.setAttribute(Qt.WA_StyledBackground, True)  # Ensure the background is styled
        self.setStyleSheet("background-color: rgba(50, 50, 50, 1);")  # background color

        self.stack = QStackedWidget(self)
        self.main_page = QWidget()
        self.color_page = QWidget()
        self.move_page = QWidget()
        self.button_page = QWidget()

        self.init_main_page()
        self.init_color_page()
        self.init_move_page()
        self.init_button_page()

        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.color_page)
        self.stack.addWidget(self.move_page)
        self.stack.addWidget(self.button_page)

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)
    
    def init_main_page(self):
        """creates the main page of the settings menu"""

        layout = QVBoxLayout()

        change_colors_button = self.create_custom_button("Change Colors")
        change_colors_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.color_page))
        layout.addWidget(change_colors_button)

        move_button = self.create_custom_button("Move Text Location")
        move_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.move_page))
        layout.addWidget(move_button)

        add_buttons_button = self.create_custom_button("Add Buttons")
        add_buttons_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.button_page))
        layout.addWidget(add_buttons_button)

        self.main_page.setLayout(layout)

    def init_color_page(self):
        """creates the color settings page"""

        layout = QVBoxLayout()

        self.color_label = QLabel("Choose a button color:", self)
        layout.addWidget(self.color_label)

        self.color_button = self.create_custom_button("Select Color")
        self.color_button.clicked.connect(self.open_color_dialog)
        layout.addWidget(self.color_button)

        self.variation_label = QLabel("Set color variation (RGB):", self)
        layout.addWidget(self.variation_label)

        self.variation_input_red = QSpinBox(self)
        self.variation_input_red.setRange(0, 255)
        self.variation_input_red.setValue(30)
        layout.addWidget(self.variation_input_red)

        self.variation_input_green = QSpinBox(self)
        self.variation_input_green.setRange(0, 255)
        self.variation_input_green.setValue(50)
        layout.addWidget(self.variation_input_green)

        self.variation_input_blue = QSpinBox(self)
        self.variation_input_blue.setRange(0, 255)
        self.variation_input_blue.setValue(30)
        layout.addWidget(self.variation_input_blue)

        self.opacity_label = QLabel("Set opacity:", self)
        layout.addWidget(self.opacity_label)

        self.opacity_slider = QSlider(Qt.Horizontal, self)
        self.opacity_slider.setRange(0, 255)
        self.opacity_slider.setValue(200)
        self.opacity_slider.valueChanged.connect(self.update_opacity_label)
        layout.addWidget(self.opacity_slider)

        self.opacity_value_label = QLabel(f"{self.opacity_slider.value()}", self)
        layout.addWidget(self.opacity_value_label)

        self.apply_button = self.create_custom_button("Apply")
        self.apply_button.clicked.connect(self.apply_settings)
        layout.addWidget(self.apply_button)

        self.reset_button = self.create_custom_button("Reset to Default")
        self.reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(self.reset_button)

        back_button = self.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.main_page))
        layout.addWidget(back_button)

        self.color_page.setLayout(layout)

        self.update_color_button_preview(QColor(40, 255, 255))

    def init_move_page(self):
        """creates the text settings page"""

        layout = QVBoxLayout()

        # Add text moving settings here later

        back_button = self.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.main_page))
        layout.addWidget(back_button)

        self.move_page.setLayout(layout)

    def init_button_page(self):
        layout = QVBoxLayout()

        # Add text moving settings here later

        back_button = self.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.main_page))
        layout.addWidget(back_button)

        self.button_page.setLayout(layout)
    
    def create_custom_button(self, text):
        """creates a custom button with a specific style for settings"""

        button = QPushButton(text, self)
        button.setFont(QFont("Arial", 14, QFont.Bold))  # Set font size and weight
        button.setStyleSheet("""
            QPushButton {
                background-color: transparent;  /* Transparent background */
                color: white;  /* White text */
                border: 2px solid white;  /* Green border */
                padding: 10px 20px;  /* Padding */
                border-radius: 5px;  /* Rounded corners */
            }
            QPushButton:hover {
                background-color: grey;  /* Darker green on hover */
            }
            QPushButton:pressed {
                background-color: black;  /* Even darker green on press */
            }
        """)
        return button

    def update_color_button_preview(self, color):
        """Updates the color button preview with the selected color."""

        self.color_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color.name()};  /* Set background color to selected color */
                color: white;  /* White text */
                border: 2px solid white;  /* White border */
                padding: 10px 20px;  /* Padding */
                border-radius: 5px;  /* Rounded corners */
            }}
            QPushButton:hover {{
                background-color: grey;  /* Darker grey on hover */
            }}
            QPushButton:pressed {{
                background-color: black;  /* Black on press */
            }}
        """)

    def update_opacity_label(self, value):
        """Updates the opacity label with the current value."""

        self.opacity_value_label.setText(f"{value}")

    def open_color_dialog(self):
        """Opens a color dialog to select a color."""

        color = QColorDialog.getColor()
        if color.isValid():
            self.selected_color = color
            self.update_color_button_preview(color)

    def apply_settings(self):
        """Applies the selected color, variation, and opacity to the buttons."""

        variation_value = {
            "red": self.variation_input_red.value(),
            "green": self.variation_input_green.value(),
            "blue": self.variation_input_blue.value()
        }
        opacity_value = self.opacity_slider.value()
        if hasattr(self, 'selected_color'):
            self.parent.apply_button_color(self.selected_color, variation_value, opacity_value)
            self.save_settings(self.selected_color, variation_value, opacity_value)

    
    def reset_settings(self):
        """Resets the settings to default."""

        self.parent.reset_button_color()
        self.opacity_slider.setValue(200)
        self.update_opacity_label(200)
        self.update_color_button_preview(QColor(40, 255, 255))
        self.selected_color = QColor(40, 255, 255)
        self.variation_input_red.setValue(30)
        self.variation_input_green.setValue(50)
        self.variation_input_blue.setValue(30)

    def save_settings(self, color, variation, opacity):
        """Saves the selected color, variation, and opacity to a settings file."""

        settings = {
            "color": color.name(),
            "variation": variation,
            "opacity": opacity
        }
        with open(SETTINGS_FILE, "w") as file:
            json.dump(settings, file)

    def load_settings(self):
        """Loads the settings from the settings file."""

        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as file:
                settings = json.load(file)
                color = QColor(settings["color"])
                variation = settings["variation"]
                opacity = settings["opacity"]

                self.selected_color = color
                self.variation_input_red.setValue(variation["red"])
                self.variation_input_green.setValue(variation["green"])
                self.variation_input_blue.setValue(variation["blue"])
                self.opacity_slider.setValue(opacity)
                self.update_opacity_label(opacity)
                self.update_color_button_preview(color)
                self.parent.apply_button_color(color, variation, opacity)