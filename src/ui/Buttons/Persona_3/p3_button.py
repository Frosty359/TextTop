from PySide6.QtWidgets import QPushButton, QGraphicsOpacityEffect
from PySide6.QtGui import QColor, QFont, QPainter, QFontMetrics, QPainterPath
from PySide6.QtCore import QPropertyAnimation, QSize, QTimer, QPointF, Qt
from ui.utils.save_n_load_json import SaveNLoad
import random, math

class P3Button(QPushButton):
    def __init__(self, text, parent, game_menu):
        super().__init__(text, parent)

        self.game_menu = game_menu # Store reference to the GameMenu
        self.show_original_text = True # Tracks if text should be shown

        # Store original text & stops drawing the original text
        self.original_text = text
        self.setText("")

        self.default_color()
        self.default_size()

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

        # Create wave animation
        self.wave_offset = 0
        self.wave_strength = 0.15 # speed of the waves
        self.amplitude = 0.75  # Decrease amplitude for a more subtle effect
        self.frequency = 0.15  # Ripple frequency
        self.wave_update_frequency = 75  # Update frequency
        self.wave_timer = QTimer(self)
        self.wave_timer.timeout.connect(self.update_wave)
        #self.wave_timer.start(self.wave_update_frequency)
        self.save_n_load = SaveNLoad()
        self.load_settings()
    
    def default_color(self):
        # Generate a random color for the button
        self.base_text_color =  QColor(40, 255, 255)
        self.color_variation =  {
            "red": 30,
            "green": 50,
            "blue": 30
        }
        self.text_opacity = 200
        self.original_text_color = self.generate_color()
    
    def default_size(self):
        # Set font size explicitly to prevent small text
        self.font_size = 50
        self.hover_font_size = self.font_size * 1.3 # Increased font size on hover
        self.font = QFont("Roboto", self.font_size, QFont.Black)

        # Generate a random text rotation angle
        self.text_rotation_angle = random.uniform(-7, 7)

    def update_wave(self):
        self.wave_offset += self.wave_strength  
        self.update()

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

        painter.save()
        if self.show_original_text:
            painter.translate(self.width() / 2, self.height() / 2)
            painter.rotate(self.text_rotation_angle)
            painter.setFont(self.font)

            painter.setPen(self.original_text_color)
            painter.setBrush(self.original_text_color)
            
            font_metrics = painter.fontMetrics()
            text_width = font_metrics.horizontalAdvance(self.original_text)
            text_height = font_metrics.height()
            x = -text_width // 2
            y = text_height // 3
            #painter.drawText(x, y, self.original_text)
            
            # Generate the text path
            path = QPainterPath()
            path.addText(x, y, self.font, self.original_text)

            # Apply ripple effect to the text path
            distorted_path = self.distort_path(path)

            # Use composition mode to avoid overlapping
            painter.setCompositionMode(QPainter.CompositionMode_Source)
            painter.drawPath(distorted_path)
        painter.restore()
        
        super().paintEvent(event)

    def distort_path(self, path):
        """Distorts the given path to create a ripple/wave effect."""
        distorted_path = QPainterPath()
        
        for i in range(path.elementCount()):
            element = path.elementAt(i)
            x = element.x
            y = element.y + math.sin(self.wave_offset + x * self.frequency) * self.amplitude
            if element.isMoveTo():
                distorted_path.moveTo(x, y)
            elif element.isLineTo():
                distorted_path.lineTo(x, y)
            elif element.isCurveTo():
                ctrl1 = QPointF(element.x, element.y + math.sin(self.wave_offset + element.x * self.frequency) * self.amplitude)
                element = path.elementAt(i + 1)
                ctrl2 = QPointF(element.x, element.y + math.sin(self.wave_offset + element.x * self.frequency) * self.amplitude)
                element = path.elementAt(i + 2)
                end = QPointF(element.x, element.y + math.sin(self.wave_offset + element.x * self.frequency) * self.amplitude)
                distorted_path.cubicTo(ctrl1, ctrl2, end)
                i += 2

        # Ensure the text fills properly without missing areas
        distorted_path.setFillRule(Qt.WindingFill)
        
        return distorted_path
    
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
    
    def start_wave_animation(self):
        """Starts the wave animation."""
        self.wave_timer.start(self.wave_update_frequency)

    def stop_wave_animation(self):
        """Stops the wave animation."""
        self.wave_timer.stop()
    
    def load_settings(self):
        settings = self.save_n_load.load_settings()
        colors = settings.get("P3_colors", {})
        if colors:
            self.base_text_color = QColor(colors.get("text_color", "#28FFFF"))
            self.color_variation = colors.get("variation", {"red": 30, "green": 50, "blue": 30})
            self.text_opacity = colors.get("text_opacity", 200)
            self.original_text_color = self.generate_color()
            self.update()
    
        
        