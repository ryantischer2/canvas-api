"""
Canvas Engine - High-quality programmatic drawing with Cairo
"""
from .canvas import Canvas
from .elements import (
    Rect, Circle, Ellipse, Line, Path, Polygon,
    Text, Image, Group, Arc, Shapes
)
from .styles import (
    LinearGradient, RadialGradient, 
    Shadow, Color
)

__version__ = "0.1.0"
__all__ = [
    "Canvas",
    "Rect", "Circle", "Ellipse", "Line", "Path", "Polygon",
    "Text", "Image", "Group", "Arc",
    "LinearGradient", "RadialGradient", "Shadow", "Color"
]
