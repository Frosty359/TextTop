from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QPropertyAnimation, QPoint, Property, Qt, QEasingCurve, QTimer
from PySide6.QtGui import QPainter, QColor, QPolygon, QFont, QPainterPath, QTransform
import random

class P3Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents) # Let mouse events pass through
        self.setFixedSize(parent.size()) # Match parent size

        self.triangle_positions = {} # Store triangle positions per button
        self.hovered_button = None # Track which button is hovered

        # Scaling factor for text (default = 1.0, grows on paint)
        self._text_scale = 1.0

        # Animation for text scaling effect
        self.text_animation = QPropertyAnimation(self, b"text_scale")
        self.text_animation.setDuration(75)
        self.text_animation.setKeyValueAt(0, 1/1.3)
        self.text_animation.setKeyValueAt(0.5, 1.2)
        self.text_animation.setKeyValueAt(1, 1)
        self.text_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.text_animation.setLoopCount(1)

        # Scaling factor for back triangle (default = 1.0, grows on hover)
        self._back_triangle_scale = 1.0

        # Animation for back triangle pulsing effect
        self.pulse_animation = QPropertyAnimation(self, b"back_triangle_scale")
        self.pulse_animation.setDuration(300)
        self.pulse_animation.setKeyValueAt(0, 1)
        self.pulse_animation.setKeyValueAt(0.5, 1.05)
        self.pulse_animation.setKeyValueAt(1, 1)
        self.pulse_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.pulse_animation.setLoopCount(1)

        # Timer to repeat pulsing while hovered
        self.pulse_timer = QTimer(self)
        self.pulse_timer.setInterval(1000)
        self.pulse_timer.timeout.connect(self.pulse_animation.start)

    def setHoveredButton(self, button):
        """Update the hovered button and trigger animation if needed."""
        if button != self.hovered_button:
            self.hovered_button = button
            if button: # If a button is hovered, start animations
                self.pulse_timer.start()
                self.pulse_animation.start()
                self.text_animation.start()
            else: # Stop animations and reset size when hover ends
                self.pulse_timer.stop()
                self.pulse_animation.stop()
                self._back_triangle_scale = 1.0
                self.text_animation.stop()
                self._text_scale = 1.0
            self.update()

    def get_text_scale(self):
        return self._text_scale

    def set_text_scale(self, value):
        self._text_scale = value
        self.update()

    text_scale = Property(float, get_text_scale, set_text_scale)

    def get_back_triangle_scale(self):
        return self._back_triangle_scale

    def set_back_triangle_scale(self, value):
        self._back_triangle_scale = value
        self.update()

    back_triangle_scale = Property(float, get_back_triangle_scale, set_back_triangle_scale)

    def paintEvent(self, event):
        """Paints the triangles behind the hovered button."""
        if not self.hovered_button:
            return # Nothing to paint if no button is hovered
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        button_rect = self.hovered_button.geometry()

        # Store a fixed randoms for each button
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

        # Define front triangle shape
        frontTriangle = QPolygon([
            QPoint(button_rect.left() // 1.15, button_rect.bottom() * 1.01),
            QPoint(button_rect.right() * 1.0, button_rect.bottom() // 1.01),
            QPoint(button_rect.right() * 1.05, button_rect.top() // 1.01)
        ])

        # Define back triangle shape (offset)
        backTriangle = QPolygon([
            QPoint(button_rect.left() // (1.15 + rand_vals["botL_x"]), button_rect.bottom() * (1.01 + rand_vals["botL_y"])),
            QPoint(button_rect.right() * (1 + rand_vals["botR_x"]), button_rect.bottom() // (1.01 - rand_vals["botR_y"])),
            QPoint(button_rect.right() * (1.05 + rand_vals["topR_x"]), button_rect.top() // (1.01 + rand_vals["topR_y"]))
        ])

        # move orgin to center
        center_x = button_rect.center().x()
        center_y = button_rect.center().y()
        painter.translate(center_x, center_y)

        # Create a QTransform object to apply same transformations to clip path
        transform = QTransform()
        transform.rotate(rand_vals["tri_rotation"])
        transform.translate(-center_x, -center_y)

        # Scale backTriangle using animation factor
        scale_transform = QTransform()
        scale_transform.translate(center_x, center_y)
        scale_transform.rotate(-rand_vals["tri_rotation"])
        scale_transform.scale(self._back_triangle_scale, self._back_triangle_scale)

        # Apply the transformation to the frontTriangle polygon
        transformed_frontTriangle = transform.map(frontTriangle)
        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))

        painter.save()

        # Apply random rotation
        painter.rotate(rand_vals["tri_rotation"])

        # Move back so the triangle stays in place
        painter.translate(-center_x, -center_y)

        # Draw back triangle
        painter.setBrush(QColor(218, 81, 209, 180)) # Purple with transparency
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(transformed_backTriangle)

        # Draw front triangle
        painter.setBrush(QColor(255, 255, 255, 180)) # White with transparency
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(frontTriangle)

        #re-position the triangle for clipping cause idk why it dont work
        scale_transform = QTransform()
        scale_transform.scale(self._back_triangle_scale, self._back_triangle_scale)
        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))

        front_clip_path = QPainterPath()
        front_clip_path.addPolygon(transformed_frontTriangle)
        back_clip_path = QPainterPath()
        back_clip_path.addPolygon(transformed_backTriangle)
        merged_clip_path = front_clip_path.united(back_clip_path)

        painter.restore()

        # Enable clipping using the triangle shape
        painter.setClipPath(merged_clip_path)

        #Debug: Draw front triangle boundary for visibility
        """painter.setPen(QPen(Qt.yellow, 2, Qt.DashLine))  # Yellow dashed outline
        painter.drawPolygon(transformed_backTriangle)
        print("Front Triangle Points:", [p.toTuple() for p in transformed_backTriangle])
        print("Clip Path Bounding Box:", merged_clip_path.boundingRect())"""

        #Draw large text
        enlarged_font = QFont(self.hovered_button.font)  
        enlarged_font.setPointSize(self.hovered_button.hover_font_size * self._text_scale)  # Apply text scale factor

        painter.setFont(enlarged_font)
        painter.setPen(QColor(0, 0, 0))

        text = self.hovered_button.original_text
        font_metrics = painter.fontMetrics()
        text_width = font_metrics.horizontalAdvance(text)
        text_height = font_metrics.height()

        # Apply the same rotation as in P3Button
        painter.rotate(self.hovered_button.text_rotation_angle)

        # Adjust text position (since origin is now centered)
        x = -text_width // 2
        y = text_height // 3

        #draws black text
        painter.setClipping(False)
        painter.drawText(x, y, text)

        #draws red text
        painter.setClipping(True)
        painter.setPen(QColor(255, 0, 0))
        painter.drawText(x, y, text)