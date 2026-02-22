"""
Styles - Colors, Gradients, Shadows, and Effects
"""
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Union
import math


def parse_color(color: str) -> Tuple[float, float, float, float]:
    """Parse hex color to RGBA tuple (0-1 range for Cairo)"""
    if color.startswith("#"):
        color = color[1:]
    
    if len(color) == 3:
        color = "".join([c * 2 for c in color])
    
    if len(color) == 6:
        r = int(color[0:2], 16) / 255
        g = int(color[2:4], 16) / 255
        b = int(color[4:6], 16) / 255
        return (r, g, b, 1.0)
    elif len(color) == 8:
        r = int(color[0:2], 16) / 255
        g = int(color[2:4], 16) / 255
        b = int(color[4:6], 16) / 255
        a = int(color[6:8], 16) / 255
        return (r, g, b, a)
    
    return (0, 0, 0, 1)


@dataclass
class Color:
    """Simple color wrapper"""
    value: str
    
    def rgba(self) -> Tuple[float, float, float, float]:
        return parse_color(self.value)
    
    @classmethod
    def from_rgb(cls, r: int, g: int, b: int) -> "Color":
        return cls(f"#{r:02x}{g:02x}{b:02x}")
    
    @classmethod
    def from_rgba(cls, r: int, g: int, b: int, a: int) -> "Color":
        return cls(f"#{r:02x}{g:02x}{b:02x}{a:02x}")


@dataclass
class ColorStop:
    """Color stop for gradients"""
    offset: float  # 0.0 to 1.0
    color: str


@dataclass
class LinearGradient:
    """Linear gradient fill"""
    x1: float
    y1: float
    x2: float
    y2: float
    stops: List[ColorStop] = field(default_factory=list)
    
    def add_stop(self, offset: float, color: str) -> "LinearGradient":
        self.stops.append(ColorStop(offset, color))
        return self
    
    @classmethod
    def horizontal(cls, colors: List[str], width: float = 100) -> "LinearGradient":
        """Create horizontal gradient from list of colors"""
        grad = cls(0, 0, width, 0)
        for i, color in enumerate(colors):
            grad.add_stop(i / max(len(colors) - 1, 1), color)
        return grad
    
    @classmethod
    def vertical(cls, colors: List[str], height: float = 100) -> "LinearGradient":
        """Create vertical gradient from list of colors"""
        grad = cls(0, 0, 0, height)
        for i, color in enumerate(colors):
            grad.add_stop(i / max(len(colors) - 1, 1), color)
        return grad
    
    @classmethod
    def diagonal(cls, colors: List[str], size: float = 100) -> "LinearGradient":
        """Create diagonal gradient"""
        grad = cls(0, 0, size, size)
        for i, color in enumerate(colors):
            grad.add_stop(i / max(len(colors) - 1, 1), color)
        return grad


@dataclass
class RadialGradient:
    """Radial gradient fill"""
    cx: float  # Center x
    cy: float  # Center y
    radius: float
    fx: Optional[float] = None  # Focal point x (defaults to cx)
    fy: Optional[float] = None  # Focal point y (defaults to cy)
    fr: float = 0  # Focal radius
    stops: List[ColorStop] = field(default_factory=list)
    
    def add_stop(self, offset: float, color: str) -> "RadialGradient":
        self.stops.append(ColorStop(offset, color))
        return self
    
    @classmethod
    def simple(cls, cx: float, cy: float, radius: float, 
               inner_color: str, outer_color: str) -> "RadialGradient":
        """Create simple two-color radial gradient"""
        grad = cls(cx, cy, radius)
        grad.add_stop(0, inner_color)
        grad.add_stop(1, outer_color)
        return grad


@dataclass
class Shadow:
    """Drop shadow effect"""
    offset_x: float = 3
    offset_y: float = 3
    blur: float = 5
    color: str = "#00000080"
    
    @classmethod
    def soft(cls, offset: float = 5) -> "Shadow":
        return cls(offset, offset, offset * 2, "#00000040")
    
    @classmethod
    def hard(cls, offset: float = 3) -> "Shadow":
        return cls(offset, offset, 0, "#000000aa")


@dataclass
class Stroke:
    """Stroke style"""
    color: str = "#000000"
    width: float = 1.0
    line_cap: str = "round"  # butt, round, square
    line_join: str = "round"  # miter, round, bevel
    dash: Optional[List[float]] = None


# Preset colors
class Colors:
    """Preset color palette"""
    # Basics
    WHITE = "#ffffff"
    BLACK = "#000000"
    RED = "#ff0000"
    GREEN = "#00ff00"
    BLUE = "#0000ff"
    YELLOW = "#ffff00"
    CYAN = "#00ffff"
    MAGENTA = "#ff00ff"
    
    # Material Design
    MD_RED = "#f44336"
    MD_PINK = "#e91e63"
    MD_PURPLE = "#9c27b0"
    MD_DEEP_PURPLE = "#673ab7"
    MD_INDIGO = "#3f51b5"
    MD_BLUE = "#2196f3"
    MD_CYAN = "#00bcd4"
    MD_TEAL = "#009688"
    MD_GREEN = "#4caf50"
    MD_LIME = "#cddc39"
    MD_YELLOW = "#ffeb3b"
    MD_AMBER = "#ffc107"
    MD_ORANGE = "#ff9800"
    MD_DEEP_ORANGE = "#ff5722"
    MD_BROWN = "#795548"
    MD_GREY = "#9e9e9e"
    
    # Skin tones
    SKIN_LIGHT = "#ffecd2"
    SKIN_MEDIUM = "#dbb896"
    SKIN_TAN = "#c49a6c"
    SKIN_BROWN = "#8d5524"
    SKIN_DARK = "#4a2c0f"
