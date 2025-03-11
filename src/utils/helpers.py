from PySide6.QtGui import QColor, QPolygon
import random

def generate_variation_color(base_red, base_green, base_blue, variation_range):
    variation_red = random.randint(-variation_range, variation_range)
    variation_green = random.randint(-variation_range, variation_range)
    variation_blue = random.randint(-variation_range, 0)
    
    return QColor(
        base_red + variation_red,
        base_green + variation_green,
        base_blue + variation_blue,
        200  # opacity
    ) 

def calculate_text_position(painter, text):
    font_metrics = painter.fontMetrics()
    text_width = font_metrics.horizontalAdvance(text)
    text_height = font_metrics.height()
    x = -text_width // 2
    y = text_height // 3
    return x, y

def create_triangle_shape(points):
    return QPolygon(points)