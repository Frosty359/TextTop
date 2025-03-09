from PySide6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout, QApplication, QGraphicsOpacityEffect
import subprocess
import random
from .p3_button import P3Button
from .p3_overlay import P3Overlay
from PySide6.QtCore import QTimer, QPoint, QEvent, Qt
from PySide6.QtGui import QFontMetrics

class GameMenu(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

        # Create the triangle overlay
        self.overlay = P3Overlay(self)
        self.overlay.show()

        #tracks mouse without clicks
        self.setMouseTracking(True)

        # Timer for hiding buttons after inactivity
        self.inactivity_timer = QTimer(self)
        self.inactivity_timer.setInterval(5000)
        self.inactivity_timer.timeout.connect(self.hide_buttons)
        self.inactivity_timer.start()

        # Track if buttons are hidden
        self.buttons_hidden = False

        # Install a global event filter to track mouse movement anywhere
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        """Captures global mouse movement events."""
        if event.type() == QEvent.MouseMove:
            self.mouseMoved()
        return super().eventFilter(obj, event)

    def mouseMoved(self):
        """Handles mouse movement to reset the inactivity timer and show buttons."""
        self.inactivity_timer.start() # Restart timer
        if self.buttons_hidden:
            self.show_buttons()

    def hide_buttons(self):
        """Hides all buttons after inactivity."""
        if self.buttons_hidden: # Prevent redundant calls
            return
        
        for button in self.main_menu_buttons:
            button.fade_animation.setStartValue(1) # Start fully visible
            button.fade_animation.setEndValue(0)   # End fully invisible
            button.fade_animation.start()          # Start fade-out animation
            button.fade_animation.finished.connect(lambda btn=button: btn.setVisible(False)) # Hide when animation ends

            start_pos = button.pos() # Get current position
            end_pos = QPoint(start_pos.x(), start_pos.y() + 50) # Move slightly above
            button.position_animation.setStartValue(start_pos)
            button.position_animation.setEndValue(end_pos) # Move slightly below
            button.position_animation.start()

        self.buttons_hidden = True
    
    def show_buttons(self):
        """Shows all buttons when mouse moves."""
        if not self.buttons_hidden: # Prevent redundant calls
            return
    
        for button in self.main_menu_buttons:
            button.setVisible(True) # Ensure the button is visible before animation
            button.fade_animation.setStartValue(0)
            button.fade_animation.setEndValue(1)
            button.fade_animation.start() # Start fade-in animation
            button.fade_animation.finished.connect(lambda btn=button: btn.setVisible(True))

            start_pos = button.pos() # Get current position
            end_pos = QPoint(start_pos.x(), start_pos.y() - 50) # Move back to original position
            button.position_animation.setStartValue(start_pos)
            button.position_animation.setEndValue(end_pos) # Move button below
            button.position_animation.start()

        self.buttons_hidden = False

    def initUI(self):
        self.setWindowTitle("TextTop")
        self.setGeometry(50, 50, 800, 800)
        self.setWindowFlag(Qt.FramelessWindowHint) # Remove window borders
        #self.setAttribute(Qt.WA_TranslucentBackground) # Make window background transparent

        # Stack of menu pages
        self.stack = QStackedWidget(self)
        self.stack.setGeometry(0, 0, 800, 800)

        # Create the main menu
        self.main_menu = QWidget(self)
        self.stack.addWidget(self.main_menu)

        self.create_main_menu()

        # Track menu history
        self.menu_history = []
        self.stack.setCurrentWidget(self.main_menu)

    def create_button(self, label, y_offset, action):
        """Creates a TriangleButton, dynamically positions it, and sets its action."""
        button = P3Button(label, self)

        # Get the text width for dynamic positioning
        font_metrics = QFontMetrics(button.font)
        text_width = font_metrics.horizontalAdvance(label)
        left_variation = random.uniform(0, 1500 / (text_width / 7 + 1))
        x_position = ((self.width() - text_width) // 2) - left_variation # Center the button

        button.move(x_position, y_offset)
        button.setParent(self.main_menu)
        button.clicked.connect(action)
        
        button.show()
        return button

    def create_main_menu(self):
        """Creates the main menu with buttons using the create_button method."""
        y_start = 100
        y_increment = 45
        labels_actions = [
            ("Browser", lambda: subprocess.Popen("C:\\Program Files\\Opera\\opera.exe")),
            ("Files", lambda: print("Open Files")),
            ("Adrenalin", lambda: print("Open Amd")),
            ("Games", lambda: print("Open games")),
            ("Discord", lambda: print("Open discord")),
            ("VsCode", lambda: print("Open vscode")),
            ("Uninstaller", lambda: print("Open revo")),
            ("Trash", lambda: print("Open trash")),
            ("Settings", lambda: print("Open settings")),
            ("System", lambda: print("Open system settings")),
            ("Exit", self.close)
        ]
        
        self.main_menu_buttons = []
        for i, (label, action) in enumerate(labels_actions):
            y_position = y_start + i * y_increment
            self.main_menu_buttons.append(self.create_button(label, y_position, action))