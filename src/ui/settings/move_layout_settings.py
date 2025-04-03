from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QCheckBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.utils.save_n_load_json import SaveNLoad

class MoveSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent

        self.default_window_size = (50, 50, 800, 800)
        self.move_mode = False


        self.initUI()
        self.save_n_load = SaveNLoad()
        self.load_geometry_settings()

    def initUI(self):
        layout = QVBoxLayout()

        self.move_mode_check = QCheckBox("Enter move mode")
        self.move_mode_check.setFont(QFont("Arial", 14))  # Set font size to 14
        self.move_mode_check.setChecked(self.move_mode)
        self.move_mode_check.stateChanged.connect(self.toggle_move_mode)
        layout.addWidget(self.move_mode_check)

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

    def toggle_move_mode(self, state):
        self.move_mode = bool(state)
        self.parent.parent.update_window_properties(self.move_mode)

    def apply_settings(self):
        # Get the current geometry of the parent window
        window_geometry = self.parent.parent.geometry()
        settings = {
            "x": window_geometry.x(),
            "y": window_geometry.y(),
            "width": window_geometry.width(),
            "height": window_geometry.height(),
        }

        self.save_n_load.save_setting("window_geometry", settings)

        self.move_mode = False
        self.move_mode_check.setChecked(False)
    
    def reset_settings(self):

        self.move_mode = False
        self.move_mode_check.setChecked(False)
        self.parent.parent.setGeometry(*self.default_window_size)

        # Save the default settings to the JSON file
        default_settings = {
            "x": self.default_window_size[0],
            "y": self.default_window_size[1],
            "width": self.default_window_size[2],
            "height": self.default_window_size[3],
        }
        self.save_n_load.save_setting("window_geometry", default_settings)

    
    def load_geometry_settings(self):
        settings = self.save_n_load.load_settings()
        window_geometry = settings.get("window_geometry", {})
        if window_geometry:
            x = window_geometry.get("x", self.default_window_size[0])
            y = window_geometry.get("y", self.default_window_size[1])
            width = window_geometry.get("width", self.default_window_size[2])
            height = window_geometry.get("height", self.default_window_size[3])
            self.parent.parent.setGeometry(x, y, width, height)
