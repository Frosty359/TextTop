from PySide6.QtWidgets import QPushButton, QGraphicsOpacityEffect
from PySide6.QtGui import QColor, QFont, QPainter, QFontMetrics
from PySide6.QtCore import QPropertyAnimation, QSize
import random

class P3Button(QPushButton):
    def __init__(self, text, game_menu, base_text_color = None, color_variation = None, text_opacity = None):
        super().__init__(text)

        self.game_menu = game_menu # Store reference to the GameMenu
        self.show_original_text = True # Tracks if text should be shown

        # Store original text & stops drawing the original text
        self.original_text = text
        self.setText("")

        # Generate a random color for the button
        self.base_text_color = base_text_color if base_text_color else QColor(40, 255, 255)
        self.color_variation = color_variation if color_variation else {
            "red": 30,
            "green": 50,
            "blue": 30
        }
        self.text_opacity = text_opacity if text_opacity else 200
        self.original_text_color = self.generate_color()

        # Set font size explicitly to prevent small text
        self.font_size = 50
        self.hover_font_size = self.font_size * 1.3 # Increased font size on hover
        self.font = QFont("Roboto", self.font_size, QFont.Black)

        # Generate a random text rotation angle
        self.text_rotation_angle = random.uniform(-7, 7)

        # Set button style
        self.setStyleSheet("""
            QPushButton {
                border: none;
                padding: 15px;
                background-color: transparent;
            }
        """)

        # Add opacity effect
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(1)

        # Create fade animation
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(500)

        # Create position animation
        self.position_animation = QPropertyAnimation(self, b"pos")
        self.position_animation.setDuration(500)

    def enterEvent(self, event):
        """handles mouse enter event"""
        if self.game_menu.overlay:
            self.game_menu.overlay.setHoveredButton(self)

        self.show_original_text = False
        self.update()
        self.raise_()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """handles mouse leave event"""
        self.game_menu.overlay.setHoveredButton(None)
        self.show_original_text = True
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        """paints the text for the button"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setClipping(False)

        if self.show_original_text:
            painter.translate(self.width() / 2, self.height() / 2)
            painter.rotate(self.text_rotation_angle)
            painter.setFont(self.font)

            painter.setPen(self.original_text_color)
            font_metrics = painter.fontMetrics()
            text_width = font_metrics.horizontalAdvance(self.original_text)
            text_height = font_metrics.height()
            x = -text_width // 2
            y = text_height // 3
            painter.drawText(x, y, self.original_text)

        super().paintEvent(event)

    def sizeHint(self):
        """Provide a size hint for the button based on the text size"""
        font_metrics = QFontMetrics(self.font)
        text_width = font_metrics.horizontalAdvance(self.original_text)
        text_height = font_metrics.height()
        extra_padding = 5
        return QSize(text_width + extra_padding, text_height + extra_padding)
    
    def generate_color(self):
        """Generates a random color based on the base color and adds variation"""

        base_red = self.base_text_color.red()
        base_green = self.base_text_color.green()
        base_blue = self.base_text_color.blue()

        variation_red = random.randint(max(base_red - self.color_variation['red'], 0), min(base_red + self.color_variation['red'], 255))
        variation_green = random.randint(max(base_green - self.color_variation['green'], 0), min(base_green + self.color_variation['green'], 255))
        variation_blue = random.randint(max(base_blue - self.color_variation['blue'], 0), min(base_blue + self.color_variation['blue'], 255))

        return QColor(
            variation_red,
            variation_green,
            variation_blue,
            self.text_opacity
        )