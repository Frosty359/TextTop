from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSpinBox, QHBoxLayout, QCheckBox, QDoubleSpinBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.utils.save_n_load_json import SaveNLoad

class AnimationSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_animations()
        
        self.save_n_load = SaveNLoad()
        self.initUI()
        self.load_settings()
    
    def default_animations(self):
        self.default_wave = (0.15, 0.75, 0.15, 75) #stength, amp, freq, update freq
        self.wave_switch = True


    def initUI(self):
        layout = QVBoxLayout()

        self.wave_switch_check = QCheckBox("Toggle Wave Animation")
        self.wave_switch_check.setFont(QFont("Arial", 14))  # Set font size to 14
        self.wave_switch_check.setChecked(self.wave_switch)
        self.wave_switch_check.stateChanged.connect(self.toggle_wave_switch)
        layout.addWidget(self.wave_switch_check)

        self.variation_label = QLabel("Set Wave settings (strength, amplitude, frequency, update frequency ms)", self)
        layout.addWidget(self.variation_label)

        wave_settings_layout = QHBoxLayout()
        self.wave_strength_input = QDoubleSpinBox(self)
        self.wave_strength_input.setRange(0.00, 10.00)
        self.wave_strength_input.setDecimals(2)
        self.wave_strength_input.setSingleStep(0.01)
        self.wave_strength_input.setValue(self.default_wave[0])
        wave_settings_layout.addWidget(self.wave_strength_input)

        self.wave_amplitude_input = QDoubleSpinBox(self)
        self.wave_amplitude_input.setRange(0.00, 10.00)
        self.wave_amplitude_input.setDecimals(2)
        self.wave_amplitude_input.setSingleStep(0.01)
        self.wave_amplitude_input.setValue(self.default_wave[1])
        wave_settings_layout.addWidget(self.wave_amplitude_input)

        self.wave_frequency_input = QDoubleSpinBox(self)
        self.wave_frequency_input.setRange(0.00, 10.00)
        self.wave_frequency_input.setDecimals(2)
        self.wave_frequency_input.setSingleStep(0.01)
        self.wave_frequency_input.setValue(self.default_wave[2])
        wave_settings_layout.addWidget(self.wave_frequency_input)

        self.wave_update_frequency_input = QSpinBox(self)
        self.wave_update_frequency_input.setRange(0, 1000)
        self.wave_update_frequency_input.setValue(self.default_wave[3])
        wave_settings_layout.addWidget(self.wave_update_frequency_input)

        layout.addLayout(wave_settings_layout)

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
    
    def toggle_wave_switch(self, state):
        self.wave_switch = bool(state)
    
    
    def save_settings(self):

        animation_settings = {"animations":{
            "wave switch": self.wave_switch,
            "wave strength":  self.wave_strength_input.value(),
            "wave amplitude": self.wave_amplitude_input.value(),
            "wave frequency": self.wave_frequency_input.value(),
            "wave update_frequency": self.wave_update_frequency_input.value()
        }}

        self.save_n_load.save_setting("P3 button", animation_settings)

        self.parent.parent.parent.parent.apply_button_settings()
    
    def reset_settings(self):
        self.default_animations()

        self.wave_switch_check.setChecked(self.wave_switch)
        self.wave_strength_input.setValue(self.default_wave[0])
        self.wave_amplitude_input.setValue(self.default_wave[1])
        self.wave_frequency_input.setValue(self.default_wave[2])
        self.wave_update_frequency_input.setValue(self.default_wave[3])

        self.save_settings()

    def load_settings(self):
        settings = self.save_n_load.load_settings()
        p3_settings = settings.get("P3 button", {})
        animations = p3_settings.get("animations", {})
        if animations:
            self.wave_switch = animations.get("wave switch", self.wave_switch)
            self.default_wave = (animations.get("wave strength", self.default_wave[0]), 
                animations.get("wave amplitude", self.default_wave[1]), 
                animations.get("wave frequency", self.default_wave[2]), 
                animations.get("wave update_frequency", self.default_wave[3]))
            
            self.wave_switch_check.setChecked(self.wave_switch)
            self.wave_strength_input.setValue(self.default_wave[0])
            self.wave_amplitude_input.setValue(self.default_wave[1])
            self.wave_frequency_input.setValue(self.default_wave[2])
            self.wave_update_frequency_input.setValue(self.default_wave[3])