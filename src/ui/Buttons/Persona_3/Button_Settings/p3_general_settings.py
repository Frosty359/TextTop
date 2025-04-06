from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSpinBox, QHBoxLayout, QCheckBox, QDoubleSpinBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.utils.save_n_load_json import SaveNLoad

class GeneralSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_general()
        
        self.save_n_load = SaveNLoad()
        self.initUI()
        self.load_settings()
    
    def default_general(self):
        self.font_size = 50
        self.hover_font_size_increase = 1.3 # Increased font size on hover
        self.font = QFont("Roboto", self.font_size, QFont.Black)

        self.text_rotation_angle = 7

        self.spacing = 45 # Spacing between text and button border
    
    def initUI(self):
        layout = QVBoxLayout()

        font_size_layout= QHBoxLayout()
        self.font_size_label = QLabel("Set Font Size:")
        font_size_layout.addWidget(self.font_size_label)

        self.font_size_input = QDoubleSpinBox(self)
        self.font_size_input.setRange(0, 999)
        self.font_size_input.setDecimals(0)
        self.font_size_input.setValue(self.font_size)
        font_size_layout.addWidget(self.font_size_input)

        layout.addLayout(font_size_layout)
    
        hover_size_increase_layout = QHBoxLayout()
        self.hover_increase_label = QLabel("Set Hover Font Size Increase:")
        hover_size_increase_layout.addWidget(self.hover_increase_label)

        self.hover_increase_input = QDoubleSpinBox(self)
        self.hover_increase_input.setRange(0.00, 10.00)
        self.hover_increase_input.setDecimals(2)
        self.hover_increase_input.setSingleStep(0.01)
        self.hover_increase_input.setValue(self.hover_font_size_increase)
        hover_size_increase_layout.addWidget(self.hover_increase_input)
        
        layout.addLayout(hover_size_increase_layout)

        text_angle_layout= QHBoxLayout()
        self.text_angle_label = QLabel("Set Text Angle:")
        text_angle_layout.addWidget(self.text_angle_label)
        
        self.text_angle_input = QDoubleSpinBox(self)
        self.text_angle_input.setRange(0.0, 45.0)
        self.text_angle_input.setDecimals(1)
        self.text_angle_input.setSingleStep(0.1)
        self.text_angle_input.setValue(self.text_rotation_angle)
        text_angle_layout.addWidget(self.text_angle_input)

        layout.addLayout(text_angle_layout)

        spacing_layout= QHBoxLayout()
        self.spacing_label = QLabel("Set Button Spacing:")
        spacing_layout.addWidget(self.spacing_label)
        
        self.spacing_input = QDoubleSpinBox(self)
        self.spacing_input.setRange(0, 999)
        self.spacing_input.setDecimals(0)
        self.spacing_input.setValue(self.spacing)
        spacing_layout.addWidget(self.spacing_input)

        layout.addLayout(spacing_layout)
        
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
    
    def save_settings(self):

        general_settings = {"general":{
            "font size": self.font_size_input.value(),
            "hover size increase": self.hover_increase_input.value(),
            "text angle": self.text_angle_input.value(),
            "spacing": self.spacing_input.value()
        }}

        self.save_n_load.save_setting("P3 button", general_settings)

        self.parent.parent.parent.parent.apply_button_settings()
    
    def reset_settings(self):
        self.default_general()

        self.font_size_input.setValue(self.font_size)
        self.hover_increase_input.setValue(self.hover_font_size_increase)
        self.text_angle_input.setValue(self.text_rotation_angle)
        self.spacing_input.setValue(self.spacing)

        self.save_settings()

    def load_settings(self):
        settings = self.save_n_load.load_settings()
        p3_settings = settings.get("P3 button", {})
        general = p3_settings.get("general", {})
        if general:
            self.font_size = general.get("font size", self.font_size)
            self.hover_font_size_increase = general.get("hover size increase", self.hover_font_size_increase)
            self.text_rotation_angle = general.get("text angle", self.text_rotation_angle)
            self.spacing = general.get("spacing", self.spacing)

            self.font_size_input.setValue(self.font_size)
            self.hover_increase_input.setValue(self.hover_font_size_increase)
            self.text_angle_input.setValue(self.text_rotation_angle)
            self.spacing_input.setValue(self.spacing)