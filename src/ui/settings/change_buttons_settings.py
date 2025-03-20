from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QCheckBox, QHBoxLayout, QSpinBox, QLabel, QDoubleSpinBox, QListWidget, QFileDialog, QListWidgetItem, QInputDialog
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
import json
import os

SETTINGS_FILE = "C:/Users/max03/Downloads/VS Programs/TextTop/config/texttop_settings.json"

class ButtonSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_wave = (0.15, 0.75, 0.15, 75) #stength, amp, freq, update freq
        self.wave_switch = True

        self.buttons = [("Settings", print("settings")), ("Test", print("settings"))]

        self.initUI()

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

        # Button List Preview
        self.button_list = QListWidget()
        self.button_list.setDragDropMode(QListWidget.InternalMove)
        self.refresh_button_list()
        layout.addWidget(self.button_list)
        
        # Add Button
        add_button = QPushButton("Add Button")
        add_button.clicked.connect(self.add_button)
        layout.addWidget(add_button)

        self.apply_button = self.parent.create_custom_button("Apply")
        self.apply_button.clicked.connect(self.apply_settings)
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
    
    def add_button(self):
        # Step 1: Ask user for button name
        name, ok = QInputDialog.getText(self, "Button Name", "Enter the name for the button:")
        if not ok or not name.strip():
            return  # Exit if canceled or empty

        # Step 2: Ask user for file path
        file_path, ok = QFileDialog.getOpenFileName(self, "Select a File")
        if not ok or not file_path:
            return  # Exit if canceled

        # Step 3: Create a new list item with name and file path
        self.buttons.append((name, file_path))
         # Create and set data on QListWidgetItem
        item = QListWidgetItem(name)
        item.setData(Qt.UserRole, file_path)  # Store the file path
        self.button_list.addItem(item)
        self.refresh_button_list()
    
    def remove_button(self, item):
        row = self.button_list.row(item)
        self.button_list.takeItem(row)
        
    def refresh_button_list(self):
        self.button_list.clear()
        for name, path in self.buttons:
            item_widget = QWidget()
            item_layout = QHBoxLayout()
            
            label = QLabel(name)
            delete_button = QPushButton("X")
            delete_button.setFixedSize(15, 15)
            
            item = QListWidgetItem(self.button_list)
            item.setSizeHint(item_widget.sizeHint())

             # Store the file path in the item
            item.setData(Qt.UserRole, path)  # This ensures the file path is saved properly

            delete_button.clicked.connect(lambda _, i=item: self.remove_button(i))
            
            item_layout.addWidget(label)
            item_layout.addWidget(delete_button)
            item_layout.setContentsMargins(0, 0, 0, 0)
            
            item_widget.setLayout(item_layout)
            
            self.button_list.setItemWidget(item, item_widget)
    
    def apply_settings(self):
        wave_settings = {
            "strength":  self.wave_strength_input.value(),
            "amplitude": self.wave_amplitude_input.value(),
            "frequency": self.wave_frequency_input.value(),
            "update_frequency": self.wave_update_frequency_input.value()
        }

        button_data = []
        for i in range(self.button_list.count()):
            item = self.button_list.item(i)
            item_widget = self.button_list.itemWidget(item)
            if item_widget:
                label = item_widget.findChild(QLabel)  # Find the label inside the custom widget
                if label:
                    button_data.append((label.text(), item.data(Qt.UserRole)))  # Store label text and file path


        print(button_data)
        print(wave_settings)
        return

    def reset_settings(self):
        self.wave_switch = True
        self.wave_switch_check.setChecked(True)

        self.wave_strength_input.setValue(self.default_wave[0])
        self.wave_amplitude_input.setValue(self.default_wave[1])
        self.wave_frequency_input.setValue(self.default_wave[2])
        self.wave_update_frequency_input.setValue(self.default_wave[3])
        return