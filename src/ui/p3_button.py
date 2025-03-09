from PySide6.QtWidgets import QPushButton, QGraphicsOpacityEffect
from PySide6.QtGui import QColor, QFont, QPainter, QPolygon, QFontMetrics
from PySide6.QtCore import Qt, QPoint, QPropertyAnimation, QSize, QEasingCurve
import random

class P3Button(QPushButton):
    def __init__(self, text, game_menu):
        super().__init__(text)

        self.game_menu = game_menu
        self.show_original_text = True
        self.original_text = text
        self.setText("")

        base_red = 40
        base_green = 225
        base_blue = 255
        variation_red = random.randint(-30, 30)
        variation_green = random.randint(-50, 30)
        variation_blue = random.randint(-30, 0)

        self.original_text_color = QColor(
            base_red + variation_red,
            base_green + variation_green,
            base_blue + variation_blue,
            200,
        )

        self.font_size = 50
        self.hover_font_size = 65
        self.font = QFont("Roboto", self.font_size, QFont.Black)
        self.text_rotation_angle = random.uniform(-7, 7)

        self.setStyleSheet("""
            QPushButton {
                border: none;
                padding: 15px;
                background-color: transparent;
            }
        """)

        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(1)

        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(500)

        self.position_animation = QPropertyAnimation(self, b"pos")
        self.position_animation.setDuration(500)

    def enterEvent(self, event):
        if self.game_menu.overlay:
            self.game_menu.overlay.setHoveredButton(self)

        self.show_original_text = False
        self.update()
        self.raise_()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.game_menu.overlay.setHoveredButton(None)
        self.show_original_text = True
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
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
        font_metrics = QFontMetrics(self.font)
        text_width = font_metrics.horizontalAdvance(self.original_text)
        text_height = font_metrics.height()
        extra_padding = 5
        return QSize(text_width + extra_padding, text_height + extra_padding)