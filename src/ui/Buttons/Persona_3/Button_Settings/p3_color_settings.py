from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QColorDialog, QSpinBox, QHBoxLayout, QSlider
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from ui.utils.save_n_load_json import SaveNLoad

class ColorSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_colors()

        self.save_n_load = SaveNLoad()
        self.initUI()
        self.load_settings()
    
    def default_colors(self):
        self.text_color = QColor(40, 255, 255)
        self.hover_color = QColor(0, 0, 0)
        self.clip_color = QColor(255, 0, 0)
        self.back_tri_color = QColor(218, 81, 209, 180)
        self.front_tri_color = QColor(255, 255, 255, 180)
        self.text_opacity = 200
        self.variation_red = 30
        self.variation_green = 50
        self.variation_blue = 30

    def initUI(self):
        layout = QVBoxLayout()

        self.color_label = QLabel("Choose a text color:", self)
        layout.addWidget(self.color_label)

        self.text_color_button = self.parent.create_custom_button("Select Text Color")
        self.text_color_button.clicked.connect(lambda: self.open_color_dialog("text", self.text_color))
        layout.addWidget(self.text_color_button)
        self.update_color_button_preview(self.text_color_button, self.text_color)

        self.variation_label = QLabel("Set color variation (RGB):", self)
        layout.addWidget(self.variation_label)

        rgb_layout = QHBoxLayout()
        self.variation_input_red = QSpinBox(self)
        self.variation_input_red.setRange(0, 255)
        self.variation_input_red.setValue(self.variation_red)
        rgb_layout.addWidget(self.variation_input_red)

        self.variation_input_green = QSpinBox(self)
        self.variation_input_green.setRange(0, 255)
        self.variation_input_green.setValue(self.variation_green)
        rgb_layout.addWidget(self.variation_input_green)

        self.variation_input_blue = QSpinBox(self)
        self.variation_input_blue.setRange(0, 255)
        self.variation_input_blue.setValue(self.variation_blue)
        rgb_layout.addWidget(self.variation_input_blue)

        layout.addLayout(rgb_layout)

        text_opacity_layout = QHBoxLayout()
        self.text_opacity_label = QLabel("Set text opacity:", self)
        text_opacity_layout.addWidget(self.text_opacity_label)

        self.text_opacity_slider = QSlider(Qt.Horizontal, self)
        self.text_opacity_slider.setRange(0, 255)
        self.text_opacity_slider.setValue(self.text_opacity)
        self.text_opacity_slider.valueChanged.connect(lambda value: self.update_opacity_label(self.text_opacity_value_label, value))
        text_opacity_layout.addWidget(self.text_opacity_slider)

        self.text_opacity_value_label = QLabel(f"{self.text_opacity_slider.value()}", self)
        text_opacity_layout.addWidget(self.text_opacity_value_label)

        layout.addLayout(text_opacity_layout)

        self.hover_color_label = QLabel("Choose a hover text color:", self)
        layout.addWidget(self.hover_color_label)

        self.hover_color_button = self.parent.create_custom_button("Select Hover Text Color")
        self.hover_color_button.clicked.connect(lambda: self.open_color_dialog("hover", self.hover_color))
        layout.addWidget(self.hover_color_button)
        self.update_color_button_preview(self.hover_color_button, self.hover_color)

        self.clip_color_label = QLabel("Choose a clip text color:", self)
        layout.addWidget(self.clip_color_label)

        self.clip_color_button = self.parent.create_custom_button("Select Clip Text Color")
        self.clip_color_button.clicked.connect(lambda: self.open_color_dialog("clip", self.clip_color))
        layout.addWidget(self.clip_color_button)
        self.update_color_button_preview(self.clip_color_button, self.clip_color)

        self.back_tri_color_label = QLabel("Choose a back triangle color:", self)
        layout.addWidget(self.back_tri_color_label)

        self.back_tri_color_button = self.parent.create_custom_button("Select Back Tri Color")
        self.back_tri_color_button.clicked.connect(lambda: self.open_color_dialog("back_tri", self.back_tri_color))
        layout.addWidget(self.back_tri_color_button)
        self.update_color_button_preview(self.back_tri_color_button, self.back_tri_color)

        self.front_tri_color_label = QLabel("Choose a front triangle color:", self)
        layout.addWidget(self.front_tri_color_label)

        self.front_tri_color_button = self.parent.create_custom_button("Select Front Tri Color")
        self.front_tri_color_button.clicked.connect(lambda: self.open_color_dialog("front_tri", self.front_tri_color))
        layout.addWidget(self.front_tri_color_button)
        self.update_color_button_preview(self.front_tri_color_button, self.front_tri_color)

        self.apply_button = self.parent.create_custom_button("Apply")
        self.apply_button.clicked.connect(self.save_settings)
        layout.addWidget(self.apply_button)

        self.reset_button = self.parent.create_custom_button("Reset to Default")
        self.reset_button.clicked.connect(self.reset_settings)
        layout.addWidget(self.reset_button)

        back_button = self.parent.create_custom_button("Back")
        back_button.clicked.connect(lambda: self.parent.stack.setCurrentWidget(self.parent.main_page))
        layout.addWidget(back_button)

        self.setLayout(layout)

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

    def update_opacity_label(self, opacity_value_label, value):
        opacity_value_label.setText(f"{value}")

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

    def save_settings(self):
        """Gathers settings, saves them, and emits a signal."""
        variation_value = {
            "red": self.variation_input_red.value(),
            "green": self.variation_input_green.value(),
            "blue": self.variation_input_blue.value()
        }
        text_opacity_value = self.text_opacity_slider.value()

        settings = {
            "text_color": self.text_color.name(),
            "hover_color": self.hover_color.name(),
            "clip_color": self.clip_color.name(),
            "back_tri_color": self.back_tri_color.name(),
            "front_tri_color": self.front_tri_color.name(),
            "variation": variation_value,
            "text_opacity": text_opacity_value
        }
        self.save_n_load.save_setting("P3_colors", settings)

        self.parent.parent.parent.parent.apply_button_settings()

    def reset_settings(self):
        self.default_colors()
        
        self.text_opacity_slider.setValue(self.text_opacity)
        self.update_opacity_label(self.text_opacity_value_label, self.text_opacity)
        self.update_color_button_preview(self.text_color_button, self.text_color)
        self.update_color_button_preview(self.hover_color_button, self.hover_color)
        self.update_color_button_preview(self.clip_color_button, self.clip_color)
        self.update_color_button_preview(self.back_tri_color_button, self.back_tri_color)
        self.update_color_button_preview(self.front_tri_color_button, self.front_tri_color)
        self.variation_input_red.setValue(self.variation_red)
        self.variation_input_green.setValue(self.variation_green)
        self.variation_input_blue.setValue(self.variation_blue)

        self.save_settings()

    def load_settings(self):
        settings = self.save_n_load.load_settings()
        colors = settings.get("P3_colors", {})
        if colors:
            text_color = QColor(colors.get("text_color", "#28FFFF"))
            hover_color = QColor(colors.get("hover_color", "#000000"))
            clip_color = QColor(colors.get("clip_color", "#FF0000"))
            back_tri_color = QColor(colors.get("back_tri_color", "#DA51D1"))
            front_tri_color = QColor(colors.get("front_tri_color", "#FFFFFF"))
            variation = colors.get("variation", {"red": 30, "green": 50, "blue": 30})
            text_opacity = colors.get("text_opacity", 200)

            self.text_color = text_color
            self.hover_color = hover_color
            self.clip_color = clip_color
            self.back_tri_color = back_tri_color
            self.front_tri_color = front_tri_color
            self.text_opacity = text_opacity

            self.variation_input_red.setValue(variation["red"])
            self.variation_input_green.setValue(variation["green"])
            self.variation_input_blue.setValue(variation["blue"])

            self.text_opacity_slider.setValue(text_opacity)
            self.update_opacity_label(self.text_opacity_value_label, self.text_opacity)
            self.update_color_button_preview(self.text_color_button, text_color)
            self.update_color_button_preview(self.hover_color_button, hover_color)
            self.update_color_button_preview(self.clip_color_button, clip_color)
            self.update_color_button_preview(self.back_tri_color_button, back_tri_color)
            self.update_color_button_preview(self.front_tri_color_button, front_tri_color)
            