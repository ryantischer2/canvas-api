"""
Elements - Drawable shapes and objects
"""
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Union, Any
from .styles import LinearGradient, RadialGradient, Shadow, Stroke, parse_color
import math


Fill = Union[str, LinearGradient, RadialGradient, None]


@dataclass
class Transform:
    """2D transformation"""
    translate_x: float = 0
    translate_y: float = 0
    rotate: float = 0  # Degrees
    scale_x: float = 1.0
    scale_y: float = 1.0
    origin_x: float = 0  # Rotation/scale origin
    origin_y: float = 0


@dataclass
class Element:
    """Base class for all drawable elements"""
    id: Optional[str] = None
    fill: Fill = None
    stroke: Optional[Union[str, Stroke]] = None
    stroke_width: float = 1.0
    opacity: float = 1.0
    shadow: Optional[Shadow] = None
    transform: Optional[Transform] = None
    
    def get_stroke(self) -> Optional[Stroke]:
        if self.stroke is None:
            return None
        if isinstance(self.stroke, Stroke):
            return self.stroke
        return Stroke(color=self.stroke, width=self.stroke_width)


@dataclass
class Rect(Element):
    """Rectangle"""
    x: float = 0
    y: float = 0
    width: float = 100
    height: float = 100
    corner_radius: float = 0  # For rounded corners


@dataclass
class Circle(Element):
    """Circle"""
    cx: float = 50
    cy: float = 50
    r: float = 50


@dataclass
class Ellipse(Element):
    """Ellipse"""
    cx: float = 50
    cy: float = 50
    rx: float = 50
    ry: float = 30


@dataclass
class Line(Element):
    """Line segment"""
    x1: float = 0
    y1: float = 0
    x2: float = 100
    y2: float = 100
    
    def __post_init__(self):
        # Lines don't have fill, only stroke
        if self.stroke is None:
            self.stroke = "#000000"


@dataclass
class Path(Element):
    """SVG-style path"""
    d: str = ""  # SVG path data
    
    @classmethod
    def from_points(cls, points: List[Tuple[float, float]], closed: bool = False, **kwargs) -> "Path":
        """Create path from list of points"""
        if not points:
            return cls(d="", **kwargs)
        
        d = f"M {points[0][0]} {points[0][1]}"
        for p in points[1:]:
            d += f" L {p[0]} {p[1]}"
        if closed:
            d += " Z"
        return cls(d=d, **kwargs)
    
    @classmethod
    def bezier(cls, start: Tuple[float, float], 
               control1: Tuple[float, float],
               control2: Tuple[float, float],
               end: Tuple[float, float], **kwargs) -> "Path":
        """Create cubic bezier curve"""
        d = f"M {start[0]} {start[1]} C {control1[0]} {control1[1]} {control2[0]} {control2[1]} {end[0]} {end[1]}"
        return cls(d=d, **kwargs)
    
    @classmethod
    def quadratic(cls, start: Tuple[float, float],
                  control: Tuple[float, float],
                  end: Tuple[float, float], **kwargs) -> "Path":
        """Create quadratic bezier curve"""
        d = f"M {start[0]} {start[1]} Q {control[0]} {control[1]} {end[0]} {end[1]}"
        return cls(d=d, **kwargs)


@dataclass
class Polygon(Element):
    """Polygon from list of points"""
    points: List[Tuple[float, float]] = field(default_factory=list)


@dataclass
class Arc(Element):
    """Arc or pie slice"""
    cx: float = 50
    cy: float = 50
    r: float = 50
    start_angle: float = 0  # Degrees
    end_angle: float = 90   # Degrees
    pie: bool = False  # If True, draw as pie slice


@dataclass 
class Text(Element):
    """Text element"""
    x: float = 0
    y: float = 0
    text: str = ""
    font_family: str = "sans-serif"
    font_size: float = 16
    font_weight: str = "normal"  # normal, bold
    font_style: str = "normal"  # normal, italic
    align: str = "left"  # left, center, right
    baseline: str = "top"  # top, middle, bottom
    
    def __post_init__(self):
        if self.fill is None:
            self.fill = "#000000"


@dataclass
class Image(Element):
    """Image element"""
    x: float = 0
    y: float = 0
    width: Optional[float] = None  # None = original size
    height: Optional[float] = None
    src: str = ""  # File path or URL
    fit: str = "contain"  # contain, cover, fill, none


@dataclass
class Group(Element):
    """Group of elements with shared transform"""
    children: List[Element] = field(default_factory=list)
    clip: Optional[Element] = None  # Clipping shape
    
    def add(self, *elements: Element) -> "Group":
        self.children.extend(elements)
        return self
    
    def __iter__(self):
        return iter(self.children)


# Shape factory functions for convenience
def rect(x: float, y: float, w: float, h: float, **kwargs) -> Rect:
    return Rect(x=x, y=y, width=w, height=h, **kwargs)

def circle(cx: float, cy: float, r: float, **kwargs) -> Circle:
    return Circle(cx=cx, cy=cy, r=r, **kwargs)

def ellipse(cx: float, cy: float, rx: float, ry: float, **kwargs) -> Ellipse:
    return Ellipse(cx=cx, cy=cy, rx=rx, ry=ry, **kwargs)

def line(x1: float, y1: float, x2: float, y2: float, **kwargs) -> Line:
    return Line(x1=x1, y1=y1, x2=x2, y2=y2, **kwargs)

def polygon(points: List[Tuple[float, float]], **kwargs) -> Polygon:
    return Polygon(points=points, **kwargs)

def text(x: float, y: float, content: str, **kwargs) -> Text:
    return Text(x=x, y=y, text=content, **kwargs)


# Preset shapes
class Shapes:
    """Factory for common shapes"""
    
    @staticmethod
    def star(cx: float, cy: float, outer_r: float, inner_r: float, 
             points: int = 5, **kwargs) -> Polygon:
        """Create a star shape"""
        pts = []
        for i in range(points * 2):
            angle = math.pi * i / points - math.pi / 2
            r = outer_r if i % 2 == 0 else inner_r
            pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        return Polygon(points=pts, **kwargs)
    
    @staticmethod
    def rounded_rect(x: float, y: float, w: float, h: float, 
                     radius: float, **kwargs) -> Rect:
        """Create rounded rectangle"""
        return Rect(x=x, y=y, width=w, height=h, corner_radius=radius, **kwargs)
    
    @staticmethod
    def arrow(x1: float, y1: float, x2: float, y2: float,
              head_size: float = 10, **kwargs) -> Group:
        """Create an arrow"""
        angle = math.atan2(y2 - y1, x2 - x1)
        head_angle = math.pi / 6  # 30 degrees
        
        # Arrow head points
        p1 = (x2 - head_size * math.cos(angle - head_angle),
              y2 - head_size * math.sin(angle - head_angle))
        p2 = (x2 - head_size * math.cos(angle + head_angle),
              y2 - head_size * math.sin(angle + head_angle))
        
        return Group(children=[
            Line(x1=x1, y1=y1, x2=x2, y2=y2, **kwargs),
            Polygon(points=[(x2, y2), p1, p2], fill=kwargs.get('stroke', '#000000'))
        ])
    
    @staticmethod
    def heart(cx: float, cy: float, size: float, **kwargs) -> Path:
        """Create a heart shape"""
        s = size / 2
        d = f"M {cx} {cy + s*0.7} "
        d += f"C {cx - s*1.2} {cy - s*0.2} {cx - s*0.7} {cy - s} {cx} {cy - s*0.3} "
        d += f"C {cx + s*0.7} {cy - s} {cx + s*1.2} {cy - s*0.2} {cx} {cy + s*0.7} Z"
        return Path(d=d, **kwargs)
    
    @staticmethod
    def speech_bubble(x: float, y: float, w: float, h: float,
                      tail_x: float, tail_y: float, **kwargs) -> Path:
        """Create a speech bubble"""
        r = min(w, h) * 0.1  # Corner radius
        # Simplified bubble path
        d = f"M {x + r} {y} "
        d += f"L {x + w - r} {y} Q {x + w} {y} {x + w} {y + r} "
        d += f"L {x + w} {y + h - r} Q {x + w} {y + h} {x + w - r} {y + h} "
        d += f"L {x + w*0.4} {y + h} L {tail_x} {tail_y} L {x + w*0.2} {y + h} "
        d += f"L {x + r} {y + h} Q {x} {y + h} {x} {y + h - r} "
        d += f"L {x} {y + r} Q {x} {y} {x + r} {y} Z"
        return Path(d=d, **kwargs)
