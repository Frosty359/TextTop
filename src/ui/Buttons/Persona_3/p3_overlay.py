from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QPropertyAnimation, QPoint, Property, Qt, QEasingCurve, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPolygon, QFont, QPainterPath, QTransform
from ui.utils.save_n_load_json import SaveNLoad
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

        # set colors for overlay
        self.default_colors()

        # Animation for text scaling effect
        self.text_animation = QPropertyAnimation(self, b"text_scale")
        self.text_animation.setDuration(100)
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
        self.pulse_timer.setInterval(750)
        self.pulse_timer.timeout.connect(self.pulse_animation.start)

        # Position offsets for triangle animations
        self._front_triangle_offset_x = 0.0
        self._front_triangle_offset_y = 0.0
        self._back_triangle_offset_x = 0.0
        self._back_triangle_offset_y = 0.0

        # Animation for front triangle position effect
        self.front_triangle_animation = QPropertyAnimation(self, b"front_triangle_offset")
        self.front_triangle_animation.setDuration(250)
        self.front_triangle_animation.setKeyValueAt(0, QPointF(30, -30))
        self.front_triangle_animation.setKeyValueAt(0.25, QPointF(-10, 10))
        self.front_triangle_animation.setKeyValueAt(0.5, QPointF(7, -7))
        self.front_triangle_animation.setKeyValueAt(0.75, QPointF(-5, 5))
        self.front_triangle_animation.setKeyValueAt(1, QPointF(0, 0))
        self.front_triangle_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.front_triangle_animation.setLoopCount(1)
        self.front_triangle_animation.finished.connect(self.start_back_triangle_animation)
        # Animation for back triangle position effect
        self.back_triangle_animation = QPropertyAnimation(self, b"back_triangle_offset")
        self.back_triangle_animation.setDuration(250)
        self.back_triangle_animation.setKeyValueAt(0, QPointF(-10, 10))
        self.back_triangle_animation.setKeyValueAt(0.25, QPointF(5, -5))
        self.back_triangle_animation.setKeyValueAt(0.5, QPointF(-3, 3))
        self.back_triangle_animation.setKeyValueAt(0.75, QPointF(2, -2))
        self.back_triangle_animation.setKeyValueAt(1, QPointF(0, 0))
        self.back_triangle_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.back_triangle_animation.setLoopCount(1)
        self.back_triangle_animation.finished.connect(self.on_triangle_animation_finished)
        
        # Flag to control back triangle visibility
        self.show_back_triangle = False
        self.move_front_triangle = True

        self.save_n_load = SaveNLoad()
        self.load_settings()

    def default_colors(self):
        self.opacity = 180
        self.front_triangle_color = QColor(255, 255, 255, self.opacity)
        self.back_triangle_color = QColor(218, 81, 209, self.opacity)
        self.hover_text_color = QColor(0, 0, 0)
        self.clip_text_color = QColor(255, 0, 0)

    def setHoveredButton(self, button):
        """Update the hovered button and trigger animation if needed."""
        if button != self.hovered_button:
            self.hovered_button = button
            if button: # If a button is hovered, start animations
                self.pulse_timer.start()
                self.pulse_animation.start()
                self.text_animation.start()
                self.show_back_triangle = False
                self.move_front_triangle = True
                self.front_triangle_animation.start()
            else: # Stop animations and reset size when hover ends
                self.pulse_timer.stop()
                self.pulse_animation.stop()
                self._back_triangle_scale = 1.0
                self.text_animation.stop()
                self._text_scale = 1.0
                self.front_triangle_animation.stop()
                self.back_triangle_animation.stop()
                self._front_triangle_offset_x = 0.0
                self._front_triangle_offset_y = 0.0
                self._back_triangle_offset_x = 0.0
                self._back_triangle_offset_y = 0.0
                self.show_back_triangle = False
                self.move_front_triangle = True
            self.update()
        
    def start_back_triangle_animation(self):
        """Start the back triangle animation."""
        self.show_back_triangle = True
        self.move_front_triangle = False
        self.back_triangle_animation.start()

    def on_triangle_animation_finished(self):
        """Callback when the triangle animation finishes."""
        
        self.show_back_triangle = True

    def get_front_triangle_offset(self):
        return QPointF(self._front_triangle_offset_x, self._front_triangle_offset_y)

    def set_front_triangle_offset(self, value):
        self._front_triangle_offset_x = value.x()
        self._front_triangle_offset_y = value.y()
        self.update()

    front_triangle_offset = Property(QPointF, get_front_triangle_offset, set_front_triangle_offset)

    def get_back_triangle_offset(self):
        return QPointF(self._back_triangle_offset_x, self._back_triangle_offset_y)

    def set_back_triangle_offset(self, value):
        self._back_triangle_offset_x = value.x()
        self._back_triangle_offset_y = value.y()
        self.update()

    back_triangle_offset = Property(QPointF, get_back_triangle_offset, set_back_triangle_offset)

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
                "tri_rotation": (self.hovered_button.text_rotation_angle) * random.uniform(-2.5, 2.5),
                "botL_x": random.uniform(0.15, 0.25), 
                "botL_y": random.uniform(-0.01, 0.02),
                "botR_x": random.uniform(0.02, 0.035),
                "botR_y": random.uniform(-0.005, 0.01),
                "topR_x": random.uniform(0.02, 0.075),
                "topR_y": random.uniform(0.005, 0.02)
            }

        rand_vals = self.triangle_positions[self.hovered_button]

        # Define front triangle shape
        frontTriangle = QPolygon([
            QPoint(button_rect.left() // 1.25, button_rect.bottom() * 1.01),
            QPoint(button_rect.right() * 1.07, button_rect.bottom() // 1.01),
            QPoint(button_rect.right() * 1.12, button_rect.top() // 1.01)
        ])

        # Define back triangle shape (offset)
        backTriangle = QPolygon([
            QPoint(button_rect.left() // (1.3 + rand_vals["botL_x"]), button_rect.bottom() * (1.01 + rand_vals["botL_y"])),
            QPoint(button_rect.right() * (1.07 + rand_vals["botR_x"]), button_rect.bottom() // (1.01 - rand_vals["botR_y"])),
            QPoint(button_rect.right() * (1.12 + rand_vals["topR_x"]), button_rect.top() // (1.01 + rand_vals["topR_y"]))
        ])

        # move orgin to center
        center_x = button_rect.center().x()
        center_y = button_rect.center().y()
        painter.translate(center_x, center_y)

        # Save painter state before applying triangle transformations
        painter.save()

        # Apply triangle offset
        if self.move_front_triangle:
            painter.translate(self._front_triangle_offset_x, self._front_triangle_offset_y)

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
        transformed_frontTriangle = transformed_frontTriangle.translated(self._front_triangle_offset_x, self._front_triangle_offset_y)  # Apply translation

        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))
        transformed_backTriangle = transformed_backTriangle.translated(self._back_triangle_offset_x, self._back_triangle_offset_y)  # Apply translation

        # Apply random rotation
        painter.rotate(rand_vals["tri_rotation"])

        # Move back so the triangle stays in place
        painter.translate(-center_x, -center_y)

        # Draw back triangle
        if self.show_back_triangle:
            painter.save()
            painter.translate(self._back_triangle_offset_x, self._back_triangle_offset_y)
            painter.setBrush(self.back_triangle_color) # Purple with transparency
            painter.setPen(Qt.NoPen)
            painter.drawPolygon(transformed_backTriangle)
            painter.restore()

        # Draw front triangle
        painter.setBrush(self.front_triangle_color) # White with transparency
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(frontTriangle)

        #re-position the triangle for clipping cause idk why it dont work
        scale_transform = QTransform()
        scale_transform.scale(self._back_triangle_scale, self._back_triangle_scale)
        transformed_backTriangle = scale_transform.map(transform.map(backTriangle))
        transformed_backTriangle = transformed_backTriangle.translated(self._back_triangle_offset_x, self._back_triangle_offset_y)  # Apply translation

        front_clip_path = QPainterPath()
        front_clip_path.addPolygon(transformed_frontTriangle)
      
        back_clip_path = QPainterPath()
        if self.show_back_triangle:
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
        painter.setPen(self.hover_text_color)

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
        painter.setPen(self.clip_text_color)
        painter.drawText(x, y, text)
    
    def load_settings(self):
        settings = self.save_n_load.load_settings()
        p3_settings = settings.get("P3 button", {})
        colors = p3_settings.get("colors", {})
        if colors:
            self.hover_text_color = QColor(colors.get("hover_color", "#000000"))
            self.clip_text_color = QColor(colors.get("clip_color", "#FF0000"))
            self.back_triangle_color = QColor(colors.get("back_tri_color", "#DA51D1"))
            self.back_triangle_color.setAlpha(self.opacity)
            self.front_triangle_color = QColor(colors.get("front_tri_color", "#FFFFFF"))
            self.front_triangle_color.setAlpha(self.opacity)
            
            self.update()