from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QColorDialog, QSpinBox, QHBoxLayout, QSlider
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
import json
import os

SETTINGS_FILE = "C:/Users/max03/Downloads/VS Programs/TextTop/config/texttop_settings.json"

class ColorSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_text_color = QColor(40, 255, 255)
        self.default_hover_color = QColor(0, 0, 0)
        self.default_clip_color = QColor(255, 0, 0)
        self.default_back_tri_color = QColor(218, 81, 209, 180)
        self.default_front_tri_color = QColor(255, 255, 255, 180)
        self.default_opacity = 200

        self.text_color = self.default_text_color
        self.hover_color = self.default_hover_color
        self.clip_color = self.default_clip_color
        self.back_tri_color = self.default_back_tri_color
        self.front_tri_color = self.default_front_tri_color

        self.initUI()
        self.load_settings()

    def initUI(self):
        layout = QVBoxLayout()

        self.color_label = QLabel("Choose a text color:", self)
        layout.addWidget(self.color_label)

        self.text_color_button = self.create_custom_button("Select Text Color")
        self.text_color_button.clicked.connect(lambda: self.open_color_dialog("text", self.text_color))
        layout.addWidget(self.text_color_button)
        self.update_color_button_preview(self.text_color_button, self.default_text_color)

        self.variation_label = QLabel("Set color variation (RGB):", self)
        layout.addWidget(self.variation_label)

        rgb_layout = QHBoxLayout()
        self.variation_input_red = QSpinBox(self)
        self.variation_input_red.setRange(0, 255)
        self.variation_input_red.setValue(30)
        rgb_layout.addWidget(self.variation_input_red)

        self.variation_input_green = QSpinBox(self)
        self.variation_input_green.setRange(0, 255)
        self.variation_input_green.setValue(50)
        rgb_layout.addWidget(self.variation_input_green)

        self.variation_input_blue = QSpinBox(self)
        self.variation_input_blue.setRange(0, 255)
        self.variation_input_blue.setValue(30)
        rgb_layout.addWidget(self.variation_input_blue)

        layout.addLayout(rgb_layout)

        opacity_layout = QHBoxLayout()
        self.opacity_label = QLabel("Set opacity:", self)
        opacity_layout.addWidget(self.opacity_label)

        self.opacity_slider = QSlider(Qt.Horizontal, self)
        self.opacity_slider.setRange(0, 255)
        self.opacity_slider.setValue(self.default_opacity)
        self.opacity_slider.valueChanged.connect(self.update_opacity_label)
        opacity_layout.addWidget(self.opacity_slider)

        self.opacity_value_label = QLabel(f"{self.opacity_slider.value()}", self)
        opacity_layout.addWidget(self.opacity_value_label)

        layout.addLayout(opacity_layout)

        self.hover_color_label = QLabel("Choose a hover text color:", self)
        layout.addWidget(self.hover_color_label)

        self.hover_color_button = self.create_custom_button("Select Hover Text Color")
        self.hover_color_button.clicked.connect(lambda: self.open_color_dialog("hover", self.hover_color))
        layout.addWidget(self.hover_color_button)
        self.update_color_button_preview(self.hover_color_button, self.default_hover_color)

        self.clip_color_label = QLabel("Choose a clip text color:", self)
        layout.addWidget(self.clip_color_label)

        self.clip_color_button = self.create_custom_button("Select Clip Text Color")
        self.clip_color_button.clicked.connect(lambda: self.open_color_dialog("clip", self.clip_color))
        layout.addWidget(self.clip_color_button)
        self.update_color_button_preview(self.clip_color_button, self.default_clip_color)

        self.back_tri_color_label = QLabel("Choose a back triangle color:", self)
        layout.addWidget(self.back_tri_color_label)

        self.back_tri_color_button = self.create_custom_button("Select Back Tri Color")
        self.back_tri_color_button.clicked.connect(lambda: self.open_color_dialog("back_tri", self.back_tri_color))
        layout.addWidget(self.back_tri_color_button)
        self.update_color_button_preview(self.back_tri_color_button, self.default_back_tri_color)

        self.front_tri_color_label = QLabel("Choose a front triangle color:", self)
        layout.addWidget(self.front_tri_color_label)

        self.front_tri_color_button = self.create_custom_button("Select Front Tri Color")
        self.front_tri_color_button.clicked.connect(lambda: self.open_color_dialog("front_tri", self.front_tri_color))
        layout.addWidget(self.front_tri_color_button)
        self.update_color_button_preview(self.front_tri_color_button, self.default_front_tri_color)

        self.apply_button = self.create_custom_button("Apply")
        self.apply_button.clicked.connect(self.apply_settings)
        layout.addWidget(self.apply_button)

        self.reset_button = self.create_custom_button("Reset to Default")
        self.reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(self.reset_button)

        back_button = self.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.parent.stack.setCurrentWidget(self.parent.main_page))
        layout.addWidget(back_button)

        self.setLayout(layout)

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

    def update_color_button_preview(self, button, color):
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color.name()};
                color: white;
                border: 2px solid white;
                padding: 10px 20px;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: grey;
            }}
            QPushButton:pressed {{
                background-color: black;
            }}
        """)

    def update_opacity_label(self, value):
        self.opacity_value_label.setText(f"{value}")

    def open_color_dialog(self, color_type, current_color):
        color = QColorDialog.getColor(initial=current_color)
        if color.isValid():
            if color_type == "text":
                self.text_color = color
                self.update_color_button_preview(self.text_color_button, color)
            elif color_type == "hover":
                self.hover_color = color
                self.update_color_button_preview(self.hover_color_button, color)
            elif color_type == "clip":
                self.clip_color = color
                self.update_color_button_preview(self.clip_color_button, color)
            elif color_type == "back_tri":
                self.back_tri_color = color
                self.update_color_button_preview(self.back_tri_color_button, color)
            elif color_type == "front_tri":
                self.front_tri_color = color
                self.update_color_button_preview(self.front_tri_color_button, color)

    def apply_settings(self):
        variation_value = {
            "red": self.variation_input_red.value(),
            "green": self.variation_input_green.value(),
            "blue": self.variation_input_blue.value()
        }
        opacity_value = self.opacity_slider.value()
        self.parent.parent.apply_button_color(self.text_color, self.hover_color, self.clip_color, self.back_tri_color, self.front_tri_color, variation_value, opacity_value)
        self.save_settings(self.text_color, self.hover_color, self.clip_color, self.back_tri_color, self.front_tri_color, variation_value, opacity_value)

    def reset_settings(self):
        self.parent.parent.reset_button_color()
        self.opacity_slider.setValue(self.default_opacity)
        self.update_opacity_label(self.default_opacity)
        self.update_color_button_preview(self.text_color_button, self.default_text_color)
        self.update_color_button_preview(self.hover_color_button, self.default_hover_color)
        self.update_color_button_preview(self.clip_color_button, self.default_clip_color)
        self.update_color_button_preview(self.back_tri_color_button, self.default_back_tri_color)
        self.update_color_button_preview(self.front_tri_color_button, self.default_front_tri_color)
        self.text_color = self.default_text_color
        self.hover_color = self.default_hover_color
        self.clip_color = self.default_clip_color
        self.back_tri_color = self.default_back_tri_color
        self.front_tri_color = self.default_front_tri_color
        self.variation_input_red.setValue(30)
        self.variation_input_green.setValue(50)
        self.variation_input_blue.setValue(30)
        self.apply_settings()

    def save_settings(self, text_color, hover_color, clip_color, back_tri_color, front_tri_color, variation, opacity):
        settings = {
            "text_color": text_color.name(),
            "hover_color": hover_color.name(),
            "clip_color": clip_color.name(),
            "back_tri_color": back_tri_color.name(),
            "front_tri_color": front_tri_color.name(),
            "variation": variation,
            "opacity": opacity
        }
        with open(SETTINGS_FILE, "w") as file:
            json.dump(settings, file)

    def load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as file:
                    settings = json.load(file)
                    text_color = QColor(settings.get("text_color", "#28FFFF"))
                    hover_color = QColor(settings.get("hover_color", "#000000"))
                    clip_color = QColor(settings.get("clip_color", "#FF0000"))
                    back_tri_color = QColor(settings.get("back_tri_color", "#DA51D1"))
                    front_tri_color = QColor(settings.get("front_tri_color", "#FFFFFF"))
                    variation = settings.get("variation", {"red": 30, "green": 50, "blue": 30})
                    opacity = settings.get("opacity", 200)

                    self.text_color = text_color
                    self.hover_color = hover_color
                    self.clip_color = clip_color
                    self.back_tri_color = back_tri_color
                    self.front_tri_color = front_tri_color
                    self.variation_input_red.setValue(variation["red"])
                    self.variation_input_green.setValue(variation["green"])
                    self.variation_input_blue.setValue(variation["blue"])
                    self.opacity_slider.setValue(opacity)
                    self.update_opacity_label(opacity)
                    self.update_color_button_preview(self.text_color_button, text_color)
                    self.update_color_button_preview(self.hover_color_button, hover_color)
                    self.update_color_button_preview(self.clip_color_button, clip_color)
                    self.update_color_button_preview(self.back_tri_color_button, back_tri_color)
                    self.update_color_button_preview(self.front_tri_color_button, front_tri_color)
                    self.parent.parent.apply_button_color(text_color, hover_color, clip_color, back_tri_color, front_tri_color, variation, opacity)
            except json.JSONDecodeError:
                print("Error: JSON file is empty or malformed. Using default settings.")
                self.reset_settings()