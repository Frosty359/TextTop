from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QPropertyAnimation, QPoint, Property, Qt, QEasingCurve, QTimer
from PySide6.QtGui import QPainter, QColor, QPolygon, QFont, QPainterPath, QTransform
import random

class P3Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFixedSize(parent.size())

        self.triangle_positions = {}
        self.hovered_button = None
        self._back_triangle_scale = 1.0

        self.pulse_animation = QPropertyAnimation(self, b"back_triangle_scale")
        self.pulse_animation.setDuration(300)
        self.pulse_animation.setKeyValueAt(0, 1)
        self.pulse_animation.setKeyValueAt(0.5, 1.05)
        self.pulse_animation.setKeyValueAt(1, 1)
        self.pulse_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.pulse_animation.setLoopCount(1)

        self.pulse_timer = QTimer(self)
        self.pulse_timer.setInterval(1000)
        self.pulse_timer.timeout.connect(self.pulse_animation.start)

    def setHoveredButton(self, button):
        if button != self.hovered_button:
            self.hovered_button = button
            if button:
                self.pulse_timer.start()
                self.pulse_animation.start()
            else:
                self.pulse_timer.stop()
                self.pulse_animation.stop()
                self._back_triangle_scale = 1.0
            self.update()

    def get_back_triangle_scale(self):
        return self._back_triangle_scale

    def set_back_triangle_scale(self, value):
        self._back_triangle_scale = value
        self.update()

    back_triangle_scale = Property(float, get_back_triangle_scale, set_back_triangle_scale)

    def paintEvent(self, event):
        if not self.hovered_button:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        button_rect = self.hovered_button.geometry()

        if self.hovered_button not in self.triangle_positions:
            self.triangle_positions[self.hovered_button] = {
                "tri_rotation": (self.hovered_button.text_rotation_angle) * random.uniform(-3, 3),
                "botL_x": random.uniform(0.05, 0.15), 
                "botL_y": random.uniform(-0.01, 0.02),
                "botR_x": random.uniform(0.01, 0.03),
                "botR_y": random.uniform(-0.005, 0.01),
                "topR_x": random.uniform(0.01, 0.07),
                "topR_y": random.uniform(0.005, 0.02)
            }

        rand_vals = self.triangle_positions[self.hovered_button]

        frontTriangle = QPolygon([
            QPoint(button_rect.left() // 1.15, button_rect.bottom() * 1.01),
            QPoint(button_rect.right() * 1.0, button_rect.bottom() // 1.01),
            QPoint(button_rect.right() * 1.05, button_rect.top() // 1.01)
        ])

        backTriangle = QPolygon([
            QPoint(button_rect.left() // (1.15 + rand_vals["botL_x"]), button_rect.bottom() * (1.01 + rand_vals["botL_y"])),
            QPoint(button_rect.right() * (1 + rand_vals["botR_x"]), button_rect.bottom() // (1.01 - rand_vals["botR_y"])),
            QPoint(button_rect.right() * (1.05 + rand_vals["topR_x"]), button_rect.top() // (1.01 + rand_vals["topR_y"]))
        ])

        center_x = button_rect.center().x()
        center_y = button_rect.center().y()
        painter.translate(center_x, center_y)

        transform = QTransform()
        transform.rotate(rand_vals["tri_rotation"])
        transform.translate(-center_x, -center_y)

        scale_transform = QTransform()
        scale_transform.translate(center_x, center_y)
        scale_transform.rotate(-rand_vals["tri_rotation"])
        scale_transform.scale(self._back_triangle_scale, self._back_triangle_scale)

        transformed_frontTriangle = transform.map(frontTriangle)
        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))

        painter.save()
        painter.rotate(rand_vals["tri_rotation"])
        painter.translate(-center_x, -center_y)

        painter.setBrush(QColor(218, 81, 209, 180))
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(transformed_backTriangle)

        painter.setBrush(QColor(255, 255, 255, 180))
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(frontTriangle)

        scale_transform = QTransform()
        scale_transform.scale(self._back_triangle_scale, self._back_triangle_scale)
        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))

        front_clip_path = QPainterPath()
        front_clip_path.addPolygon(transformed_frontTriangle)
        back_clip_path = QPainterPath()
        back_clip_path.addPolygon(transformed_backTriangle)
        merged_clip_path = front_clip_path.united(back_clip_path)

        painter.restore()
        painter.setClipPath(merged_clip_path)

        enlarged_font = QFont(self.hovered_button.font)  
        enlarged_font.setPointSize(self.hovered_button.hover_font_size)

        painter.setFont(enlarged_font)
        painter.setPen(QColor(0, 0, 0))

        text = self.hovered_button.original_text
        font_metrics = painter.fontMetrics()
        text_width = font_metrics.horizontalAdvance(text)
        text_height = font_metrics.height()

        painter.rotate(self.hovered_button.text_rotation_angle)

        x = -text_width // 2
        y = text_height // 3

        painter.setClipping(False)
        painter.drawText(x, y, text)

        painter.setClipping(True)
        painter.setPen(QColor(255, 0, 0))
        painter.drawText(x, y, text)