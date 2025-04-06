from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QHBoxLayout, QSizePolicy, QPushButton, QDialog, QLineEdit, QCheckBox, QDialogButtonBox
from ui.Buttons.Persona_3.p3_settings_menu import ButtonSettingsMenu
from ui.utils.save_n_load_json import SaveNLoad
import os
import json

class PresetSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.save_n_load = SaveNLoad()
        self.initUI()
    
    def initUI(self):
         # Create horizontal layout for label + dropdown
        layout = QHBoxLayout()

        # Label for current preset
        self.preset_label = QLabel("Change Current Preset:", self)
        self.preset_label.setStyleSheet("color: white; font-size: 14px;")

        # Dropdown for selecting presets
        self.preset_dropdown = QComboBox(self)
        self.preset_dropdown.setStyleSheet("""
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

        # Load available presets (folders) and populate the dropdown
        self.load_presets()

        # Load and set the current preset from settings
        self.load_current_preset()

        # Connect dropdown change event
        self.preset_dropdown.currentIndexChanged.connect(self.change_preset)

        # Add widgets to horizontal layout
        layout.addWidget(self.preset_label)
        layout.addWidget(self.preset_dropdown)

        plus_button = QPushButton("+")
        plus_button.setFixedSize(30, 30)
        plus_button.clicked.connect(lambda: self.new_preset())
        layout.addWidget(plus_button)

        delete_button = QPushButton("X")
        delete_button.setFixedSize(30, 30)
        delete_button.clicked.connect(lambda: self.delete_preset())
        layout.addWidget(delete_button)
        
        self.setLayout(layout)
        self.setMaximumSize(1000,50)
  
    def load_presets(self):
        """Loads all folders from the config directory and populates the dropdown."""
        if os.path.exists(self.save_n_load.config_dir):
            json_files = [
            os.path.splitext(f)[0]
            for f in os.listdir(self.save_n_load.config_dir)
            if f.endswith('.json') and f != 'current_preset.json'
            ]
            
            self.preset_dropdown.addItems(json_files)
        else:
            print("Error: config folder not found!")

    def load_current_preset(self):
        """Loads the current selected preset from the settings."""
        settings = self.save_n_load.load_preset()
        current_preset = settings.get("current_preset", "")
        if current_preset in [self.preset_dropdown.itemText(i) for i in range(self.preset_dropdown.count())]:
            index = self.preset_dropdown.findText(current_preset)
            self.preset_dropdown.setCurrentIndex(index)
        else:
            self.preset_dropdown.setCurrentIndex(0)

    def change_preset(self):
        """Handles changing the preset when a new folder is selected."""
        selected_preset = self.preset_dropdown.currentText()
        self.save_n_load.save_preset("current_preset", selected_preset)
        self.parent.parent.reload_game_menu()
        self.parent.reload_settings_menu()
    
    def new_preset(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Preset")

        dialog_layout = QVBoxLayout(dialog)
        name_label = QLabel("Enter the name for the Preset:")
        name_input = QLineEdit()
        name_input.setPlaceholderText("Preset Name")

        copy_checkbox = QCheckBox("Copy Current Preset")
        copy_checkbox.setChecked(True)

        dialog_buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)

        dialog_layout.addWidget(name_label)
        dialog_layout.addWidget(name_input)
        dialog_layout.addWidget(copy_checkbox)
        dialog_layout.addWidget(dialog_buttons)

        dialog_buttons.accepted.connect(dialog.accept)
        dialog_buttons.rejected.connect(dialog.reject)

        if dialog.exec() != QDialog.Accepted:
            return  # Exit if canceled

        name = name_input.text().strip()
        if not name:
            return  # Exit if name is empty

        self.save_n_load.add_new_preset(name, copy_checkbox.isChecked())
        self.preset_dropdown.clear()
        self.load_presets()
        index = self.preset_dropdown.findText(name)
        self.preset_dropdown.setCurrentIndex(index)
    
    def delete_preset(self):
        self.save_n_load.delete_preset(self.preset_dropdown.currentText())
        self.preset_dropdown.clear()
        self.load_presets()
        self.preset_dropdown.setCurrentIndex(0)
