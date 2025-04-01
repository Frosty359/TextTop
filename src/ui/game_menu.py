from PySide6.QtWidgets import QWidget, QStackedWidget, QApplication
from PySide6.QtCore import QTimer, QPoint, QEvent, Qt, QEasingCurve
from PySide6.QtGui import QFontMetrics, QColor
from .settings_menu import SettingsMenu
from .Buttons.Persona_3.p3_button import P3Button
from .Buttons.Persona_3.p3_overlay import P3Overlay
import subprocess
import random

class GameMenu(QWidget):
    def __init__(self):
        super().__init__()

        self.submenus = {}  # Dictionary to store submenus

        # Dictionary to store original positions of buttons
        self.original_positions = {}

        # Track if buttons are hidden
        self.buttons_hidden = True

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

        # Install a global event filter to track mouse movement anywhere
        QApplication.instance().installEventFilter(self)

        # Initialize the settings menu
        self.settings_menu = SettingsMenu(self)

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
        
        delay = 0
        for button in reversed(self.main_menu_buttons):
            QTimer.singleShot(delay, lambda btn=button: self.animate_hide_button(btn))
            delay += 30  # Adjust the delay as needed

        self.buttons_hidden = True


    def animate_hide_button(self, button):
        """animates hiding a single button"""
        
        button.fade_animation.setStartValue(1) # Start fully visible
        button.fade_animation.setEndValue(0)   # End fully invisible
        button.fade_animation.setDuration(250)
        button.fade_animation.start()          # Start fade-out animation
        button.fade_animation.finished.connect(lambda btn=button: btn.setVisible(False)) # Hide when animation ends

        start_pos = self.original_positions[button] # Get original position
        end_pos = QPoint(start_pos.x(), start_pos.y() + 75) # Move slightly above
        button.position_animation.setStartValue(start_pos)
        button.position_animation.setEndValue(end_pos) # Move slightly below
        button.position_animation.setDuration(250)
        button.position_animation.setEasingCurve(QEasingCurve.InQuad) # Apply easing curve
        button.position_animation.start()

        button.stop_wave_animation()

    def show_buttons(self):
        """Shows all buttons when mouse moves."""
        if not self.buttons_hidden: # Prevent redundant calls
            return

        delay = 0
        for button in reversed(self.main_menu_buttons):
            QTimer.singleShot(delay, lambda btn=button: self.animate_show_button(btn))
            delay += 30  # Adjust the delay as needed

        self.buttons_hidden = False
    
    def animate_show_button(self, button):
        """animates showing a single button"""

        button.setVisible(True) # Ensure the button is visible before animation
        button.fade_animation.setStartValue(0)
        button.fade_animation.setEndValue(1)
        button.fade_animation.setDuration(250)
        button.fade_animation.start() # Start fade-in animation
        button.fade_animation.finished.connect(lambda btn=button: btn.setVisible(True))

        end_pos = self.original_positions[button] # get original position
        start_pos = QPoint(end_pos.x(), end_pos.y() - 75) # Move back to original position
        button.position_animation.setStartValue(start_pos)
        button.position_animation.setEndValue(end_pos) # Move button below
        button.position_animation.setDuration(250)
        button.position_animation.setEasingCurve(QEasingCurve.OutQuad) # Apply easing curve
        button.position_animation.start()

        button.start_wave_animation()

    def initUI(self):
        self.setWindowTitle("TextTop")
        self.setGeometry(50, 50, 800, 800)
        self.setWindowFlag(Qt.FramelessWindowHint # Remove window borders
                           | Qt.WindowStaysOnBottomHint) 
        self.setAttribute(Qt.WA_TranslucentBackground) # Make window background transparent
        self.setStyleSheet("background-color: rgba(0, 0, 0, 0.01);")  # Almost Fully transparent

        # Track menu history
        self.menu_history = []
        
        # Stack of menu pages
        self.stack = QStackedWidget(self)
        self.stack.setGeometry(self.rect())

        # Create the main menu
        self.main_menu = QWidget(self)
        self.main_menu.name = "Main_menu"
        self.stack.addWidget(self.main_menu)

        buttons = []
        self.main_menu_buttons = []
        self.create_menu(buttons, self.main_menu)
        # Store the current widget in the menu history
        self.menu_history.append(self.stack.currentWidget())

        self.stack.setCurrentWidget(self.main_menu)
    
    def update_game_menu_buttons(self, button_data):
        """Updates the buttons in the main menu based on the new settings."""
        # Clear existing buttons
        for button in self.main_menu_buttons:
            button.deleteLater()
        
        self.submenus = {} # resets submenus

        #print("button data in menu: ", button_data)

        def process_action(label, action):
            """Processes actions to correctly wrap them in lambdas."""
            if label == "Settings":
                return self.open_settings_menu
            elif label == "Exit":
                return self.close
            elif isinstance(action, str):  # Handle file paths
                #print("heres action: ", action)
                return lambda: subprocess.Popen(str(action))
            elif isinstance(action, list):  # Handle nested submenus
                return lambda: self.open_sub_menu([
                    (sub_label, process_action(sub_label, sub_action))
                    for sub_label, sub_action in action
                ])
            elif callable(action):  # If action is already callable
                return action
            else:
                #print(f"Unknown action type for {label}")
                return lambda: None

        # Process and convert button data
        #print("Button data:", button_data)
        new_button_data = [
            (label, process_action(label, action)) for label, action in button_data
        ]

        self.main_menu_buttons.clear()
        self.create_menu(new_button_data, self.main_menu)
        self.stack.setCurrentWidget(self.main_menu)
        
    def create_button(self, label, y_offset, action, parent):
        """Creates a TriangleButton, and dynamically positions it"""
        button = P3Button(label, parent, self)

        # Get the text width for dynamic positioning
        font_metrics = QFontMetrics(button.font)
        text_width = font_metrics.horizontalAdvance(label)
        left_variation = random.uniform(0, 1500 / (text_width / 7 + 1))
        x_position = ((self.width() - text_width) // 2) - left_variation # Center the button

        button.move(x_position, y_offset)
        button.setParent(parent)
        button.clicked.connect(action)
        
        button.show()
        button.setVisible(not self.buttons_hidden) # start hidden

        # Store the original position of the button
        self.original_positions[button] = button.pos()

        return button

    def create_menu(self, labels_actions, parent):
        """Creates a menu with buttons and sets their action using the create_button method."""
       
        y_start = 100
        y_increment = 45
        
        for i, (label, action) in enumerate(labels_actions):
            y_position = y_start + i * y_increment
            self.main_menu_buttons.append(self.create_button(label, y_position, action, parent))
    
    def open_sub_menu(self, new_menu_buttons):
        # Convert the new_menu_buttons list to a tuple to use as a dictionary key
        menu_key = tuple(label for label, action in new_menu_buttons)

        # Check if the submenu already exists
        if menu_key in self.submenus:
            submenu = self.submenus[menu_key]
            # Store the current widget in the menu history
            self.menu_history.append(self.stack.currentWidget())
            self.stack.setCurrentWidget(submenu)
            #print("previous menu found")
            #print(f"Switched to existing submenu: {submenu.name}")
            return

        # Otherwise, create a new submenu
        submenu = QWidget()
        submenu.menu_buttons = new_menu_buttons  # Store buttons in widget
        submenu.name = f"Submenu {self.stack.count()}"  # Assign a name to the submenu
        self.stack.addWidget(submenu)

        # Store the current widget in the menu history
        self.menu_history.append(self.stack.currentWidget())

        # Store the new submenu in the dictionary
        self.submenus[menu_key] = submenu

        # Create and add menu buttons inside the submenu
        self.create_menu(new_menu_buttons + [("Back", lambda: self.go_back())], submenu)
        #self.settings_menu.color_settings.apply_settings() need to find a way to change colors in settings menu
        self.stack.setCurrentWidget(submenu)
        #print(f"Created and switched to new submenu: {submenu.name}")


    def go_back(self):
        """Goes back to the previous menu in the stack."""
        if self.menu_history:
            previous_submenu = self.menu_history.pop()
            self.stack.setCurrentWidget(previous_submenu)
            #print(f"Switched back to submenu: {previous_submenu.name}")
            #print(self.menu_history)

    def open_settings_menu(self):
        """Opens the settings menu."""
        self.settings_menu.stack.setCurrentWidget(self.settings_menu.main_page)
        self.settings_menu.show()
    
    def apply_button_color(self, text_color, hover_color, clip_color, back_tri_color, front_tri_color, variation, opacity):
        """Applies the selected color, variation, and opacity to all buttons."""
        for button in self.main_menu_buttons:
            button.base_text_color = text_color
            button.color_variation = variation
            button.text_opacity = opacity
            button.original_text_color = button.generate_color()
            button.update()
        
        # Apply color settings to buttons in all submenus
        for menu_key, submenu in self.submenus.items():
            for button in submenu.findChildren(P3Button):
                button.base_text_color = text_color
                button.color_variation = variation
                button.text_opacity = opacity
                button.original_text_color = button.generate_color()
                button.update()
        
        #update overlay
        self.overlay.hover_text_color = hover_color
        self.overlay.clip_text_color = clip_color
        self.overlay.back_triangle_color = QColor(back_tri_color.red(), back_tri_color.green(), back_tri_color.blue(), 180)
        self.overlay.front_triangle_color = QColor(front_tri_color.red(), front_tri_color.green(), front_tri_color.blue(), 180)
        self.overlay.update()

    def reset_button_color(self):
        """Resets the button color to default."""
        for button in self.main_menu_buttons:
            button.base_text_color = QColor(40, 255, 255)
            button.color_variation = {
                "red": 30,
                "green": 50,
                "blue": 30
            }
            button.text_opacity = 200
            button.original_text_color = button.generate_color()
            button.update()
        
        #update overlay
        self.overlay.hover_text_color = QColor(0, 0, 0)
        self.overlay.clip_text_color = QColor(255, 0, 0)
        self.overlay.back_triangle_color = QColor(218, 81, 209, 180)
        self.overlay.front_triangle_color = QColor(255, 255, 255, 180)
        self.overlay.update()
    
    def update_window_properties(self, move_mode):
        """Updates the window properties based on move mode."""

        current_geometry = self.geometry()
        if move_mode:
            self.setWindowFlag(Qt.FramelessWindowHint, False)
            self.setAttribute(Qt.WA_TranslucentBackground, False)
            self.setStyleSheet("background-color: rgba(50, 50, 50, 1);")  # Fully opaque

            new_geometry = self.geometry() #updates geometry so buttons dont move when frameless
            offset_x = new_geometry.x() - current_geometry.x()
            offset_y = new_geometry.y() - current_geometry.y()
            self.setGeometry(current_geometry.adjusted(-offset_x, -offset_y, -offset_x, -offset_y))
        else:
            self.setWindowFlag(Qt.FramelessWindowHint, True)
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setStyleSheet("background-color: rgba(0, 0, 0, 0.01);")  # Almost fully transparent

            self.setGeometry(current_geometry) #resets geometry to the original
        self.show()  # Apply changes
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.stack.setGeometry(self.rect())

        """# Calculate new center position
        center_x = (self.stack.width() - 800) // 2 
        center_y = (self.stack.height() - 800) // 2

        # Update button positions dynamically
        for button in self.main_menu_buttons:
            button_x = center_x + self.original_positions[button].x()
            button_y = center_y + self.original_positions[button].y()
            button.move(button_x, button_y)"""
        
    def moveEvent(self, event):
        super().moveEvent(event)
        self.stack.setGeometry(self.rect())