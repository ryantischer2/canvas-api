"""
Drawing API - Programmatic image generation via JSON descriptions
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, Union, List
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import io
import json
import math

# Enhanced text effects
from .text_effects import (
    draw_text_3d, draw_text_comic, draw_text_gradient,
    draw_grunge_texture, draw_halftone_overlay,
    draw_explosion_burst, draw_halftone_cloud, draw_speed_lines,
    draw_sunburst, draw_comic_awesome
)

# SVG import
from .svg_import import draw_svg

# Templates
from .templates import draw_template

# Patterns
from .patterns import draw_pattern
from enum import Enum

router = APIRouter(prefix="/api/draw", tags=["draw"])

# --- Asset Library ---
# In-memory asset storage (use Redis/DB for production)
_asset_library = {}


class Asset(BaseModel):
    id: str
    name: str
    type: str  # image, template, pattern, gradient
    data: Optional[str] = None  # Base64 for images, JSON for templates
    metadata: dict = {}


def get_asset(asset_id: str) -> Optional[dict]:
    """Retrieve an asset by ID"""
    return _asset_library.get(asset_id)


def save_asset(asset: Asset) -> str:
    """Save an asset and return its ID"""
    _asset_library[asset.id] = asset.model_dump()
    return asset.id


# --- Models ---

class GradientFill(BaseModel):
    gradient: List[str]  # List of colors for linear gradient
    angle: float = 0  # Gradient angle in degrees


class Transform(BaseModel):
    x: float = 0
    y: float = 0
    rotate: float = 0
    scale: float = 1.0


class BaseElement(BaseModel):
    id: Optional[str] = None
    type: str
    transform: Optional[Transform] = None
    opacity: float = 1.0


class RectElement(BaseElement):
    type: str = "rect"
    x: float
    y: float
    width: float
    height: float
    fill: Optional[Union[str, GradientFill]] = None
    stroke: Optional[str] = None
    stroke_width: float = 1


class CircleElement(BaseElement):
    type: str = "circle"
    cx: float
    cy: float
    r: float
    fill: Optional[Union[str, GradientFill]] = None
    stroke: Optional[str] = None
    stroke_width: float = 1


class LineElement(BaseElement):
    type: str = "line"
    x1: float
    y1: float
    x2: float
    y2: float
    stroke: str = "#000000"
    stroke_width: float = 1


class TextElement(BaseElement):
    type: str = "text"
    x: float
    y: float
    text: str
    font_size: int = 16
    font_family: str = "arial"
    fill: str = "#000000"
    align: str = "left"


class PixelsElement(BaseElement):
    type: str = "pixels"
    x: float
    y: float
    scale: int = 1
    data: List[List[Optional[str]]]  # 2D array of colors (null = transparent)


class GroupElement(BaseElement):
    type: str = "group"
    children: List[dict]  # Nested elements


class CanvasConfig(BaseModel):
    width: int = 800
    height: int = 600
    background: Optional[str] = "#ffffff"


class BlendMode(str, Enum):
    NORMAL = "normal"
    MULTIPLY = "multiply"
    SCREEN = "screen"
    OVERLAY = "overlay"
    SOFT_LIGHT = "soft_light"
    HARD_LIGHT = "hard_light"
    DIFFERENCE = "difference"
    ADD = "add"
    SUBTRACT = "subtract"
    DARKEN = "darken"
    LIGHTEN = "lighten"


class Layer(BaseModel):
    id: Optional[str] = None
    elements: List[dict] = []
    opacity: float = 1.0
    blend_mode: str = "normal"
    visible: bool = True
    filters: List[dict] = []  # Filters to apply to this layer


class DrawRequest(BaseModel):
    canvas: CanvasConfig
    elements: List[dict] = []  # Legacy single-layer support
    layers: List[Layer] = []   # New multi-layer support


class DrawResponse(BaseModel):
    success: bool
    message: str
    width: int
    height: int


# --- Drawing Functions ---

def parse_color(color: Union[str, None]) -> Optional[tuple]:
    """Parse hex color to RGB tuple"""
    if color is None:
        return None
    if color.startswith("#"):
        color = color[1:]
    if len(color) == 3:
        color = "".join([c*2 for c in color])
    if len(color) == 6:
        return tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
    if len(color) == 8:  # RGBA
        return tuple(int(color[i:i+2], 16) for i in (0, 2, 4, 6))
    return None


def draw_rect(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a rectangle with optional hand-drawn sketch effect.
    
    Props:
        sketch: if True, draws with wobbly hand-drawn lines
        wobble: randomness amount (0-1, default 0.3)
    """
    import random
    
    x, y = elem.get("x", 0), elem.get("y", 0)
    w, h = elem.get("width", 100), elem.get("height", 100)
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", False)
    
    if not sketch:
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=stroke, width=int(stroke_width))
        return
    
    # Hand-drawn sketch mode
    wobble = elem.get("wobble", 0.3)
    
    # Fill first if specified
    if fill:
        draw.rectangle([x, y, x + w, y + h], fill=fill)
    
    if stroke:
        # Draw four wobbly edges
        corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        
        for i in range(4):
            x1, y1 = corners[i]
            x2, y2 = corners[(i + 1) % 4]
            
            # Create wobbly line for this edge
            edge_len = math.sqrt((x2-x1)**2 + (y2-y1)**2)
            segments = max(3, int(edge_len / 10))
            
            points = []
            for j in range(segments + 1):
                t = j / segments
                px = x1 + t * (x2 - x1)
                py = y1 + t * (y2 - y1)
                
                if 0 < j < segments:
                    # Perpendicular wobble
                    dx, dy = x2 - x1, y2 - y1
                    ln = math.sqrt(dx*dx + dy*dy) or 1
                    perp_x, perp_y = -dy / ln, dx / ln
                    offset = random.gauss(0, wobble * stroke_width * 1.2)
                    px += perp_x * offset
                    py += perp_y * offset
                
                points.append((int(px), int(py)))
            
            for j in range(len(points) - 1):
                draw.line([points[j], points[j+1]], fill=stroke, width=int(stroke_width))


def draw_circle(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a circle with optional hand-drawn sketch effect.
    
    Props:
        sketch: if True, draws with wobbly hand-drawn outline
        wobble: randomness amount (0-1, default 0.3)
    """
    import random
    
    cx, cy = elem.get("cx", 0), elem.get("cy", 0)
    r = elem.get("r", 50)
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", False)
    
    if not sketch:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=stroke, width=int(stroke_width))
        return
    
    # Hand-drawn sketch mode
    wobble = elem.get("wobble", 0.3)
    
    # Fill first if specified
    if fill:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    
    if stroke:
        # Draw wobbly circle using points around circumference
        num_points = max(16, int(r * 0.8))
        points = []
        
        for i in range(num_points + 1):
            angle = 2 * math.pi * i / num_points
            # Base point on circle
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            
            # Add radial wobble
            if i < num_points:  # Don't wobble the closing point
                wobble_r = random.gauss(0, wobble * stroke_width * 1.5)
                px += wobble_r * math.cos(angle)
                py += wobble_r * math.sin(angle)
            
            points.append((int(px), int(py)))
        
        # Close the loop by matching first point
        points[-1] = points[0]
        
        # Draw connected segments
        for i in range(len(points) - 1):
            draw.line([points[i], points[i+1]], fill=stroke, width=int(stroke_width))


def draw_line(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a line with optional hand-drawn sketch effect.
    
    Props:
        x1, y1, x2, y2: line endpoints
        stroke: line color
        stroke_width: line thickness
        sketch: if True, adds hand-drawn wobble effect
        wobble: amount of randomness (0-1, default 0.3)
        segments: number of segments for sketch mode (default: auto)
        strokes: number of times to draw the line (1-3, creates "gone over" effect)
    """
    import random
    
    x1, y1 = elem.get("x1", 0), elem.get("y1", 0)
    x2, y2 = elem.get("x2", 100), elem.get("y2", 100)
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", False)
    num_strokes = min(3, max(1, elem.get("strokes", 1)))
    
    if not sketch:
        draw.line([x1, y1, x2, y2], fill=stroke, width=int(stroke_width))
        return
    
    # Hand-drawn sketch mode
    wobble = elem.get("wobble", 0.3)
    length = math.sqrt((x2-x1)**2 + (y2-y1)**2)
    segments = elem.get("segments", max(3, int(length / 8)))
    
    # Draw the line multiple times with variations for "gone over" effect
    for stroke_pass in range(num_strokes):
        # Slight offset for each pass
        pass_offset_x = random.gauss(0, stroke_width * 0.3) if stroke_pass > 0 else 0
        pass_offset_y = random.gauss(0, stroke_width * 0.3) if stroke_pass > 0 else 0
        
        # Generate wobbly points along the line
        points = []
        for i in range(segments + 1):
            t = i / segments
            # Base point on line
            px = x1 + t * (x2 - x1) + pass_offset_x
            py = y1 + t * (y2 - y1) + pass_offset_y
            
            # Add perpendicular wobble (less at endpoints)
            if 0 < i < segments:
                # Perpendicular direction
                dx, dy = x2 - x1, y2 - y1
                length_norm = math.sqrt(dx*dx + dy*dy) or 1
                perp_x, perp_y = -dy / length_norm, dx / length_norm
                
                # Random offset, scaled by wobble and stroke width
                offset = random.gauss(0, wobble * stroke_width * 1.5)
                px += perp_x * offset
                py += perp_y * offset
            
            points.append((int(px), int(py)))
        
        # Draw connected line segments
        for i in range(len(points) - 1):
            draw.line([points[i], points[i+1]], fill=stroke, width=int(stroke_width))


def draw_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw text with advanced features: gradients, shadows, outlines, letter spacing, rotation"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    text = elem.get("text", "")
    fill = elem.get("fill", "#000000")
    font_size = elem.get("font_size", 16)
    font_family = elem.get("font_family", "")
    letter_spacing = elem.get("letter_spacing", 0)
    line_height = elem.get("line_height", 1.2)
    align = elem.get("align", "left")  # left, center, right
    max_width = elem.get("max_width")  # For word wrap
    rotation = elem.get("rotation", 0)  # Rotation in degrees (clockwise)
    
    # Shadow settings
    shadow = elem.get("shadow")  # {"color": "#000000", "offset_x": 2, "offset_y": 2, "blur": 3}
    
    # Outline/stroke settings
    outline = elem.get("outline")  # {"color": "#ffffff", "width": 2}
    
    # Gradient fill
    gradient = elem.get("gradient")  # {"colors": ["#ff0000", "#0000ff"], "angle": 0}
    
    # Handle rotation by rendering to temp image first
    if rotation != 0:
        # Create a temp image large enough to hold rotated text
        temp_size = max(img.size[0], img.size[1]) * 2
        temp_img = Image.new("RGBA", (temp_size, temp_size), (0, 0, 0, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        
        # Draw text at center of temp image
        center = temp_size // 2
        elem_copy = elem.copy()
        elem_copy["x"] = center
        elem_copy["y"] = center
        elem_copy["rotation"] = 0  # Prevent recursion
        
        # Recursive call to draw non-rotated text on temp
        draw_text(temp_img, temp_draw, elem_copy)
        
        # Rotate around center
        rotated = temp_img.rotate(-rotation, resample=Image.BICUBIC, expand=False, center=(center, center))
        
        # Calculate paste position (original x,y should be the rotation center)
        paste_x = int(x - center)
        paste_y = int(y - center)
        
        # Composite onto main image
        img.paste(rotated, (paste_x, paste_y), rotated)
        return
    
    # Try to load a font
    font = None
    font_paths = [
        f"/System/Library/Fonts/{font_family}.ttf" if font_family else None,
        f"/System/Library/Fonts/{font_family}.ttc" if font_family else None,
        f"/System/Library/Fonts/Supplemental/{font_family}.ttf" if font_family else None,
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    
    for fp in font_paths:
        if fp:
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except:
                continue
    
    if font is None:
        font = ImageFont.load_default()
    
    # Word wrap if max_width specified
    if max_width:
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
    else:
        lines = text.split('\n')
    
    # Calculate total text dimensions
    actual_line_height = int(font_size * line_height)
    
    def draw_single_line(line_text, line_x, line_y):
        """Draw a single line of text with all effects"""
        
        # Calculate line width for alignment
        if letter_spacing > 0:
            # Manual letter spacing calculation
            line_width = sum(draw.textbbox((0, 0), c, font=font)[2] for c in line_text) + letter_spacing * (len(line_text) - 1)
        else:
            bbox = draw.textbbox((0, 0), line_text, font=font)
            line_width = bbox[2] - bbox[0]
        
        # Adjust x for alignment
        if align == "center" and max_width:
            line_x = x + (max_width - line_width) // 2
        elif align == "right" and max_width:
            line_x = x + max_width - line_width
        
        # Draw shadow first (behind text)
        if shadow:
            shadow_color = parse_color(shadow.get("color", "#000000"))
            offset_x = shadow.get("offset_x", 2)
            offset_y = shadow.get("offset_y", 2)
            blur_radius = shadow.get("blur", 0)
            
            if blur_radius > 0:
                # Create shadow on temp image, blur, then composite
                shadow_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
                shadow_draw = ImageDraw.Draw(shadow_img)
                _draw_text_chars(shadow_draw, line_text, line_x + offset_x, line_y + offset_y, 
                                font, shadow_color, letter_spacing)
                shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
                img.paste(shadow_img, (0, 0), shadow_img)
            else:
                _draw_text_chars(draw, line_text, line_x + offset_x, line_y + offset_y, 
                                font, shadow_color, letter_spacing)
        
        # Draw outline (stroke)
        if outline:
            outline_color = parse_color(outline.get("color", "#ffffff"))
            outline_width = int(outline.get("width", 2))
            
            for ox in range(-outline_width, outline_width + 1):
                for oy in range(-outline_width, outline_width + 1):
                    if ox != 0 or oy != 0:
                        _draw_text_chars(draw, line_text, line_x + ox, line_y + oy,
                                        font, outline_color, letter_spacing)
        
        # Draw main text
        if gradient:
            # Gradient text: render to temp, create gradient mask
            _draw_gradient_text(img, line_text, line_x, line_y, font, gradient, letter_spacing)
        else:
            text_color = parse_color(fill) if isinstance(fill, str) else fill
            _draw_text_chars(draw, line_text, line_x, line_y, font, text_color, letter_spacing)
    
    # Draw all lines
    current_y = y
    for line in lines:
        draw_single_line(line, x, current_y)
        current_y += actual_line_height


def _draw_text_chars(draw: ImageDraw.Draw, text: str, x: float, y: float, 
                     font, color, letter_spacing: int = 0):
    """Helper to draw text with optional letter spacing"""
    if letter_spacing <= 0:
        draw.text((x, y), text, fill=color, font=font)
    else:
        current_x = x
        for char in text:
            draw.text((current_x, y), char, fill=color, font=font)
            bbox = draw.textbbox((0, 0), char, font=font)
            current_x += (bbox[2] - bbox[0]) + letter_spacing


def _draw_gradient_text(img: Image.Image, text: str, x: float, y: float, 
                        font, gradient: dict, letter_spacing: int = 0):
    """Draw text with gradient fill"""
    import numpy as np
    
    colors = gradient.get("colors", ["#000000", "#ffffff"])
    angle = gradient.get("angle", 0)
    
    # Create text mask
    temp = Image.new("L", img.size, 0)
    temp_draw = ImageDraw.Draw(temp)
    _draw_text_chars(temp_draw, text, x, y, font, 255, letter_spacing)
    
    # Get text bounding box
    bbox = temp.getbbox()
    if not bbox:
        return
    
    # Create gradient
    gx, gy, gw, gh = bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]
    
    # Parse colors
    parsed_colors = [parse_color(c) for c in colors]
    
    # Create gradient image
    gradient_img = Image.new("RGBA", (gw, gh))
    angle_rad = math.radians(angle)
    cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
    
    for py in range(gh):
        for px in range(gw):
            # Project point onto gradient line
            proj = px * cos_a + py * sin_a
            max_proj = gw * abs(cos_a) + gh * abs(sin_a)
            t = proj / max_proj if max_proj else 0
            t = max(0, min(1, t))
            
            # Interpolate color
            segment = t * (len(parsed_colors) - 1)
            idx = int(segment)
            frac = segment - idx
            
            if idx >= len(parsed_colors) - 1:
                color = parsed_colors[-1]
            else:
                c1, c2 = parsed_colors[idx], parsed_colors[idx + 1]
                color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(3))
            
            gradient_img.putpixel((px, py), color + (255,))
    
    # Apply text mask to gradient
    text_region = temp.crop(bbox)
    gradient_img.putalpha(text_region)
    
    # Paste onto main image
    img.paste(gradient_img, (gx, gy), gradient_img)


def draw_text_path(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw text along a curved path (arc, bezier, or custom path)"""
    text = elem.get("text", "")
    font_size = elem.get("font_size", 16)
    fill = parse_color(elem.get("fill", "#000000"))
    path_type = elem.get("path_type", "arc")  # arc, bezier, circle
    letter_spacing = elem.get("letter_spacing", 2)
    
    # Load font
    font = None
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
        except:
            font = ImageFont.load_default()
    
    if path_type == "arc":
        # Arc path: text follows circular arc
        cx = elem.get("cx", 200)  # Center x
        cy = elem.get("cy", 200)  # Center y
        radius = elem.get("radius", 100)
        start_angle = math.radians(elem.get("start_angle", -90))  # Start from top
        
        # Calculate total arc length needed
        char_widths = []
        for char in text:
            bbox = draw.textbbox((0, 0), char, font=font)
            char_widths.append(bbox[2] - bbox[0])
        
        total_width = sum(char_widths) + letter_spacing * (len(text) - 1)
        arc_length = total_width
        angle_span = arc_length / radius if radius > 0 else 0
        
        # Draw each character along the arc
        current_angle = start_angle
        for i, char in enumerate(text):
            char_width = char_widths[i]
            
            # Position for this character
            char_x = cx + radius * math.cos(current_angle)
            char_y = cy + radius * math.sin(current_angle)
            
            # Create rotated character
            char_img = Image.new("RGBA", (font_size * 2, font_size * 2), (0, 0, 0, 0))
            char_draw = ImageDraw.Draw(char_img)
            char_draw.text((font_size // 2, font_size // 2), char, fill=fill, font=font)
            
            # Rotate character to follow path tangent
            rotation = math.degrees(current_angle) + 90
            char_img = char_img.rotate(-rotation, expand=True, resample=Image.Resampling.BICUBIC)
            
            # Paste onto main image
            paste_x = int(char_x - char_img.width // 2)
            paste_y = int(char_y - char_img.height // 2)
            img.paste(char_img, (paste_x, paste_y), char_img)
            
            # Advance angle for next character
            char_arc = (char_width + letter_spacing) / radius if radius > 0 else 0
            current_angle += char_arc
    
    elif path_type == "circle":
        # Full circle text
        cx = elem.get("cx", 200)
        cy = elem.get("cy", 200)
        radius = elem.get("radius", 100)
        
        # Evenly space characters around circle
        angle_step = 2 * math.pi / len(text) if text else 0
        
        for i, char in enumerate(text):
            angle = -math.pi / 2 + i * angle_step  # Start from top
            
            char_x = cx + radius * math.cos(angle)
            char_y = cy + radius * math.sin(angle)
            
            # Create and rotate character
            char_img = Image.new("RGBA", (font_size * 2, font_size * 2), (0, 0, 0, 0))
            char_draw = ImageDraw.Draw(char_img)
            char_draw.text((font_size // 2, font_size // 2), char, fill=fill, font=font)
            
            rotation = math.degrees(angle) + 90
            char_img = char_img.rotate(-rotation, expand=True, resample=Image.Resampling.BICUBIC)
            
            paste_x = int(char_x - char_img.width // 2)
            paste_y = int(char_y - char_img.height // 2)
            img.paste(char_img, (paste_x, paste_y), char_img)
    
    elif path_type == "wave":
        # Wavy text
        x = elem.get("x", 50)
        y = elem.get("y", 200)
        amplitude = elem.get("amplitude", 30)
        frequency = elem.get("frequency", 0.05)
        
        current_x = x
        for i, char in enumerate(text):
            bbox = draw.textbbox((0, 0), char, font=font)
            char_width = bbox[2] - bbox[0]
            
            # Calculate wave offset
            wave_y = y + amplitude * math.sin(frequency * current_x)
            
            draw.text((current_x, wave_y), char, fill=fill, font=font)
            current_x += char_width + letter_spacing
    
    elif path_type == "bezier":
        # Bezier curve path
        points = elem.get("points", [[50, 200], [150, 50], [250, 350], [350, 200]])
        
        if len(points) >= 4:
            p0, p1, p2, p3 = [points[i] for i in range(4)]
            
            # Calculate total path length (approximate)
            segments = 100
            path_points = []
            for i in range(segments + 1):
                t = i / segments
                # Cubic bezier formula
                x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
                y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
                path_points.append((x, y))
            
            # Calculate cumulative path lengths
            path_lengths = [0]
            for i in range(1, len(path_points)):
                dx = path_points[i][0] - path_points[i-1][0]
                dy = path_points[i][1] - path_points[i-1][1]
                path_lengths.append(path_lengths[-1] + math.sqrt(dx*dx + dy*dy))
            
            total_length = path_lengths[-1]
            
            # Place characters along path
            current_dist = 0
            for char in text:
                bbox = draw.textbbox((0, 0), char, font=font)
                char_width = bbox[2] - bbox[0]
                
                # Find position on path
                for i in range(len(path_lengths) - 1):
                    if path_lengths[i] <= current_dist <= path_lengths[i+1]:
                        # Interpolate position
                        t = (current_dist - path_lengths[i]) / (path_lengths[i+1] - path_lengths[i]) if path_lengths[i+1] != path_lengths[i] else 0
                        px = path_points[i][0] + t * (path_points[i+1][0] - path_points[i][0])
                        py = path_points[i][1] + t * (path_points[i+1][1] - path_points[i][1])
                        
                        # Calculate tangent angle
                        dx = path_points[i+1][0] - path_points[i][0]
                        dy = path_points[i+1][1] - path_points[i][1]
                        angle = math.atan2(dy, dx)
                        
                        # Draw rotated character
                        char_img = Image.new("RGBA", (font_size * 2, font_size * 2), (0, 0, 0, 0))
                        char_draw = ImageDraw.Draw(char_img)
                        char_draw.text((font_size // 2, font_size // 2), char, fill=fill, font=font)
                        char_img = char_img.rotate(-math.degrees(angle), expand=True, resample=Image.Resampling.BICUBIC)
                        
                        paste_x = int(px - char_img.width // 2)
                        paste_y = int(py - char_img.height // 2)
                        img.paste(char_img, (paste_x, paste_y), char_img)
                        break
                
                current_dist += char_width + letter_spacing


def draw_text_box(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw text centered in a box - convenient helper for captions/labels.
    
    Props:
        x, y: top-left corner of box
        width, height: box dimensions
        text: text to display (can include \\n for multiple lines)
        font_size: text size (default 14)
        font_family: font name (default "Comic Sans MS")
        fill: text color (default black)
        bg: background color (default "#f5f5dc" / beige)
        stroke: border color (default black)
        stroke_width: border width (default 1)
        padding: inner padding (default 5)
        valign: vertical align - "top", "center", "bottom" (default "center")
    """
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 100)
    height = elem.get("height", None)  # Auto-calculate if not provided
    text = elem.get("text", "")
    font_size = elem.get("font_size", 14)
    font_family = elem.get("font_family", "Comic Sans MS")
    fill = parse_color(elem.get("fill", "#000000"))
    bg = parse_color(elem.get("bg", "#f5f5dc"))
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 1)
    padding = elem.get("padding", 5)
    valign = elem.get("valign", "center")
    
    # Load font
    font = None
    font_paths = [
        f"/System/Library/Fonts/{font_family}.ttf",
        f"/System/Library/Fonts/{font_family}.ttc",
        f"/System/Library/Fonts/Supplemental/{font_family}.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for fp in font_paths:
        try:
            font = ImageFont.truetype(fp, font_size)
            break
        except:
            continue
    if font is None:
        font = ImageFont.load_default()
    
    # Split text into lines
    lines = text.split('\n')
    line_height = font_size + 4
    
    # Calculate height if not provided
    if height is None:
        height = len(lines) * line_height + padding * 2
    
    # Draw background box
    draw.rectangle([x, y, x + width, y + height], fill=bg, outline=stroke, width=stroke_width)
    
    # Calculate vertical starting position
    total_text_height = len(lines) * line_height
    if valign == "center":
        text_y = y + (height - total_text_height) // 2
    elif valign == "bottom":
        text_y = y + height - total_text_height - padding
    else:  # top
        text_y = y + padding
    
    # Draw each line centered horizontally
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        text_x = x + (width - line_width) // 2
        draw.text((text_x, text_y), line, fill=fill, font=font)
        text_y += line_height


def draw_highlighter(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a highlighter stroke effect - semi-transparent with rough edges.
    
    Props:
        x1, y1, x2, y2: line endpoints
        width: highlighter width (default 20)
        color: highlighter color (default yellow)
        opacity: transparency 0-1 (default 0.4)
        wobble: edge roughness (default 0.3)
    """
    import random
    
    x1 = elem.get("x1", 0)
    y1 = elem.get("y1", 0)
    x2 = elem.get("x2", 100)
    y2 = elem.get("y2", 0)
    width = elem.get("width", 20)
    color = elem.get("color", "#ffff00")
    opacity = elem.get("opacity", 0.4)
    wobble = elem.get("wobble", 0.3)
    
    # Parse color
    rgb = parse_color(color)
    if rgb:
        r, g, b = rgb[:3]
    else:
        r, g, b = 255, 255, 0
    
    # Create semi-transparent overlay
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    
    # Calculate direction and perpendicular
    dx, dy = x2 - x1, y2 - y1
    length = math.sqrt(dx*dx + dy*dy) or 1
    
    # Unit perpendicular vector
    perp_x, perp_y = -dy / length, dx / length
    
    # Draw multiple passes for highlighter effect
    alpha = int(255 * opacity * 0.3)  # Reduced alpha per pass
    
    for pass_num in range(5):
        # Offset each pass slightly
        offset = (pass_num - 2) * (width / 8)
        
        points = []
        segments = max(5, int(length / 10))
        
        for i in range(segments + 1):
            t = i / segments
            px = x1 + t * dx + perp_x * offset
            py = y1 + t * dy + perp_y * offset
            
            # Add wobble to edges
            if 0 < i < segments:
                px += random.gauss(0, wobble * width * 0.1)
                py += random.gauss(0, wobble * width * 0.1)
            
            points.append((int(px), int(py)))
        
        # Draw thick line for this pass
        for i in range(len(points) - 1):
            overlay_draw.line(
                [points[i], points[i+1]], 
                fill=(r, g, b, alpha), 
                width=int(width / 3)
            )
    
    # Composite onto image
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay))


def draw_eraser_smudge(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an eraser smudge mark - lightened area with texture.
    
    Props:
        x, y: center position
        width, height: smudge size
        intensity: how much to lighten 0-1 (default 0.5)
        texture: amount of texture variation (default 0.4)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", 60)
    height = elem.get("height", 30)
    intensity = elem.get("intensity", 0.5)
    texture = elem.get("texture", 0.4)
    
    # Sample the paper color (approximate as light gray)
    paper_r, paper_g, paper_b = 248, 246, 240
    
    # Draw smudged area with texture
    for _ in range(int(width * height * 0.3)):
        # Random position within elliptical area
        angle = random.random() * 2 * math.pi
        r_x = random.random() * width / 2
        r_y = random.random() * height / 2
        
        px = int(x + r_x * math.cos(angle))
        py = int(y + r_y * math.sin(angle))
        
        # Lighten effect with variation
        light = intensity * (0.7 + random.random() * 0.3)
        
        # Smudge color (lighter than paper with gray tint)
        smudge_color = (
            min(255, int(paper_r + (255 - paper_r) * light * 0.5)),
            min(255, int(paper_g + (255 - paper_g) * light * 0.5)),
            min(255, int(paper_b + (255 - paper_b) * light * 0.5))
        )
        
        # Draw small marks
        size = random.randint(1, 3)
        draw.ellipse([px - size, py - size, px + size, py + size], fill=smudge_color)
    
    # Add some darker streaks for eraser residue
    for _ in range(int(width * 0.1)):
        sx = x + random.gauss(0, width / 4)
        sy = y + random.gauss(0, height / 4)
        streak_len = random.randint(5, 15)
        angle = random.random() * math.pi  # Mostly horizontal
        ex = sx + streak_len * math.cos(angle)
        ey = sy + streak_len * math.sin(angle) * 0.3
        
        residue_color = (
            paper_r - random.randint(10, 30),
            paper_g - random.randint(10, 30),
            paper_b - random.randint(10, 30)
        )
        draw.line([(sx, sy), (ex, ey)], fill=residue_color, width=1)


def draw_coffee_stain(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a coffee ring stain effect.
    
    Props:
        cx, cy: center position
        radius: stain radius (default 40)
        intensity: darkness 0-1 (default 0.3)
        ring_only: if True, just the ring; False includes interior (default True)
        drip: add a drip trail (default False)
        drip_angle: angle of drip in degrees (default 180, pointing down)
    """
    import random
    
    cx = elem.get("cx", 100)
    cy = elem.get("cy", 100)
    radius = elem.get("radius", 40)
    intensity = elem.get("intensity", 0.3)
    ring_only = elem.get("ring_only", True)
    drip = elem.get("drip", False)
    drip_angle = elem.get("drip_angle", 180)
    
    # Coffee brown color with variation
    base_r, base_g, base_b = 139, 90, 43
    
    # Draw the ring
    ring_width = int(radius * 0.15)
    
    for r in range(int(radius - ring_width), int(radius + ring_width)):
        # Intensity falls off from the ring center
        dist_from_ring = abs(r - radius)
        ring_intensity = intensity * (1 - dist_from_ring / ring_width)
        
        num_points = int(2 * math.pi * r * 0.5)
        for _ in range(num_points):
            angle = random.random() * 2 * math.pi
            
            # Wobble the radius for organic look
            wobbled_r = r + random.gauss(0, 2)
            
            px = int(cx + wobbled_r * math.cos(angle))
            py = int(cy + wobbled_r * math.sin(angle))
            
            # Vary the color
            var = random.randint(-20, 20)
            alpha = ring_intensity * (0.5 + random.random() * 0.5)
            
            stain_color = (
                max(0, min(255, int(base_r + var))),
                max(0, min(255, int(base_g + var - 10))),
                max(0, min(255, int(base_b + var - 20)))
            )
            
            draw.point((px, py), fill=stain_color)
    
    # Interior stain if not ring_only
    if not ring_only:
        for _ in range(int(radius * radius * 0.1)):
            angle = random.random() * 2 * math.pi
            r = random.random() * (radius - ring_width)
            
            px = int(cx + r * math.cos(angle))
            py = int(cy + r * math.sin(angle))
            
            interior_intensity = intensity * 0.3 * random.random()
            var = random.randint(-15, 15)
            
            stain_color = (
                max(0, min(255, int(base_r + var + 30))),
                max(0, min(255, int(base_g + var + 20))),
                max(0, min(255, int(base_b + var + 10)))
            )
            
            draw.point((px, py), fill=stain_color)
    
    # Drip trail
    if drip:
        drip_rad = math.radians(drip_angle)
        drip_length = radius * random.uniform(1.5, 3)
        
        # Starting point on the ring
        start_x = cx + radius * math.cos(drip_rad)
        start_y = cy + radius * math.sin(drip_rad)
        
        # Drip path
        for i in range(int(drip_length)):
            t = i / drip_length
            
            # Drip narrows as it goes
            drip_width = ring_width * (1 - t * 0.7)
            
            # Position along drip
            dx = start_x + i * math.cos(drip_rad) + random.gauss(0, 2)
            dy = start_y + i * math.sin(drip_rad)
            
            # Fade out
            drip_intensity = intensity * (1 - t * 0.5) * random.random()
            
            for _ in range(int(drip_width * 2)):
                px = int(dx + random.gauss(0, drip_width / 2))
                py = int(dy + random.gauss(0, drip_width / 4))
                
                var = random.randint(-20, 10)
                stain_color = (
                    max(0, min(255, int(base_r + var))),
                    max(0, min(255, int(base_g + var - 10))),
                    max(0, min(255, int(base_b + var - 15)))
                )
                
                draw.point((px, py), fill=stain_color)


def draw_sketch_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw hand-drawn looking text with slight wobble on each character.
    
    Props:
        x, y: position
        text: the text to draw
        font_size: size (default 24)
        font_family: font name (default "")
        fill: text color (default black)
        wobble: amount of position/rotation variation (0-1, default 0.3)
        baseline_wobble: vertical variation for baseline (default True)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    text = elem.get("text", "")
    font_size = elem.get("font_size", 24)
    font_family = elem.get("font_family", "")
    fill = parse_color(elem.get("fill", "#000000"))
    wobble = elem.get("wobble", 0.3)
    baseline_wobble = elem.get("baseline_wobble", True)
    
    # Load font
    font = None
    font_paths = [
        f"/System/Library/Fonts/{font_family}.ttf" if font_family else None,
        f"/System/Library/Fonts/{font_family}.ttc" if font_family else None,
        f"/System/Library/Fonts/Supplemental/{font_family}.ttf" if font_family else None,
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    
    for fp in font_paths:
        if fp:
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except:
                continue
    
    if font is None:
        font = ImageFont.load_default()
    
    # Draw each character with variation
    current_x = x
    for char in text:
        if char == ' ':
            # Space - just advance
            bbox = draw.textbbox((0, 0), ' ', font=font)
            current_x += (bbox[2] - bbox[0]) + random.gauss(0, wobble * 2)
            continue
        
        # Random offsets for hand-drawn effect
        offset_x = random.gauss(0, wobble * font_size * 0.05)
        offset_y = random.gauss(0, wobble * font_size * 0.08) if baseline_wobble else 0
        
        # Slight size variation
        size_var = 1 + random.gauss(0, wobble * 0.05)
        
        # Draw character
        char_x = current_x + offset_x
        char_y = y + offset_y
        
        # For more variation, could render to temp and rotate slightly
        # For now, just position wobble
        draw.text((char_x, char_y), char, fill=fill, font=font)
        
        # Advance position
        bbox = draw.textbbox((0, 0), char, font=font)
        char_width = bbox[2] - bbox[0]
        current_x += char_width + random.gauss(0, wobble * 2)


def draw_paper_texture(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a paper-like textured background.
    
    Props:
        x, y: top-left corner (default 0,0)
        width, height: area (default full canvas)
        color: base paper color (default #f5f5f0)
        grain: amount of grain texture 0-1 (default 0.3)
        style: "clean", "aged", "rough", "graph" (default "clean")
        grid_size: for graph paper style (default 20)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", img.width - x)
    height = elem.get("height", img.height - y)
    base_color = elem.get("color", "#f5f5f0")
    grain = elem.get("grain", 0.3)
    style = elem.get("style", "clean")
    grid_size = elem.get("grid_size", 20)
    
    # Parse base color
    r, g, b = parse_color(base_color)[:3] if parse_color(base_color) else (245, 245, 240)
    
    # Fill base color
    draw.rectangle([x, y, x + width, y + height], fill=(r, g, b))
    
    # Add grain texture
    if grain > 0:
        num_specs = int(width * height * grain * 0.002)
        for _ in range(num_specs):
            px = random.randint(x, x + width - 1)
            py = random.randint(y, y + height - 1)
            # Slight color variation
            var = random.randint(-15, 15)
            spec_color = (
                max(0, min(255, r + var)),
                max(0, min(255, g + var)),
                max(0, min(255, b + var))
            )
            draw.point((px, py), fill=spec_color)
    
    # Style-specific additions
    if style == "aged":
        # Add some brownish stains
        for _ in range(3):
            stain_x = random.randint(x, x + width - 50)
            stain_y = random.randint(y, y + height - 50)
            stain_r = random.randint(20, 50)
            stain_color = (
                max(0, r - 20),
                max(0, g - 30),
                max(0, b - 40)
            )
            # Draw faded circle
            for i in range(stain_r):
                alpha = 1 - (i / stain_r)
                c = tuple(int(stain_color[j] * alpha + (r, g, b)[j] * (1 - alpha)) for j in range(3))
                draw.ellipse([stain_x - i, stain_y - i, stain_x + i, stain_y + i], outline=c)
    
    elif style == "rough":
        # Add fiber lines
        for _ in range(int(width * height * 0.0001)):
            lx = random.randint(x, x + width)
            ly = random.randint(y, y + height)
            length = random.randint(3, 15)
            angle = random.random() * math.pi
            lx2 = lx + length * math.cos(angle)
            ly2 = ly + length * math.sin(angle)
            fiber_color = (
                max(0, r - random.randint(10, 30)),
                max(0, g - random.randint(10, 30)),
                max(0, b - random.randint(10, 30))
            )
            draw.line([(lx, ly), (lx2, ly2)], fill=fiber_color, width=1)
    
    elif style == "graph":
        # Draw grid lines
        grid_color = (
            max(0, r - 40),
            max(0, g - 40),
            max(0, b - 30)
        )
        # Vertical lines
        for gx in range(x, x + width, grid_size):
            draw.line([(gx, y), (gx, y + height)], fill=grid_color, width=1)
        # Horizontal lines
        for gy in range(y, y + height, grid_size):
            draw.line([(x, gy), (x + width, gy)], fill=grid_color, width=1)


def draw_crosshatch(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw crosshatch/hatching pattern for hand-drawn shading effect.
    
    Props:
        x, y: top-left corner
        width, height: area to fill
        spacing: distance between hatch lines (default 8)
        angle: angle of first hatch direction in degrees (default 45)
        cross: if True, adds perpendicular lines (default True)
        stroke: line color (default black)
        stroke_width: line thickness (default 1)
        sketch: if True, adds wobble to lines (default True)
        wobble: amount of randomness (default 0.2)
        density: 1-3, adds more line sets at different angles (default 1)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", 100)
    height = elem.get("height", 100)
    spacing = elem.get("spacing", 8)
    angle = elem.get("angle", 45)
    cross = elem.get("cross", True)
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", True)
    wobble = elem.get("wobble", 0.2)
    density = elem.get("density", 1)
    
    def draw_hatch_lines(angle_deg):
        angle_rad = math.radians(angle_deg)
        cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
        
        # Calculate how many lines we need
        diagonal = math.sqrt(width**2 + height**2)
        num_lines = int(diagonal / spacing) + 2
        
        # Center of the region
        cx, cy = x + width/2, y + height/2
        
        for i in range(-num_lines, num_lines + 1):
            # Offset perpendicular to the hatch direction
            offset = i * spacing
            
            # Line endpoints (extend beyond bounds, will be clipped)
            # Perpendicular direction for offset
            perp_x, perp_y = -sin_a, cos_a
            # Base point offset from center
            base_x = cx + perp_x * offset
            base_y = cy + perp_y * offset
            
            # Extend line in hatch direction
            half_len = diagonal
            x1 = base_x - cos_a * half_len
            y1 = base_y - sin_a * half_len
            x2 = base_x + cos_a * half_len
            y2 = base_y + sin_a * half_len
            
            # Clip to bounding box
            # Simple clip: find intersections with box edges
            points_in_box = []
            for t in [0, 0.25, 0.5, 0.75, 1.0]:
                px = x1 + t * (x2 - x1)
                py = y1 + t * (y2 - y1)
                if x <= px <= x + width and y <= py <= y + height:
                    points_in_box.append((px, py))
            
            if len(points_in_box) >= 2:
                lx1, ly1 = points_in_box[0]
                lx2, ly2 = points_in_box[-1]
                
                if sketch:
                    # Draw wobbly line
                    line_len = math.sqrt((lx2-lx1)**2 + (ly2-ly1)**2)
                    segments = max(2, int(line_len / 15))
                    pts = []
                    for j in range(segments + 1):
                        t = j / segments
                        px = lx1 + t * (lx2 - lx1)
                        py = ly1 + t * (ly2 - ly1)
                        if 0 < j < segments:
                            # Add wobble
                            px += random.gauss(0, wobble * stroke_width * 2)
                            py += random.gauss(0, wobble * stroke_width * 2)
                        pts.append((int(px), int(py)))
                    
                    for j in range(len(pts) - 1):
                        draw.line([pts[j], pts[j+1]], fill=stroke, width=int(stroke_width))
                else:
                    draw.line([(int(lx1), int(ly1)), (int(lx2), int(ly2))], 
                             fill=stroke, width=int(stroke_width))
    
    # Draw primary hatch lines
    draw_hatch_lines(angle)
    
    # Draw cross hatch if enabled
    if cross:
        draw_hatch_lines(angle + 90)
    
    # Add more density if requested
    if density >= 2:
        draw_hatch_lines(angle + 30)
        if cross:
            draw_hatch_lines(angle + 120)
    
    if density >= 3:
        draw_hatch_lines(angle + 60)
        if cross:
            draw_hatch_lines(angle + 150)


def draw_pencil_brush(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw pencil/graphite brush strokes with realistic texture.
    
    Props:
        x1, y1, x2, y2: stroke endpoints
        width: pencil stroke width (default 3)
        color: pencil color (default #333333 for graphite)
        pressure: 0-1, varies opacity/density (default 0.7)
        texture: grain amount 0-1 (default 0.5)
        strokes: number of overlapping strokes 1-3 (default 2)
    """
    import random
    
    x1 = elem.get("x1", 0)
    y1 = elem.get("y1", 0)
    x2 = elem.get("x2", 100)
    y2 = elem.get("y2", 0)
    width = elem.get("width", 3)
    color = elem.get("color", "#333333")
    pressure = elem.get("pressure", 0.7)
    texture = elem.get("texture", 0.5)
    strokes = min(3, max(1, elem.get("strokes", 2)))
    
    rgb = parse_color(color)
    if rgb:
        r, g, b = rgb[:3]
    else:
        r, g, b = 51, 51, 51  # Graphite gray
    
    # Calculate stroke direction
    dx, dy = x2 - x1, y2 - y1
    length = math.sqrt(dx*dx + dy*dy) or 1
    
    # Unit perpendicular vector
    perp_x, perp_y = -dy / length, dx / length
    
    for stroke in range(strokes):
        # Each stroke slightly offset
        offset = (stroke - strokes/2) * width * 0.3
        
        segments = max(5, int(length / 5))
        
        for i in range(segments):
            t = i / segments
            t_next = (i + 1) / segments
            
            # Base positions along line
            px1 = x1 + t * dx + perp_x * offset
            py1 = y1 + t * dy + perp_y * offset
            px2 = x1 + t_next * dx + perp_x * offset
            py2 = y1 + t_next * dy + perp_y * offset
            
            # Add slight wobble
            if 0 < i < segments - 1:
                px1 += random.gauss(0, width * 0.2)
                py1 += random.gauss(0, width * 0.2)
            
            # Draw segment with texture
            seg_width = max(1, int(width * (0.7 + random.random() * 0.3)))
            
            # Pencil has gaps and variable pressure
            if random.random() < 0.9 * pressure:
                alpha = int(255 * pressure * (0.6 + random.random() * 0.4))
                stroke_color = (r, g, b, alpha)
                
                # Draw main stroke
                draw.line([(int(px1), int(py1)), (int(px2), int(py2))], 
                         fill=stroke_color[:3], width=seg_width)
                
                # Add graphite grain texture
                if texture > 0:
                    for _ in range(int(seg_width * texture * 3)):
                        grain_x = px1 + random.gauss(0, seg_width)
                        grain_y = py1 + random.gauss(0, seg_width * 0.5)
                        grain_alpha = int(alpha * 0.3 * random.random())
                        if grain_alpha > 10:
                            draw.point((int(grain_x), int(grain_y)), 
                                       fill=(r, g, b))


def draw_charcoal_brush(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw charcoal brush strokes - chunky, smudgy, high contrast.
    
    Props:
        x1, y1, x2, y2: stroke endpoints
        width: charcoal stroke width (default 12)
        color: charcoal color (default #1a1a1a)
        pressure: 0-1, density of charcoal (default 0.8)
        smudge: smudge/blur amount 0-1 (default 0.4)
        chunky: chunkiness of edges 0-1 (default 0.6)
    """
    import random
    
    x1 = elem.get("x1", 0)
    y1 = elem.get("y1", 0)
    x2 = elem.get("x2", 100)
    y2 = elem.get("y2", 0)
    width = elem.get("width", 12)
    color = elem.get("color", "#1a1a1a")
    pressure = elem.get("pressure", 0.8)
    smudge = elem.get("smudge", 0.4)
    chunky = elem.get("chunky", 0.6)
    
    rgb = parse_color(color)
    if rgb:
        r, g, b = rgb[:3]
    else:
        r, g, b = 26, 26, 26  # Near black
    
    dx, dy = x2 - x1, y2 - y1
    length = math.sqrt(dx*dx + dy*dy) or 1
    perp_x, perp_y = -dy / length, dx / length
    
    # Charcoal is built up with many overlapping marks
    num_passes = int(width * 2 * pressure)
    
    for _ in range(num_passes):
        # Random offset within stroke width
        offset = random.gauss(0, width / 3)
        
        # Random start/end variation for chunky effect
        start_t = random.random() * chunky * 0.1
        end_t = 1 - random.random() * chunky * 0.1
        
        segments = max(3, int(length / 8))
        pts = []
        
        for i in range(segments + 1):
            t = start_t + (end_t - start_t) * (i / segments)
            px = x1 + t * dx + perp_x * offset
            py = y1 + t * dy + perp_y * offset
            
            # Chunky variation
            if 0 < i < segments:
                px += random.gauss(0, width * chunky * 0.3)
                py += random.gauss(0, width * chunky * 0.3)
            
            pts.append((int(px), int(py)))
        
        # Variable stroke width for chunky look
        stroke_w = max(1, int(random.gauss(width / 3, width / 6)))
        
        # Color variation
        var = int(random.gauss(0, 15))
        stroke_color = (
            max(0, min(255, r + var)),
            max(0, min(255, g + var)),
            max(0, min(255, b + var))
        )
        
        for i in range(len(pts) - 1):
            if random.random() < pressure:
                draw.line([pts[i], pts[i+1]], fill=stroke_color, width=stroke_w)
    
    # Add smudge marks
    if smudge > 0:
        for _ in range(int(length * smudge * 0.5)):
            t = random.random()
            sx = x1 + t * dx + random.gauss(0, width)
            sy = y1 + t * dy + random.gauss(0, width)
            smudge_len = random.randint(5, int(width * 1.5))
            smudge_angle = random.random() * math.pi * 2
            ex = sx + smudge_len * math.cos(smudge_angle)
            ey = sy + smudge_len * math.sin(smudge_angle)
            
            smudge_color = (
                min(255, r + 40),
                min(255, g + 40),
                min(255, b + 40)
            )
            draw.line([(int(sx), int(sy)), (int(ex), int(ey))], 
                     fill=smudge_color, width=2)


def draw_torn_paper(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a piece of paper with torn/ragged edges.
    
    Props:
        x, y: top-left corner
        width, height: paper size
        color: paper color (default #fffef5)
        torn_edges: list of edges to tear - "top", "bottom", "left", "right" (default all)
        tear_depth: how deep tears go 0-1 (default 0.3)
        roughness: tear roughness (default 0.5)
        shadow: add drop shadow (default True)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", 200)
    height = elem.get("height", 150)
    color = elem.get("color", "#fffef5")
    torn_edges = elem.get("torn_edges", ["top", "bottom", "left", "right"])
    tear_depth = elem.get("tear_depth", 0.3)
    roughness = elem.get("roughness", 0.5)
    shadow = elem.get("shadow", True)
    
    rgb = parse_color(color)
    if rgb:
        r, g, b = rgb[:3]
    else:
        r, g, b = 255, 254, 245
    
    def generate_torn_edge(start, end, is_horizontal, inward_dir):
        """Generate points for a torn edge"""
        pts = [start]
        
        if is_horizontal:
            edge_len = abs(end[0] - start[0])
            segments = max(10, int(edge_len / 8))
            direction = 1 if end[0] > start[0] else -1
            
            for i in range(1, segments):
                t = i / segments
                px = start[0] + direction * edge_len * t
                # Tear variation
                tear_amount = random.gauss(0, tear_depth * 15 * roughness)
                tear_amount += math.sin(t * math.pi * random.uniform(2, 5)) * tear_depth * 10
                py = start[1] + inward_dir * abs(tear_amount)
                pts.append((px, py))
        else:
            edge_len = abs(end[1] - start[1])
            segments = max(10, int(edge_len / 8))
            direction = 1 if end[1] > start[1] else -1
            
            for i in range(1, segments):
                t = i / segments
                py = start[1] + direction * edge_len * t
                tear_amount = random.gauss(0, tear_depth * 15 * roughness)
                tear_amount += math.sin(t * math.pi * random.uniform(2, 5)) * tear_depth * 10
                px = start[0] + inward_dir * abs(tear_amount)
                pts.append((px, py))
        
        pts.append(end)
        return pts
    
    # Build polygon points going clockwise
    polygon = []
    
    # Top edge (left to right)
    if "top" in torn_edges:
        polygon.extend(generate_torn_edge((x, y), (x + width, y), True, 1))
    else:
        polygon.extend([(x, y), (x + width, y)])
    
    # Right edge (top to bottom)
    if "right" in torn_edges:
        polygon.extend(generate_torn_edge((x + width, y), (x + width, y + height), False, -1)[1:])
    else:
        polygon.append((x + width, y + height))
    
    # Bottom edge (right to left)
    if "bottom" in torn_edges:
        polygon.extend(generate_torn_edge((x + width, y + height), (x, y + height), True, -1)[1:])
    else:
        polygon.append((x, y + height))
    
    # Left edge (bottom to top)
    if "left" in torn_edges:
        polygon.extend(generate_torn_edge((x, y + height), (x, y), False, 1)[1:])
    
    # Draw shadow
    if shadow:
        shadow_offset = 4
        shadow_polygon = [(p[0] + shadow_offset, p[1] + shadow_offset) for p in polygon]
        draw.polygon(shadow_polygon, fill=(180, 180, 180))
    
    # Draw paper
    draw.polygon(polygon, fill=(r, g, b))
    
    # Add subtle edge darkening on torn areas
    for i in range(len(polygon) - 1):
        p1, p2 = polygon[i], polygon[i + 1]
        edge_color = (max(0, r - 20), max(0, g - 20), max(0, b - 15))
        draw.line([p1, p2], fill=edge_color, width=1)


def draw_postit_arrow(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a hand-drawn curved arrow like on a sticky note.
    
    Props:
        x1, y1: start point
        x2, y2: end point (arrow head)
        color: arrow color (default #333333)
        width: stroke width (default 3)
        curve: curve amount -1 to 1 (default 0.3, positive = curve right)
        head_size: arrow head size (default 15)
        style: "filled", "open", "double" (default "filled")
        wobble: hand-drawn wobble 0-1 (default 0.4)
    """
    import random
    
    x1 = elem.get("x1", 0)
    y1 = elem.get("y1", 0)
    x2 = elem.get("x2", 100)
    y2 = elem.get("y2", 100)
    color = elem.get("color", "#333333")
    width = elem.get("width", 3)
    curve = elem.get("curve", 0.3)
    head_size = elem.get("head_size", 15)
    style = elem.get("style", "filled")
    wobble = elem.get("wobble", 0.4)
    
    rgb = parse_color(color)
    if rgb:
        fill_color = rgb[:3]
    else:
        fill_color = (51, 51, 51)
    
    # Calculate midpoint and curve control point
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    
    dx, dy = x2 - x1, y2 - y1
    length = math.sqrt(dx*dx + dy*dy) or 1
    perp_x, perp_y = -dy / length, dx / length
    
    # Control point for curve
    curve_offset = length * curve * 0.5
    ctrl_x = mid_x + perp_x * curve_offset
    ctrl_y = mid_y + perp_y * curve_offset
    
    # Generate curved path points with wobble
    segments = max(10, int(length / 10))
    pts = []
    
    for i in range(segments + 1):
        t = i / segments
        
        # Quadratic bezier
        px = (1-t)**2 * x1 + 2*(1-t)*t * ctrl_x + t**2 * x2
        py = (1-t)**2 * y1 + 2*(1-t)*t * ctrl_y + t**2 * y2
        
        # Add wobble
        if 0 < i < segments:
            px += random.gauss(0, wobble * width)
            py += random.gauss(0, wobble * width)
        
        pts.append((int(px), int(py)))
    
    # Draw the curved line
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=fill_color, width=width)
    
    # Calculate arrow head direction from last segment
    if len(pts) >= 2:
        last_dx = pts[-1][0] - pts[-2][0]
        last_dy = pts[-1][1] - pts[-2][1]
        last_len = math.sqrt(last_dx**2 + last_dy**2) or 1
        dir_x, dir_y = last_dx / last_len, last_dy / last_len
    else:
        dir_x, dir_y = dx / length, dy / length
    
    # Arrow head points
    perp_x, perp_y = -dir_y, dir_x
    
    head_pts = [
        (x2, y2),  # Tip
        (x2 - dir_x * head_size + perp_x * head_size * 0.5 + random.gauss(0, wobble * 2),
         y2 - dir_y * head_size + perp_y * head_size * 0.5 + random.gauss(0, wobble * 2)),
        (x2 - dir_x * head_size - perp_x * head_size * 0.5 + random.gauss(0, wobble * 2),
         y2 - dir_y * head_size - perp_y * head_size * 0.5 + random.gauss(0, wobble * 2))
    ]
    
    head_pts = [(int(p[0]), int(p[1])) for p in head_pts]
    
    if style == "filled":
        draw.polygon(head_pts, fill=fill_color)
    elif style == "open":
        draw.line([head_pts[1], head_pts[0]], fill=fill_color, width=width)
        draw.line([head_pts[2], head_pts[0]], fill=fill_color, width=width)
    elif style == "double":
        draw.polygon(head_pts, fill=fill_color)
        # Second arrow head further back
        back_x = x2 - dir_x * head_size * 1.3
        back_y = y2 - dir_y * head_size * 1.3
        head_pts2 = [
            (int(back_x), int(back_y)),
            (int(back_x - dir_x * head_size + perp_x * head_size * 0.5),
             int(back_y - dir_y * head_size + perp_y * head_size * 0.5)),
            (int(back_x - dir_x * head_size - perp_x * head_size * 0.5),
             int(back_y - dir_y * head_size - perp_y * head_size * 0.5))
        ]
        draw.polygon(head_pts2, fill=fill_color)


def draw_whiteboard(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a whiteboard background with optional content.
    
    Props:
        x, y: top-left corner
        width, height: whiteboard size
        frame: draw metal frame (default True)
        frame_color: frame color (default #c0c0c0)
        tray: draw marker tray (default True)
        content: list of text/drawing elements to add
        markers: list of marker colors available (default red, blue, green, black)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", 400)
    height = elem.get("height", 300)
    frame = elem.get("frame", True)
    frame_color = parse_color(elem.get("frame_color", "#c0c0c0"))
    tray = elem.get("tray", True)
    content = elem.get("content", [])
    
    # Whiteboard surface - slightly off-white with subtle gloss
    surface_color = (252, 252, 250)
    draw.rectangle([x, y, x + width, y + height], fill=surface_color)
    
    # Subtle gloss/reflection effect
    for i in range(3):
        gloss_y = y + int(height * (0.2 + i * 0.3))
        gloss_alpha = 15 - i * 4
        draw.line([(x + 10, gloss_y), (x + width - 10, gloss_y)], 
                 fill=(255, 255, 255), width=2)
    
    # Frame
    if frame:
        frame_width = 8
        # Top
        draw.rectangle([x - frame_width, y - frame_width, 
                       x + width + frame_width, y], fill=frame_color)
        # Bottom
        draw.rectangle([x - frame_width, y + height, 
                       x + width + frame_width, y + height + frame_width], fill=frame_color)
        # Left
        draw.rectangle([x - frame_width, y, x, y + height], fill=frame_color)
        # Right
        draw.rectangle([x + width, y, x + width + frame_width, y + height], fill=frame_color)
        
        # Corner accents
        corner_color = (150, 150, 150)
        corners = [
            (x - frame_width, y - frame_width),
            (x + width, y - frame_width),
            (x - frame_width, y + height),
            (x + width, y + height)
        ]
        for cx, cy in corners:
            draw.rectangle([cx, cy, cx + frame_width, cy + frame_width], 
                          fill=corner_color)
    
    # Marker tray
    if tray:
        tray_y = y + height + (12 if frame else 4)
        tray_height = 25
        tray_color = (200, 200, 200)
        draw.rectangle([x + 20, tray_y, x + width - 20, tray_y + tray_height], 
                      fill=tray_color, outline=(150, 150, 150), width=1)
        
        # Markers in tray
        marker_colors = [(220, 50, 50), (50, 50, 220), (50, 180, 50), (30, 30, 30)]
        marker_x = x + 40
        for mc in marker_colors:
            # Marker body
            draw.rectangle([marker_x, tray_y + 5, marker_x + 12, tray_y + 20], fill=mc)
            # Marker cap
            draw.rectangle([marker_x + 1, tray_y + 2, marker_x + 11, tray_y + 7], 
                          fill=(min(255, mc[0] + 40), min(255, mc[1] + 40), min(255, mc[2] + 40)))
            marker_x += 25
        
        # Eraser
        draw.rectangle([x + width - 70, tray_y + 3, x + width - 35, tray_y + 22], 
                      fill=(240, 220, 180), outline=(200, 180, 140), width=1)
    
    # Draw content if provided
    for item in content:
        item_type = item.get("type", "text")
        if item_type == "text":
            tx = x + item.get("x", 20)
            ty = y + item.get("y", 20)
            text = item.get("text", "")
            text_color = parse_color(item.get("color", "#333333"))
            font = get_font("helvetica", item.get("size", 18))
            draw.text((tx, ty), text, fill=text_color, font=font)


def draw_chalkboard(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a chalkboard/blackboard with chalk-style content.
    
    Props:
        x, y: top-left corner
        width, height: chalkboard size
        color: board color "green" or "black" (default "green")
        frame: draw wooden frame (default True)
        content: list of chalk text/drawings
        dust: add chalk dust effect (default True)
        eraser_marks: add subtle eraser smudges (default True)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    width = elem.get("width", 500)
    height = elem.get("height", 350)
    board_color = elem.get("color", "green")
    frame = elem.get("frame", True)
    content = elem.get("content", [])
    dust = elem.get("dust", True)
    eraser_marks = elem.get("eraser_marks", True)
    
    # Board surface color
    if board_color == "black":
        surface = (25, 25, 30)
    else:  # green
        surface = (30, 60, 45)
    
    draw.rectangle([x, y, x + width, y + height], fill=surface)
    
    # Subtle texture variation
    for _ in range(int(width * height * 0.001)):
        px = random.randint(x, x + width - 1)
        py = random.randint(y, y + height - 1)
        var = random.randint(-8, 8)
        tex_color = (
            max(0, min(255, surface[0] + var)),
            max(0, min(255, surface[1] + var)),
            max(0, min(255, surface[2] + var))
        )
        draw.point((px, py), fill=tex_color)
    
    # Eraser marks (lighter streaky areas)
    if eraser_marks:
        for _ in range(random.randint(2, 5)):
            ex = random.randint(x + 20, x + width - 100)
            ey = random.randint(y + 20, y + height - 50)
            ew = random.randint(60, 120)
            eh = random.randint(20, 40)
            
            for _ in range(int(ew * eh * 0.1)):
                px = ex + random.gauss(ew/2, ew/3)
                py = ey + random.gauss(eh/2, eh/3)
                if x < px < x + width and y < py < y + height:
                    # Lighter smudge
                    smudge = (
                        min(255, surface[0] + random.randint(5, 20)),
                        min(255, surface[1] + random.randint(5, 20)),
                        min(255, surface[2] + random.randint(5, 20))
                    )
                    draw.point((int(px), int(py)), fill=smudge)
    
    # Chalk dust at bottom
    if dust:
        dust_y = y + height - 15
        for _ in range(int(width * 0.5)):
            px = random.randint(x + 10, x + width - 10)
            py = dust_y + random.randint(0, 12)
            if random.random() < 0.7:
                dust_color = (220, 220, 210)  # White chalk
            else:
                # Colored chalk dust
                dust_color = random.choice([
                    (255, 200, 200),  # Pink
                    (200, 200, 255),  # Blue
                    (255, 255, 180),  # Yellow
                ])
            size = random.randint(1, 2)
            draw.ellipse([px - size, py - size, px + size, py + size], fill=dust_color)
    
    # Wooden frame
    if frame:
        frame_width = 12
        wood_color = (101, 67, 33)  # Brown wood
        wood_light = (139, 90, 43)
        wood_dark = (66, 40, 14)
        
        # Top frame
        draw.rectangle([x - frame_width, y - frame_width, 
                       x + width + frame_width, y], fill=wood_color)
        draw.line([(x - frame_width, y - frame_width + 2), 
                  (x + width + frame_width, y - frame_width + 2)], 
                 fill=wood_light, width=2)
        
        # Bottom frame with chalk tray
        tray_depth = 20
        draw.rectangle([x - frame_width, y + height, 
                       x + width + frame_width, y + height + frame_width + tray_depth], 
                      fill=wood_color)
        # Tray lip
        draw.rectangle([x - frame_width + 3, y + height + 2, 
                       x + width + frame_width - 3, y + height + 6], fill=wood_light)
        
        # Side frames
        draw.rectangle([x - frame_width, y, x, y + height], fill=wood_color)
        draw.rectangle([x + width, y, x + width + frame_width, y + height], fill=wood_color)
        
        # Wood grain lines
        for fy in range(y - frame_width, y + height + frame_width + tray_depth, 8):
            grain_color = wood_dark if random.random() < 0.3 else wood_light
            draw.line([(x - frame_width + 2, fy), (x - 2, fy)], fill=grain_color, width=1)
            draw.line([(x + width + 2, fy), (x + width + frame_width - 2, fy)], 
                     fill=grain_color, width=1)
    
    # Draw chalk content
    for item in content:
        draw_chalk_text(img, draw, {
            "x": x + item.get("x", 20),
            "y": y + item.get("y", 20),
            "text": item.get("text", ""),
            "color": item.get("color", "white"),
            "size": item.get("size", 24),
            "roughness": item.get("roughness", 0.5)
        })


def draw_chalk_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw chalk-style text with dusty, imperfect edges.
    
    Props:
        x, y: position
        text: text to draw
        color: chalk color - "white", "yellow", "pink", "blue" or hex (default white)
        size: font size (default 24)
        roughness: edge roughness 0-1 (default 0.5)
        pressure: chalk pressure/opacity 0-1 (default 0.8)
    """
    import random
    
    x = elem.get("x", 0)
    y = elem.get("y", 0)
    text = elem.get("text", "")
    color = elem.get("color", "white")
    size = elem.get("size", 24)
    roughness = elem.get("roughness", 0.5)
    pressure = elem.get("pressure", 0.8)
    
    # Named chalk colors
    chalk_colors = {
        "white": (240, 240, 235),
        "yellow": (255, 255, 180),
        "pink": (255, 180, 200),
        "blue": (180, 200, 255),
        "green": (180, 255, 200),
        "orange": (255, 200, 150)
    }
    
    if color in chalk_colors:
        r, g, b = chalk_colors[color]
    else:
        rgb = parse_color(color)
        if rgb:
            r, g, b = rgb[:3]
        else:
            r, g, b = 240, 240, 235
    
    # Get font
    font = get_font("helvetica", size, bold=True)
    
    # Draw multiple passes for chalk effect
    passes = 3
    for p in range(passes):
        # Each pass slightly offset
        offset_x = random.gauss(0, roughness * 1.5)
        offset_y = random.gauss(0, roughness * 1.5)
        
        # Color variation per pass
        var = random.randint(-10, 10)
        pass_color = (
            max(0, min(255, r + var)),
            max(0, min(255, g + var)),
            max(0, min(255, b + var))
        )
        
        draw.text((x + offset_x, y + offset_y), text, fill=pass_color, font=font)
    
    # Add chalk dust particles around text
    bbox = draw.textbbox((x, y), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    num_dust = int(text_width * text_height * roughness * 0.005 * pressure)
    for _ in range(num_dust):
        dx = x + random.gauss(text_width / 2, text_width / 2)
        dy = y + random.gauss(text_height / 2, text_height)
        
        if bbox[0] - 20 < dx < bbox[2] + 20 and bbox[1] - 10 < dy < bbox[3] + 10:
            dust_color = (
                min(255, r + random.randint(-20, 20)),
                min(255, g + random.randint(-20, 20)),
                min(255, b + random.randint(-20, 20))
            )
            draw.point((int(dx), int(dy)), fill=dust_color)


def draw_pixels(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw pixel art from 2D color array"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    scale = elem.get("scale", 1)
    data = elem.get("data", [])
    
    for row_idx, row in enumerate(data):
        for col_idx, color in enumerate(row):
            if color is not None:
                fill = parse_color(color)
                px = x + col_idx * scale
                py = y + row_idx * scale
                draw.rectangle([px, py, px + scale - 1, py + scale - 1], fill=fill)


def parse_svg_path(d: str) -> list:
    """Parse SVG path data into a list of points for Pillow polygon"""
    import re
    
    # Simple SVG path parser for M, L, C, Q, Z commands
    commands = re.findall(r'([MLCQZ])\s*([-\d.,\s]*)', d, re.IGNORECASE)
    points = []
    current_x, current_y = 0, 0
    start_x, start_y = 0, 0
    
    for cmd, args in commands:
        cmd_upper = cmd.upper()
        relative = cmd.islower()
        
        # Parse numeric arguments
        nums = [float(n) for n in re.findall(r'-?\d+\.?\d*', args)]
        
        if cmd_upper == 'M':  # Move to
            if relative and points:
                current_x += nums[0]
                current_y += nums[1]
            else:
                current_x, current_y = nums[0], nums[1]
            start_x, start_y = current_x, current_y
            points.append((current_x, current_y))
            
        elif cmd_upper == 'L':  # Line to
            if relative:
                current_x += nums[0]
                current_y += nums[1]
            else:
                current_x, current_y = nums[0], nums[1]
            points.append((current_x, current_y))
            
        elif cmd_upper == 'H':  # Horizontal line
            if relative:
                current_x += nums[0]
            else:
                current_x = nums[0]
            points.append((current_x, current_y))
            
        elif cmd_upper == 'V':  # Vertical line
            if relative:
                current_y += nums[0]
            else:
                current_y = nums[0]
            points.append((current_x, current_y))
            
        elif cmd_upper == 'C':  # Cubic bezier - approximate with line segments
            # C x1,y1 x2,y2 x,y
            for i in range(0, len(nums), 6):
                if i + 5 < len(nums):
                    x1, y1, x2, y2, x, y = nums[i:i+6]
                    if relative:
                        x1 += current_x; y1 += current_y
                        x2 += current_x; y2 += current_y
                        x += current_x; y += current_y
                    # Approximate bezier with line segments
                    for t in [0.25, 0.5, 0.75, 1.0]:
                        px = (1-t)**3 * current_x + 3*(1-t)**2*t * x1 + 3*(1-t)*t**2 * x2 + t**3 * x
                        py = (1-t)**3 * current_y + 3*(1-t)**2*t * y1 + 3*(1-t)*t**2 * y2 + t**3 * y
                        points.append((px, py))
                    current_x, current_y = x, y
                    
        elif cmd_upper == 'Q':  # Quadratic bezier
            for i in range(0, len(nums), 4):
                if i + 3 < len(nums):
                    x1, y1, x, y = nums[i:i+4]
                    if relative:
                        x1 += current_x; y1 += current_y
                        x += current_x; y += current_y
                    for t in [0.25, 0.5, 0.75, 1.0]:
                        px = (1-t)**2 * current_x + 2*(1-t)*t * x1 + t**2 * x
                        py = (1-t)**2 * current_y + 2*(1-t)*t * y1 + t**2 * y
                        points.append((px, py))
                    current_x, current_y = x, y
                    
        elif cmd_upper == 'Z':  # Close path
            points.append((start_x, start_y))
            current_x, current_y = start_x, start_y
    
    return points


def draw_path(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an SVG-style path or point list"""
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    
    # Check for "paths" key (AI-generated format: [{x, y}, ...])
    paths = elem.get("paths", [])
    if paths:
        points = []
        for p in paths:
            if isinstance(p, dict):
                points.append((p.get("x", 0), p.get("y", 0)))
            elif isinstance(p, (list, tuple)) and len(p) >= 2:
                points.append((p[0], p[1]))
    else:
        # SVG path format
        d = elem.get("d", "")
        points = parse_svg_path(d)
    
    if len(points) < 2:
        return
    
    if fill:
        draw.polygon(points, fill=fill, outline=stroke, width=int(stroke_width))
    elif stroke:
        draw.line(points, fill=stroke, width=int(stroke_width))


def draw_polygon(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a polygon with optional hand-drawn sketch effect.
    
    Props:
        points: list of [x,y] or {x,y} points
        sketch: if True, draws with wobbly hand-drawn edges
        wobble: randomness amount (0-1, default 0.3)
    """
    import random
    
    points = elem.get("points", [])
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", False)
    
    if len(points) < 3:
        return
    
    # Convert points to tuples
    point_tuples = []
    for p in points:
        if isinstance(p, dict):
            point_tuples.append((p.get("x", 0), p.get("y", 0)))
        elif isinstance(p, (list, tuple)) and len(p) >= 2:
            point_tuples.append((p[0], p[1]))
    
    if len(point_tuples) < 3:
        return
    
    if not sketch:
        draw.polygon(point_tuples, fill=fill, outline=stroke, width=int(stroke_width))
        return
    
    # Hand-drawn sketch mode
    wobble = elem.get("wobble", 0.3)
    
    # Fill first if specified
    if fill:
        draw.polygon(point_tuples, fill=fill)
    
    if stroke:
        # Draw each edge with wobble
        num_points = len(point_tuples)
        for i in range(num_points):
            x1, y1 = point_tuples[i]
            x2, y2 = point_tuples[(i + 1) % num_points]
            
            # Break edge into segments
            edge_len = math.sqrt((x2-x1)**2 + (y2-y1)**2)
            segments = max(3, int(edge_len / 10))
            
            edge_points = []
            for j in range(segments + 1):
                t = j / segments
                px = x1 + t * (x2 - x1)
                py = y1 + t * (y2 - y1)
                
                if 0 < j < segments:
                    # Perpendicular wobble
                    dx, dy = x2 - x1, y2 - y1
                    ln = math.sqrt(dx*dx + dy*dy) or 1
                    perp_x, perp_y = -dy / ln, dx / ln
                    offset = random.gauss(0, wobble * stroke_width * 1.2)
                    px += perp_x * offset
                    py += perp_y * offset
                
                edge_points.append((int(px), int(py)))
            
            for j in range(len(edge_points) - 1):
                draw.line([edge_points[j], edge_points[j+1]], fill=stroke, width=int(stroke_width))


def draw_arc(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an arc or pie slice.
    
    Supports two formats:
    1. x, y, width, height (bounding box)
    2. cx, cy, rx, ry (center + radii) - like ellipse
    
    Props:
        start: start angle in degrees (0 = 3 o'clock, 90 = 12 o'clock)
        end: end angle in degrees
        fill: fill color (creates pie slice)
        stroke: outline color
    """
    start = elem.get("start", 0)
    end = elem.get("end", 90)
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    
    # Support cx, cy, rx, ry format
    if "cx" in elem or "cy" in elem:
        cx = elem.get("cx", 0)
        cy = elem.get("cy", 0)
        rx = elem.get("rx", 50)
        ry = elem.get("ry", rx)
        bbox = [cx - rx, cy - ry, cx + rx, cy + ry]
    else:
        x, y = elem.get("x", 0), elem.get("y", 0)
        width = elem.get("width", 100)
        height = elem.get("height", 100)
        bbox = [x, y, x + width, y + height]
    
    if fill:
        draw.pieslice(bbox, start, end, fill=fill, outline=stroke, width=int(stroke_width))
    else:
        draw.arc(bbox, start, end, fill=stroke, width=int(stroke_width))


def draw_ellipse(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an ellipse with optional hand-drawn sketch effect.
    
    Supports both (x, y, width, height) and (cx, cy, rx, ry) formats.
    
    Props:
        sketch: if True, draws with wobbly hand-drawn outline
        wobble: randomness amount (0-1, default 0.3)
    """
    import random
    
    fill = parse_color(elem.get("fill")) if isinstance(elem.get("fill"), str) else None
    stroke = parse_color(elem.get("stroke"))
    stroke_width = elem.get("stroke_width", 1)
    sketch = elem.get("sketch", False)
    
    # Support cx, cy, rx, ry format (center + radii)
    if "cx" in elem or "cy" in elem:
        cx = elem.get("cx", 0)
        cy = elem.get("cy", 0)
        rx = elem.get("rx", 50)
        ry = elem.get("ry", rx)
    else:
        # Legacy x, y, width, height format
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        width = elem.get("width", 100)
        height = elem.get("height", 50)
        cx = x + width / 2
        cy = y + height / 2
        rx = width / 2
        ry = height / 2
    
    x1, y1 = cx - rx, cy - ry
    x2, y2 = cx + rx, cy + ry
    
    if not sketch:
        draw.ellipse([x1, y1, x2, y2], fill=fill, outline=stroke, width=int(stroke_width))
        return
    
    # Hand-drawn sketch mode
    wobble = elem.get("wobble", 0.3)
    
    # Fill first
    if fill:
        draw.ellipse([x1, y1, x2, y2], fill=fill)
    
    if stroke:
        # Draw wobbly ellipse
        num_points = max(20, int((rx + ry) * 0.5))
        points = []
        
        for i in range(num_points + 1):
            angle = 2 * math.pi * i / num_points
            # Base point on ellipse
            px = cx + rx * math.cos(angle)
            py = cy + ry * math.sin(angle)
            
            # Add radial wobble
            if i < num_points:
                wobble_amount = random.gauss(0, wobble * stroke_width * 1.5)
                # Scale wobble by local radius direction
                px += wobble_amount * math.cos(angle)
                py += wobble_amount * math.sin(angle)
            
            points.append((int(px), int(py)))
        
        points[-1] = points[0]  # Close loop
        
        for i in range(len(points) - 1):
            draw.line([points[i], points[i+1]], fill=stroke, width=int(stroke_width))


# --- Comic Book Primitives ---

def draw_speech_bubble(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a speech bubble with tail pointing to speaker"""
    import math
    
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 150)
    height = elem.get("height", 80)
    tail_x = elem.get("tail_x", x + width // 2)  # Where tail points
    tail_y = elem.get("tail_y", y + height + 30)
    tail_width = elem.get("tail_width", 20)
    style = elem.get("style", "speech")  # speech, thought, shout
    fill = parse_color(elem.get("fill", "#ffffff"))
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 2)
    
    # Draw main bubble shape
    if style == "thought":
        # Thought bubble - cloud-like bumps
        # Draw main ellipse
        draw.ellipse([x, y, x + width, y + height], fill=fill, outline=stroke, width=int(stroke_width))
        # Draw smaller circles leading to speaker
        cx, cy = x + width // 2, y + height // 2
        dx = tail_x - cx
        dy = tail_y - cy
        dist = math.sqrt(dx*dx + dy*dy)
        for i, size in enumerate([12, 8, 5]):
            t = 0.6 + i * 0.15
            bx = cx + dx * t
            by = cy + dy * t
            draw.ellipse([bx - size, by - size, bx + size, by + size], 
                        fill=fill, outline=stroke, width=int(stroke_width))
    elif style == "shout":
        # Shout bubble - spiky edges
        cx, cy = x + width // 2, y + height // 2
        rx, ry = width // 2, height // 2
        spikes = elem.get("spikes", 12)
        points = []
        for i in range(spikes * 2):
            angle = (i * math.pi) / spikes
            if i % 2 == 0:
                r = 1.0  # Normal radius
            else:
                r = 1.25  # Spike outward
            px = cx + rx * r * math.cos(angle)
            py = cy + ry * r * math.sin(angle)
            points.append((px, py))
        draw.polygon(points, fill=fill, outline=stroke, width=int(stroke_width))
        # Add tail
        _draw_bubble_tail(draw, x, y, width, height, tail_x, tail_y, tail_width, fill, stroke, stroke_width)
    else:
        # Standard speech bubble - rounded rectangle with tail
        radius = min(width, height) // 4
        # Draw rounded rectangle
        draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, 
                               fill=fill, outline=stroke, width=int(stroke_width))
        # Add tail
        _draw_bubble_tail(draw, x, y, width, height, tail_x, tail_y, tail_width, fill, stroke, stroke_width)


def _draw_bubble_tail(draw, x, y, width, height, tail_x, tail_y, tail_width, fill, stroke, stroke_width):
    """Helper to draw speech bubble tail"""
    # Find closest edge point
    cx = x + width // 2
    cy = y + height // 2
    
    # Determine which edge the tail should attach to
    if tail_y > y + height:  # Tail points down
        base_y = y + height
        base_x1 = cx - tail_width // 2
        base_x2 = cx + tail_width // 2
    elif tail_y < y:  # Tail points up
        base_y = y
        base_x1 = cx - tail_width // 2
        base_x2 = cx + tail_width // 2
    elif tail_x > x + width:  # Tail points right
        base_x1 = base_x2 = x + width
        base_y = cy
    else:  # Tail points left
        base_x1 = base_x2 = x
        base_y = cy
    
    # Draw triangle tail
    if tail_y > y + height or tail_y < y:
        points = [(base_x1, base_y), (tail_x, tail_y), (base_x2, base_y)]
    else:
        points = [(base_x1, cy - tail_width // 2), (tail_x, tail_y), (base_x2, cy + tail_width // 2)]
    
    draw.polygon(points, fill=fill, outline=stroke, width=int(stroke_width))


def draw_panel(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a comic panel frame"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 200)
    height = elem.get("height", 150)
    border = elem.get("border", 3)
    border_color = parse_color(elem.get("border_color", "#000000"))
    fill = parse_color(elem.get("fill")) if elem.get("fill") else None
    corner_radius = elem.get("corner_radius", 0)
    
    if corner_radius > 0:
        draw.rounded_rectangle([x, y, x + width, y + height], 
                               radius=corner_radius, fill=fill, 
                               outline=border_color, width=border)
    else:
        draw.rectangle([x, y, x + width, y + height], 
                      fill=fill, outline=border_color, width=border)


def draw_panel_grid(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a grid of comic panels"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 600)
    height = elem.get("height", 800)
    rows = elem.get("rows", 3)
    cols = elem.get("cols", 2)
    gutter = elem.get("gutter", 10)  # Space between panels
    border = elem.get("border", 3)
    border_color = parse_color(elem.get("border_color", "#000000"))
    
    # Calculate panel dimensions
    panel_w = (width - gutter * (cols + 1)) // cols
    panel_h = (height - gutter * (rows + 1)) // rows
    
    # Store panel info for reference
    panels = []
    
    for row in range(rows):
        for col in range(cols):
            px = x + gutter + col * (panel_w + gutter)
            py = y + gutter + row * (panel_h + gutter)
            draw.rectangle([px, py, px + panel_w, py + panel_h], 
                          outline=border_color, width=border)
            panels.append({"x": px, "y": py, "width": panel_w, "height": panel_h, 
                          "row": row, "col": col})
    
    return panels


def draw_speed_lines(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw speed/action lines radiating from a point"""
    import math
    import random
    
    cx = elem.get("cx", 100)
    cy = elem.get("cy", 100)
    inner_radius = elem.get("inner_radius", 30)
    outer_radius = elem.get("outer_radius", 150)
    num_lines = elem.get("num_lines", 24)
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 2)
    angle_offset = elem.get("angle_offset", 0)  # Starting angle
    angle_span = elem.get("angle_span", 360)  # How many degrees to cover
    randomize = elem.get("randomize", True)
    
    seed = elem.get("seed", 42)
    random.seed(seed)
    
    for i in range(num_lines):
        angle = math.radians(angle_offset + (i / num_lines) * angle_span)
        
        # Randomize lengths slightly
        inner_r = inner_radius
        outer_r = outer_radius
        if randomize:
            inner_r *= random.uniform(0.8, 1.2)
            outer_r *= random.uniform(0.85, 1.0)
        
        x1 = cx + inner_r * math.cos(angle)
        y1 = cy + inner_r * math.sin(angle)
        x2 = cx + outer_r * math.cos(angle)
        y2 = cy + outer_r * math.sin(angle)
        
        draw.line([x1, y1, x2, y2], fill=stroke, width=int(stroke_width))


def draw_impact_star(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a comic impact/explosion star"""
    import math
    
    cx = elem.get("cx", 100)
    cy = elem.get("cy", 100)
    outer_radius = elem.get("outer_radius", 60)
    inner_radius = elem.get("inner_radius", 25)
    points = elem.get("points", 8)
    fill = parse_color(elem.get("fill", "#ffff00"))
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 2)
    
    star_points = []
    for i in range(points * 2):
        angle = (i * math.pi) / points - math.pi / 2  # Start from top
        if i % 2 == 0:
            r = outer_radius
        else:
            r = inner_radius
        px = cx + r * math.cos(angle)
        py = cy + r * math.sin(angle)
        star_points.append((px, py))
    
    draw.polygon(star_points, fill=fill, outline=stroke, width=int(stroke_width))


def draw_comic_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw comic-style text with word wrap and effects"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    max_width = elem.get("max_width", 200)
    text = elem.get("text", "")
    font_size = elem.get("font_size", 16)
    fill = parse_color(elem.get("fill", "#000000"))
    align = elem.get("align", "center")  # left, center, right
    line_height = elem.get("line_height", 1.2)
    style = elem.get("style", "normal")  # normal, bold, sound_effect
    outline = elem.get("outline")
    outline_width = elem.get("outline_width", 2)
    
    # Try to load a font
    try:
        # Try comic-style fonts first
        font_paths = [
            "/System/Library/Fonts/Comic Sans MS.ttf",
            "/System/Library/Fonts/Supplemental/Comic Sans MS.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        font = None
        for fp in font_paths:
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except:
                continue
        if font is None:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # Word wrap
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(' '.join(current_line))
    
    # Draw each line
    actual_line_height = font_size * line_height
    total_height = len(lines) * actual_line_height
    
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        
        if align == "center":
            line_x = x + (max_width - line_width) // 2
        elif align == "right":
            line_x = x + max_width - line_width
        else:
            line_x = x
        
        line_y = y + i * actual_line_height
        
        # Draw outline if specified
        if outline:
            outline_color = parse_color(outline)
            for ox in range(-outline_width, outline_width + 1):
                for oy in range(-outline_width, outline_width + 1):
                    if ox != 0 or oy != 0:
                        draw.text((line_x + ox, line_y + oy), line, fill=outline_color, font=font)
        
        draw.text((line_x, line_y), line, fill=fill, font=font)


def draw_motion_blur(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw horizontal motion blur lines behind an object"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 100)
    height = elem.get("height", 50)
    num_lines = elem.get("num_lines", 8)
    line_length = elem.get("line_length", 80)
    stroke = parse_color(elem.get("stroke", "#888888"))
    stroke_width = elem.get("stroke_width", 2)
    direction = elem.get("direction", "left")  # left or right (where lines trail)
    
    import random
    random.seed(elem.get("seed", 42))
    
    for i in range(num_lines):
        # Random y position within height
        ly = y + random.uniform(0, height)
        # Random length variation
        length = line_length * random.uniform(0.6, 1.0)
        
        if direction == "left":
            lx1 = x - length
            lx2 = x - random.uniform(5, 15)
        else:
            lx1 = x + width + random.uniform(5, 15)
            lx2 = x + width + length
        
        draw.line([lx1, ly, lx2, ly], fill=stroke, width=int(stroke_width))


def draw_image(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Embed an external image (from URL, file path, or base64)"""
    import base64
    import urllib.request
    
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = elem.get("width")
    height = elem.get("height")
    src = elem.get("src", "")  # URL, file path, or base64 data URI
    fit = elem.get("fit", "contain")  # contain, cover, fill, none
    opacity = elem.get("opacity", 1.0)
    
    try:
        # Load source image
        if src.startswith("data:"):
            # Base64 data URI
            header, data = src.split(",", 1)
            img_data = base64.b64decode(data)
            source_img = Image.open(io.BytesIO(img_data))
        elif src.startswith("http://") or src.startswith("https://"):
            # URL
            with urllib.request.urlopen(src, timeout=10) as response:
                source_img = Image.open(io.BytesIO(response.read()))
        else:
            # File path
            source_img = Image.open(src)
        
        # Convert to RGBA
        source_img = source_img.convert("RGBA")
        
        # Calculate target dimensions
        src_w, src_h = source_img.size
        
        if width is None and height is None:
            target_w, target_h = src_w, src_h
        elif width is None:
            ratio = height / src_h
            target_w, target_h = int(src_w * ratio), int(height)
        elif height is None:
            ratio = width / src_w
            target_w, target_h = int(width), int(src_h * ratio)
        else:
            target_w, target_h = int(width), int(height)
        
        # Resize based on fit mode
        if fit == "fill":
            # Stretch to fill
            source_img = source_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        elif fit == "cover":
            # Cover entire area, crop excess
            ratio = max(target_w / src_w, target_h / src_h)
            new_w, new_h = int(src_w * ratio), int(src_h * ratio)
            source_img = source_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # Crop to target size
            left = (new_w - target_w) // 2
            top = (new_h - target_h) // 2
            source_img = source_img.crop((left, top, left + target_w, top + target_h))
        elif fit == "contain":
            # Fit within bounds, maintain aspect ratio
            ratio = min(target_w / src_w, target_h / src_h)
            new_w, new_h = int(src_w * ratio), int(src_h * ratio)
            source_img = source_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # Center in target area
            x += (target_w - new_w) // 2
            y += (target_h - new_h) // 2
        # fit == "none" - use original size
        
        # Apply opacity
        if opacity < 1.0:
            alpha = source_img.split()[3]
            alpha = alpha.point(lambda p: int(p * opacity))
            source_img.putalpha(alpha)
        
        # Paste onto main image
        img.paste(source_img, (x, y), source_img)
        
    except Exception as e:
        # Draw error placeholder
        draw.rectangle([x, y, x + (width or 100), y + (height or 100)], 
                      fill=(200, 200, 200), outline=(255, 0, 0), width=2)
        draw.text((x + 5, y + 5), f"Image error:\n{str(e)[:30]}", fill=(255, 0, 0))


def draw_caption_box(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a narrator/caption box (typically at top or bottom of panel)"""
    x, y = elem.get("x", 0), elem.get("y", 0)
    width = elem.get("width", 200)
    text = elem.get("text", "")
    font_size = elem.get("font_size", 14)
    fill = parse_color(elem.get("fill", "#ffffcc"))  # Yellow tint default
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = elem.get("stroke_width", 1)
    text_color = parse_color(elem.get("text_color", "#000000"))
    padding = elem.get("padding", 8)
    style = elem.get("style", "rectangle")  # rectangle, slant, torn
    
    # Load font
    try:
        font_paths = [
            "/System/Library/Fonts/Times New Roman.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
        font = None
        for fp in font_paths:
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except:
                continue
        if font is None:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # Word wrap text
    words = text.split()
    lines = []
    current_line = []
    max_text_width = width - padding * 2
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_text_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    # Calculate height
    line_height = font_size * 1.3
    height = int(len(lines) * line_height + padding * 2)
    
    # Draw box
    if style == "slant":
        # Slanted caption box
        points = [
            (x + 10, y),
            (x + width, y),
            (x + width - 10, y + height),
            (x, y + height)
        ]
        draw.polygon(points, fill=fill, outline=stroke, width=int(stroke_width))
    else:
        # Standard rectangle
        draw.rectangle([x, y, x + width, y + height], 
                      fill=fill, outline=stroke, width=int(stroke_width))
    
    # Draw text
    text_y = y + padding
    for line in lines:
        draw.text((x + padding, text_y), line, fill=text_color, font=font)
        text_y += line_height


# --- Advanced Features ---

def create_gradient_image(width: int, height: int, colors: list, angle: float = 0, gradient_type: str = "linear") -> Image.Image:
    """Create a gradient image"""
    gradient = Image.new("RGBA", (width, height))
    
    if len(colors) < 2:
        # Single color fill
        color = parse_color(colors[0]) if colors else (255, 255, 255)
        gradient.paste(color, (0, 0, width, height))
        return gradient
    
    # Parse colors
    parsed_colors = [parse_color(c) for c in colors]
    
    if gradient_type == "radial":
        # Radial gradient from center
        cx, cy = width // 2, height // 2
        max_dist = math.sqrt(cx*cx + cy*cy)
        
        for y in range(height):
            for x in range(width):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                t = min(dist / max_dist, 1.0)
                
                # Interpolate between colors
                segment = t * (len(parsed_colors) - 1)
                idx = int(segment)
                frac = segment - idx
                
                if idx >= len(parsed_colors) - 1:
                    color = parsed_colors[-1]
                else:
                    c1, c2 = parsed_colors[idx], parsed_colors[idx + 1]
                    color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(min(len(c1), len(c2))))
                
                gradient.putpixel((x, y), color + (255,) if len(color) == 3 else color)
    else:
        # Linear gradient
        angle_rad = math.radians(angle)
        cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
        
        # Project corners to find gradient range
        corners = [(0, 0), (width, 0), (0, height), (width, height)]
        projections = [x * cos_a + y * sin_a for x, y in corners]
        min_proj, max_proj = min(projections), max(projections)
        proj_range = max_proj - min_proj if max_proj != min_proj else 1
        
        for y in range(height):
            for x in range(width):
                proj = x * cos_a + y * sin_a
                t = (proj - min_proj) / proj_range
                t = max(0, min(1, t))
                
                # Interpolate between colors
                segment = t * (len(parsed_colors) - 1)
                idx = int(segment)
                frac = segment - idx
                
                if idx >= len(parsed_colors) - 1:
                    color = parsed_colors[-1]
                else:
                    c1, c2 = parsed_colors[idx], parsed_colors[idx + 1]
                    color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(min(len(c1), len(c2))))
                
                gradient.putpixel((x, y), color + (255,) if len(color) == 3 else color)
    
    return gradient


def draw_gradient(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a gradient rectangle"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 100))
    height = int(elem.get("height", 100))
    colors = elem.get("colors", ["#ffffff", "#000000"])
    angle = elem.get("angle", 0)
    gradient_type = elem.get("gradient_type", "linear")  # linear or radial
    
    gradient_img = create_gradient_image(width, height, colors, angle, gradient_type)
    img.paste(gradient_img, (x, y), gradient_img)


def draw_halftone(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw halftone/screentone pattern (classic comic shading)"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 100))
    height = int(elem.get("height", 100))
    dot_spacing = elem.get("spacing", 8)
    dot_size = elem.get("dot_size", 3)
    dot_color = parse_color(elem.get("color", "#000000"))
    pattern = elem.get("pattern", "dots")  # dots, lines, crosshatch
    angle = elem.get("angle", 45)
    density = elem.get("density", 0.5)  # 0-1, affects dot size variation
    
    if pattern == "dots":
        # Classic halftone dots
        for row in range(int(height / dot_spacing) + 1):
            for col in range(int(width / dot_spacing) + 1):
                # Offset every other row for better coverage
                offset = (dot_spacing / 2) if row % 2 else 0
                dx = x + col * dot_spacing + offset
                dy = y + row * dot_spacing
                
                if dx < x + width and dy < y + height:
                    size = dot_size * density
                    draw.ellipse([dx - size, dy - size, dx + size, dy + size], fill=dot_color)
    
    elif pattern == "lines":
        # Parallel lines
        angle_rad = math.radians(angle)
        cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
        
        # Calculate line spacing perpendicular to angle
        for i in range(-int(max(width, height)), int(max(width, height) * 2), int(dot_spacing)):
            # Line start and end points
            x1 = x + i * cos_a
            y1 = y + i * sin_a
            x2 = x1 - height * sin_a
            y2 = y1 + height * cos_a
            
            draw.line([x1, y1, x2, y2], fill=dot_color, width=int(dot_size))
    
    elif pattern == "crosshatch":
        # Crossed lines
        for i in range(0, int(max(width, height) * 2), int(dot_spacing)):
            # Diagonal lines one way
            draw.line([x + i, y, x, y + i], fill=dot_color, width=int(dot_size))
            draw.line([x + width - i, y, x + width, y + i], fill=dot_color, width=int(dot_size))


def draw_clip_group(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a group of elements clipped to a rectangular region (panel masking)"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 200))
    height = int(elem.get("height", 200))
    children = elem.get("children", [])
    border = elem.get("border", 0)
    border_color = parse_color(elem.get("border_color", "#000000"))
    corner_radius = elem.get("corner_radius", 0)
    
    # Create a temporary image for the clipped content
    clip_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    clip_draw = ImageDraw.Draw(clip_img)
    
    # Draw children into clip image (offset by -x, -y)
    for child in children:
        offset_child = child.copy()
        # Offset coordinates
        for coord in ["x", "x1", "x2"]:
            if coord in offset_child:
                offset_child[coord] = offset_child[coord] - x
        for coord in ["y", "y1", "y2"]:
            if coord in offset_child:
                offset_child[coord] = offset_child[coord] - y
        if "cx" in offset_child:
            offset_child["cx"] = offset_child["cx"] - x
        if "cy" in offset_child:
            offset_child["cy"] = offset_child["cy"] - y
        
        draw_element(clip_img, clip_draw, offset_child)
    
    # Create mask for clipping
    mask = Image.new("L", (width, height), 0)
    mask_draw = ImageDraw.Draw(mask)
    if corner_radius > 0:
        mask_draw.rounded_rectangle([0, 0, width, height], radius=corner_radius, fill=255)
    else:
        mask_draw.rectangle([0, 0, width, height], fill=255)
    
    # Apply mask and paste
    clip_img.putalpha(mask)
    img.paste(clip_img, (x, y), clip_img)
    
    # Draw border on top
    if border > 0:
        if corner_radius > 0:
            draw.rounded_rectangle([x, y, x + width, y + height], 
                                   radius=corner_radius, outline=border_color, width=border)
        else:
            draw.rectangle([x, y, x + width, y + height], 
                          outline=border_color, width=border)


def draw_vignette(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a vignette (darkened edges) effect"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", img.width))
    height = int(elem.get("height", img.height))
    strength = elem.get("strength", 0.5)  # 0-1
    color = parse_color(elem.get("color", "#000000"))
    
    # Create vignette overlay
    vignette = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    
    cx, cy = width // 2, height // 2
    max_dist = math.sqrt(cx*cx + cy*cy)
    
    for py in range(height):
        for px in range(width):
            dist = math.sqrt((px - cx)**2 + (py - cy)**2)
            # Smooth falloff from center
            t = (dist / max_dist) ** 2  # Quadratic falloff
            alpha = int(255 * t * strength)
            vignette.putpixel((px, py), color + (alpha,))
    
    img.paste(vignette, (x, y), vignette)


def draw_drop_shadow(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a drop shadow for an element"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 100))
    height = int(elem.get("height", 100))
    offset_x = elem.get("offset_x", 5)
    offset_y = elem.get("offset_y", 5)
    blur = elem.get("blur", 5)
    color = parse_color(elem.get("color", "#000000"))
    opacity = elem.get("opacity", 0.5)
    shape = elem.get("shape", "rect")  # rect, ellipse
    corner_radius = elem.get("corner_radius", 0)
    
    # Create shadow image
    shadow_size = max(width, height) + blur * 4
    shadow = Image.new("RGBA", (shadow_size, shadow_size), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    
    # Draw shadow shape
    margin = blur * 2
    if shape == "ellipse":
        shadow_draw.ellipse([margin, margin, margin + width, margin + height], 
                           fill=color + (int(255 * opacity),))
    elif corner_radius > 0:
        shadow_draw.rounded_rectangle([margin, margin, margin + width, margin + height],
                                      radius=corner_radius, fill=color + (int(255 * opacity),))
    else:
        shadow_draw.rectangle([margin, margin, margin + width, margin + height], 
                             fill=color + (int(255 * opacity),))
    
    # Apply blur
    if blur > 0:
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=blur))
    
    # Paste shadow
    shadow_x = x + offset_x - margin
    shadow_y = y + offset_y - margin
    img.paste(shadow, (shadow_x, shadow_y), shadow)


# --- Storybook Elements ---

def draw_decorative_frame(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a decorative border frame for storybooks"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 400))
    height = int(elem.get("height", 500))
    border_width = int(elem.get("border_width", 20))
    style = elem.get("style", "ornate")  # ornate, simple, vine, art_deco
    fill = parse_color(elem.get("fill"))
    stroke = parse_color(elem.get("stroke", "#8B4513"))
    inner_color = parse_color(elem.get("inner_color", "#F5DEB3"))
    
    if style == "simple":
        # Double line border
        draw.rectangle([x, y, x + width, y + height], outline=stroke, width=3)
        draw.rectangle([x + 8, y + 8, x + width - 8, y + height - 8], outline=stroke, width=1)
    elif style == "vine":
        # Vine-like border with circles
        draw.rectangle([x, y, x + width, y + height], outline=stroke, width=2)
        # Draw leaf/circle decorations along edges
        for i in range(0, width, 30):
            draw.ellipse([x + i - 5, y - 5, x + i + 5, y + 5], fill=stroke)
            draw.ellipse([x + i - 5, y + height - 5, x + i + 5, y + height + 5], fill=stroke)
        for i in range(0, height, 30):
            draw.ellipse([x - 5, y + i - 5, x + 5, y + i + 5], fill=stroke)
            draw.ellipse([x + width - 5, y + i - 5, x + width + 5, y + i + 5], fill=stroke)
    elif style == "art_deco":
        # Art deco geometric corners
        draw.rectangle([x, y, x + width, y + height], outline=stroke, width=3)
        corner_size = 40
        # Top-left corner
        draw.polygon([(x, y), (x + corner_size, y), (x, y + corner_size)], fill=stroke)
        # Top-right
        draw.polygon([(x + width, y), (x + width - corner_size, y), (x + width, y + corner_size)], fill=stroke)
        # Bottom-left
        draw.polygon([(x, y + height), (x + corner_size, y + height), (x, y + height - corner_size)], fill=stroke)
        # Bottom-right
        draw.polygon([(x + width, y + height), (x + width - corner_size, y + height), (x + width, y + height - corner_size)], fill=stroke)
    else:
        # Ornate - multiple nested rectangles
        for i in range(0, border_width, 5):
            alpha = 1 - (i / border_width) * 0.5
            draw.rectangle([x + i, y + i, x + width - i, y + height - i], outline=stroke, width=1)


def draw_drop_cap(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a decorative drop cap letter for storybook openings"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    letter = elem.get("letter", "O")[:1]  # First character only
    size = int(elem.get("size", 100))
    fill = parse_color(elem.get("fill", "#8B0000"))
    bg_fill = parse_color(elem.get("bg_fill"))
    stroke = parse_color(elem.get("stroke"))
    stroke_width = int(elem.get("stroke_width", 2))
    style = elem.get("style", "simple")  # simple, boxed, ornate
    
    # Try decorative fonts
    font_paths = [
        "/System/Library/Fonts/Supplemental/Apple Chancery.ttf",
        "/System/Library/Fonts/Times New Roman.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]
    font = None
    for fp in font_paths:
        try:
            font = ImageFont.truetype(fp, size)
            break
        except:
            continue
    if font is None:
        font = ImageFont.load_default()
    
    # Get letter dimensions
    bbox = draw.textbbox((0, 0), letter, font=font)
    letter_w = bbox[2] - bbox[0]
    letter_h = bbox[3] - bbox[1]
    
    if style == "boxed":
        padding = 10
        box_size = max(letter_w, letter_h) + padding * 2
        if bg_fill:
            draw.rectangle([x, y, x + box_size, y + box_size], fill=bg_fill, outline=stroke, width=stroke_width)
        center_x = x + (box_size - letter_w) // 2 - bbox[0]
        center_y = y + (box_size - letter_h) // 2 - bbox[1]
        draw.text((center_x, center_y), letter, fill=fill, font=font)
    elif style == "ornate":
        # Draw with shadow effect
        draw.text((x + 3, y + 3), letter, fill=(0, 0, 0, 100), font=font)
        draw.text((x, y), letter, fill=fill, font=font)
    else:
        draw.text((x, y), letter, fill=fill, font=font)


def draw_page_number(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a styled page number"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    number = elem.get("number", 1)
    style = elem.get("style", "simple")  # simple, roman, circled, decorated
    font_size = int(elem.get("font_size", 24))
    fill = parse_color(elem.get("fill", "#333333"))
    align = elem.get("align", "center")  # left, center, right
    width = int(elem.get("width", 100))  # Width for alignment
    
    # Convert to roman numerals if needed
    if style == "roman":
        roman_map = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
                     (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
                     (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
        result = ''
        num = int(number)
        for value, numeral in roman_map:
            while num >= value:
                result += numeral
                num -= value
        text = result.lower()
    else:
        text = str(number)
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Times New Roman.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    
    if align == "center":
        text_x = x + (width - text_w) // 2
    elif align == "right":
        text_x = x + width - text_w
    else:
        text_x = x
    
    if style == "circled":
        radius = max(text_w, font_size) // 2 + 10
        cx = text_x + text_w // 2
        cy = y + font_size // 2
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=fill, width=2)
    elif style == "decorated":
        # Add decorative dashes
        dash_len = 30
        draw.line([text_x - dash_len - 10, y + font_size // 2, text_x - 10, y + font_size // 2], fill=fill, width=1)
        draw.line([text_x + text_w + 10, y + font_size // 2, text_x + text_w + dash_len + 10, y + font_size // 2], fill=fill, width=1)
    
    draw.text((text_x, y), text, fill=fill, font=font)


def draw_chapter_header(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a chapter header with number and title"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 400))
    chapter_num = elem.get("chapter", 1)
    title = elem.get("title", "")
    style = elem.get("style", "classic")  # classic, modern, ornate
    num_size = int(elem.get("num_size", 48))
    title_size = int(elem.get("title_size", 32))
    fill = parse_color(elem.get("fill", "#333333"))
    accent = parse_color(elem.get("accent", "#8B4513"))
    
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Times New Roman.ttf", title_size)
        num_font = ImageFont.truetype("/System/Library/Fonts/Times New Roman.ttf", num_size)
    except:
        title_font = num_font = ImageFont.load_default()
    
    chapter_text = f"Chapter {chapter_num}"
    
    if style == "classic":
        # Centered with decorative line
        ch_bbox = draw.textbbox((0, 0), chapter_text, font=num_font)
        ch_w = ch_bbox[2] - ch_bbox[0]
        draw.text((x + (width - ch_w) // 2, y), chapter_text, fill=accent, font=num_font)
        
        # Decorative line
        line_y = y + num_size + 15
        draw.line([x + 50, line_y, x + width - 50, line_y], fill=accent, width=2)
        
        # Title
        if title:
            t_bbox = draw.textbbox((0, 0), title, font=title_font)
            t_w = t_bbox[2] - t_bbox[0]
            draw.text((x + (width - t_w) // 2, line_y + 20), title, fill=fill, font=title_font)
    
    elif style == "modern":
        # Large number with title beside
        draw.text((x, y), str(chapter_num), fill=accent, font=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", num_size * 2) if num_size > 20 else num_font)
        if title:
            draw.text((x + num_size * 2 + 20, y + num_size), title, fill=fill, font=title_font)


# --- Technical Drawing Elements ---

def draw_arrow(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an arrow with various head styles"""
    x1, y1 = elem.get("x1", 0), elem.get("y1", 0)
    x2, y2 = elem.get("x2", 100), elem.get("y2", 0)
    stroke = parse_color(elem.get("stroke", "#000000"))
    stroke_width = int(elem.get("stroke_width", 2))
    head_style = elem.get("head_style", "triangle")  # triangle, open, diamond, circle, none
    head_size = elem.get("head_size", 15)
    double_headed = elem.get("double_headed", False)
    
    # Draw shaft
    draw.line([x1, y1, x2, y2], fill=stroke, width=stroke_width)
    
    # Calculate angle
    angle = math.atan2(y2 - y1, x2 - x1)
    
    def draw_head(x, y, angle, size):
        if head_style == "triangle":
            # Filled triangle
            p1 = (x, y)
            p2 = (x - size * math.cos(angle - math.pi/6), y - size * math.sin(angle - math.pi/6))
            p3 = (x - size * math.cos(angle + math.pi/6), y - size * math.sin(angle + math.pi/6))
            draw.polygon([p1, p2, p3], fill=stroke)
        elif head_style == "open":
            # Open arrow head
            p2 = (x - size * math.cos(angle - math.pi/6), y - size * math.sin(angle - math.pi/6))
            p3 = (x - size * math.cos(angle + math.pi/6), y - size * math.sin(angle + math.pi/6))
            draw.line([p2, (x, y)], fill=stroke, width=stroke_width)
            draw.line([p3, (x, y)], fill=stroke, width=stroke_width)
        elif head_style == "diamond":
            p1 = (x, y)
            p2 = (x - size * 0.7 * math.cos(angle - math.pi/4), y - size * 0.7 * math.sin(angle - math.pi/4))
            p3 = (x - size * math.cos(angle), y - size * math.sin(angle))
            p4 = (x - size * 0.7 * math.cos(angle + math.pi/4), y - size * 0.7 * math.sin(angle + math.pi/4))
            draw.polygon([p1, p2, p3, p4], fill=stroke)
        elif head_style == "circle":
            draw.ellipse([x - size//3, y - size//3, x + size//3, y + size//3], fill=stroke)
    
    # Draw head at end
    if head_style != "none":
        draw_head(x2, y2, angle, head_size)
    
    # Draw head at start if double-headed
    if double_headed and head_style != "none":
        draw_head(x1, y1, angle + math.pi, head_size)


def draw_dimension_line(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a dimension line with measurement text"""
    x1, y1 = elem.get("x1", 0), elem.get("y1", 0)
    x2, y2 = elem.get("x2", 100), elem.get("y2", 0)
    offset = elem.get("offset", 20)  # Distance from points
    measurement = elem.get("measurement", "")  # Override calculated measurement
    unit = elem.get("unit", "")  # px, mm, in, etc.
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 1))
    font_size = int(elem.get("font_size", 12))
    fill = parse_color(elem.get("fill", "#333333"))
    
    # Calculate perpendicular direction
    dx, dy = x2 - x1, y2 - y1
    length = math.sqrt(dx*dx + dy*dy)
    
    if length == 0:
        return
    
    # Perpendicular unit vector
    px, py = -dy / length, dx / length
    
    # Offset points
    ox1, oy1 = x1 + px * offset, y1 + py * offset
    ox2, oy2 = x2 + px * offset, y2 + py * offset
    
    # Draw extension lines
    draw.line([x1, y1, ox1, oy1], fill=stroke, width=stroke_width)
    draw.line([x2, y2, ox2, oy2], fill=stroke, width=stroke_width)
    
    # Draw dimension line with arrows
    draw.line([ox1, oy1, ox2, oy2], fill=stroke, width=stroke_width)
    
    # Draw small perpendicular ticks at ends
    tick_size = 5
    draw.line([ox1 - tick_size * px, oy1 - tick_size * py, ox1 + tick_size * px, oy1 + tick_size * py], fill=stroke, width=stroke_width)
    draw.line([ox2 - tick_size * px, oy2 - tick_size * py, ox2 + tick_size * px, oy2 + tick_size * py], fill=stroke, width=stroke_width)
    
    # Draw measurement text
    if not measurement:
        measurement = f"{length:.1f}"
    if unit:
        measurement = f"{measurement} {unit}"
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()
    
    bbox = draw.textbbox((0, 0), measurement, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    # Center text on dimension line
    text_x = (ox1 + ox2) / 2 - text_w / 2
    text_y = (oy1 + oy2) / 2 - text_h / 2 - 5
    
    # Draw white background for readability
    draw.rectangle([text_x - 2, text_y - 1, text_x + text_w + 2, text_y + text_h + 1], fill=(255, 255, 255))
    draw.text((text_x, text_y), measurement, fill=fill, font=font)


def draw_callout(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a callout/annotation with leader line"""
    target_x, target_y = elem.get("target_x", 0), elem.get("target_y", 0)
    text_x, text_y = elem.get("x", 100), elem.get("y", 100)
    text = elem.get("text", "")
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 1))
    fill = parse_color(elem.get("fill", "#333333"))
    bg_fill = parse_color(elem.get("bg_fill", "#FFFFCC"))
    font_size = int(elem.get("font_size", 12))
    style = elem.get("style", "box")  # box, underline, bubble
    padding = int(elem.get("padding", 5))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()
    
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    # Draw leader line
    draw.line([target_x, target_y, text_x, text_y], fill=stroke, width=stroke_width)
    
    # Draw callout dot at target
    draw.ellipse([target_x - 3, target_y - 3, target_x + 3, target_y + 3], fill=stroke)
    
    # Draw text background
    if style == "box":
        draw.rectangle([text_x - padding, text_y - padding, text_x + text_w + padding, text_y + text_h + padding], 
                      fill=bg_fill, outline=stroke, width=stroke_width)
    elif style == "underline":
        draw.line([text_x, text_y + text_h + 2, text_x + text_w, text_y + text_h + 2], fill=stroke, width=stroke_width)
    elif style == "bubble":
        draw.rounded_rectangle([text_x - padding, text_y - padding, text_x + text_w + padding, text_y + text_h + padding],
                               radius=10, fill=bg_fill, outline=stroke, width=stroke_width)
    
    draw.text((text_x, text_y), text, fill=fill, font=font)


def draw_grid_background(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a grid background (graph paper, blueprint, etc.)"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", img.width))
    height = int(elem.get("height", img.height))
    cell_size = int(elem.get("cell_size", 20))
    major_every = int(elem.get("major_every", 5))  # Major line every N cells
    stroke = parse_color(elem.get("stroke", "#CCCCCC"))
    major_stroke = parse_color(elem.get("major_stroke", "#999999"))
    stroke_width = int(elem.get("stroke_width", 1))
    style = elem.get("style", "lines")  # lines, dots, crosses
    
    if style == "dots":
        for gx in range(0, width + 1, cell_size):
            for gy in range(0, height + 1, cell_size):
                is_major = (gx // cell_size) % major_every == 0 and (gy // cell_size) % major_every == 0
                color = major_stroke if is_major else stroke
                size = 2 if is_major else 1
                draw.ellipse([x + gx - size, y + gy - size, x + gx + size, y + gy + size], fill=color)
    elif style == "crosses":
        cross_size = 3
        for gx in range(0, width + 1, cell_size):
            for gy in range(0, height + 1, cell_size):
                is_major = (gx // cell_size) % major_every == 0 and (gy // cell_size) % major_every == 0
                color = major_stroke if is_major else stroke
                draw.line([x + gx - cross_size, y + gy, x + gx + cross_size, y + gy], fill=color, width=stroke_width)
                draw.line([x + gx, y + gy - cross_size, x + gx, y + gy + cross_size], fill=color, width=stroke_width)
    else:
        # Lines
        for gx in range(0, width + 1, cell_size):
            is_major = (gx // cell_size) % major_every == 0
            color = major_stroke if is_major else stroke
            w = stroke_width + 1 if is_major else stroke_width
            draw.line([x + gx, y, x + gx, y + height], fill=color, width=w)
        for gy in range(0, height + 1, cell_size):
            is_major = (gy // cell_size) % major_every == 0
            color = major_stroke if is_major else stroke
            w = stroke_width + 1 if is_major else stroke_width
            draw.line([x, y + gy, x + width, y + gy], fill=color, width=w)


def draw_flowchart_shape(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a flowchart shape"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 120))
    height = int(elem.get("height", 60))
    shape = elem.get("shape", "process")  # process, decision, terminal, io, document, database, predefined
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 2))
    text = elem.get("text", "")
    text_fill = parse_color(elem.get("text_fill", "#000000"))
    font_size = int(elem.get("font_size", 14))
    
    if shape == "process":
        # Rectangle
        draw.rectangle([x, y, x + width, y + height], fill=fill, outline=stroke, width=stroke_width)
    elif shape == "decision":
        # Diamond
        cx, cy = x + width // 2, y + height // 2
        points = [(cx, y), (x + width, cy), (cx, y + height), (x, cy)]
        draw.polygon(points, fill=fill, outline=stroke, width=stroke_width)
    elif shape == "terminal":
        # Rounded rectangle (start/end)
        draw.rounded_rectangle([x, y, x + width, y + height], radius=height // 2, fill=fill, outline=stroke, width=stroke_width)
    elif shape == "io":
        # Parallelogram (input/output)
        skew = width // 6
        points = [(x + skew, y), (x + width, y), (x + width - skew, y + height), (x, y + height)]
        draw.polygon(points, fill=fill, outline=stroke, width=stroke_width)
    elif shape == "document":
        # Rectangle with wavy bottom
        draw.rectangle([x, y, x + width, y + height - 10], fill=fill, outline=stroke, width=stroke_width)
        # Wavy bottom (simplified)
        for wx in range(0, width, 4):
            wave_y = y + height - 10 + int(5 * math.sin(wx / 10))
            draw.line([x + wx, y + height - 10, x + wx, wave_y], fill=fill, width=2)
    elif shape == "database":
        # Cylinder
        ellipse_h = height // 5
        draw.ellipse([x, y, x + width, y + ellipse_h * 2], fill=fill, outline=stroke, width=stroke_width)
        draw.rectangle([x, y + ellipse_h, x + width, y + height - ellipse_h], fill=fill)
        draw.line([x, y + ellipse_h, x, y + height - ellipse_h], fill=stroke, width=stroke_width)
        draw.line([x + width, y + ellipse_h, x + width, y + height - ellipse_h], fill=stroke, width=stroke_width)
        draw.arc([x, y + height - ellipse_h * 2, x + width, y + height], 0, 180, fill=stroke, width=stroke_width)
    elif shape == "predefined":
        # Rectangle with double vertical lines
        draw.rectangle([x, y, x + width, y + height], fill=fill, outline=stroke, width=stroke_width)
        bar_w = width // 8
        draw.line([x + bar_w, y, x + bar_w, y + height], fill=stroke, width=stroke_width)
        draw.line([x + width - bar_w, y, x + width - bar_w, y + height], fill=stroke, width=stroke_width)
    
    # Draw text centered
    if text:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        text_x = x + (width - text_w) // 2
        text_y = y + (height - text_h) // 2
        draw.text((text_x, text_y), text, fill=text_fill, font=font)


def draw_connector(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a connector line between shapes (orthogonal, curved, straight)"""
    x1, y1 = elem.get("x1", 0), elem.get("y1", 0)
    x2, y2 = elem.get("x2", 100), elem.get("y2", 100)
    style = elem.get("style", "straight")  # straight, orthogonal, curved
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 2))
    arrow = elem.get("arrow", True)
    arrow_size = elem.get("arrow_size", 10)
    
    if style == "orthogonal":
        # Right-angle connector
        mid_x = (x1 + x2) // 2
        points = [(x1, y1), (mid_x, y1), (mid_x, y2), (x2, y2)]
        draw.line(points, fill=stroke, width=stroke_width)
        end_angle = 0 if x2 > mid_x else math.pi
    elif style == "curved":
        # Bezier-like curve (approximate with segments)
        points = []
        cx1, cy1 = (x1 + x2) // 2, y1
        cx2, cy2 = (x1 + x2) // 2, y2
        for t in [i / 20 for i in range(21)]:
            px = (1-t)**3 * x1 + 3*(1-t)**2*t * cx1 + 3*(1-t)*t**2 * cx2 + t**3 * x2
            py = (1-t)**3 * y1 + 3*(1-t)**2*t * cy1 + 3*(1-t)*t**2 * cy2 + t**3 * y2
            points.append((px, py))
        draw.line(points, fill=stroke, width=stroke_width)
        # Calculate end angle from last segment
        end_angle = math.atan2(y2 - points[-2][1], x2 - points[-2][0])
    else:
        # Straight line
        draw.line([x1, y1, x2, y2], fill=stroke, width=stroke_width)
        end_angle = math.atan2(y2 - y1, x2 - x1)
    
    # Draw arrow head
    if arrow:
        p1 = (x2, y2)
        p2 = (x2 - arrow_size * math.cos(end_angle - math.pi/6), y2 - arrow_size * math.sin(end_angle - math.pi/6))
        p3 = (x2 - arrow_size * math.cos(end_angle + math.pi/6), y2 - arrow_size * math.sin(end_angle + math.pi/6))
        draw.polygon([p1, p2, p3], fill=stroke)


# --- Cartoon Elements ---

def draw_emanata(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw cartoon emanata (visual emotion symbols)"""
    cx, cy = elem.get("cx", 100), elem.get("cy", 100)
    style = elem.get("style", "sweat")  # sweat, anger, confusion, surprise, love, sleep
    size = int(elem.get("size", 20))
    fill = parse_color(elem.get("fill"))
    stroke = parse_color(elem.get("stroke", "#000000"))
    count = int(elem.get("count", 3))
    
    if style == "sweat":
        # Sweat drops
        for i in range(count):
            angle = -math.pi/4 + (i / max(count-1, 1)) * math.pi/4
            dx = size * 1.5 * math.cos(angle)
            dy = size * 1.5 * math.sin(angle)
            # Teardrop shape
            points = [
                (cx + dx, cy + dy - size//2),
                (cx + dx + size//4, cy + dy + size//3),
                (cx + dx, cy + dy + size//2),
                (cx + dx - size//4, cy + dy + size//3),
            ]
            draw.polygon(points, fill=fill or (135, 206, 250), outline=stroke)
    
    elif style == "anger":
        # Anger cross/vein marks
        for i in range(count):
            angle = i * (2 * math.pi / count)
            x = cx + size * math.cos(angle)
            y = cy + size * math.sin(angle)
            cross_size = size // 2
            draw.line([x - cross_size, y - cross_size, x + cross_size, y + cross_size], fill=stroke or (255, 0, 0), width=3)
            draw.line([x + cross_size, y - cross_size, x - cross_size, y + cross_size], fill=stroke or (255, 0, 0), width=3)
    
    elif style == "confusion":
        # Question marks or spirals
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)
        except:
            font = ImageFont.load_default()
        draw.text((cx - size//4, cy - size), "?", fill=stroke, font=font)
    
    elif style == "surprise":
        # Exclamation marks or starbursts
        for i in range(6):
            angle = i * math.pi / 3
            x1 = cx + size * 0.5 * math.cos(angle)
            y1 = cy + size * 0.5 * math.sin(angle)
            x2 = cx + size * math.cos(angle)
            y2 = cy + size * math.sin(angle)
            draw.line([x1, y1, x2, y2], fill=stroke, width=2)
    
    elif style == "love":
        # Heart shapes
        for i in range(count):
            hx = cx + (i - count//2) * size
            hy = cy
            # Simple heart
            draw.ellipse([hx - size//3, hy - size//4, hx, hy + size//6], fill=fill or (255, 105, 180))
            draw.ellipse([hx, hy - size//4, hx + size//3, hy + size//6], fill=fill or (255, 105, 180))
            draw.polygon([(hx - size//3, hy), (hx + size//3, hy), (hx, hy + size//2)], fill=fill or (255, 105, 180))
    
    elif style == "sleep":
        # Z's
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)
        except:
            font = ImageFont.load_default()
        for i in range(count):
            z_size = size - i * 5
            draw.text((cx + i * 15, cy - i * 15), "Z", fill=stroke, font=font)


def draw_cartoon_strip(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a horizontal cartoon strip layout"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 900))
    height = int(elem.get("height", 300))
    panels = int(elem.get("panels", 3))
    gutter = int(elem.get("gutter", 15))
    border = int(elem.get("border", 3))
    border_color = parse_color(elem.get("border_color", "#000000"))
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    
    panel_width = (width - gutter * (panels + 1)) // panels
    
    for i in range(panels):
        px = x + gutter + i * (panel_width + gutter)
        draw.rectangle([px, y, px + panel_width, y + height], fill=fill, outline=border_color, width=border)


# --- Magazine Elements ---

def draw_headline(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a magazine-style headline"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    text = elem.get("text", "HEADLINE")
    font_size = int(elem.get("font_size", 72))
    fill = parse_color(elem.get("fill", "#000000"))
    stroke = parse_color(elem.get("stroke"))
    stroke_width = int(elem.get("stroke_width", 3))
    style = elem.get("style", "bold")  # bold, italic, outline, shadow
    letter_spacing = int(elem.get("letter_spacing", 0))
    max_width = elem.get("max_width")
    
    try:
        if style == "italic":
            font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf", font_size)
        else:
            font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", font_size)
    except:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            font = ImageFont.load_default()
    
    if style == "shadow":
        draw.text((x + 4, y + 4), text, fill=(0, 0, 0, 128), font=font)
        draw.text((x, y), text, fill=fill, font=font)
    elif style == "outline" and stroke:
        for ox in range(-stroke_width, stroke_width + 1):
            for oy in range(-stroke_width, stroke_width + 1):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), text, fill=stroke, font=font)
        draw.text((x, y), text, fill=fill, font=font)
    else:
        draw.text((x, y), text, fill=fill, font=font)


def draw_cover_line(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a magazine cover teaser line"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    main_text = elem.get("main_text", "")
    sub_text = elem.get("sub_text", "")
    main_size = int(elem.get("main_size", 24))
    sub_size = int(elem.get("sub_size", 14))
    main_fill = parse_color(elem.get("main_fill", "#000000"))
    sub_fill = parse_color(elem.get("sub_fill", "#666666"))
    accent = parse_color(elem.get("accent"))  # Optional accent color for highlight
    
    try:
        main_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", main_size)
        sub_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", sub_size)
    except:
        main_font = sub_font = ImageFont.load_default()
    
    # Draw main text
    draw.text((x, y), main_text, fill=main_fill, font=main_font)
    
    # Draw sub text below
    if sub_text:
        draw.text((x, y + main_size + 5), sub_text, fill=sub_fill, font=sub_font)


def draw_barcode(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a simple barcode placeholder"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 100))
    height = int(elem.get("height", 50))
    code = elem.get("code", "1234567890")
    fill = parse_color(elem.get("fill", "#000000"))
    bg = parse_color(elem.get("bg", "#FFFFFF"))
    
    # Draw background
    draw.rectangle([x, y, x + width, y + height], fill=bg)
    
    # Generate pseudo-barcode pattern from code
    import random
    random.seed(hash(code))
    
    bar_x = x + 5
    while bar_x < x + width - 5:
        bar_width = random.choice([1, 2, 3])
        draw.rectangle([bar_x, y + 5, bar_x + bar_width, y + height - 15], fill=fill)
        bar_x += bar_width + random.choice([1, 2])
    
    # Draw code text below
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Courier New.ttf", 10)
    except:
        font = ImageFont.load_default()
    
    bbox = draw.textbbox((0, 0), code, font=font)
    text_w = bbox[2] - bbox[0]
    draw.text((x + (width - text_w) // 2, y + height - 12), code, fill=fill, font=font)


def draw_badge(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a badge/sticker element"""
    cx, cy = int(elem.get("cx", 50)), int(elem.get("cy", 50))
    radius = int(elem.get("radius", 40))
    text = elem.get("text", "")
    fill = parse_color(elem.get("fill", "#FF0000"))
    stroke = parse_color(elem.get("stroke", "#FFFFFF"))
    stroke_width = int(elem.get("stroke_width", 3))
    text_fill = parse_color(elem.get("text_fill", "#FFFFFF"))
    style = elem.get("style", "circle")  # circle, star, ribbon
    font_size = int(elem.get("font_size", 14))
    
    if style == "star":
        # Star burst
        points = []
        for i in range(12):
            angle = i * math.pi / 6 - math.pi / 2
            r = radius if i % 2 == 0 else radius * 0.7
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        draw.polygon(points, fill=fill, outline=stroke, width=stroke_width)
    elif style == "ribbon":
        # Ribbon banner
        draw.polygon([
            (cx - radius, cy - radius // 3),
            (cx + radius, cy - radius // 3),
            (cx + radius + radius // 4, cy),
            (cx + radius, cy + radius // 3),
            (cx - radius, cy + radius // 3),
            (cx - radius - radius // 4, cy),
        ], fill=fill, outline=stroke, width=stroke_width)
    else:
        # Circle
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=fill, outline=stroke, width=stroke_width)
    
    # Draw text
    if text:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        draw.text((cx - text_w // 2, cy - text_h // 2), text, fill=text_fill, font=font)


# --- Charts & Data Visualization ---

def draw_pie_chart(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a pie chart"""
    cx, cy = int(elem.get("cx", 150)), int(elem.get("cy", 150))
    radius = int(elem.get("radius", 100))
    data = elem.get("data", [])  # List of {"value": 30, "label": "A", "color": "#ff0000"}
    stroke = parse_color(elem.get("stroke", "#FFFFFF"))
    stroke_width = int(elem.get("stroke_width", 2))
    show_labels = elem.get("show_labels", True)
    
    if not data:
        return
    
    total = sum(d.get("value", 0) for d in data)
    if total == 0:
        return
    
    start_angle = -90  # Start from top
    
    for d in data:
        value = d.get("value", 0)
        sweep = (value / total) * 360
        color = parse_color(d.get("color", "#CCCCCC"))
        
        # Draw pie slice
        draw.pieslice(
            [cx - radius, cy - radius, cx + radius, cy + radius],
            start=start_angle, end=start_angle + sweep,
            fill=color, outline=stroke, width=stroke_width
        )
        
        # Draw label
        if show_labels and d.get("label"):
            mid_angle = math.radians(start_angle + sweep / 2)
            label_r = radius * 0.7
            lx = cx + label_r * math.cos(mid_angle)
            ly = cy + label_r * math.sin(mid_angle)
            
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
            except:
                font = ImageFont.load_default()
            
            label = d.get("label")
            bbox = draw.textbbox((0, 0), label, font=font)
            text_w = bbox[2] - bbox[0]
            draw.text((lx - text_w // 2, ly - 6), label, fill=(255, 255, 255), font=font)
        
        start_angle += sweep


def draw_bar_chart(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a bar chart"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 200))
    data = elem.get("data", [])  # List of {"value": 30, "label": "A", "color": "#ff0000"}
    orientation = elem.get("orientation", "vertical")  # vertical or horizontal
    stroke = parse_color(elem.get("stroke", "#333333"))
    bar_gap = int(elem.get("bar_gap", 10))
    show_values = elem.get("show_values", True)
    
    if not data:
        return
    
    max_value = max(d.get("value", 0) for d in data)
    if max_value == 0:
        max_value = 1
    
    n_bars = len(data)
    
    if orientation == "vertical":
        bar_width = (width - bar_gap * (n_bars + 1)) // n_bars
        
        # Draw axis
        draw.line([x, y + height, x + width, y + height], fill=stroke, width=2)
        draw.line([x, y, x, y + height], fill=stroke, width=2)
        
        for i, d in enumerate(data):
            value = d.get("value", 0)
            bar_h = int((value / max_value) * (height - 20))
            bar_x = x + bar_gap + i * (bar_width + bar_gap)
            bar_y = y + height - bar_h
            color = parse_color(d.get("color", "#4A90D9"))
            
            draw.rectangle([bar_x, bar_y, bar_x + bar_width, y + height], fill=color)
            
            # Label
            if d.get("label"):
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
                except:
                    font = ImageFont.load_default()
                label = d.get("label")
                bbox = draw.textbbox((0, 0), label, font=font)
                text_w = bbox[2] - bbox[0]
                draw.text((bar_x + (bar_width - text_w) // 2, y + height + 5), label, fill=stroke, font=font)
            
            # Value
            if show_values:
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
                except:
                    font = ImageFont.load_default()
                val_str = str(int(value))
                bbox = draw.textbbox((0, 0), val_str, font=font)
                text_w = bbox[2] - bbox[0]
                draw.text((bar_x + (bar_width - text_w) // 2, bar_y - 15), val_str, fill=stroke, font=font)


def draw_line_chart(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a line chart"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 200))
    data = elem.get("data", [])  # List of values or {"value": 30, "label": "A"}
    stroke = parse_color(elem.get("stroke", "#4A90D9"))
    line_width = int(elem.get("line_width", 2))
    show_points = elem.get("show_points", True)
    fill_under = elem.get("fill_under", False)
    axis_color = parse_color(elem.get("axis_color", "#333333"))
    
    if not data:
        return
    
    # Normalize data
    values = [d.get("value", d) if isinstance(d, dict) else d for d in data]
    max_value = max(values) if values else 1
    min_value = min(values) if values else 0
    value_range = max_value - min_value if max_value != min_value else 1
    
    # Draw axes
    draw.line([x, y + height, x + width, y + height], fill=axis_color, width=2)
    draw.line([x, y, x, y + height], fill=axis_color, width=2)
    
    # Calculate points
    n_points = len(values)
    points = []
    for i, v in enumerate(values):
        px = x + int((i / max(n_points - 1, 1)) * width)
        py = y + height - int(((v - min_value) / value_range) * (height - 20))
        points.append((px, py))
    
    # Fill under line
    if fill_under and len(points) > 1:
        fill_points = [(x, y + height)] + points + [(x + width, y + height)]
        draw.polygon(fill_points, fill=stroke + (50,) if len(stroke) == 3 else stroke[:3] + (50,))
    
    # Draw line
    if len(points) > 1:
        draw.line(points, fill=stroke, width=line_width)
    
    # Draw points
    if show_points:
        for px, py in points:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=stroke, outline=(255, 255, 255), width=2)


# --- Utility Elements ---

def draw_divider(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a decorative divider line"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 200))
    style = elem.get("style", "line")  # line, dots, dashes, ornate, gradient
    stroke = parse_color(elem.get("stroke", "#CCCCCC"))
    stroke_width = int(elem.get("stroke_width", 2))
    
    if style == "dots":
        for dx in range(0, width, 10):
            draw.ellipse([x + dx - 2, y - 2, x + dx + 2, y + 2], fill=stroke)
    elif style == "dashes":
        for dx in range(0, width, 15):
            draw.line([x + dx, y, x + dx + 8, y], fill=stroke, width=stroke_width)
    elif style == "ornate":
        # Line with center diamond
        mid = width // 2
        draw.line([x, y, x + mid - 10, y], fill=stroke, width=stroke_width)
        draw.line([x + mid + 10, y, x + width, y], fill=stroke, width=stroke_width)
        draw.polygon([
            (x + mid, y - 8),
            (x + mid + 8, y),
            (x + mid, y + 8),
            (x + mid - 8, y)
        ], fill=stroke)
    else:
        draw.line([x, y, x + width, y], fill=stroke, width=stroke_width)


def draw_watermark(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a watermark overlay"""
    text = elem.get("text", "WATERMARK")
    font_size = int(elem.get("font_size", 48))
    fill = elem.get("fill", "#000000")
    opacity = elem.get("opacity", 0.15)
    angle = elem.get("angle", -30)
    repeat = elem.get("repeat", True)
    
    # Parse color and add opacity
    color = parse_color(fill)
    if len(color) == 3:
        color = color + (int(255 * opacity),)
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()
    
    # Create rotated watermark
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    if repeat:
        # Tile watermark across image
        spacing_x = text_w + 100
        spacing_y = text_h + 100
        for ty in range(-img.height, img.height * 2, spacing_y):
            for tx in range(-img.width, img.width * 2, spacing_x):
                # Create small image for rotated text
                txt_img = Image.new("RGBA", (text_w + 20, text_h + 20), (0, 0, 0, 0))
                txt_draw = ImageDraw.Draw(txt_img)
                txt_draw.text((10, 10), text, fill=color, font=font)
                txt_img = txt_img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
                img.paste(txt_img, (tx, ty), txt_img)
    else:
        # Single centered watermark
        txt_img = Image.new("RGBA", (text_w + 20, text_h + 20), (0, 0, 0, 0))
        txt_draw = ImageDraw.Draw(txt_img)
        txt_draw.text((10, 10), text, fill=color, font=font)
        txt_img = txt_img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        paste_x = (img.width - txt_img.width) // 2
        paste_y = (img.height - txt_img.height) // 2
        img.paste(txt_img, (paste_x, paste_y), txt_img)


def draw_qr_placeholder(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a QR code placeholder (actual QR generation would need qrcode library)"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    size = int(elem.get("size", 100))
    fill = parse_color(elem.get("fill", "#000000"))
    bg = parse_color(elem.get("bg", "#FFFFFF"))
    
    # Draw background
    draw.rectangle([x, y, x + size, y + size], fill=bg, outline=fill, width=2)
    
    # Draw QR-like pattern
    cell_size = size // 10
    import random
    random.seed(42)
    
    # Corner markers
    for corner in [(0, 0), (7, 0), (0, 7)]:
        cx, cy = x + corner[0] * cell_size, y + corner[1] * cell_size
        draw.rectangle([cx, cy, cx + cell_size * 3, cy + cell_size * 3], fill=fill)
        draw.rectangle([cx + cell_size // 2, cy + cell_size // 2, 
                       cx + cell_size * 2.5, cy + cell_size * 2.5], fill=bg)
        draw.rectangle([cx + cell_size, cy + cell_size, 
                       cx + cell_size * 2, cy + cell_size * 2], fill=fill)
    
    # Random pattern in middle
    for row in range(3, 7):
        for col in range(3, 7):
            if random.random() > 0.5:
                cx, cy = x + col * cell_size, y + row * cell_size
                draw.rectangle([cx, cy, cx + cell_size, cy + cell_size], fill=fill)


# --- Social Media Templates ---

def draw_social_template(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a social media post template"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    platform = elem.get("platform", "instagram")  # instagram, twitter, facebook
    style = elem.get("style", "quote")  # quote, announcement, stat
    bg_color = parse_color(elem.get("bg_color", "#4A90D9"))
    text = elem.get("text", "")
    author = elem.get("author", "")
    
    # Platform dimensions
    sizes = {
        "instagram": (540, 540),  # 1:1 (scaled down)
        "twitter": (600, 314),    # ~1.91:1
        "facebook": (600, 314),
    }
    width, height = sizes.get(platform, (600, 600))
    
    # Draw background
    draw.rectangle([x, y, x + width, y + height], fill=bg_color)
    
    # Add subtle gradient overlay
    for i in range(height // 4):
        alpha = int((i / (height // 4)) * 30)
        draw.line([x, y + height - i, x + width, y + height - i], fill=(0, 0, 0, alpha))
    
    if style == "quote":
        # Large quote marks
        try:
            quote_font = ImageFont.truetype("/System/Library/Fonts/Georgia.ttf", 80)
            text_font = ImageFont.truetype("/System/Library/Fonts/Georgia.ttf", 24)
            author_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        except:
            quote_font = text_font = author_font = ImageFont.load_default()
        
        draw.text((x + 30, y + 20), "\u201C", fill=(255, 255, 255, 100), font=quote_font)
        
        # Wrap and draw text
        words = text.split()
        lines = []
        current = []
        for word in words:
            test = ' '.join(current + [word])
            if draw.textbbox((0, 0), test, font=text_font)[2] < width - 80:
                current.append(word)
            else:
                if current:
                    lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        
        text_y = y + height // 3
        for line in lines[:5]:  # Limit lines
            draw.text((x + 40, text_y), line, fill=(255, 255, 255), font=text_font)
            text_y += 35
        
        if author:
            draw.text((x + 40, y + height - 50), f"— {author}", fill=(255, 255, 255, 200), font=author_font)


# --- Education Elements ---

def draw_timeline(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a horizontal or vertical timeline"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    length = int(elem.get("length", 500))
    orientation = elem.get("orientation", "horizontal")  # horizontal or vertical
    events = elem.get("events", [])  # List of {"position": 0.25, "label": "Event 1", "date": "2020"}
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 3))
    marker_size = int(elem.get("marker_size", 10))
    marker_color = parse_color(elem.get("marker_color", "#4A90D9"))
    font_size = int(elem.get("font_size", 12))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size - 2)
    except:
        font = small_font = ImageFont.load_default()
    
    if orientation == "horizontal":
        # Draw main line
        draw.line([x, y, x + length, y], fill=stroke, width=stroke_width)
        # Draw end caps
        draw.line([x, y - 10, x, y + 10], fill=stroke, width=stroke_width)
        draw.line([x + length, y - 10, x + length, y + 10], fill=stroke, width=stroke_width)
        
        # Draw events
        for i, event in enumerate(events):
            pos = event.get("position", i / max(len(events) - 1, 1))
            ex = x + int(pos * length)
            
            # Marker
            draw.ellipse([ex - marker_size//2, y - marker_size//2, 
                         ex + marker_size//2, y + marker_size//2], fill=marker_color)
            
            # Label (alternate above/below)
            label = event.get("label", "")
            date = event.get("date", "")
            if i % 2 == 0:
                if date:
                    draw.text((ex - 20, y - 35), date, fill=stroke, font=small_font)
                draw.text((ex - 20, y - 50), label, fill=stroke, font=font)
            else:
                if date:
                    draw.text((ex - 20, y + 20), date, fill=stroke, font=small_font)
                draw.text((ex - 20, y + 35), label, fill=stroke, font=font)
    else:
        # Vertical timeline
        draw.line([x, y, x, y + length], fill=stroke, width=stroke_width)
        draw.line([x - 10, y, x + 10, y], fill=stroke, width=stroke_width)
        draw.line([x - 10, y + length, x + 10, y + length], fill=stroke, width=stroke_width)
        
        for i, event in enumerate(events):
            pos = event.get("position", i / max(len(events) - 1, 1))
            ey = y + int(pos * length)
            
            draw.ellipse([x - marker_size//2, ey - marker_size//2,
                         x + marker_size//2, ey + marker_size//2], fill=marker_color)
            
            label = event.get("label", "")
            date = event.get("date", "")
            draw.text((x + 20, ey - 8), f"{date} - {label}" if date else label, fill=stroke, font=font)


def draw_venn_diagram(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a Venn diagram (2 or 3 circles)"""
    cx, cy = int(elem.get("cx", 200)), int(elem.get("cy", 200))
    radius = int(elem.get("radius", 100))
    circles = elem.get("circles", 2)  # 2 or 3
    labels = elem.get("labels", [])  # ["A", "B"] or ["A", "B", "C"]
    colors = elem.get("colors", ["#FF6B6B80", "#4ECDC480", "#45B7D180"])
    stroke = parse_color(elem.get("stroke", "#333333"))
    stroke_width = int(elem.get("stroke_width", 2))
    center_label = elem.get("center_label", "")
    font_size = int(elem.get("font_size", 16))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()
    
    overlap = radius * 0.6
    
    # Create overlay for transparency
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    
    if circles >= 2:
        # Left circle
        c1x = cx - overlap // 2
        color1 = parse_color(colors[0]) if len(colors) > 0 else (255, 107, 107, 128)
        overlay_draw.ellipse([c1x - radius, cy - radius, c1x + radius, cy + radius], fill=color1)
        
        # Right circle
        c2x = cx + overlap // 2
        color2 = parse_color(colors[1]) if len(colors) > 1 else (78, 205, 196, 128)
        overlay_draw.ellipse([c2x - radius, cy - radius, c2x + radius, cy + radius], fill=color2)
    
    if circles >= 3:
        # Bottom circle
        c3y = cy + int(overlap * 0.866)
        color3 = parse_color(colors[2]) if len(colors) > 2 else (69, 183, 209, 128)
        overlay_draw.ellipse([cx - radius, c3y - radius, cx + radius, c3y + radius], fill=color3)
    
    # Composite overlay
    img.paste(overlay, (0, 0), overlay)
    
    # Draw outlines
    if circles >= 2:
        draw.ellipse([c1x - radius, cy - radius, c1x + radius, cy + radius], outline=stroke, width=stroke_width)
        draw.ellipse([c2x - radius, cy - radius, c2x + radius, cy + radius], outline=stroke, width=stroke_width)
        if len(labels) > 0:
            draw.text((c1x - radius - 30, cy - 8), labels[0], fill=stroke, font=font)
        if len(labels) > 1:
            draw.text((c2x + radius + 10, cy - 8), labels[1], fill=stroke, font=font)
    
    if circles >= 3:
        draw.ellipse([cx - radius, c3y - radius, cx + radius, c3y + radius], outline=stroke, width=stroke_width)
        if len(labels) > 2:
            draw.text((cx - 10, c3y + radius + 10), labels[2], fill=stroke, font=font)
    
    # Center label
    if center_label:
        bbox = draw.textbbox((0, 0), center_label, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw // 2, cy - 8), center_label, fill=stroke, font=font)


def draw_flashcard(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a flashcard"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 200))
    front_text = elem.get("front", "Question")
    back_text = elem.get("back", "")  # If provided, shows divider
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    stroke = parse_color(elem.get("stroke", "#333333"))
    accent = parse_color(elem.get("accent", "#4A90D9"))
    font_size = int(elem.get("font_size", 18))
    show_lines = elem.get("show_lines", True)
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()
    
    # Card shadow
    draw.rectangle([x + 4, y + 4, x + width + 4, y + height + 4], fill=(200, 200, 200))
    
    # Main card
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, fill=fill, outline=stroke, width=2)
    
    # Top accent bar
    draw.rectangle([x, y, x + width, y + 8], fill=accent)
    draw.rounded_rectangle([x, y, x + width, y + 12], radius=10, fill=accent)
    draw.rectangle([x, y + 5, x + width, y + 12], fill=accent)
    
    # Lines for writing
    if show_lines:
        for ly in range(y + 50, y + height - 20, 25):
            draw.line([x + 20, ly, x + width - 20, ly], fill=(220, 220, 220), width=1)
    
    # Front text
    bbox = draw.textbbox((0, 0), front_text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 30), front_text, fill=stroke, font=font)


def draw_certificate(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a certificate/diploma"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 600))
    height = int(elem.get("height", 400))
    title = elem.get("title", "Certificate of Achievement")
    recipient = elem.get("recipient", "John Doe")
    description = elem.get("description", "for outstanding performance")
    date = elem.get("date", "")
    signature = elem.get("signature", "")
    fill = parse_color(elem.get("fill", "#FFFEF5"))
    border_color = parse_color(elem.get("border_color", "#C9A227"))
    text_color = parse_color(elem.get("text_color", "#333333"))
    
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf", 32)
        name_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Apple Chancery.ttf", 36)
        text_font = ImageFont.truetype("/System/Library/Fonts/Times New Roman.ttf", 16)
    except:
        title_font = name_font = text_font = ImageFont.load_default()
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=fill)
    
    # Decorative border (multiple lines)
    for i in range(3):
        offset = 10 + i * 8
        draw.rectangle([x + offset, y + offset, x + width - offset, y + height - offset], 
                      outline=border_color, width=2 if i == 1 else 1)
    
    # Corner ornaments
    corner_size = 30
    for cx, cy in [(x + 25, y + 25), (x + width - 25, y + 25), 
                   (x + 25, y + height - 25), (x + width - 25, y + height - 25)]:
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=border_color)
    
    # Title
    bbox = draw.textbbox((0, 0), title, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 60), title, fill=border_color, font=title_font)
    
    # Decorative line
    draw.line([x + 100, y + 110, x + width - 100, y + 110], fill=border_color, width=2)
    
    # "This is to certify that"
    certify_text = "This is to certify that"
    bbox = draw.textbbox((0, 0), certify_text, font=text_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 140), certify_text, fill=text_color, font=text_font)
    
    # Recipient name
    bbox = draw.textbbox((0, 0), recipient, font=name_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 170), recipient, fill=text_color, font=name_font)
    
    # Description
    bbox = draw.textbbox((0, 0), description, font=text_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 230), description, fill=text_color, font=text_font)
    
    # Date and signature line
    if date or signature:
        line_y = y + height - 80
        draw.line([x + 80, line_y, x + 200, line_y], fill=text_color, width=1)
        draw.line([x + width - 200, line_y, x + width - 80, line_y], fill=text_color, width=1)
        
        if date:
            draw.text((x + 110, line_y + 5), date, fill=text_color, font=text_font)
        draw.text((x + 120, line_y - 20), "Date", fill=text_color, font=text_font)
        
        if signature:
            draw.text((x + width - 180, line_y + 5), signature, fill=text_color, font=text_font)
        draw.text((x + width - 170, line_y - 20), "Signature", fill=text_color, font=text_font)


def draw_equation(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a mathematical equation with basic formatting"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    equation = elem.get("equation", "E = mc²")
    font_size = int(elem.get("font_size", 24))
    fill = parse_color(elem.get("fill", "#000000"))
    bg = parse_color(elem.get("bg"))
    box = elem.get("box", False)
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Times New Roman.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # Replace common math symbols
    display = equation.replace("*", "×").replace("/", "÷")
    
    bbox = draw.textbbox((0, 0), display, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    
    if box or bg:
        padding = 10
        if bg:
            draw.rectangle([x - padding, y - padding, x + tw + padding, y + th + padding], fill=bg)
        if box:
            draw.rectangle([x - padding, y - padding, x + tw + padding, y + th + padding], outline=fill, width=1)
    
    draw.text((x, y), display, fill=fill, font=font)


# --- Business Elements ---

def draw_business_card(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a business card layout"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 350))
    height = int(elem.get("height", 200))
    name = elem.get("name", "John Doe")
    title = elem.get("title", "Software Engineer")
    company = elem.get("company", "")
    email = elem.get("email", "")
    phone = elem.get("phone", "")
    website = elem.get("website", "")
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    accent = parse_color(elem.get("accent", "#2C3E50"))
    text_color = parse_color(elem.get("text_color", "#333333"))
    style = elem.get("style", "modern")  # modern, classic, minimal
    
    try:
        name_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
        info_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    except:
        name_font = title_font = info_font = ImageFont.load_default()
    
    # Card background
    draw.rectangle([x, y, x + width, y + height], fill=fill)
    
    if style == "modern":
        # Side accent bar
        draw.rectangle([x, y, x + 8, y + height], fill=accent)
        
        # Name and title
        draw.text((x + 25, y + 30), name, fill=accent, font=name_font)
        draw.text((x + 25, y + 60), title, fill=text_color, font=title_font)
        
        if company:
            draw.text((x + 25, y + 80), company, fill=(128, 128, 128), font=info_font)
        
        # Contact info
        info_y = y + height - 60
        if email:
            draw.text((x + 25, info_y), f"✉ {email}", fill=text_color, font=info_font)
            info_y += 18
        if phone:
            draw.text((x + 25, info_y), f"☎ {phone}", fill=text_color, font=info_font)
        if website:
            draw.text((x + width - 150, y + height - 30), website, fill=accent, font=info_font)
    
    elif style == "classic":
        # Centered layout with lines
        draw.line([x + 30, y + height // 2, x + width - 30, y + height // 2], fill=accent, width=1)
        
        bbox = draw.textbbox((0, 0), name, font=name_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 40), name, fill=accent, font=name_font)
        
        bbox = draw.textbbox((0, 0), title, font=title_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 70), title, fill=text_color, font=title_font)
        
        info_y = y + height // 2 + 20
        for info in [email, phone, website]:
            if info:
                bbox = draw.textbbox((0, 0), info, font=info_font)
                tw = bbox[2] - bbox[0]
                draw.text((x + (width - tw) // 2, info_y), info, fill=text_color, font=info_font)
                info_y += 20
    
    # Border
    draw.rectangle([x, y, x + width, y + height], outline=(200, 200, 200), width=1)


def draw_org_chart_node(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an organizational chart node"""
    x, y = int(elem.get("x", 100)), int(elem.get("y", 50))
    width = int(elem.get("width", 150))
    height = int(elem.get("height", 70))
    name = elem.get("name", "Employee")
    title = elem.get("title", "Position")
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    stroke = parse_color(elem.get("stroke", "#333333"))
    header_color = parse_color(elem.get("header_color", "#4A90D9"))
    
    try:
        name_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    except:
        name_font = title_font = ImageFont.load_default()
    
    # Shadow
    draw.rounded_rectangle([x + 3, y + 3, x + width + 3, y + height + 3], radius=5, fill=(200, 200, 200))
    
    # Main card
    draw.rounded_rectangle([x, y, x + width, y + height], radius=5, fill=fill, outline=stroke, width=1)
    
    # Header bar
    draw.rounded_rectangle([x, y, x + width, y + 25], radius=5, fill=header_color)
    draw.rectangle([x, y + 15, x + width, y + 25], fill=header_color)
    
    # Text
    bbox = draw.textbbox((0, 0), name, font=name_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 5), name, fill=(255, 255, 255), font=name_font)
    
    bbox = draw.textbbox((0, 0), title, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 40), title, fill=stroke, font=title_font)


def draw_progress_bar(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a progress bar"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 30))
    progress = min(max(elem.get("progress", 0.5), 0), 1)  # 0-1
    fill = parse_color(elem.get("fill", "#4A90D9"))
    bg = parse_color(elem.get("bg", "#E0E0E0"))
    stroke = parse_color(elem.get("stroke"))
    show_percent = elem.get("show_percent", True)
    style = elem.get("style", "rounded")  # rounded, flat, striped
    label = elem.get("label", "")
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
    except:
        font = ImageFont.load_default()
    
    radius = height // 2 if style == "rounded" else 0
    
    # Background
    if style == "rounded":
        draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, fill=bg)
    else:
        draw.rectangle([x, y, x + width, y + height], fill=bg)
    
    # Progress fill
    fill_width = int(width * progress)
    if fill_width > 0:
        if style == "rounded":
            draw.rounded_rectangle([x, y, x + fill_width, y + height], radius=radius, fill=fill)
        elif style == "striped":
            draw.rectangle([x, y, x + fill_width, y + height], fill=fill)
            # Add stripes
            for sx in range(0, fill_width, 15):
                draw.polygon([
                    (x + sx, y + height),
                    (x + sx + 10, y),
                    (x + sx + 15, y),
                    (x + sx + 5, y + height)
                ], fill=(255, 255, 255, 50))
        else:
            draw.rectangle([x, y, x + fill_width, y + height], fill=fill)
    
    # Border
    if stroke:
        if style == "rounded":
            draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, outline=stroke, width=1)
        else:
            draw.rectangle([x, y, x + width, y + height], outline=stroke, width=1)
    
    # Percentage text
    if show_percent:
        pct_text = f"{int(progress * 100)}%"
        bbox = draw.textbbox((0, 0), pct_text, font=font)
        tw = bbox[2] - bbox[0]
        text_x = x + (width - tw) // 2
        text_y = y + (height - 12) // 2
        # Use contrasting color
        text_color = (255, 255, 255) if progress > 0.5 else (0, 0, 0)
        draw.text((text_x, text_y), pct_text, fill=text_color, font=font)
    
    # Label
    if label:
        draw.text((x, y - 20), label, fill=(100, 100, 100), font=font)


def draw_invoice_header(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an invoice header"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 600))
    company = elem.get("company", "Company Name")
    invoice_num = elem.get("invoice_num", "INV-001")
    date = elem.get("date", "")
    due_date = elem.get("due_date", "")
    bill_to = elem.get("bill_to", "")
    accent = parse_color(elem.get("accent", "#2C3E50"))
    
    try:
        company_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        label_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
        value_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except:
        company_font = label_font = value_font = ImageFont.load_default()
    
    # Company name
    draw.text((x + 20, y + 20), company, fill=accent, font=company_font)
    
    # INVOICE label
    draw.text((x + width - 120, y + 20), "INVOICE", fill=accent, font=company_font)
    
    # Divider
    draw.line([x + 20, y + 70, x + width - 20, y + 70], fill=accent, width=2)
    
    # Invoice details
    detail_y = y + 90
    draw.text((x + width - 150, detail_y), "Invoice #:", fill=(128, 128, 128), font=label_font)
    draw.text((x + width - 80, detail_y), invoice_num, fill=(0, 0, 0), font=value_font)
    
    if date:
        detail_y += 25
        draw.text((x + width - 150, detail_y), "Date:", fill=(128, 128, 128), font=label_font)
        draw.text((x + width - 80, detail_y), date, fill=(0, 0, 0), font=value_font)
    
    if due_date:
        detail_y += 25
        draw.text((x + width - 150, detail_y), "Due Date:", fill=(128, 128, 128), font=label_font)
        draw.text((x + width - 80, detail_y), due_date, fill=(0, 0, 0), font=value_font)
    
    # Bill to
    if bill_to:
        draw.text((x + 20, y + 90), "Bill To:", fill=(128, 128, 128), font=label_font)
        draw.text((x + 20, y + 105), bill_to, fill=(0, 0, 0), font=value_font)


def draw_table(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a data table"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    headers = elem.get("headers", ["Col 1", "Col 2", "Col 3"])
    rows = elem.get("rows", [])  # List of lists
    col_widths = elem.get("col_widths", [100] * len(headers))
    row_height = int(elem.get("row_height", 30))
    header_fill = parse_color(elem.get("header_fill", "#4A90D9"))
    header_text = parse_color(elem.get("header_text", "#FFFFFF"))
    row_fill = parse_color(elem.get("row_fill", "#FFFFFF"))
    alt_fill = parse_color(elem.get("alt_fill", "#F5F5F5"))
    stroke = parse_color(elem.get("stroke", "#DDDDDD"))
    text_color = parse_color(elem.get("text_color", "#333333"))
    font_size = int(elem.get("font_size", 12))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        bold_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = bold_font = ImageFont.load_default()
    
    total_width = sum(col_widths)
    
    # Draw header row
    draw.rectangle([x, y, x + total_width, y + row_height], fill=header_fill)
    col_x = x
    for i, header in enumerate(headers):
        w = col_widths[i] if i < len(col_widths) else 100
        draw.text((col_x + 10, y + 8), str(header), fill=header_text, font=bold_font)
        col_x += w
    
    # Draw data rows
    for row_idx, row in enumerate(rows):
        ry = y + (row_idx + 1) * row_height
        fill = alt_fill if row_idx % 2 == 1 else row_fill
        draw.rectangle([x, ry, x + total_width, ry + row_height], fill=fill)
        
        col_x = x
        for i, cell in enumerate(row):
            w = col_widths[i] if i < len(col_widths) else 100
            draw.text((col_x + 10, ry + 8), str(cell), fill=text_color, font=font)
            col_x += w
    
    # Draw grid lines
    total_rows = len(rows) + 1
    # Horizontal lines
    for i in range(total_rows + 1):
        ly = y + i * row_height
        draw.line([x, ly, x + total_width, ly], fill=stroke, width=1)
    # Vertical lines
    col_x = x
    for w in col_widths:
        draw.line([col_x, y, col_x, y + total_rows * row_height], fill=stroke, width=1)
        col_x += w
    draw.line([col_x, y, col_x, y + total_rows * row_height], fill=stroke, width=1)


# --- Gaming Elements ---

def draw_trading_card(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a trading card frame"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 250))
    height = int(elem.get("height", 350))
    name = elem.get("name", "Card Name")
    card_type = elem.get("card_type", "Character")
    rarity = elem.get("rarity", "common")  # common, uncommon, rare, legendary
    stats = elem.get("stats", {})  # {"ATK": 100, "DEF": 80}
    description = elem.get("description", "")
    fill = parse_color(elem.get("fill", "#F5F5DC"))
    
    rarity_colors = {
        "common": "#808080",
        "uncommon": "#1E90FF",
        "rare": "#9932CC",
        "legendary": "#FFD700"
    }
    border_color = parse_color(rarity_colors.get(rarity, "#808080"))
    
    try:
        name_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        type_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
        stat_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
        desc_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 9)
    except:
        name_font = type_font = stat_font = desc_font = ImageFont.load_default()
    
    # Card border (thicker for rarer cards)
    border_width = {"common": 3, "uncommon": 4, "rare": 5, "legendary": 6}.get(rarity, 3)
    draw.rounded_rectangle([x, y, x + width, y + height], radius=15, fill=fill, outline=border_color, width=border_width)
    
    # Inner frame for art
    art_margin = 15
    art_height = int(height * 0.5)
    draw.rectangle([x + art_margin, y + 40, x + width - art_margin, y + 40 + art_height], 
                   fill=(200, 200, 200), outline=border_color, width=2)
    draw.text((x + width // 2 - 30, y + 40 + art_height // 2), "[IMAGE]", fill=(150, 150, 150), font=type_font)
    
    # Name banner
    draw.rectangle([x + 10, y + 10, x + width - 10, y + 35], fill=border_color)
    draw.text((x + 20, y + 15), name, fill=(255, 255, 255), font=name_font)
    
    # Card type
    draw.text((x + art_margin, y + 45 + art_height), card_type, fill=(100, 100, 100), font=type_font)
    
    # Rarity indicator
    draw.text((x + width - 60, y + 45 + art_height), rarity.upper(), fill=border_color, font=type_font)
    
    # Description box
    desc_y = y + 55 + art_height + 20
    draw.rectangle([x + art_margin, desc_y, x + width - art_margin, y + height - 45], 
                   fill=(255, 255, 255), outline=(200, 200, 200), width=1)
    if description:
        # Simple word wrap
        words = description.split()
        lines = []
        current = []
        for word in words:
            test = ' '.join(current + [word])
            if len(test) * 5 < width - 40:
                current.append(word)
            else:
                lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        for i, line in enumerate(lines[:3]):
            draw.text((x + art_margin + 5, desc_y + 5 + i * 14), line, fill=(50, 50, 50), font=desc_font)
    
    # Stats at bottom
    if stats:
        stat_x = x + art_margin
        stat_y = y + height - 35
        for stat_name, stat_value in list(stats.items())[:4]:
            draw.text((stat_x, stat_y), f"{stat_name}: {stat_value}", fill=(0, 0, 0), font=stat_font)
            stat_x += 60


def draw_health_bar(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a game-style health bar"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 200))
    height = int(elem.get("height", 25))
    current = elem.get("current", 75)
    maximum = elem.get("max", 100)
    show_text = elem.get("show_text", True)
    style = elem.get("style", "gradient")  # gradient, segments, simple
    bar_type = elem.get("bar_type", "health")  # health, mana, stamina, xp
    
    colors = {
        "health": ("#FF0000", "#00FF00"),
        "mana": ("#000080", "#0080FF"),
        "stamina": ("#806000", "#FFFF00"),
        "xp": ("#400080", "#8000FF")
    }
    low_color, high_color = colors.get(bar_type, ("#FF0000", "#00FF00"))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    except:
        font = ImageFont.load_default()
    
    ratio = min(max(current / maximum, 0), 1)
    
    # Background
    draw.rounded_rectangle([x, y, x + width, y + height], radius=5, fill=(40, 40, 40))
    draw.rounded_rectangle([x + 2, y + 2, x + width - 2, y + height - 2], radius=4, fill=(80, 80, 80))
    
    # Fill
    fill_width = int((width - 4) * ratio)
    if fill_width > 0:
        # Color based on health level
        if ratio > 0.5:
            fill_color = parse_color(high_color)
        elif ratio > 0.25:
            fill_color = parse_color("#FFFF00")  # Yellow warning
        else:
            fill_color = parse_color(low_color)
        
        if style == "segments":
            segment_width = (width - 4) // 10
            for i in range(int(ratio * 10)):
                sx = x + 2 + i * segment_width
                draw.rounded_rectangle([sx + 1, y + 2, sx + segment_width - 1, y + height - 2], 
                                       radius=2, fill=fill_color)
        else:
            draw.rounded_rectangle([x + 2, y + 2, x + 2 + fill_width, y + height - 2], 
                                   radius=4, fill=fill_color)
            # Highlight
            draw.line([x + 4, y + 5, x + fill_width - 2, y + 5], fill=(255, 255, 255, 100), width=2)
    
    # Text overlay
    if show_text:
        text = f"{int(current)}/{int(maximum)}"
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 6), text, fill=(255, 255, 255), font=font)


def draw_achievement(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a game achievement badge"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 80))
    title = elem.get("title", "Achievement Unlocked!")
    description = elem.get("description", "You did something awesome")
    icon = elem.get("icon", "★")
    unlocked = elem.get("unlocked", True)
    rarity = elem.get("rarity", "bronze")  # bronze, silver, gold, platinum
    
    rarity_colors = {
        "bronze": "#CD7F32",
        "silver": "#C0C0C0",
        "gold": "#FFD700",
        "platinum": "#E5E4E2"
    }
    accent = parse_color(rarity_colors.get(rarity, "#CD7F32"))
    
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
        desc_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
        icon_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
    except:
        title_font = desc_font = icon_font = ImageFont.load_default()
    
    bg_color = (50, 50, 50) if unlocked else (30, 30, 30)
    text_color = (255, 255, 255) if unlocked else (100, 100, 100)
    
    # Background
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, fill=bg_color, outline=accent, width=2)
    
    # Icon circle
    icon_size = 50
    icon_x = x + 15
    icon_y = y + (height - icon_size) // 2
    draw.ellipse([icon_x, icon_y, icon_x + icon_size, icon_y + icon_size], 
                 fill=accent if unlocked else (60, 60, 60), outline=accent, width=2)
    
    # Icon text
    icon_display = icon if unlocked else "?"
    bbox = draw.textbbox((0, 0), icon_display, font=icon_font)
    iw = bbox[2] - bbox[0]
    draw.text((icon_x + (icon_size - iw) // 2, icon_y + 10), icon_display, 
              fill=(255, 255, 255) if unlocked else (80, 80, 80), font=icon_font)
    
    # Text
    text_x = x + 80
    draw.text((text_x, y + 18), title, fill=accent if unlocked else text_color, font=title_font)
    draw.text((text_x, y + 40), description, fill=text_color, font=desc_font)
    
    # Rarity label
    draw.text((x + width - 70, y + height - 20), rarity.upper(), fill=accent, font=desc_font)


def draw_leaderboard_row(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a leaderboard entry row"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 400))
    height = int(elem.get("height", 50))
    rank = elem.get("rank", 1)
    name = elem.get("name", "Player")
    score = elem.get("score", 0)
    highlight = elem.get("highlight", False)
    
    rank_colors = {1: "#FFD700", 2: "#C0C0C0", 3: "#CD7F32"}
    
    try:
        rank_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
        name_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        score_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    except:
        rank_font = name_font = score_font = ImageFont.load_default()
    
    # Background
    bg = (60, 60, 80) if highlight else (40, 40, 50)
    draw.rounded_rectangle([x, y, x + width, y + height], radius=8, fill=bg)
    
    # Rank medal/number
    rank_color = parse_color(rank_colors.get(rank, "#FFFFFF"))
    if rank <= 3:
        draw.ellipse([x + 10, y + 10, x + 40, y + 40], fill=rank_color)
        draw.text((x + 20, y + 13), str(rank), fill=(0, 0, 0), font=rank_font)
    else:
        draw.text((x + 15, y + 13), f"#{rank}", fill=(150, 150, 150), font=rank_font)
    
    # Name
    draw.text((x + 60, y + 15), name, fill=(255, 255, 255), font=name_font)
    
    # Score
    score_text = f"{score:,}"
    bbox = draw.textbbox((0, 0), score_text, font=score_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + width - tw - 20, y + 13), score_text, fill=rank_color if rank <= 3 else (200, 200, 200), font=score_font)


# --- UI/Wireframe Elements ---

def draw_wireframe_button(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a wireframe/mockup button"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 120))
    height = int(elem.get("height", 40))
    text = elem.get("text", "Button")
    style = elem.get("style", "primary")  # primary, secondary, outline, text
    state = elem.get("state", "normal")  # normal, hover, disabled
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except:
        font = ImageFont.load_default()
    
    styles = {
        "primary": {"fill": "#4A90D9", "text": "#FFFFFF", "stroke": None},
        "secondary": {"fill": "#6C757D", "text": "#FFFFFF", "stroke": None},
        "outline": {"fill": "#FFFFFF", "text": "#4A90D9", "stroke": "#4A90D9"},
        "text": {"fill": None, "text": "#4A90D9", "stroke": None}
    }
    s = styles.get(style, styles["primary"])
    
    if state == "disabled":
        s = {"fill": "#E0E0E0", "text": "#A0A0A0", "stroke": None}
    elif state == "hover":
        # Slightly darker
        pass
    
    # Draw button
    if s["fill"]:
        draw.rounded_rectangle([x, y, x + width, y + height], radius=6, 
                               fill=parse_color(s["fill"]), 
                               outline=parse_color(s["stroke"]) if s["stroke"] else None, width=2)
    elif s["stroke"]:
        draw.rounded_rectangle([x, y, x + width, y + height], radius=6, 
                               outline=parse_color(s["stroke"]), width=2)
    
    # Text
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x + (width - tw) // 2, y + (height - th) // 2 - 2), text, fill=parse_color(s["text"]), font=font)


def draw_phone_frame(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a smartphone frame/mockup"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 280))
    height = int(elem.get("height", 580))
    style = elem.get("style", "modern")  # modern, classic
    screen_color = parse_color(elem.get("screen_color", "#FFFFFF"))
    frame_color = parse_color(elem.get("frame_color", "#1a1a1a"))
    notch = elem.get("notch", True)
    
    # Outer frame
    draw.rounded_rectangle([x, y, x + width, y + height], radius=40, fill=frame_color)
    
    # Screen
    screen_margin = 12
    screen_top = 45 if notch else 20
    draw.rounded_rectangle([x + screen_margin, y + screen_top, 
                           x + width - screen_margin, y + height - 20], 
                           radius=5, fill=screen_color)
    
    # Notch/Dynamic Island
    if notch:
        notch_width = 100
        notch_height = 28
        notch_x = x + (width - notch_width) // 2
        draw.rounded_rectangle([notch_x, y + 12, notch_x + notch_width, y + 12 + notch_height], 
                               radius=14, fill=frame_color)
    
    # Side buttons
    # Volume
    draw.rounded_rectangle([x - 3, y + 120, x, y + 160], radius=2, fill=frame_color)
    draw.rounded_rectangle([x - 3, y + 175, x, y + 215], radius=2, fill=frame_color)
    # Power
    draw.rounded_rectangle([x + width, y + 150, x + width + 3, y + 200], radius=2, fill=frame_color)


def draw_browser_frame(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a browser window mockup"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 600))
    height = int(elem.get("height", 400))
    url = elem.get("url", "https://example.com")
    title = elem.get("title", "Page Title")
    content_color = parse_color(elem.get("content_color", "#FFFFFF"))
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    except:
        font = ImageFont.load_default()
    
    # Window frame
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, fill=(240, 240, 240), outline=(200, 200, 200), width=1)
    
    # Title bar
    draw.rounded_rectangle([x, y, x + width, y + 35], radius=10, fill=(240, 240, 240))
    draw.rectangle([x, y + 20, x + width, y + 35], fill=(240, 240, 240))
    
    # Traffic lights
    draw.ellipse([x + 15, y + 12, x + 27, y + 24], fill="#FF5F57")
    draw.ellipse([x + 35, y + 12, x + 47, y + 24], fill="#FFBD2E")
    draw.ellipse([x + 55, y + 12, x + 67, y + 24], fill="#28CA41")
    
    # Title
    draw.text((x + 85, y + 10), title, fill=(100, 100, 100), font=font)
    
    # URL bar
    bar_margin = 80
    draw.rounded_rectangle([x + bar_margin, y + 45, x + width - 20, y + 70], radius=8, fill=(255, 255, 255), outline=(220, 220, 220), width=1)
    
    # Lock icon
    draw.text((x + bar_margin + 10, y + 50), "🔒", fill=(100, 100, 100), font=font)
    draw.text((x + bar_margin + 30, y + 52), url, fill=(50, 50, 50), font=font)
    
    # Toolbar divider
    draw.line([x, y + 80, x + width, y + 80], fill=(220, 220, 220), width=1)
    
    # Content area
    draw.rectangle([x + 1, y + 81, x + width - 1, y + height - 1], fill=content_color)


# --- Event/Marketing Elements ---

def draw_ticket(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an event ticket"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 400))
    height = int(elem.get("height", 150))
    event = elem.get("event", "Event Name")
    date = elem.get("date", "Jan 1, 2025")
    time = elem.get("time", "7:00 PM")
    venue = elem.get("venue", "Venue Name")
    seat = elem.get("seat", "")
    ticket_num = elem.get("ticket_num", "000001")
    accent = parse_color(elem.get("accent", "#E63946"))
    
    try:
        event_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
        detail_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
        num_font = ImageFont.truetype("/System/Library/Fonts/Courier New.ttf", 10)
    except:
        event_font = detail_font = num_font = ImageFont.load_default()
    
    # Main ticket body
    stub_width = 80
    draw.rounded_rectangle([x, y, x + width - stub_width, y + height], radius=10, fill=(255, 255, 255))
    
    # Stub
    draw.rounded_rectangle([x + width - stub_width + 5, y, x + width, y + height], radius=10, fill=(255, 255, 255))
    
    # Perforation line (dashed)
    for py in range(y + 10, y + height - 10, 8):
        draw.line([x + width - stub_width, py, x + width - stub_width, py + 4], fill=(200, 200, 200), width=1)
    
    # Accent bar
    draw.rectangle([x + 10, y + 10, x + 20, y + height - 10], fill=accent)
    
    # Event details
    draw.text((x + 35, y + 20), event, fill=accent, font=event_font)
    draw.text((x + 35, y + 55), f"📅 {date}  ⏰ {time}", fill=(100, 100, 100), font=detail_font)
    draw.text((x + 35, y + 80), f"📍 {venue}", fill=(100, 100, 100), font=detail_font)
    if seat:
        draw.text((x + 35, y + 105), f"Seat: {seat}", fill=(50, 50, 50), font=detail_font)
    
    # Stub content
    stub_x = x + width - stub_width + 15
    draw.text((stub_x, y + 20), "ADMIT", fill=accent, font=detail_font)
    draw.text((stub_x, y + 40), "ONE", fill=accent, font=detail_font)
    draw.text((stub_x, y + height - 30), ticket_num, fill=(150, 150, 150), font=num_font)
    
    # Border
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, outline=(220, 220, 220), width=1)


def draw_coupon(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a discount coupon"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 350))
    height = int(elem.get("height", 150))
    discount = elem.get("discount", "20% OFF")
    code = elem.get("code", "SAVE20")
    description = elem.get("description", "On your next purchase")
    expires = elem.get("expires", "")
    accent = parse_color(elem.get("accent", "#FF6B35"))
    
    try:
        discount_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        code_font = ImageFont.truetype("/System/Library/Fonts/Courier New.ttf", 18)
        detail_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
    except:
        discount_font = code_font = detail_font = ImageFont.load_default()
    
    # Background with zigzag edges
    draw.rectangle([x + 10, y, x + width - 10, y + height], fill=(255, 255, 255))
    
    # Left zigzag
    for zy in range(y, y + height, 20):
        draw.polygon([(x, zy + 10), (x + 15, zy), (x + 15, zy + 20)], fill=(255, 255, 255))
    
    # Right zigzag
    for zy in range(y, y + height, 20):
        draw.polygon([(x + width, zy + 10), (x + width - 15, zy), (x + width - 15, zy + 20)], fill=(255, 255, 255))
    
    # Accent stripe
    draw.rectangle([x + 15, y + 5, x + width - 15, y + 50], fill=accent)
    
    # Discount text
    draw.text((x + 30, y + 12), discount, fill=(255, 255, 255), font=discount_font)
    
    # Description
    draw.text((x + 30, y + 65), description, fill=(100, 100, 100), font=detail_font)
    
    # Code box
    draw.rounded_rectangle([x + 30, y + 95, x + 180, y + 125], radius=5, fill=(245, 245, 245), outline=(200, 200, 200), width=1)
    draw.text((x + 50, y + 100), code, fill=accent, font=code_font)
    
    # Expires
    if expires:
        draw.text((x + 200, y + 105), f"Expires: {expires}", fill=(150, 150, 150), font=detail_font)


def draw_price_tag(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a price tag"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    size = int(elem.get("size", 100))
    price = elem.get("price", "$9.99")
    original = elem.get("original", "")  # Original price for sale
    label = elem.get("label", "")  # "SALE", "NEW", etc.
    fill = parse_color(elem.get("fill", "#FF4757"))
    
    try:
        price_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", int(size * 0.25))
        label_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", int(size * 0.12))
        small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", int(size * 0.1))
    except:
        price_font = label_font = small_font = ImageFont.load_default()
    
    # Tag shape (circle with hole)
    draw.ellipse([x, y, x + size, y + size], fill=fill)
    
    # String hole
    hole_size = size // 8
    draw.ellipse([x + size - hole_size - 10, y + 10, x + size - 10, y + 10 + hole_size], fill=(255, 255, 255))
    
    # Label
    if label:
        draw.text((x + size // 2 - 15, y + 15), label, fill=(255, 255, 255), font=label_font)
    
    # Price
    bbox = draw.textbbox((0, 0), price, font=price_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (size - tw) // 2, y + size // 2 - 10), price, fill=(255, 255, 255), font=price_font)
    
    # Original price (strikethrough)
    if original:
        bbox = draw.textbbox((0, 0), original, font=small_font)
        tw = bbox[2] - bbox[0]
        orig_x = x + (size - tw) // 2
        orig_y = y + size // 2 + 20
        draw.text((orig_x, orig_y), original, fill=(255, 200, 200), font=small_font)
        draw.line([orig_x - 2, orig_y + 5, orig_x + tw + 2, orig_y + 5], fill=(255, 200, 200), width=1)


def draw_countdown(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a countdown timer display"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    days = int(elem.get("days", 0))
    hours = int(elem.get("hours", 0))
    minutes = int(elem.get("minutes", 0))
    seconds = int(elem.get("seconds", 0))
    label = elem.get("label", "Time Remaining")
    style = elem.get("style", "boxes")  # boxes, flip, minimal
    fill = parse_color(elem.get("fill", "#2C3E50"))
    accent = parse_color(elem.get("accent", "#E74C3C"))
    
    try:
        num_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
        label_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except:
        num_font = label_font = title_font = ImageFont.load_default()
    
    # Label
    if label:
        draw.text((x, y), label, fill=fill, font=title_font)
        y += 30
    
    units = [("DAYS", days), ("HRS", hours), ("MIN", minutes), ("SEC", seconds)]
    box_width = 60
    box_height = 70
    gap = 15
    
    for i, (unit_label, value) in enumerate(units):
        bx = x + i * (box_width + gap)
        
        if style == "boxes":
            # Box background
            draw.rounded_rectangle([bx, y, bx + box_width, y + box_height], radius=8, fill=fill)
            # Number
            num_str = f"{value:02d}"
            bbox = draw.textbbox((0, 0), num_str, font=num_font)
            tw = bbox[2] - bbox[0]
            draw.text((bx + (box_width - tw) // 2, y + 10), num_str, fill=(255, 255, 255), font=num_font)
            # Unit label
            bbox = draw.textbbox((0, 0), unit_label, font=label_font)
            tw = bbox[2] - bbox[0]
            draw.text((bx + (box_width - tw) // 2, y + 52), unit_label, fill=(200, 200, 200), font=label_font)
        
        # Separator colon
        if i < 3:
            draw.text((bx + box_width + 3, y + 20), ":", fill=fill, font=num_font)


# --- Photo/Art Elements ---

def draw_polaroid(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a polaroid-style photo frame"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 250))
    image_height = int(elem.get("image_height", 200))
    caption = elem.get("caption", "")
    rotation = elem.get("rotation", 0)
    fill = parse_color(elem.get("fill", "#FEFEFE"))
    shadow = elem.get("shadow", True)
    
    try:
        caption_font = ImageFont.truetype("/System/Library/Fonts/Noteworthy.ttc", 16)
    except:
        try:
            caption_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        except:
            caption_font = ImageFont.load_default()
    
    border = 15
    bottom_border = 50
    total_height = image_height + border + bottom_border
    
    # Shadow
    if shadow:
        draw.rectangle([x + 5, y + 5, x + width + 5, y + total_height + 5], fill=(180, 180, 180))
    
    # Frame
    draw.rectangle([x, y, x + width, y + total_height], fill=fill)
    
    # Image area
    draw.rectangle([x + border, y + border, x + width - border, y + border + image_height], 
                   fill=(220, 220, 220), outline=(200, 200, 200), width=1)
    draw.text((x + width // 2 - 30, y + border + image_height // 2), "[PHOTO]", fill=(150, 150, 150))
    
    # Caption
    if caption:
        bbox = draw.textbbox((0, 0), caption, font=caption_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + border + image_height + 15), caption, fill=(50, 50, 50), font=caption_font)


def draw_film_strip(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a film strip with frames"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    frames = int(elem.get("frames", 4))
    frame_width = int(elem.get("frame_width", 100))
    frame_height = int(elem.get("frame_height", 75))
    orientation = elem.get("orientation", "horizontal")
    
    strip_padding = 15
    sprocket_size = 8
    
    if orientation == "horizontal":
        total_width = frames * frame_width + (frames + 1) * 10
        total_height = frame_height + strip_padding * 2
        
        # Film strip background
        draw.rectangle([x, y, x + total_width, y + total_height], fill=(30, 30, 30))
        
        # Sprocket holes
        for sx in range(x + 15, x + total_width - 15, 20):
            draw.rounded_rectangle([sx, y + 3, sx + sprocket_size, y + 3 + sprocket_size], radius=2, fill=(255, 255, 255))
            draw.rounded_rectangle([sx, y + total_height - 3 - sprocket_size, sx + sprocket_size, y + total_height - 3], radius=2, fill=(255, 255, 255))
        
        # Frames
        for i in range(frames):
            fx = x + 10 + i * (frame_width + 10)
            draw.rectangle([fx, y + strip_padding, fx + frame_width, y + strip_padding + frame_height], 
                          fill=(200, 200, 200), outline=(100, 100, 100), width=1)
            draw.text((fx + frame_width // 2 - 10, y + strip_padding + frame_height // 2 - 5), 
                     str(i + 1), fill=(100, 100, 100))
    else:
        total_width = frame_width + strip_padding * 2
        total_height = frames * frame_height + (frames + 1) * 10
        
        draw.rectangle([x, y, x + total_width, y + total_height], fill=(30, 30, 30))
        
        # Vertical sprockets
        for sy in range(y + 15, y + total_height - 15, 20):
            draw.rounded_rectangle([x + 3, sy, x + 3 + sprocket_size, sy + sprocket_size], radius=2, fill=(255, 255, 255))
            draw.rounded_rectangle([x + total_width - 3 - sprocket_size, sy, x + total_width - 3, sy + sprocket_size], radius=2, fill=(255, 255, 255))
        
        for i in range(frames):
            fy = y + 10 + i * (frame_height + 10)
            draw.rectangle([x + strip_padding, fy, x + strip_padding + frame_width, fy + frame_height], 
                          fill=(200, 200, 200), outline=(100, 100, 100), width=1)


def draw_color_palette(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a color palette swatch"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    colors = elem.get("colors", ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7"])
    swatch_size = int(elem.get("swatch_size", 50))
    show_hex = elem.get("show_hex", True)
    orientation = elem.get("orientation", "horizontal")
    style = elem.get("style", "squares")  # squares, circles, pills
    
    try:
        hex_font = ImageFont.truetype("/System/Library/Fonts/Courier New.ttf", 9)
    except:
        hex_font = ImageFont.load_default()
    
    for i, color in enumerate(colors):
        parsed = parse_color(color)
        
        if orientation == "horizontal":
            sx = x + i * (swatch_size + 10)
            sy = y
        else:
            sx = x
            sy = y + i * (swatch_size + (25 if show_hex else 10))
        
        if style == "circles":
            draw.ellipse([sx, sy, sx + swatch_size, sy + swatch_size], fill=parsed, outline=(200, 200, 200), width=1)
        elif style == "pills":
            draw.rounded_rectangle([sx, sy, sx + swatch_size, sy + swatch_size // 2], radius=swatch_size // 4, fill=parsed)
        else:
            draw.rectangle([sx, sy, sx + swatch_size, sy + swatch_size], fill=parsed, outline=(200, 200, 200), width=1)
        
        if show_hex:
            hex_str = color if isinstance(color, str) else f"#{parsed[0]:02x}{parsed[1]:02x}{parsed[2]:02x}"
            if orientation == "horizontal":
                draw.text((sx, sy + swatch_size + 5), hex_str.upper(), fill=(100, 100, 100), font=hex_font)
            else:
                draw.text((sx + swatch_size + 10, sy + swatch_size // 3), hex_str.upper(), fill=(100, 100, 100), font=hex_font)


# --- Sports Elements ---

def draw_scoreboard(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a sports scoreboard"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 400))
    height = int(elem.get("height", 150))
    home_name = elem.get("home", "HOME")
    away_name = elem.get("away", "AWAY")
    home_score = elem.get("home_score", 0)
    away_score = elem.get("away_score", 0)
    period = elem.get("period", "")
    time = elem.get("time", "")
    sport = elem.get("sport", "generic")  # generic, basketball, soccer, hockey
    
    try:
        team_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
        score_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
        info_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except:
        team_font = score_font = info_font = ImageFont.load_default()
    
    # Background
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, fill=(20, 20, 30))
    
    # Divider
    mid_x = x + width // 2
    draw.line([mid_x, y + 10, mid_x, y + height - 10], fill=(60, 60, 80), width=2)
    
    # Home side
    draw.text((x + 30, y + 20), home_name, fill=(200, 200, 200), font=team_font)
    score_str = str(home_score)
    bbox = draw.textbbox((0, 0), score_str, font=score_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width // 4) - tw // 2, y + 55), score_str, fill=(255, 255, 255), font=score_font)
    
    # Away side
    bbox = draw.textbbox((0, 0), away_name, font=team_font)
    tw = bbox[2] - bbox[0]
    draw.text((mid_x + (width // 4) - tw // 2, y + 20), away_name, fill=(200, 200, 200), font=team_font)
    score_str = str(away_score)
    bbox = draw.textbbox((0, 0), score_str, font=score_font)
    tw = bbox[2] - bbox[0]
    draw.text((mid_x + (width // 4) - tw // 2, y + 55), score_str, fill=(255, 255, 255), font=score_font)
    
    # Period/Time info
    if period or time:
        info = f"{period}  {time}".strip()
        bbox = draw.textbbox((0, 0), info, font=info_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + height - 30), info, fill=(255, 200, 0), font=info_font)


def draw_bracket_match(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a tournament bracket match"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 200))
    team1 = elem.get("team1", "Team 1")
    team2 = elem.get("team2", "Team 2")
    score1 = elem.get("score1")
    score2 = elem.get("score2")
    winner = elem.get("winner")  # 1 or 2
    connector = elem.get("connector", "right")  # right, left, none
    
    try:
        team_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
        score_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
    except:
        team_font = score_font = ImageFont.load_default()
    
    row_height = 30
    total_height = row_height * 2
    
    # Team 1
    fill1 = (230, 255, 230) if winner == 1 else (255, 255, 255)
    draw.rectangle([x, y, x + width, y + row_height], fill=fill1, outline=(200, 200, 200), width=1)
    draw.text((x + 10, y + 8), team1, fill=(50, 50, 50), font=team_font)
    if score1 is not None:
        score_str = str(score1)
        bbox = draw.textbbox((0, 0), score_str, font=score_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + width - tw - 10, y + 8), score_str, fill=(50, 50, 50), font=score_font)
    
    # Team 2
    fill2 = (230, 255, 230) if winner == 2 else (255, 255, 255)
    draw.rectangle([x, y + row_height, x + width, y + total_height], fill=fill2, outline=(200, 200, 200), width=1)
    draw.text((x + 10, y + row_height + 8), team2, fill=(50, 50, 50), font=team_font)
    if score2 is not None:
        score_str = str(score2)
        bbox = draw.textbbox((0, 0), score_str, font=score_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + width - tw - 10, y + row_height + 8), score_str, fill=(50, 50, 50), font=score_font)
    
    # Connector line
    if connector == "right":
        mid_y = y + row_height
        draw.line([x + width, mid_y, x + width + 20, mid_y], fill=(150, 150, 150), width=2)
    elif connector == "left":
        mid_y = y + row_height
        draw.line([x - 20, mid_y, x, mid_y], fill=(150, 150, 150), width=2)


# --- Audio/Music Elements ---

def draw_waveform(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an audio waveform visualization"""
    import random
    
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 60))
    bars = int(elem.get("bars", 50))
    fill = parse_color(elem.get("fill", "#4A90D9"))
    progress = elem.get("progress", 0)  # 0-1 for played portion
    played_fill = parse_color(elem.get("played_fill", "#2ECC71"))
    seed = elem.get("seed", 42)
    style = elem.get("style", "bars")  # bars, wave, rounded
    
    random.seed(seed)
    
    bar_width = max(2, (width - bars) // bars)
    gap = 2
    
    played_bars = int(bars * progress)
    
    for i in range(bars):
        bx = x + i * (bar_width + gap)
        bar_height = random.randint(int(height * 0.2), height)
        by = y + (height - bar_height) // 2
        
        color = played_fill if i < played_bars else fill
        
        if style == "rounded":
            draw.rounded_rectangle([bx, by, bx + bar_width, by + bar_height], radius=bar_width // 2, fill=color)
        else:
            draw.rectangle([bx, by, bx + bar_width, by + bar_height], fill=color)


def draw_album_card(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an album/track card (like Spotify)"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 300))
    height = int(elem.get("height", 80))
    title = elem.get("title", "Track Title")
    artist = elem.get("artist", "Artist Name")
    duration = elem.get("duration", "3:45")
    is_playing = elem.get("is_playing", False)
    fill = parse_color(elem.get("fill", "#282828"))
    
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
        artist_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
        duration_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
    except:
        title_font = artist_font = duration_font = ImageFont.load_default()
    
    # Background
    draw.rounded_rectangle([x, y, x + width, y + height], radius=8, fill=fill)
    
    # Album art placeholder
    art_size = height - 20
    draw.rectangle([x + 10, y + 10, x + 10 + art_size, y + 10 + art_size], fill=(60, 60, 60))
    draw.text((x + 10 + art_size // 2 - 5, y + 10 + art_size // 2 - 5), "♪", fill=(100, 100, 100))
    
    # Text
    text_x = x + 20 + art_size
    title_color = (30, 215, 96) if is_playing else (255, 255, 255)
    draw.text((text_x, y + 18), title, fill=title_color, font=title_font)
    draw.text((text_x, y + 40), artist, fill=(180, 180, 180), font=artist_font)
    
    # Duration
    draw.text((x + width - 50, y + 30), duration, fill=(180, 180, 180), font=duration_font)
    
    # Playing indicator
    if is_playing:
        for i in range(3):
            bar_h = 10 + (i % 2) * 5
            draw.rectangle([x + width - 80 + i * 5, y + 35 - bar_h // 2, 
                           x + width - 78 + i * 5, y + 35 + bar_h // 2], fill=(30, 215, 96))


# --- Font System ---

# Font registry - maps friendly names to paths
FONT_REGISTRY = {
    # Sans-serif
    "helvetica": ["/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "arial": ["/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "roboto": ["/usr/share/fonts/truetype/roboto/Roboto-Regular.ttf"],
    "open-sans": ["/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf"],
    
    # Serif
    "times": ["/System/Library/Fonts/Times New Roman.ttf", "/System/Library/Fonts/Supplemental/Times New Roman.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"],
    "georgia": ["/System/Library/Fonts/Supplemental/Georgia.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"],
    "garamond": ["/System/Library/Fonts/Supplemental/Garamond.ttf"],
    
    # Monospace
    "courier": ["/System/Library/Fonts/Courier New.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"],
    "monaco": ["/System/Library/Fonts/Monaco.ttf"],
    "menlo": ["/System/Library/Fonts/Menlo.ttc"],
    
    # Display
    "impact": ["/System/Library/Fonts/Supplemental/Impact.ttf"],
    "comic-sans": ["/System/Library/Fonts/Supplemental/Comic Sans MS.ttf"],
    "papyrus": ["/System/Library/Fonts/Supplemental/Papyrus.ttc"],
    
    # Script/Decorative
    "chancery": ["/System/Library/Fonts/Supplemental/Apple Chancery.ttf"],
    "brush-script": ["/System/Library/Fonts/Supplemental/Brush Script.ttf"],
    "noteworthy": ["/System/Library/Fonts/Noteworthy.ttc"],
    
    # System defaults
    "system": ["/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "default": ["/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}

def get_font(name: str = "default", size: int = 16, bold: bool = False, italic: bool = False):
    """Get a font by friendly name with size and style variants"""
    # Check if it's a direct path
    if name.startswith("/") or name.endswith(".ttf") or name.endswith(".ttc") or name.endswith(".otf"):
        try:
            return ImageFont.truetype(name, size)
        except:
            pass
    
    # Try registry
    paths = FONT_REGISTRY.get(name.lower(), FONT_REGISTRY["default"])
    
    for path in paths:
        try:
            # Try style variants
            if bold and italic:
                variants = [path.replace(".ttf", "-BoldItalic.ttf"), path.replace(".ttf", "-BoldOblique.ttf"), path]
            elif bold:
                variants = [path.replace(".ttf", "-Bold.ttf"), path.replace(".ttc", "-Bold.ttc"), path]
            elif italic:
                variants = [path.replace(".ttf", "-Italic.ttf"), path.replace(".ttf", "-Oblique.ttf"), path]
            else:
                variants = [path]
            
            for variant in variants:
                try:
                    return ImageFont.truetype(variant, size)
                except:
                    continue
            
            return ImageFont.truetype(path, size)
        except:
            continue
    
    return ImageFont.load_default()


# --- Stationery Elements ---

def draw_letterhead(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a business letterhead"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 600))
    company = elem.get("company", "Company Name")
    tagline = elem.get("tagline", "")
    address = elem.get("address", "")
    phone = elem.get("phone", "")
    email = elem.get("email", "")
    website = elem.get("website", "")
    logo_src = elem.get("logo")
    accent = parse_color(elem.get("accent", "#2C3E50"))
    style = elem.get("style", "modern")  # modern, classic, minimal
    
    company_font = get_font("helvetica", 28, bold=True)
    tagline_font = get_font("helvetica", 12)
    info_font = get_font("helvetica", 10)
    
    if style == "modern":
        # Logo area
        if logo_src:
            draw_image(img, draw, {"x": x + 20, "y": y + 15, "width": 60, "height": 60, "src": logo_src, "fit": "contain"})
            text_start = x + 100
        else:
            text_start = x + 20
        
        # Company name
        draw.text((text_start, y + 20), company, fill=accent, font=company_font)
        
        # Tagline
        if tagline:
            draw.text((text_start, y + 55), tagline, fill=(128, 128, 128), font=tagline_font)
        
        # Accent line
        draw.rectangle([x, y + 85, x + width, y + 88], fill=accent)
        
        # Contact info right-aligned
        info_y = y + 20
        if phone:
            bbox = draw.textbbox((0, 0), phone, font=info_font)
            draw.text((x + width - (bbox[2] - bbox[0]) - 20, info_y), phone, fill=(100, 100, 100), font=info_font)
            info_y += 15
        if email:
            bbox = draw.textbbox((0, 0), email, font=info_font)
            draw.text((x + width - (bbox[2] - bbox[0]) - 20, info_y), email, fill=(100, 100, 100), font=info_font)
            info_y += 15
        if website:
            bbox = draw.textbbox((0, 0), website, font=info_font)
            draw.text((x + width - (bbox[2] - bbox[0]) - 20, info_y), website, fill=accent, font=info_font)
    
    elif style == "classic":
        # Centered layout
        bbox = draw.textbbox((0, 0), company, font=company_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 20), company, fill=accent, font=company_font)
        
        # Decorative lines
        draw.line([x + 50, y + 60, x + width - 50, y + 60], fill=accent, width=1)
        draw.line([x + 100, y + 65, x + width - 100, y + 65], fill=accent, width=1)
        
        # Contact centered below
        contact_parts = [p for p in [phone, email, website] if p]
        contact_line = "  |  ".join(contact_parts)
        bbox = draw.textbbox((0, 0), contact_line, font=info_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 75), contact_line, fill=(100, 100, 100), font=info_font)
    
    else:  # minimal
        draw.text((x + 20, y + 20), company, fill=accent, font=company_font)
        draw.line([x + 20, y + 55, x + 150, y + 55], fill=accent, width=2)


def draw_envelope(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an envelope layout"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 500))
    height = int(elem.get("height", 220))
    return_name = elem.get("return_name", "")
    return_address = elem.get("return_address", "")
    to_name = elem.get("to_name", "Recipient Name")
    to_address = elem.get("to_address", "123 Main Street\nCity, State 12345")
    stamp = elem.get("stamp", True)
    fill = parse_color(elem.get("fill", "#FFFEF5"))
    accent = parse_color(elem.get("accent", "#2C3E50"))
    
    name_font = get_font("helvetica", 14, bold=True)
    addr_font = get_font("helvetica", 11)
    small_font = get_font("helvetica", 9)
    
    # Envelope background
    draw.rectangle([x, y, x + width, y + height], fill=fill, outline=(200, 200, 200), width=1)
    
    # Return address (top left)
    if return_name:
        draw.text((x + 15, y + 12), return_name, fill=accent, font=small_font)
        if return_address:
            for i, line in enumerate(return_address.split("\n")[:2]):
                draw.text((x + 15, y + 25 + i * 12), line, fill=(80, 80, 80), font=small_font)
    
    # Stamp area (top right)
    if stamp:
        stamp_w, stamp_h = 50, 40
        stamp_x = x + width - stamp_w - 15
        stamp_y = y + 12
        draw.rectangle([stamp_x, stamp_y, stamp_x + stamp_w, stamp_y + stamp_h], 
                      fill=(255, 255, 255), outline=(180, 180, 180), width=1)
        draw.text((stamp_x + 8, stamp_y + 12), "STAMP", fill=(180, 180, 180), font=small_font)
    
    # Recipient address (center)
    to_x = x + width // 3
    to_y = y + height // 2 - 20
    draw.text((to_x, to_y), to_name, fill=(0, 0, 0), font=name_font)
    for i, line in enumerate(to_address.split("\n")):
        draw.text((to_x, to_y + 20 + i * 16), line, fill=(50, 50, 50), font=addr_font)


def draw_sticky_note(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a sticky note / post-it"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    size = int(elem.get("size", 150))
    text = elem.get("text", "")
    color = elem.get("color", "yellow")  # yellow, pink, blue, green, orange
    rotation = elem.get("rotation", 0)  # slight rotation for realism
    
    colors = {
        "yellow": "#FFFF88",
        "pink": "#FFB6C1",
        "blue": "#87CEEB",
        "green": "#90EE90",
        "orange": "#FFD700",
        "purple": "#DDA0DD"
    }
    fill = parse_color(colors.get(color, colors["yellow"]))
    
    font = get_font("noteworthy", 14)
    
    # Shadow
    draw.polygon([
        (x + 5, y + size + 3),
        (x + size + 5, y + size + 3),
        (x + size + 5, y + 20),
        (x + size + 3, y + 18)
    ], fill=(180, 180, 180))
    
    # Main note
    draw.rectangle([x, y, x + size, y + size], fill=fill)
    
    # Slight fold effect at top
    draw.polygon([
        (x + size - 20, y),
        (x + size, y),
        (x + size, y + 20)
    ], fill=(0, 0, 0, 20))
    
    # Text with word wrap
    if text:
        words = text.split()
        lines = []
        current = []
        for word in words:
            test = ' '.join(current + [word])
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] < size - 20:
                current.append(word)
            else:
                if current:
                    lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        
        for i, line in enumerate(lines[:6]):
            draw.text((x + 10, y + 15 + i * 20), line, fill=(50, 50, 50), font=font)


def draw_label(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a shipping/address label"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 288))  # 4" at 72dpi
    height = int(elem.get("height", 144))  # 2" at 72dpi
    from_name = elem.get("from_name", "")
    from_address = elem.get("from_address", "")
    to_name = elem.get("to_name", "Recipient")
    to_address = elem.get("to_address", "Address Line 1\nCity, ST 12345")
    tracking = elem.get("tracking", "")
    style = elem.get("style", "shipping")  # shipping, return, priority
    
    small_font = get_font("helvetica", 9)
    name_font = get_font("helvetica", 12, bold=True)
    addr_font = get_font("helvetica", 11)
    tracking_font = get_font("courier", 10)
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=(255, 255, 255), outline=(0, 0, 0), width=1)
    
    if style == "priority":
        # Priority mail banner
        draw.rectangle([x, y, x + width, y + 25], fill=(0, 51, 160))
        draw.text((x + 10, y + 5), "PRIORITY MAIL", fill=(255, 255, 255), font=name_font)
    
    # From address (small, top left)
    from_y = y + 30 if style == "priority" else y + 8
    if from_name:
        draw.text((x + 8, from_y), f"FROM: {from_name}", fill=(100, 100, 100), font=small_font)
        if from_address:
            for i, line in enumerate(from_address.split("\n")[:2]):
                draw.text((x + 8, from_y + 12 + i * 10), line, fill=(100, 100, 100), font=small_font)
    
    # To address (larger, centered)
    to_y = y + height // 2 - 10
    draw.text((x + width // 3, to_y), to_name, fill=(0, 0, 0), font=name_font)
    for i, line in enumerate(to_address.split("\n")):
        draw.text((x + width // 3, to_y + 18 + i * 14), line, fill=(0, 0, 0), font=addr_font)
    
    # Tracking number at bottom
    if tracking:
        draw.text((x + 8, y + height - 18), f"TRACKING: {tracking}", fill=(100, 100, 100), font=tracking_font)


def draw_memo(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a memo/internal document"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 500))
    to = elem.get("to", "")
    from_field = elem.get("from", "")
    date = elem.get("date", "")
    subject = elem.get("subject", "")
    body = elem.get("body", "")
    company = elem.get("company", "")
    
    title_font = get_font("helvetica", 24, bold=True)
    label_font = get_font("helvetica", 11, bold=True)
    value_font = get_font("helvetica", 11)
    body_font = get_font("times", 12)
    
    # Header
    if company:
        draw.text((x + 20, y + 15), company, fill=(100, 100, 100), font=value_font)
    
    draw.text((x + 20, y + 35), "MEMORANDUM", fill=(0, 0, 0), font=title_font)
    draw.line([x + 20, y + 70, x + width - 20, y + 70], fill=(0, 0, 0), width=2)
    
    # Fields
    field_y = y + 85
    fields = [("TO:", to), ("FROM:", from_field), ("DATE:", date), ("SUBJECT:", subject)]
    
    for label, value in fields:
        if value:
            draw.text((x + 20, field_y), label, fill=(0, 0, 0), font=label_font)
            draw.text((x + 100, field_y), value, fill=(0, 0, 0), font=value_font)
            field_y += 20
    
    draw.line([x + 20, field_y + 5, x + width - 20, field_y + 5], fill=(150, 150, 150), width=1)
    
    # Body
    if body:
        body_y = field_y + 25
        words = body.split()
        lines = []
        current = []
        for word in words:
            test = ' '.join(current + [word])
            bbox = draw.textbbox((0, 0), test, font=body_font)
            if bbox[2] - bbox[0] < width - 60:
                current.append(word)
            else:
                lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        
        for line in lines:
            draw.text((x + 20, body_y), line, fill=(0, 0, 0), font=body_font)
            body_y += 18


# --- Social Media Elements ---

def draw_instagram_post(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an Instagram post template"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    size = int(elem.get("size", 400))  # Square
    username = elem.get("username", "username")
    caption = elem.get("caption", "")
    likes = elem.get("likes", 0)
    image_src = elem.get("image")
    bg_color = parse_color(elem.get("bg_color", "#FAFAFA"))
    style = elem.get("style", "feed")  # feed, story, reel
    
    username_font = get_font("helvetica", 13, bold=True)
    caption_font = get_font("helvetica", 12)
    meta_font = get_font("helvetica", 11)
    
    if style == "story":
        # Story format (9:16)
        height = int(size * 16 / 9)
        draw.rounded_rectangle([x, y, x + size, y + height], radius=15, fill=(0, 0, 0))
        
        # Gradient header
        for i in range(50):
            alpha = int(200 * (1 - i / 50))
            draw.line([x, y + i, x + size, y + i], fill=(0, 0, 0, alpha))
        
        # Username at top
        draw.ellipse([x + 10, y + 10, x + 40, y + 40], fill=(150, 150, 150))
        draw.text((x + 50, y + 18), username, fill=(255, 255, 255), font=username_font)
        
        # Image area
        if image_src:
            draw_image(img, draw, {"x": x, "y": y, "width": size, "height": height, "src": image_src, "fit": "cover"})
    else:
        # Feed post (square)
        draw.rectangle([x, y, x + size, y + size + 100], fill=bg_color)
        
        # Header with avatar
        draw.ellipse([x + 10, y + 10, x + 40, y + 40], fill=(200, 200, 200), outline=(220, 220, 220))
        draw.text((x + 50, y + 18), username, fill=(0, 0, 0), font=username_font)
        
        # Image area
        draw.rectangle([x, y + 50, x + size, y + 50 + size], fill=(240, 240, 240))
        if image_src:
            draw_image(img, draw, {"x": x, "y": y + 50, "width": size, "height": size, "src": image_src, "fit": "cover"})
        else:
            draw.text((x + size // 2 - 30, y + 50 + size // 2), "[IMAGE]", fill=(180, 180, 180), font=caption_font)
        
        # Action bar
        icon_y = y + 55 + size
        draw.text((x + 15, icon_y), "♥", fill=(50, 50, 50), font=get_font("helvetica", 24))
        draw.text((x + 50, icon_y), "💬", fill=(50, 50, 50), font=get_font("helvetica", 22))
        draw.text((x + 85, icon_y), "➤", fill=(50, 50, 50), font=get_font("helvetica", 22))
        
        # Likes
        if likes:
            draw.text((x + 15, icon_y + 30), f"{likes:,} likes", fill=(0, 0, 0), font=username_font)
        
        # Caption
        if caption:
            cap_y = icon_y + 50 if likes else icon_y + 30
            draw.text((x + 15, cap_y), f"{username} ", fill=(0, 0, 0), font=username_font)
            draw.text((x + 15 + len(username) * 8, cap_y), caption[:50], fill=(0, 0, 0), font=caption_font)


def draw_youtube_thumbnail(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a YouTube thumbnail template"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 480))
    height = int(width * 9 // 16)  # 16:9 aspect
    title = elem.get("title", "VIDEO TITLE")
    subtitle = elem.get("subtitle", "")
    image_src = elem.get("image")
    overlay = elem.get("overlay", "gradient")  # gradient, solid, none
    text_position = elem.get("text_position", "bottom")  # top, center, bottom
    accent = parse_color(elem.get("accent", "#FF0000"))
    
    title_font = get_font("impact", 36)
    subtitle_font = get_font("helvetica", 18, bold=True)
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=(30, 30, 30))
    
    # Image if provided
    if image_src:
        draw_image(img, draw, {"x": x, "y": y, "width": width, "height": height, "src": image_src, "fit": "cover"})
    
    # Overlay
    if overlay == "gradient":
        for i in range(height // 2):
            alpha = int(200 * (i / (height // 2)))
            if text_position == "top":
                draw.line([x, y + i, x + width, y + i], fill=(0, 0, 0, alpha))
            else:
                draw.line([x, y + height - i, x + width, y + height - i], fill=(0, 0, 0, alpha))
    elif overlay == "solid":
        overlay_img = Image.new("RGBA", (width, height), (0, 0, 0, 150))
        img.paste(overlay_img, (x, y), overlay_img)
    
    # Title text
    if text_position == "top":
        text_y = y + 20
    elif text_position == "center":
        text_y = y + height // 2 - 30
    else:
        text_y = y + height - 80
    
    # Title with outline
    for ox in [-2, 0, 2]:
        for oy in [-2, 0, 2]:
            if ox != 0 or oy != 0:
                draw.text((x + 20 + ox, text_y + oy), title, fill=(0, 0, 0), font=title_font)
    draw.text((x + 20, text_y), title, fill=(255, 255, 255), font=title_font)
    
    if subtitle:
        draw.text((x + 20, text_y + 45), subtitle, fill=accent, font=subtitle_font)
    
    # Duration badge
    duration = elem.get("duration", "")
    if duration:
        dur_font = get_font("helvetica", 12, bold=True)
        bbox = draw.textbbox((0, 0), duration, font=dur_font)
        dur_w = bbox[2] - bbox[0] + 10
        draw.rectangle([x + width - dur_w - 10, y + height - 25, x + width - 10, y + height - 5], fill=(0, 0, 0, 200))
        draw.text((x + width - dur_w - 5, y + height - 23), duration, fill=(255, 255, 255), font=dur_font)


def draw_twitter_post(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a Twitter/X post template"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 500))
    name = elem.get("name", "Display Name")
    handle = elem.get("handle", "@username")
    text = elem.get("text", "Tweet content goes here...")
    verified = elem.get("verified", False)
    likes = elem.get("likes", 0)
    retweets = elem.get("retweets", 0)
    replies = elem.get("replies", 0)
    timestamp = elem.get("timestamp", "1h")
    dark_mode = elem.get("dark_mode", False)
    
    bg = (21, 32, 43) if dark_mode else (255, 255, 255)
    text_color = (255, 255, 255) if dark_mode else (15, 20, 25)
    secondary = (139, 152, 165) if dark_mode else (83, 100, 113)
    
    name_font = get_font("helvetica", 15, bold=True)
    handle_font = get_font("helvetica", 14)
    text_font = get_font("helvetica", 15)
    meta_font = get_font("helvetica", 13)
    
    # Calculate height based on text
    words = text.split()
    lines = []
    current = []
    for word in words:
        test = ' '.join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=text_font)
        if bbox[2] - bbox[0] < width - 90:
            current.append(word)
        else:
            lines.append(' '.join(current))
            current = [word]
    if current:
        lines.append(' '.join(current))
    
    height = 80 + len(lines) * 22 + 50
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=bg)
    
    # Avatar
    draw.ellipse([x + 15, y + 15, x + 60, y + 60], fill=(200, 200, 200) if not dark_mode else (60, 60, 60))
    
    # Name and handle
    draw.text((x + 75, y + 15), name, fill=text_color, font=name_font)
    if verified:
        draw.text((x + 75 + len(name) * 9, y + 15), " ✓", fill=(29, 161, 242), font=name_font)
    draw.text((x + 75, y + 35), f"{handle} · {timestamp}", fill=secondary, font=handle_font)
    
    # Tweet text
    text_y = y + 65
    for line in lines:
        draw.text((x + 75, text_y), line, fill=text_color, font=text_font)
        text_y += 22
    
    # Engagement metrics
    metrics_y = text_y + 15
    metrics = [
        ("💬", replies),
        ("🔁", retweets),
        ("♥", likes)
    ]
    metric_x = x + 75
    for icon, count in metrics:
        draw.text((metric_x, metrics_y), icon, fill=secondary, font=meta_font)
        if count:
            draw.text((metric_x + 25, metrics_y), f"{count:,}", fill=secondary, font=meta_font)
        metric_x += 100


def draw_linkedin_banner(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a LinkedIn banner/header"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 584))
    height = int(elem.get("height", 147))  # LinkedIn standard
    headline = elem.get("headline", "")
    subtext = elem.get("subtext", "")
    style = elem.get("style", "gradient")  # gradient, solid, pattern
    colors = elem.get("colors", ["#0077B5", "#00A0DC"])
    
    headline_font = get_font("helvetica", 32, bold=True)
    subtext_font = get_font("helvetica", 16)
    
    # Background
    if style == "gradient":
        draw_gradient(img, draw, {"x": x, "y": y, "width": width, "height": height, "colors": colors, "angle": 135})
    elif style == "pattern":
        draw.rectangle([x, y, x + width, y + height], fill=parse_color(colors[0]))
        # Add subtle pattern
        for i in range(0, width, 30):
            draw.line([x + i, y, x + i + height, y + height], fill=(255, 255, 255, 20), width=10)
    else:
        draw.rectangle([x, y, x + width, y + height], fill=parse_color(colors[0]))
    
    # Text
    if headline:
        bbox = draw.textbbox((0, 0), headline, font=headline_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 40), headline, fill=(255, 255, 255), font=headline_font)
    
    if subtext:
        bbox = draw.textbbox((0, 0), subtext, font=subtext_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (width - tw) // 2, y + 90), subtext, fill=(255, 255, 255, 200), font=subtext_font)


# --- Marketing Elements ---

def draw_poster(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw an event/marketing poster"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 400))
    height = int(elem.get("height", 600))
    title = elem.get("title", "EVENT TITLE")
    subtitle = elem.get("subtitle", "")
    date = elem.get("date", "")
    time = elem.get("time", "")
    venue = elem.get("venue", "")
    cta = elem.get("cta", "")  # Call to action
    bg_color = parse_color(elem.get("bg_color", "#1a1a2e"))
    accent = parse_color(elem.get("accent", "#e94560"))
    image_src = elem.get("image")
    
    title_font = get_font("impact", 48)
    subtitle_font = get_font("helvetica", 20)
    detail_font = get_font("helvetica", 16)
    cta_font = get_font("helvetica", 18, bold=True)
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=bg_color)
    
    # Image if provided (top half)
    if image_src:
        draw_image(img, draw, {"x": x, "y": y, "width": width, "height": height // 2, "src": image_src, "fit": "cover"})
        # Gradient fade
        for i in range(100):
            alpha = int(255 * i / 100)
            draw.line([x, y + height // 2 - 100 + i, x + width, y + height // 2 - 100 + i], fill=bg_color[:3] + (alpha,))
    
    # Title
    title_y = y + height // 2 + 20 if image_src else y + 80
    for ox in [-2, 0, 2]:
        for oy in [-2, 0, 2]:
            if ox != 0 or oy != 0:
                draw.text((x + 30 + ox, title_y + oy), title, fill=(0, 0, 0), font=title_font)
    draw.text((x + 30, title_y), title, fill=(255, 255, 255), font=title_font)
    
    if subtitle:
        draw.text((x + 30, title_y + 60), subtitle, fill=accent, font=subtitle_font)
    
    # Details
    detail_y = title_y + 120
    if date:
        draw.text((x + 30, detail_y), f"📅  {date}", fill=(200, 200, 200), font=detail_font)
        detail_y += 30
    if time:
        draw.text((x + 30, detail_y), f"🕐  {time}", fill=(200, 200, 200), font=detail_font)
        detail_y += 30
    if venue:
        draw.text((x + 30, detail_y), f"📍  {venue}", fill=(200, 200, 200), font=detail_font)
    
    # CTA button
    if cta:
        btn_y = y + height - 80
        btn_width = width - 60
        draw.rounded_rectangle([x + 30, btn_y, x + 30 + btn_width, btn_y + 50], radius=25, fill=accent)
        bbox = draw.textbbox((0, 0), cta, font=cta_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + 30 + (btn_width - tw) // 2, btn_y + 13), cta, fill=(255, 255, 255), font=cta_font)


def draw_menu_item(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a restaurant menu item"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 350))
    name = elem.get("name", "Dish Name")
    description = elem.get("description", "")
    price = elem.get("price", "$0.00")
    spicy = elem.get("spicy", 0)  # 0-3
    vegetarian = elem.get("vegetarian", False)
    featured = elem.get("featured", False)
    
    name_font = get_font("georgia", 18)
    desc_font = get_font("georgia", 12)
    price_font = get_font("georgia", 16, bold=True)
    
    # Featured background
    if featured:
        draw.rounded_rectangle([x - 10, y - 5, x + width + 10, y + 60], radius=5, fill=(255, 250, 240))
    
    # Name with dot leaders to price
    name_bbox = draw.textbbox((0, 0), name, font=name_font)
    price_bbox = draw.textbbox((0, 0), price, font=price_font)
    name_width = name_bbox[2] - name_bbox[0]
    price_width = price_bbox[2] - price_bbox[0]
    
    draw.text((x, y), name, fill=(30, 30, 30), font=name_font)
    
    # Indicators
    indicator_x = x + name_width + 10
    if vegetarian:
        draw.text((indicator_x, y), "🌱", font=desc_font)
        indicator_x += 20
    if spicy > 0:
        draw.text((indicator_x, y), "🌶" * spicy, font=desc_font)
        indicator_x += spicy * 15
    
    # Dot leaders
    dots_start = indicator_x + 10
    dots_end = x + width - price_width - 10
    if dots_end > dots_start:
        dots = "." * ((dots_end - dots_start) // 5)
        draw.text((dots_start, y + 5), dots, fill=(150, 150, 150), font=desc_font)
    
    # Price
    draw.text((x + width - price_width, y), price, fill=(30, 30, 30), font=price_font)
    
    # Description
    if description:
        draw.text((x, y + 25), description[:60], fill=(100, 100, 100), font=desc_font)


def draw_sale_banner(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a sale/promotional banner"""
    x, y = int(elem.get("x", 0)), int(elem.get("y", 0))
    width = int(elem.get("width", 600))
    height = int(elem.get("height", 200))
    headline = elem.get("headline", "SALE")
    discount = elem.get("discount", "50% OFF")
    subtext = elem.get("subtext", "Limited Time Only")
    code = elem.get("code", "")
    bg_color = parse_color(elem.get("bg_color", "#E63946"))
    accent = parse_color(elem.get("accent", "#FFFF00"))
    
    headline_font = get_font("impact", 72)
    discount_font = get_font("impact", 48)
    subtext_font = get_font("helvetica", 18)
    code_font = get_font("courier", 20, bold=True)
    
    # Background
    draw.rectangle([x, y, x + width, y + height], fill=bg_color)
    
    # Diagonal stripes accent
    for i in range(-height, width + height, 40):
        draw.line([x + i, y, x + i + height, y + height], fill=(255, 255, 255, 30), width=15)
    
    # Headline
    bbox = draw.textbbox((0, 0), headline, font=headline_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 20), headline, fill=(255, 255, 255), font=headline_font)
    
    # Discount
    bbox = draw.textbbox((0, 0), discount, font=discount_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 90), discount, fill=accent, font=discount_font)
    
    # Subtext
    bbox = draw.textbbox((0, 0), subtext, font=subtext_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (width - tw) // 2, y + 150), subtext, fill=(255, 255, 255), font=subtext_font)
    
    # Code
    if code:
        code_text = f"Use code: {code}"
        bbox = draw.textbbox((0, 0), code_text, font=code_font)
        tw = bbox[2] - bbox[0]
        draw.rounded_rectangle([x + (width - tw) // 2 - 15, y + height - 40, x + (width + tw) // 2 + 15, y + height - 10], 
                               radius=5, fill=(255, 255, 255))
        draw.text((x + (width - tw) // 2, y + height - 38), code_text, fill=bg_color, font=code_font)


# --- Infographic Elements ---

def draw_stat_card(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a statistics highlight card"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 180))
    height = int(elem.get("height", 120))
    value = elem.get("value", "0")
    label = elem.get("label", "Metric")
    icon = elem.get("icon", "")
    trend = elem.get("trend", "")  # up, down, or empty
    trend_value = elem.get("trend_value", "")
    fill = parse_color(elem.get("fill", "#FFFFFF"))
    accent = parse_color(elem.get("accent", "#4A90D9"))
    
    value_font = get_font("helvetica", 36, bold=True)
    label_font = get_font("helvetica", 14)
    trend_font = get_font("helvetica", 12)
    icon_font = get_font("helvetica", 24)
    
    # Card background
    draw.rounded_rectangle([x, y, x + width, y + height], radius=10, fill=fill, outline=(230, 230, 230), width=1)
    
    # Icon
    if icon:
        draw.text((x + 15, y + 15), icon, fill=accent, font=icon_font)
    
    # Value
    bbox = draw.textbbox((0, 0), str(value), font=value_font)
    draw.text((x + 15, y + 45), str(value), fill=(30, 30, 30), font=value_font)
    
    # Trend
    if trend:
        trend_color = (34, 197, 94) if trend == "up" else (239, 68, 68)
        trend_icon = "↑" if trend == "up" else "↓"
        trend_text = f"{trend_icon} {trend_value}" if trend_value else trend_icon
        draw.text((x + width - 60, y + 55), trend_text, fill=trend_color, font=trend_font)
    
    # Label
    draw.text((x + 15, y + height - 30), label, fill=(100, 100, 100), font=label_font)


def draw_process_step(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a process/workflow step"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    width = int(elem.get("width", 200))
    step_num = elem.get("step", 1)
    title = elem.get("title", "Step Title")
    description = elem.get("description", "")
    icon = elem.get("icon", "")
    connector = elem.get("connector", "right")  # right, down, none
    accent = parse_color(elem.get("accent", "#4A90D9"))
    
    num_font = get_font("helvetica", 24, bold=True)
    title_font = get_font("helvetica", 16, bold=True)
    desc_font = get_font("helvetica", 12)
    
    # Step number circle
    circle_size = 50
    draw.ellipse([x, y, x + circle_size, y + circle_size], fill=accent)
    num_str = str(step_num)
    bbox = draw.textbbox((0, 0), num_str, font=num_font)
    tw = bbox[2] - bbox[0]
    draw.text((x + (circle_size - tw) // 2, y + 12), num_str, fill=(255, 255, 255), font=num_font)
    
    # Title and description
    text_x = x + circle_size + 15
    draw.text((text_x, y + 5), title, fill=(30, 30, 30), font=title_font)
    if description:
        draw.text((text_x, y + 28), description, fill=(100, 100, 100), font=desc_font)
    
    # Connector
    if connector == "right":
        draw.line([x + width - 30, y + circle_size // 2, x + width, y + circle_size // 2], fill=accent, width=2)
        draw.polygon([
            (x + width, y + circle_size // 2),
            (x + width - 10, y + circle_size // 2 - 6),
            (x + width - 10, y + circle_size // 2 + 6)
        ], fill=accent)
    elif connector == "down":
        draw.line([x + circle_size // 2, y + circle_size + 10, x + circle_size // 2, y + circle_size + 40], fill=accent, width=2)


def draw_icon_list(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a list with icons"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    items = elem.get("items", [])  # [{"icon": "✓", "text": "Item 1"}, ...]
    spacing = int(elem.get("spacing", 35))
    icon_size = int(elem.get("icon_size", 24))
    accent = parse_color(elem.get("accent", "#4A90D9"))
    
    icon_font = get_font("helvetica", icon_size)
    text_font = get_font("helvetica", 14)
    
    for i, item in enumerate(items):
        item_y = y + i * spacing
        icon = item.get("icon", "•")
        text = item.get("text", "")
        
        # Icon in circle
        draw.ellipse([x, item_y, x + 28, item_y + 28], fill=accent)
        draw.text((x + 6, item_y + 2), icon, fill=(255, 255, 255), font=get_font("helvetica", 16))
        
        # Text
        draw.text((x + 40, item_y + 5), text, fill=(50, 50, 50), font=text_font)


# --- Logo/Branding Elements ---

def draw_logo_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a text-based logo"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    text = elem.get("text", "LOGO")
    font_name = elem.get("font", "impact")
    size = int(elem.get("size", 48))
    fill = parse_color(elem.get("fill", "#333333"))
    accent = parse_color(elem.get("accent"))
    style = elem.get("style", "solid")  # solid, outline, shadow, gradient
    letter_spacing = int(elem.get("letter_spacing", 0))
    
    font = get_font(font_name, size, bold=True)
    
    if style == "shadow":
        draw.text((x + 3, y + 3), text, fill=(0, 0, 0, 100), font=font)
        draw.text((x, y), text, fill=fill, font=font)
    elif style == "outline":
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), text, fill=accent or (0, 0, 0), font=font)
        draw.text((x, y), text, fill=fill, font=font)
    else:
        draw.text((x, y), text, fill=fill, font=font)


def draw_monogram(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a monogram/initials logo"""
    cx, cy = int(elem.get("cx", 100)), int(elem.get("cy", 100))
    size = int(elem.get("size", 100))
    letters = elem.get("letters", "AB")[:3]
    style = elem.get("style", "circle")  # circle, square, diamond, shield
    fill = parse_color(elem.get("fill", "#2C3E50"))
    text_fill = parse_color(elem.get("text_fill", "#FFFFFF"))
    stroke = parse_color(elem.get("stroke"))
    
    font_size = size // 2 if len(letters) <= 2 else size // 3
    font = get_font("times", font_size, bold=True)
    
    half = size // 2
    
    if style == "circle":
        draw.ellipse([cx - half, cy - half, cx + half, cy + half], fill=fill, outline=stroke, width=3 if stroke else 0)
    elif style == "square":
        draw.rectangle([cx - half, cy - half, cx + half, cy + half], fill=fill, outline=stroke, width=3 if stroke else 0)
    elif style == "diamond":
        draw.polygon([
            (cx, cy - half),
            (cx + half, cy),
            (cx, cy + half),
            (cx - half, cy)
        ], fill=fill, outline=stroke, width=3 if stroke else 0)
    elif style == "shield":
        draw.polygon([
            (cx - half, cy - half),
            (cx + half, cy - half),
            (cx + half, cy + half // 2),
            (cx, cy + half),
            (cx - half, cy + half // 2)
        ], fill=fill, outline=stroke, width=3 if stroke else 0)
    
    bbox = draw.textbbox((0, 0), letters, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw // 2, cy - th // 2 - 5), letters, fill=text_fill, font=font)


def draw_qr_code(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a QR code (requires qrcode library, falls back to placeholder)"""
    x, y = int(elem.get("x", 50)), int(elem.get("y", 50))
    size = int(elem.get("size", 150))
    data = elem.get("data", "https://example.com")
    fill = parse_color(elem.get("fill", "#000000"))
    bg = parse_color(elem.get("bg", "#FFFFFF"))
    
    try:
        import qrcode
        qr = qrcode.QRCode(version=1, box_size=10, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color=fill, back_color=bg)
        qr_img = qr_img.resize((size, size), Image.Resampling.NEAREST)
        img.paste(qr_img, (x, y))
    except ImportError:
        # Fallback to placeholder
        draw_qr_placeholder(img, draw, {"x": x, "y": y, "size": size, "fill": fill, "bg": bg})


def draw_element(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Draw a single element based on its type"""
    elem_type = elem.get("type", "")
    
    # Basic shapes
    if elem_type == "rect" or elem_type == "rectangle":
        draw_rect(img, draw, elem)
    elif elem_type == "square":
        # Square is a rect with equal width/height
        size = elem.get("size", elem.get("width", 100))
        elem["width"] = size
        elem["height"] = size
        draw_rect(img, draw, elem)
    elif elem_type == "circle":
        draw_circle(img, draw, elem)
    elif elem_type == "ellipse" or elem_type == "oval":
        draw_ellipse(img, draw, elem)
    elif elem_type == "line":
        draw_line(img, draw, elem)
    elif elem_type == "text":
        draw_text(img, draw, elem)
    elif elem_type == "text_box":
        draw_text_box(img, draw, elem)
    elif elem_type == "text_3d":
        draw_text_3d(img, draw, elem)
    elif elem_type == "text_comic":
        draw_text_comic(img, draw, elem)
    elif elem_type == "text_gradient":
        draw_text_gradient(img, draw, elem)
    elif elem_type == "grunge" or elem_type == "texture":
        draw_grunge_texture(img, elem)
    elif elem_type == "halftone_overlay":
        draw_halftone_overlay(img, elem)
    elif elem_type == "explosion_burst" or elem_type == "comic_burst":
        draw_explosion_burst(img, draw, elem)
    elif elem_type == "halftone_cloud" or elem_type == "comic_cloud":
        draw_halftone_cloud(img, draw, elem)
    elif elem_type == "speed_lines" or elem_type == "action_lines":
        draw_speed_lines(img, draw, elem)
    elif elem_type == "sunburst" or elem_type == "radial_burst":
        draw_sunburst(img, draw, elem)
    elif elem_type == "comic_awesome":
        draw_comic_awesome(img, draw, elem)
    elif elem_type == "svg":
        draw_svg(img, draw, elem)
    elif elem_type == "template":
        draw_template(img, draw, elem)
    elif elem_type == "pattern":
        draw_pattern(img, draw, elem)
    elif elem_type == "text_path":
        draw_text_path(img, draw, elem)
    elif elem_type == "pixels":
        draw_pixels(img, draw, elem)
    elif elem_type == "crosshatch" or elem_type == "hatch":
        draw_crosshatch(img, draw, elem)
    elif elem_type == "paper" or elem_type == "paper_texture":
        draw_paper_texture(img, draw, elem)
    elif elem_type == "sketch_text" or elem_type == "hand_text":
        draw_sketch_text(img, draw, elem)
    elif elem_type == "highlighter":
        draw_highlighter(img, draw, elem)
    elif elem_type == "eraser" or elem_type == "eraser_smudge":
        draw_eraser_smudge(img, draw, elem)
    elif elem_type == "coffee_stain" or elem_type == "coffee":
        draw_coffee_stain(img, draw, elem)
    elif elem_type == "pencil_brush" or elem_type == "pencil":
        draw_pencil_brush(img, draw, elem)
    elif elem_type == "charcoal_brush" or elem_type == "charcoal":
        draw_charcoal_brush(img, draw, elem)
    elif elem_type == "torn_paper" or elem_type == "torn":
        draw_torn_paper(img, draw, elem)
    elif elem_type == "postit_arrow" or elem_type == "sticky_arrow":
        draw_postit_arrow(img, draw, elem)
    elif elem_type == "whiteboard":
        draw_whiteboard(img, draw, elem)
    elif elem_type == "chalkboard" or elem_type == "blackboard":
        draw_chalkboard(img, draw, elem)
    elif elem_type == "chalk_text" or elem_type == "chalk":
        draw_chalk_text(img, draw, elem)
    elif elem_type == "path":
        draw_path(img, draw, elem)
    elif elem_type == "polygon":
        draw_polygon(img, draw, elem)
    elif elem_type == "triangle":
        # Convert triangle to polygon
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        size = elem.get("size", elem.get("width", 100))
        height = elem.get("height", size * 0.866)  # Equilateral default
        # Points: top center, bottom left, bottom right
        elem["points"] = [
            [x + size / 2, y],
            [x, y + height],
            [x + size, y + height]
        ]
        draw_polygon(img, draw, elem)
    elif elem_type == "diamond" or elem_type == "rhombus":
        # Convert diamond to polygon
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        width = elem.get("width", 100)
        height = elem.get("height", width)
        elem["points"] = [
            [x + width / 2, y],
            [x + width, y + height / 2],
            [x + width / 2, y + height],
            [x, y + height / 2]
        ]
        draw_polygon(img, draw, elem)
    elif elem_type == "hexagon":
        # Convert hexagon to polygon
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        size = elem.get("size", elem.get("width", 100))
        import math
        points = []
        for i in range(6):
            angle = math.pi / 6 + i * math.pi / 3
            px = x + size / 2 + (size / 2) * math.cos(angle)
            py = y + size / 2 + (size / 2) * math.sin(angle)
            points.append([px, py])
        elem["points"] = points
        draw_polygon(img, draw, elem)
    elif elem_type == "star":
        # Convert star to polygon
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        size = elem.get("size", elem.get("width", 100))
        points_count = elem.get("points_count", 5)
        inner_ratio = elem.get("inner_ratio", 0.4)
        import math
        points = []
        for i in range(points_count * 2):
            angle = -math.pi / 2 + i * math.pi / points_count
            r = size / 2 if i % 2 == 0 else size / 2 * inner_ratio
            px = x + size / 2 + r * math.cos(angle)
            py = y + size / 2 + r * math.sin(angle)
            points.append([px, py])
        elem["points"] = points
        draw_polygon(img, draw, elem)
    elif elem_type == "pentagon":
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        size = elem.get("size", elem.get("width", 100))
        import math
        points = []
        for i in range(5):
            angle = -math.pi / 2 + i * 2 * math.pi / 5
            px = x + size / 2 + (size / 2) * math.cos(angle)
            py = y + size / 2 + (size / 2) * math.sin(angle)
            points.append([px, py])
        elem["points"] = points
        draw_polygon(img, draw, elem)
    elif elem_type == "octagon":
        x = elem.get("x", 0)
        y = elem.get("y", 0)
        size = elem.get("size", elem.get("width", 100))
        import math
        points = []
        for i in range(8):
            angle = math.pi / 8 + i * math.pi / 4
            px = x + size / 2 + (size / 2) * math.cos(angle)
            py = y + size / 2 + (size / 2) * math.sin(angle)
            points.append([px, py])
        elem["points"] = points
        draw_polygon(img, draw, elem)
    elif elem_type == "arc":
        draw_arc(img, draw, elem)
    # Comic book primitives
    elif elem_type == "speech_bubble":
        draw_speech_bubble(img, draw, elem)
    elif elem_type == "panel":
        draw_panel(img, draw, elem)
    elif elem_type == "panel_grid":
        draw_panel_grid(img, draw, elem)
    elif elem_type == "speed_lines":
        draw_speed_lines(img, draw, elem)
    elif elem_type == "impact_star":
        draw_impact_star(img, draw, elem)
    elif elem_type == "comic_text":
        draw_comic_text(img, draw, elem)
    elif elem_type == "motion_blur":
        draw_motion_blur(img, draw, elem)
    elif elem_type == "image":
        draw_image(img, draw, elem)
    elif elem_type == "caption":
        draw_caption_box(img, draw, elem)
    # Advanced features
    elif elem_type == "gradient" or elem_type == "gradient_rect":
        draw_gradient(img, draw, elem)
    elif elem_type == "halftone":
        draw_halftone(img, draw, elem)
    elif elem_type == "clip":
        draw_clip_group(img, draw, elem)
    elif elem_type == "vignette":
        draw_vignette(img, draw, elem)
    elif elem_type == "shadow":
        draw_drop_shadow(img, draw, elem)
    # Storybook elements
    elif elem_type == "decorative_frame":
        draw_decorative_frame(img, draw, elem)
    elif elem_type == "drop_cap":
        draw_drop_cap(img, draw, elem)
    elif elem_type == "page_number":
        draw_page_number(img, draw, elem)
    elif elem_type == "chapter_header":
        draw_chapter_header(img, draw, elem)
    # Technical drawing elements
    elif elem_type == "arrow":
        draw_arrow(img, draw, elem)
    elif elem_type == "dimension_line":
        draw_dimension_line(img, draw, elem)
    elif elem_type == "callout":
        draw_callout(img, draw, elem)
    elif elem_type == "grid_background":
        draw_grid_background(img, draw, elem)
    elif elem_type == "flowchart_shape":
        draw_flowchart_shape(img, draw, elem)
    elif elem_type == "connector":
        draw_connector(img, draw, elem)
    # Cartoon elements
    elif elem_type == "emanata":
        draw_emanata(img, draw, elem)
    elif elem_type == "cartoon_strip":
        draw_cartoon_strip(img, draw, elem)
    # Magazine elements
    elif elem_type == "headline":
        draw_headline(img, draw, elem)
    elif elem_type == "cover_line":
        draw_cover_line(img, draw, elem)
    elif elem_type == "barcode":
        draw_barcode(img, draw, elem)
    elif elem_type == "badge":
        draw_badge(img, draw, elem)
    # Charts
    elif elem_type == "pie_chart":
        draw_pie_chart(img, draw, elem)
    elif elem_type == "bar_chart":
        draw_bar_chart(img, draw, elem)
    elif elem_type == "line_chart":
        draw_line_chart(img, draw, elem)
    # Utility elements
    elif elem_type == "divider":
        draw_divider(img, draw, elem)
    elif elem_type == "watermark":
        draw_watermark(img, draw, elem)
    elif elem_type == "qr_placeholder":
        draw_qr_placeholder(img, draw, elem)
    elif elem_type == "social_template":
        draw_social_template(img, draw, elem)
    # Education elements
    elif elem_type == "timeline":
        draw_timeline(img, draw, elem)
    elif elem_type == "venn_diagram":
        draw_venn_diagram(img, draw, elem)
    elif elem_type == "flashcard":
        draw_flashcard(img, draw, elem)
    elif elem_type == "certificate":
        draw_certificate(img, draw, elem)
    elif elem_type == "equation":
        draw_equation(img, draw, elem)
    # Business elements
    elif elem_type == "business_card":
        draw_business_card(img, draw, elem)
    elif elem_type == "org_chart_node":
        draw_org_chart_node(img, draw, elem)
    elif elem_type == "progress_bar":
        draw_progress_bar(img, draw, elem)
    elif elem_type == "invoice_header":
        draw_invoice_header(img, draw, elem)
    elif elem_type == "table":
        draw_table(img, draw, elem)
    # Gaming elements
    elif elem_type == "trading_card":
        draw_trading_card(img, draw, elem)
    elif elem_type == "health_bar":
        draw_health_bar(img, draw, elem)
    elif elem_type == "achievement":
        draw_achievement(img, draw, elem)
    elif elem_type == "leaderboard_row":
        draw_leaderboard_row(img, draw, elem)
    # UI/Wireframe elements
    elif elem_type == "wireframe_button":
        draw_wireframe_button(img, draw, elem)
    elif elem_type == "phone_frame":
        draw_phone_frame(img, draw, elem)
    elif elem_type == "browser_frame":
        draw_browser_frame(img, draw, elem)
    # Event/Marketing elements
    elif elem_type == "ticket":
        draw_ticket(img, draw, elem)
    elif elem_type == "coupon":
        draw_coupon(img, draw, elem)
    elif elem_type == "price_tag":
        draw_price_tag(img, draw, elem)
    elif elem_type == "countdown":
        draw_countdown(img, draw, elem)
    # Photo/Art elements
    elif elem_type == "polaroid":
        draw_polaroid(img, draw, elem)
    elif elem_type == "film_strip":
        draw_film_strip(img, draw, elem)
    elif elem_type == "color_palette":
        draw_color_palette(img, draw, elem)
    # Sports elements
    elif elem_type == "scoreboard":
        draw_scoreboard(img, draw, elem)
    elif elem_type == "bracket_match":
        draw_bracket_match(img, draw, elem)
    # Music/Audio elements
    elif elem_type == "waveform":
        draw_waveform(img, draw, elem)
    elif elem_type == "album_card":
        draw_album_card(img, draw, elem)
    # Stationery elements
    elif elem_type == "letterhead":
        draw_letterhead(img, draw, elem)
    elif elem_type == "envelope":
        draw_envelope(img, draw, elem)
    elif elem_type == "sticky_note":
        draw_sticky_note(img, draw, elem)
    elif elem_type == "label":
        draw_label(img, draw, elem)
    elif elem_type == "memo":
        draw_memo(img, draw, elem)
    # Social media elements
    elif elem_type == "instagram_post":
        draw_instagram_post(img, draw, elem)
    elif elem_type == "youtube_thumbnail":
        draw_youtube_thumbnail(img, draw, elem)
    elif elem_type == "twitter_post":
        draw_twitter_post(img, draw, elem)
    elif elem_type == "linkedin_banner":
        draw_linkedin_banner(img, draw, elem)
    # Marketing elements
    elif elem_type == "poster":
        draw_poster(img, draw, elem)
    elif elem_type == "menu_item":
        draw_menu_item(img, draw, elem)
    elif elem_type == "sale_banner":
        draw_sale_banner(img, draw, elem)
    # Infographic elements
    elif elem_type == "stat_card":
        draw_stat_card(img, draw, elem)
    elif elem_type == "process_step":
        draw_process_step(img, draw, elem)
    elif elem_type == "icon_list":
        draw_icon_list(img, draw, elem)
    # Logo/Branding elements
    elif elem_type == "logo_text":
        draw_logo_text(img, draw, elem)
    elif elem_type == "monogram":
        draw_monogram(img, draw, elem)
    elif elem_type == "qr_code":
        draw_qr_code(img, draw, elem)
    elif elem_type == "group":
        # Recursively draw children
        for child in elem.get("children", []):
            # Apply group transform to children (simplified)
            transform = elem.get("transform", {})
            if transform:
                # Offset children by group position
                if "x" in child:
                    child["x"] = child.get("x", 0) + transform.get("x", 0)
                if "y" in child:
                    child["y"] = child.get("y", 0) + transform.get("y", 0)
                if "cx" in child:
                    child["cx"] = child.get("cx", 0) + transform.get("x", 0)
                if "cy" in child:
                    child["cy"] = child.get("cy", 0) + transform.get("y", 0)
            draw_element(img, draw, child)


def apply_blend_mode(base: Image.Image, layer: Image.Image, mode: str, opacity: float = 1.0) -> Image.Image:
    """Apply a blend mode to composite layer onto base image"""
    
    # Ensure both images are RGBA
    base = base.convert("RGBA")
    layer = layer.convert("RGBA")
    
    # Apply opacity to layer
    if opacity < 1.0:
        alpha = layer.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        layer.putalpha(alpha)
    
    # Get RGB channels for blending
    base_rgb = base.convert("RGB")
    layer_rgb = layer.convert("RGB")
    
    if mode == "normal":
        result = base.copy()
        result.paste(layer, (0, 0), layer)
        return result
    
    elif mode == "multiply":
        blended = ImageChops.multiply(base_rgb, layer_rgb)
    
    elif mode == "screen":
        blended = ImageChops.screen(base_rgb, layer_rgb)
    
    elif mode == "add":
        blended = ImageChops.add(base_rgb, layer_rgb)
    
    elif mode == "subtract":
        blended = ImageChops.subtract(base_rgb, layer_rgb)
    
    elif mode == "difference":
        blended = ImageChops.difference(base_rgb, layer_rgb)
    
    elif mode == "darken":
        blended = ImageChops.darker(base_rgb, layer_rgb)
    
    elif mode == "lighten":
        blended = ImageChops.lighter(base_rgb, layer_rgb)
    
    elif mode == "overlay":
        # Overlay: combines multiply and screen
        # If base < 0.5: 2 * base * layer
        # If base >= 0.5: 1 - 2 * (1 - base) * (1 - layer)
        import numpy as np
        base_arr = np.array(base_rgb, dtype=np.float32) / 255.0
        layer_arr = np.array(layer_rgb, dtype=np.float32) / 255.0
        
        mask = base_arr < 0.5
        result_arr = np.where(mask, 
                              2 * base_arr * layer_arr,
                              1 - 2 * (1 - base_arr) * (1 - layer_arr))
        result_arr = np.clip(result_arr * 255, 0, 255).astype(np.uint8)
        blended = Image.fromarray(result_arr, "RGB")
    
    elif mode == "soft_light":
        # Soft light: softer version of overlay
        import numpy as np
        base_arr = np.array(base_rgb, dtype=np.float32) / 255.0
        layer_arr = np.array(layer_rgb, dtype=np.float32) / 255.0
        
        result_arr = np.where(layer_arr < 0.5,
                              base_arr - (1 - 2 * layer_arr) * base_arr * (1 - base_arr),
                              base_arr + (2 * layer_arr - 1) * (np.sqrt(base_arr) - base_arr))
        result_arr = np.clip(result_arr * 255, 0, 255).astype(np.uint8)
        blended = Image.fromarray(result_arr, "RGB")
    
    elif mode == "hard_light":
        # Hard light: like overlay but with layer and base swapped
        import numpy as np
        base_arr = np.array(base_rgb, dtype=np.float32) / 255.0
        layer_arr = np.array(layer_rgb, dtype=np.float32) / 255.0
        
        mask = layer_arr < 0.5
        result_arr = np.where(mask,
                              2 * base_arr * layer_arr,
                              1 - 2 * (1 - base_arr) * (1 - layer_arr))
        result_arr = np.clip(result_arr * 255, 0, 255).astype(np.uint8)
        blended = Image.fromarray(result_arr, "RGB")
    
    else:
        # Fallback to normal
        result = base.copy()
        result.paste(layer, (0, 0), layer)
        return result
    
    # Composite blended result with layer alpha
    blended = blended.convert("RGBA")
    layer_alpha = layer.split()[3]
    
    result = base.copy()
    result.paste(blended, (0, 0), layer_alpha)
    return result


def apply_filter(img: Image.Image, filter_elem: dict) -> Image.Image:
    """Apply a filter effect to an image"""
    filter_type = filter_elem.get("filter_type", "blur")
    radius = filter_elem.get("radius", 2)
    strength = filter_elem.get("strength", 1.0)
    
    if filter_type == "blur":
        return img.filter(ImageFilter.GaussianBlur(radius=radius))
    
    elif filter_type == "sharpen":
        sharpened = img.filter(ImageFilter.SHARPEN)
        if strength != 1.0:
            return Image.blend(img, sharpened, strength)
        return sharpened
    
    elif filter_type == "contour":
        return img.filter(ImageFilter.CONTOUR)
    
    elif filter_type == "emboss":
        embossed = img.filter(ImageFilter.EMBOSS)
        if strength != 1.0:
            return Image.blend(img, embossed, strength)
        return embossed
    
    elif filter_type == "edge_enhance":
        enhanced = img.filter(ImageFilter.EDGE_ENHANCE_MORE if strength > 0.5 else ImageFilter.EDGE_ENHANCE)
        return enhanced
    
    elif filter_type == "smooth":
        smoothed = img.filter(ImageFilter.SMOOTH_MORE if strength > 0.5 else ImageFilter.SMOOTH)
        return smoothed
    
    elif filter_type == "glow":
        # Glow effect: blur + screen blend
        blurred = img.filter(ImageFilter.GaussianBlur(radius=radius))
        glowed = ImageChops.screen(img.convert("RGB"), blurred.convert("RGB"))
        glowed = glowed.convert("RGBA")
        glowed.putalpha(img.split()[3] if img.mode == "RGBA" else 255)
        if strength != 1.0:
            return Image.blend(img, glowed, strength)
        return glowed
    
    elif filter_type == "bloom":
        # Bloom: threshold highlights, blur, and add back
        import numpy as np
        threshold = filter_elem.get("threshold", 200)
        arr = np.array(img.convert("RGB"))
        bright = np.where(arr > threshold, arr, 0).astype(np.uint8)
        bright_img = Image.fromarray(bright, "RGB")
        blurred = bright_img.filter(ImageFilter.GaussianBlur(radius=radius))
        result = ImageChops.add(img.convert("RGB"), blurred)
        result = result.convert("RGBA")
        if img.mode == "RGBA":
            result.putalpha(img.split()[3])
        return result
    
    elif filter_type == "vignette":
        # Darken edges
        import numpy as np
        w, h = img.size
        cx, cy = w // 2, h // 2
        max_dist = math.sqrt(cx*cx + cy*cy)
        
        vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for y in range(h):
            for x in range(w):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                t = (dist / max_dist) ** 2
                alpha = int(255 * t * strength)
                vignette.putpixel((x, y), (0, 0, 0, alpha))
        
        result = img.copy()
        result = Image.alpha_composite(result.convert("RGBA"), vignette)
        return result
    
    elif filter_type == "noise":
        # Add random noise
        import numpy as np
        import random
        arr = np.array(img)
        noise_amount = int(strength * 50)
        noise = np.random.randint(-noise_amount, noise_amount + 1, arr.shape, dtype=np.int16)
        noisy = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        return Image.fromarray(noisy, img.mode)
    
    elif filter_type == "grayscale":
        gray = img.convert("L").convert("RGBA")
        if strength < 1.0:
            return Image.blend(img.convert("RGBA"), gray, strength)
        return gray
    
    elif filter_type == "sepia":
        import numpy as np
        arr = np.array(img.convert("RGB"), dtype=np.float32)
        sepia_filter = np.array([[0.393, 0.769, 0.189],
                                  [0.349, 0.686, 0.168],
                                  [0.272, 0.534, 0.131]])
        sepia_arr = arr @ sepia_filter.T
        sepia_arr = np.clip(sepia_arr, 0, 255).astype(np.uint8)
        sepia_img = Image.fromarray(sepia_arr, "RGB").convert("RGBA")
        if img.mode == "RGBA":
            sepia_img.putalpha(img.split()[3])
        if strength < 1.0:
            return Image.blend(img.convert("RGBA"), sepia_img, strength)
        return sepia_img
    
    elif filter_type == "invert":
        inverted = ImageChops.invert(img.convert("RGB")).convert("RGBA")
        if img.mode == "RGBA":
            inverted.putalpha(img.split()[3])
        if strength < 1.0:
            return Image.blend(img.convert("RGBA"), inverted, strength)
        return inverted
    
    # Unknown filter, return unchanged
    return img


def render_layer(canvas_size: tuple, elements: list, filters: list = None) -> Image.Image:
    """Render a single layer with its elements and filters"""
    # Create transparent layer
    layer_img = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    layer_draw = ImageDraw.Draw(layer_img)
    
    # Draw all elements
    for elem in elements:
        draw_element(layer_img, layer_draw, elem)
    
    # Apply filters if any
    if filters:
        for f in filters:
            layer_img = apply_filter(layer_img, f)
    
    return layer_img


def render_drawing(request: DrawRequest) -> Image.Image:
    """Render a complete drawing from a DrawRequest with layer support"""
    canvas = request.canvas
    canvas_size = (canvas.width, canvas.height)
    
    # Create base image with background
    bg_color = parse_color(canvas.background) or (255, 255, 255)
    if len(bg_color) == 3:
        bg_color = bg_color + (255,)
    img = Image.new("RGBA", canvas_size, bg_color)
    
    # Check if using new layer system or legacy elements
    if request.layers:
        # Multi-layer rendering
        for layer in request.layers:
            if not layer.visible:
                continue
            
            # Render layer
            layer_img = render_layer(canvas_size, layer.elements, layer.filters)
            
            # Composite with blend mode
            img = apply_blend_mode(img, layer_img, layer.blend_mode, layer.opacity)
    
    elif request.elements:
        # Legacy single-layer rendering
        draw = ImageDraw.Draw(img)
        for elem in request.elements:
            draw_element(img, draw, elem)
    
    return img


# --- API Endpoints ---

@router.post("/render")
async def render(request: DrawRequest, format: str = "png"):
    """
    Render a drawing from JSON description.
    Returns the image in the specified format (png, jpeg, webp).
    """
    try:
        img = render_drawing(request)
        
        # Convert to bytes
        buffer = io.BytesIO()
        img_format = format.upper()
        if img_format == "JPG":
            img_format = "JPEG"
        
        if img_format == "JPEG":
            # JPEG doesn't support transparency
            img = img.convert("RGB")
        
        img.save(buffer, format=img_format)
        buffer.seek(0)
        
        media_type = f"image/{format.lower()}"
        if format.lower() == "jpg":
            media_type = "image/jpeg"
            
        return Response(content=buffer.getvalue(), media_type=media_type)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/preview")
async def preview(request: DrawRequest, max_size: int = 256):
    """
    Render a thumbnail preview of the drawing.
    Returns base64 encoded PNG.
    """
    import base64
    
    try:
        img = render_drawing(request)
        
        # Resize for preview
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        b64 = base64.b64encode(buffer.getvalue()).decode()
        
        return {
            "success": True,
            "width": img.width,
            "height": img.height,
            "data": f"data:image/png;base64,{b64}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/render/pdf")
async def render_pdf(request: DrawRequest, dpi: int = 150, title: str = "Drawing"):
    """
    Render drawing to PDF format.
    Requires reportlab: pip install reportlab
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas as pdf_canvas
        from reportlab.lib.utils import ImageReader
        
        img = render_drawing(request)
        
        buffer = io.BytesIO()
        
        # Calculate page size based on image and DPI
        width_inches = img.width / dpi
        height_inches = img.height / dpi
        page_size = (width_inches * 72, height_inches * 72)  # PDF uses 72 points/inch
        
        c = pdf_canvas.Canvas(buffer, pagesize=page_size)
        c.setTitle(title)
        
        # Convert PIL image to reportlab format
        img_buffer = io.BytesIO()
        img.save(img_buffer, format="PNG")
        img_buffer.seek(0)
        
        c.drawImage(ImageReader(img_buffer), 0, 0, width=page_size[0], height=page_size[1])
        c.save()
        
        buffer.seek(0)
        return Response(content=buffer.getvalue(), media_type="application/pdf",
                       headers={"Content-Disposition": f"attachment; filename={title}.pdf"})
        
    except ImportError:
        raise HTTPException(status_code=501, detail="PDF export requires reportlab: pip install reportlab")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/render/webp")
async def render_webp(request: DrawRequest, quality: int = 85, lossless: bool = False):
    """
    Render drawing to WebP format with quality control.
    Quality: 1-100 (higher = better quality, larger file)
    Lossless: true for lossless compression
    """
    try:
        img = render_drawing(request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="WEBP", quality=quality, lossless=lossless)
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/webp")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class AnimationFrame(BaseModel):
    elements: List[dict] = []
    layers: List[Layer] = []
    duration_ms: int = 100


class AnimationRequest(BaseModel):
    canvas: CanvasConfig
    frames: List[AnimationFrame]
    loop: bool = True
    format: str = "gif"  # gif or apng


@router.post("/render/animation")
async def render_animation(request: AnimationRequest):
    """
    Render an animated image (GIF or APNG) from multiple frames.
    Each frame can have its own elements/layers and duration.
    """
    try:
        frames = []
        durations = []
        
        for frame in request.frames:
            # Create a DrawRequest for this frame
            frame_request = DrawRequest(
                canvas=request.canvas,
                elements=frame.elements,
                layers=frame.layers
            )
            
            img = render_drawing(frame_request)
            frames.append(img)
            durations.append(frame.duration_ms)
        
        if not frames:
            raise HTTPException(status_code=400, detail="No frames provided")
        
        buffer = io.BytesIO()
        
        if request.format.lower() == "apng":
            # Save as APNG
            frames[0].save(
                buffer,
                format="PNG",
                save_all=True,
                append_images=frames[1:] if len(frames) > 1 else [],
                duration=durations,
                loop=0 if request.loop else 1
            )
            media_type = "image/apng"
        else:
            # Save as GIF
            # Convert to palette mode for GIF
            gif_frames = []
            for f in frames:
                # Convert RGBA to RGB with white background for GIF
                if f.mode == "RGBA":
                    bg = Image.new("RGB", f.size, (255, 255, 255))
                    bg.paste(f, mask=f.split()[3])
                    gif_frames.append(bg.convert("P", palette=Image.ADAPTIVE, colors=256))
                else:
                    gif_frames.append(f.convert("P", palette=Image.ADAPTIVE, colors=256))
            
            gif_frames[0].save(
                buffer,
                format="GIF",
                save_all=True,
                append_images=gif_frames[1:] if len(gif_frames) > 1 else [],
                duration=durations,
                loop=0 if request.loop else 1
            )
            media_type = "image/gif"
        
        buffer.seek(0)
        return Response(content=buffer.getvalue(), media_type=media_type)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/render/svg")
async def render_svg(request: DrawRequest):
    """
    Render drawing to SVG format.
    Note: This is a best-effort conversion - complex effects may not translate perfectly.
    """
    try:
        canvas = request.canvas
        
        # Start SVG document
        svg_parts = [
            f'<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas.width}" height="{canvas.height}" viewBox="0 0 {canvas.width} {canvas.height}">'
        ]
        
        # Add background
        if canvas.background:
            svg_parts.append(f'  <rect width="100%" height="100%" fill="{canvas.background}"/>')
        
        def element_to_svg(elem: dict) -> str:
            """Convert a single element to SVG"""
            elem_type = elem.get("type", "")
            
            if elem_type == "rect":
                x, y = elem.get("x", 0), elem.get("y", 0)
                w, h = elem.get("width", 100), elem.get("height", 100)
                fill = elem.get("fill", "none")
                stroke = elem.get("stroke", "none")
                stroke_width = elem.get("stroke_width", 1)
                return f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
            
            elif elem_type == "circle":
                cx, cy = elem.get("cx", 0), elem.get("cy", 0)
                r = elem.get("r", 50)
                fill = elem.get("fill", "none")
                stroke = elem.get("stroke", "none")
                stroke_width = elem.get("stroke_width", 1)
                return f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
            
            elif elem_type == "ellipse":
                x, y = elem.get("x", 0), elem.get("y", 0)
                w, h = elem.get("width", 100), elem.get("height", 50)
                fill = elem.get("fill", "none")
                stroke = elem.get("stroke", "none")
                return f'  <ellipse cx="{x + w/2}" cy="{y + h/2}" rx="{w/2}" ry="{h/2}" fill="{fill}" stroke="{stroke}"/>'
            
            elif elem_type == "line":
                x1, y1 = elem.get("x1", 0), elem.get("y1", 0)
                x2, y2 = elem.get("x2", 100), elem.get("y2", 100)
                stroke = elem.get("stroke", "#000000")
                stroke_width = elem.get("stroke_width", 1)
                return f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
            
            elif elem_type == "text":
                x, y = elem.get("x", 0), elem.get("y", 0)
                text = elem.get("text", "")
                fill = elem.get("fill", "#000000")
                font_size = elem.get("font_size", 16)
                return f'  <text x="{x}" y="{y + font_size}" fill="{fill}" font-size="{font_size}">{text}</text>'
            
            elif elem_type == "polygon":
                points = elem.get("points", [])
                points_str = " ".join([f"{p[0]},{p[1]}" for p in points])
                fill = elem.get("fill", "none")
                stroke = elem.get("stroke", "none")
                return f'  <polygon points="{points_str}" fill="{fill}" stroke="{stroke}"/>'
            
            elif elem_type == "path":
                d = elem.get("d", "")
                fill = elem.get("fill", "none")
                stroke = elem.get("stroke", "#000000")
                return f'  <path d="{d}" fill="{fill}" stroke="{stroke}"/>'
            
            # For complex elements, fall back to embedded raster
            return ""
        
        # Convert elements
        all_elements = request.elements
        if request.layers:
            for layer in request.layers:
                if layer.visible:
                    all_elements.extend(layer.elements)
        
        for elem in all_elements:
            svg_elem = element_to_svg(elem)
            if svg_elem:
                svg_parts.append(svg_elem)
        
        svg_parts.append('</svg>')
        
        svg_content = '\n'.join(svg_parts)
        
        return Response(
            content=svg_content, 
            media_type="image/svg+xml",
            headers={"Content-Disposition": "attachment; filename=drawing.svg"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class ComicPanel(BaseModel):
    """Definition of a single comic panel"""
    dialogue: List[dict] = []  # [{"character": "Hero", "text": "Hello!", "emotion": "happy"}]
    action: Optional[str] = None  # Description of action in panel
    size: str = "normal"  # small, normal, large, splash
    background: Optional[str] = None  # Background description or color


class ComicPage(BaseModel):
    """Definition of a comic page layout"""
    panels: List[ComicPanel]
    layout: str = "auto"  # auto, grid, manga, webtoon
    style: str = "comic"  # comic, manga, webtoon
    page_number: Optional[int] = None


class ComicScriptRequest(BaseModel):
    """Full comic script request"""
    canvas: CanvasConfig
    pages: List[ComicPage] = []
    panels: List[ComicPanel] = []  # For single-page comics
    title: Optional[str] = None
    style: str = "comic"  # comic, manga, webtoon
    theme: dict = {}  # {"bubble_style": "speech", "font": "comic-sans", "colors": {...}}


def generate_panel_layout(num_panels: int, layout: str, canvas_width: int, canvas_height: int, style: str = "comic") -> List[dict]:
    """Generate panel positions and sizes based on layout type"""
    gutter = 15
    margin = 20
    
    available_width = canvas_width - (2 * margin)
    available_height = canvas_height - (2 * margin)
    
    panels = []
    
    if layout == "grid" or (layout == "auto" and num_panels <= 6):
        # Simple grid layout
        if num_panels == 1:
            panels = [{"x": margin, "y": margin, "width": available_width, "height": available_height}]
        elif num_panels == 2:
            panel_height = (available_height - gutter) // 2
            panels = [
                {"x": margin, "y": margin, "width": available_width, "height": panel_height},
                {"x": margin, "y": margin + panel_height + gutter, "width": available_width, "height": panel_height}
            ]
        elif num_panels == 3:
            # Top large, bottom two small
            top_height = available_height // 2
            bottom_height = available_height - top_height - gutter
            half_width = (available_width - gutter) // 2
            panels = [
                {"x": margin, "y": margin, "width": available_width, "height": top_height},
                {"x": margin, "y": margin + top_height + gutter, "width": half_width, "height": bottom_height},
                {"x": margin + half_width + gutter, "y": margin + top_height + gutter, "width": half_width, "height": bottom_height}
            ]
        elif num_panels == 4:
            # 2x2 grid
            half_width = (available_width - gutter) // 2
            half_height = (available_height - gutter) // 2
            panels = [
                {"x": margin, "y": margin, "width": half_width, "height": half_height},
                {"x": margin + half_width + gutter, "y": margin, "width": half_width, "height": half_height},
                {"x": margin, "y": margin + half_height + gutter, "width": half_width, "height": half_height},
                {"x": margin + half_width + gutter, "y": margin + half_height + gutter, "width": half_width, "height": half_height}
            ]
        elif num_panels == 5:
            # Top two, middle one large, bottom two
            third_height = (available_height - 2 * gutter) // 3
            half_width = (available_width - gutter) // 2
            panels = [
                {"x": margin, "y": margin, "width": half_width, "height": third_height},
                {"x": margin + half_width + gutter, "y": margin, "width": half_width, "height": third_height},
                {"x": margin, "y": margin + third_height + gutter, "width": available_width, "height": third_height},
                {"x": margin, "y": margin + 2 * (third_height + gutter), "width": half_width, "height": third_height},
                {"x": margin + half_width + gutter, "y": margin + 2 * (third_height + gutter), "width": half_width, "height": third_height}
            ]
        else:
            # 2x3 grid
            half_width = (available_width - gutter) // 2
            third_height = (available_height - 2 * gutter) // 3
            for row in range(3):
                for col in range(2):
                    if len(panels) < num_panels:
                        panels.append({
                            "x": margin + col * (half_width + gutter),
                            "y": margin + row * (third_height + gutter),
                            "width": half_width,
                            "height": third_height
                        })
    
    elif layout == "manga":
        # Manga-style layout (right-to-left, varied sizes)
        if num_panels <= 4:
            # Vertical strips
            panel_width = (available_width - (num_panels - 1) * gutter) // num_panels
            for i in range(num_panels):
                panels.append({
                    "x": margin + (num_panels - 1 - i) * (panel_width + gutter),  # Right to left
                    "y": margin,
                    "width": panel_width,
                    "height": available_height
                })
        else:
            # Mix of sizes
            panels = generate_panel_layout(num_panels, "grid", canvas_width, canvas_height)
    
    elif layout == "webtoon":
        # Vertical scroll layout (tall panels stacked)
        panel_height = (available_height - (num_panels - 1) * gutter) // num_panels
        for i in range(num_panels):
            panels.append({
                "x": margin,
                "y": margin + i * (panel_height + gutter),
                "width": available_width,
                "height": panel_height
            })
    
    else:
        # Auto layout - try to make interesting composition
        panels = generate_panel_layout(num_panels, "grid", canvas_width, canvas_height)
    
    return panels


def place_dialogue_bubbles(panel: dict, dialogues: List[dict], style: str = "comic") -> List[dict]:
    """Generate speech bubble elements for a panel's dialogue"""
    elements = []
    
    if not dialogues:
        return elements
    
    # Calculate positions for bubbles
    num_bubbles = len(dialogues)
    panel_x, panel_y = panel["x"], panel["y"]
    panel_w, panel_h = panel["width"], panel["height"]
    
    # Bubble sizing
    max_bubble_width = min(panel_w * 0.7, 200)
    bubble_height = 60
    padding = 15
    
    for i, dialogue in enumerate(dialogues):
        text = dialogue.get("text", "")
        character = dialogue.get("character", "")
        emotion = dialogue.get("emotion", "neutral")
        
        # Determine bubble style based on emotion
        if emotion in ["angry", "shouting", "yelling"]:
            bubble_style = "shout"
        elif emotion in ["thinking", "wondering", "confused"]:
            bubble_style = "thought"
        else:
            bubble_style = "speech"
        
        # Position bubbles - alternate sides, stack vertically
        if i % 2 == 0:
            # Left side
            bubble_x = panel_x + padding
        else:
            # Right side
            bubble_x = panel_x + panel_w - max_bubble_width - padding
        
        bubble_y = panel_y + padding + (i * (bubble_height + 10))
        
        # Ensure bubble stays in panel
        if bubble_y + bubble_height > panel_y + panel_h - 20:
            bubble_y = panel_y + panel_h - bubble_height - 20
        
        # Tail points toward speaker (approximate)
        tail_x = bubble_x + max_bubble_width // 2
        tail_y = bubble_y + bubble_height + 15
        
        elements.append({
            "type": "speech_bubble",
            "x": int(bubble_x),
            "y": int(bubble_y),
            "width": int(max_bubble_width),
            "height": int(bubble_height),
            "style": bubble_style,
            "tail_x": int(tail_x),
            "tail_y": int(tail_y),
            "fill": "#ffffff",
            "stroke": "#000000",
            "stroke_width": 2
        })
        
        # Add text inside bubble
        elements.append({
            "type": "comic_text",
            "x": int(bubble_x + 10),
            "y": int(bubble_y + 10),
            "text": text,
            "max_width": int(max_bubble_width - 20),
            "font_size": 12,
            "fill": "#000000",
            "align": "center"
        })
    
    return elements


@router.post("/comic/layout")
async def comic_layout(request: ComicScriptRequest):
    """
    Generate a comic page layout from a script.
    Input: Script with panels, dialogue, and actions.
    Output: Rendered comic page image.
    """
    try:
        canvas = request.canvas
        style = request.style
        theme = request.theme
        
        # Get panels from request
        panels_def = request.panels if request.panels else (request.pages[0].panels if request.pages else [])
        
        if not panels_def:
            raise HTTPException(status_code=400, detail="No panels defined")
        
        # Generate panel layout
        layout_type = "auto"
        if request.pages and request.pages[0].layout:
            layout_type = request.pages[0].layout
        
        panel_positions = generate_panel_layout(
            len(panels_def), 
            layout_type, 
            canvas.width, 
            canvas.height,
            style
        )
        
        # Build elements list
        all_elements = []
        
        # Draw panel frames
        for i, (panel_def, panel_pos) in enumerate(zip(panels_def, panel_positions)):
            # Panel background
            bg_color = panel_def.background if panel_def.background else "#ffffff"
            if not bg_color.startswith("#"):
                bg_color = "#f5f5f5"  # Default light gray for described backgrounds
            
            all_elements.append({
                "type": "panel",
                "x": panel_pos["x"],
                "y": panel_pos["y"],
                "width": panel_pos["width"],
                "height": panel_pos["height"],
                "fill": bg_color,
                "border": 3,
                "border_color": "#000000"
            })
            
            # Add action text if present (as caption)
            if panel_def.action:
                all_elements.append({
                    "type": "caption",
                    "x": panel_pos["x"] + 5,
                    "y": panel_pos["y"] + 5,
                    "width": panel_pos["width"] - 10,
                    "text": panel_def.action,
                    "font_size": 10,
                    "fill": "#ffffcc",
                    "text_color": "#333333"
                })
            
            # Add dialogue bubbles
            bubble_elements = place_dialogue_bubbles(panel_pos, panel_def.dialogue, style)
            all_elements.extend(bubble_elements)
        
        # Add page number if specified
        if request.pages and request.pages[0].page_number:
            all_elements.append({
                "type": "page_number",
                "x": canvas.width // 2 - 20,
                "y": canvas.height - 30,
                "number": request.pages[0].page_number,
                "style": "simple",
                "font_size": 14
            })
        
        # Render the comic page
        draw_request = DrawRequest(
            canvas=canvas,
            elements=all_elements
        )
        
        img = render_drawing(draw_request)
        
        # Return as PNG
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/comic/layout/json")
async def comic_layout_json(request: ComicScriptRequest):
    """
    Generate comic layout as JSON elements (for customization before rendering).
    Returns the element array that would be rendered.
    """
    try:
        canvas = request.canvas
        style = request.style
        
        panels_def = request.panels if request.panels else (request.pages[0].panels if request.pages else [])
        
        if not panels_def:
            raise HTTPException(status_code=400, detail="No panels defined")
        
        layout_type = "auto"
        if request.pages and request.pages[0].layout:
            layout_type = request.pages[0].layout
        
        panel_positions = generate_panel_layout(
            len(panels_def),
            layout_type,
            canvas.width,
            canvas.height,
            style
        )
        
        all_elements = []
        
        for i, (panel_def, panel_pos) in enumerate(zip(panels_def, panel_positions)):
            bg_color = panel_def.background if panel_def.background and panel_def.background.startswith("#") else "#ffffff"
            
            all_elements.append({
                "type": "panel",
                "x": panel_pos["x"],
                "y": panel_pos["y"],
                "width": panel_pos["width"],
                "height": panel_pos["height"],
                "fill": bg_color,
                "border": 3,
                "border_color": "#000000",
                "_panel_index": i,
                "_action": panel_def.action
            })
            
            if panel_def.action:
                all_elements.append({
                    "type": "caption",
                    "x": panel_pos["x"] + 5,
                    "y": panel_pos["y"] + 5,
                    "width": panel_pos["width"] - 10,
                    "text": panel_def.action,
                    "font_size": 10
                })
            
            bubble_elements = place_dialogue_bubbles(panel_pos, panel_def.dialogue, style)
            all_elements.extend(bubble_elements)
        
        return {
            "success": True,
            "canvas": canvas.model_dump(),
            "elements": all_elements,
            "panel_count": len(panels_def),
            "layout": layout_type
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- Asset Library Endpoints ---

@router.post("/assets")
async def create_asset(asset: Asset):
    """
    Create or update an asset in the library.
    Assets can be images (base64), templates (JSON elements), patterns, or gradients.
    """
    try:
        asset_id = save_asset(asset)
        return {"success": True, "id": asset_id, "message": f"Asset '{asset.name}' saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/assets/{asset_id}")
async def get_asset_by_id(asset_id: str):
    """Retrieve an asset by ID"""
    asset = get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail=f"Asset '{asset_id}' not found")
    return asset


@router.get("/assets")
async def list_assets(type: Optional[str] = None):
    """List all assets, optionally filtered by type"""
    assets = list(_asset_library.values())
    if type:
        assets = [a for a in assets if a.get("type") == type]
    return {
        "count": len(assets),
        "assets": [{"id": a["id"], "name": a["name"], "type": a["type"]} for a in assets]
    }


@router.delete("/assets/{asset_id}")
async def delete_asset(asset_id: str):
    """Delete an asset from the library"""
    if asset_id not in _asset_library:
        raise HTTPException(status_code=404, detail=f"Asset '{asset_id}' not found")
    del _asset_library[asset_id]
    return {"success": True, "message": f"Asset '{asset_id}' deleted"}


@router.post("/assets/preload")
async def preload_builtin_assets():
    """
    Preload built-in assets (backgrounds, patterns, icons).
    Call this on startup to populate the library with defaults.
    """
    builtin_assets = [
        # Gradient presets
        Asset(id="gradient_sunset", name="Sunset", type="gradient", 
              data='{"colors": ["#ff7e5f", "#feb47b"], "angle": 45}'),
        Asset(id="gradient_ocean", name="Ocean", type="gradient",
              data='{"colors": ["#2193b0", "#6dd5ed"], "angle": 90}'),
        Asset(id="gradient_forest", name="Forest", type="gradient",
              data='{"colors": ["#134e5e", "#71b280"], "angle": 135}'),
        Asset(id="gradient_fire", name="Fire", type="gradient",
              data='{"colors": ["#f12711", "#f5af19"], "angle": 0}'),
        Asset(id="gradient_purple", name="Purple Haze", type="gradient",
              data='{"colors": ["#7f00ff", "#e100ff"], "angle": 45}'),
        Asset(id="gradient_night", name="Night Sky", type="gradient",
              data='{"colors": ["#0f0c29", "#302b63", "#24243e"], "angle": 180}'),
        
        # Pattern presets (stored as element templates)
        Asset(id="pattern_dots", name="Polka Dots", type="pattern",
              data='{"type": "halftone", "pattern": "dots", "spacing": 20, "dot_size": 5, "color": "#000000"}'),
        Asset(id="pattern_lines", name="Diagonal Lines", type="pattern",
              data='{"type": "halftone", "pattern": "lines", "spacing": 10, "dot_size": 2, "angle": 45}'),
        Asset(id="pattern_grid", name="Grid", type="pattern",
              data='{"type": "grid_background", "cell_size": 20, "stroke": "#cccccc"}'),
        
        # Comic bubble presets
        Asset(id="bubble_speech", name="Speech Bubble", type="template",
              data='{"type": "speech_bubble", "style": "speech", "fill": "#ffffff", "stroke": "#000000", "stroke_width": 2}'),
        Asset(id="bubble_thought", name="Thought Bubble", type="template",
              data='{"type": "speech_bubble", "style": "thought", "fill": "#ffffff", "stroke": "#000000", "stroke_width": 2}'),
        Asset(id="bubble_shout", name="Shout Bubble", type="template",
              data='{"type": "speech_bubble", "style": "shout", "fill": "#ffff00", "stroke": "#ff0000", "stroke_width": 3}'),
        
        # Panel layout presets
        Asset(id="layout_4panel", name="4-Panel Grid", type="template",
              data='{"layout": "grid", "panels": 4}'),
        Asset(id="layout_manga", name="Manga Layout", type="template",
              data='{"layout": "manga", "panels": 5}'),
        Asset(id="layout_webtoon", name="Webtoon Strip", type="template",
              data='{"layout": "webtoon", "panels": 3}'),
    ]
    
    for asset in builtin_assets:
        save_asset(asset)
    
    return {"success": True, "loaded": len(builtin_assets), "message": "Built-in assets loaded"}


@router.post("/render/with-assets")
async def render_with_assets(request: DrawRequest, resolve_assets: bool = True):
    """
    Render a drawing, automatically resolving asset references.
    Elements can reference assets via {"asset": "asset_id", ...overrides}
    """
    import json
    
    try:
        resolved_elements = []
        
        for elem in request.elements:
            if "asset" in elem:
                # Resolve asset reference
                asset_id = elem.pop("asset")
                asset = get_asset(asset_id)
                
                if asset and asset.get("data"):
                    try:
                        asset_data = json.loads(asset["data"])
                        # Merge asset data with element overrides
                        merged = {**asset_data, **elem}
                        resolved_elements.append(merged)
                    except json.JSONDecodeError:
                        resolved_elements.append(elem)
                else:
                    resolved_elements.append(elem)
            else:
                resolved_elements.append(elem)
        
        # Render with resolved elements
        resolved_request = DrawRequest(
            canvas=request.canvas,
            elements=resolved_elements,
            layers=request.layers
        )
        
        img = render_drawing(resolved_request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- GPU Acceleration Endpoints ---

# --- AI Integration Endpoints ---

class AIDrawRequest(BaseModel):
    """Natural language drawing request"""
    prompt: str
    model: Optional[str] = None
    render: bool = True  # If True, return image; if False, return JSON


class AIRefineRequest(BaseModel):
    """Refinement request for existing drawing"""
    current: dict  # Current drawing JSON
    refinement: str  # What to change
    model: Optional[str] = None
    render: bool = True


class AISceneRequest(BaseModel):
    """Scene description for comic generation"""
    description: str
    style: str = "comic"  # comic, manga, realistic
    model: Optional[str] = None


class AITemplateRequest(BaseModel):
    """Template-based generation"""
    template: str  # social_post, youtube_thumbnail, comic_panel, meme
    customization: str
    model: Optional[str] = None


@router.get("/ai/status")
async def ai_status():
    """Check AI backend (Ollama) status"""
    from app.ai import check_ollama_health
    return await check_ollama_health()


@router.post("/ai/generate")
async def ai_generate(request: AIDrawRequest):
    """
    Generate drawing from natural language description.
    Uses Llama 3.3 on DGX Spark for NL → JSON conversion.
    """
    from app.ai import generate_drawing_json
    
    try:
        drawing_json = await generate_drawing_json(
            request.prompt,
            model=request.model or "llama3.3:70b"
        )
        
        if not request.render:
            return {"success": True, "drawing": drawing_json}
        
        # Render the generated drawing
        canvas_data = drawing_json.get("canvas", {"width": 800, "height": 600, "background": "#ffffff"})
        canvas = CanvasConfig(**canvas_data)
        
        elements = drawing_json.get("elements", [])
        
        draw_request = DrawRequest(
            canvas=canvas,
            elements=elements
        )
        
        img = render_drawing(draw_request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/generate/json")
async def ai_generate_json(request: AIDrawRequest):
    """Generate drawing JSON only (no rendering)"""
    from app.ai import generate_drawing_json
    
    try:
        drawing_json = await generate_drawing_json(
            request.prompt,
            model=request.model or "llama3.3:70b"
        )
        return {"success": True, "drawing": drawing_json}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/refine")
async def ai_refine(request: AIRefineRequest):
    """
    Refine an existing drawing using natural language.
    "Make the background darker", "Add a red circle in the corner", etc.
    """
    from app.ai import refine_drawing
    
    try:
        refined_json = await refine_drawing(
            request.current,
            request.refinement,
            model=request.model or "llama3.3:70b"
        )
        
        if not request.render:
            return {"success": True, "drawing": refined_json}
        
        # Render
        canvas_data = refined_json.get("canvas", {"width": 800, "height": 600})
        canvas = CanvasConfig(**canvas_data)
        elements = refined_json.get("elements", [])
        
        draw_request = DrawRequest(canvas=canvas, elements=elements)
        img = render_drawing(draw_request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/scene")
async def ai_scene(request: AISceneRequest):
    """
    Convert scene description to comic panel elements.
    "A hero stands on a cliff, looking at the sunset"
    """
    from app.ai import describe_image_to_elements
    
    try:
        drawing_json = await describe_image_to_elements(
            request.description,
            style=request.style,
            model=request.model or "llama3.3:70b"
        )
        
        # Render
        canvas_data = drawing_json.get("canvas", {"width": 800, "height": 600})
        canvas = CanvasConfig(**canvas_data)
        elements = drawing_json.get("elements", [])
        
        draw_request = DrawRequest(canvas=canvas, elements=elements)
        img = render_drawing(draw_request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/template")
async def ai_template(request: AITemplateRequest):
    """
    Generate from template with AI customization.
    Templates: social_post, youtube_thumbnail, comic_panel, meme
    """
    from app.ai import generate_from_template
    
    try:
        drawing_json = await generate_from_template(
            request.template,
            request.customization,
            model=request.model or "llama3.3:70b"
        )
        
        # Render
        canvas_data = drawing_json.get("canvas", {"width": 800, "height": 600})
        canvas = CanvasConfig(**canvas_data)
        elements = drawing_json.get("elements", [])
        
        draw_request = DrawRequest(canvas=canvas, elements=elements)
        img = render_drawing(draw_request)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ai/templates")
async def ai_templates():
    """List available templates"""
    from app.ai import TEMPLATES
    return {
        "templates": list(TEMPLATES.keys()),
        "details": TEMPLATES
    }


@router.get("/gpu/status")
async def gpu_status():
    """Check GPU availability and backend info"""
    from app.gpu import GPU_AVAILABLE, get_backend
    return {
        "gpu_available": GPU_AVAILABLE,
        "backend": get_backend(),
        "accelerated_ops": ["blur", "brightness", "contrast", "saturation", 
                           "grayscale", "invert", "threshold", "blend"]
    }


@router.post("/gpu/benchmark")
async def gpu_benchmark(iterations: int = 5):
    """Run GPU benchmark on test image"""
    from app.gpu import benchmark
    
    # Create test image
    test_img = Image.new("RGBA", (800, 600), "#3498db")
    draw = ImageDraw.Draw(test_img)
    for i in range(50):
        draw.ellipse([i*15, i*10, i*15+100, i*10+100], fill=f"#{i*5:02x}{i*3:02x}{i*4:02x}")
    
    results = benchmark(test_img, iterations)
    return results


class BatchRequest(BaseModel):
    """Batch processing request"""
    operation: str  # blur, brightness, contrast, saturation, grayscale, invert, threshold
    images: List[str]  # Base64 encoded images
    params: dict = {}  # Operation parameters


@router.post("/gpu/batch")
async def gpu_batch(request: BatchRequest):
    """
    Process multiple images in batch with GPU acceleration.
    Returns base64 encoded results.
    """
    from app.gpu import batch_render
    import base64
    
    try:
        # Decode images
        pil_images = []
        for img_b64 in request.images:
            if img_b64.startswith("data:"):
                img_b64 = img_b64.split(",")[1]
            img_data = base64.b64decode(img_b64)
            pil_images.append(Image.open(io.BytesIO(img_data)))
        
        # Process batch
        results, elapsed = batch_render(pil_images, request.operation, **request.params)
        
        # Encode results
        encoded = []
        for img in results:
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            encoded.append(base64.b64encode(buf.getvalue()).decode())
        
        return {
            "success": True,
            "count": len(encoded),
            "elapsed_ms": elapsed * 1000,
            "images": encoded
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema")
async def schema():
    """Return the drawing schema documentation"""
    return {
        "canvas": {
            "width": "int - Canvas width in pixels",
            "height": "int - Canvas height in pixels",
            "background": "string - Background color (hex)"
        },
        "basic_shapes": {
            "rect": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "fill": "string (hex color)",
                "stroke": "string (hex color)",
                "stroke_width": "float"
            },
            "circle": {
                "cx": "float - center x", "cy": "float - center y",
                "r": "float - radius",
                "fill": "string", "stroke": "string"
            },
            "ellipse": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "fill": "string", "stroke": "string"
            },
            "line": {
                "x1": "float", "y1": "float",
                "x2": "float", "y2": "float",
                "stroke": "string", "stroke_width": "float"
            },
            "path": {
                "d": "string - SVG path data (M, L, C, Q, H, V, Z commands)",
                "fill": "string", "stroke": "string", "stroke_width": "float",
                "example": "M 100 100 C 150 50 200 50 250 100 L 250 200 Z"
            },
            "polygon": {
                "points": "array of [x, y] coordinates",
                "fill": "string", "stroke": "string"
            },
            "arc": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "start": "float - start angle in degrees",
                "end": "float - end angle in degrees",
                "fill": "string (fills as pie slice)", "stroke": "string"
            },
            "text": {
                "x": "float", "y": "float",
                "text": "string",
                "font_size": "int",
                "fill": "string"
            },
            "pixels": {
                "x": "float", "y": "float",
                "scale": "int - pixel size multiplier",
                "data": "2D array of hex colors (null for transparent)"
            },
            "group": {
                "transform": {"x": "float", "y": "float", "rotate": "float"},
                "children": "array of elements"
            }
        },
        "comic_primitives": {
            "speech_bubble": {
                "x": "float - bubble top-left x",
                "y": "float - bubble top-left y",
                "width": "float - bubble width",
                "height": "float - bubble height",
                "tail_x": "float - where tail points (speaker x)",
                "tail_y": "float - where tail points (speaker y)",
                "tail_width": "int - width of tail base (default 20)",
                "style": "speech | thought | shout",
                "fill": "string (default #ffffff)",
                "stroke": "string (default #000000)",
                "stroke_width": "float (default 2)",
                "spikes": "int - number of spikes for shout style (default 12)"
            },
            "panel": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "border": "int - border thickness (default 3)",
                "border_color": "string (default #000000)",
                "fill": "string - optional background",
                "corner_radius": "int - for rounded corners"
            },
            "panel_grid": {
                "x": "float", "y": "float",
                "width": "float - total grid width",
                "height": "float - total grid height",
                "rows": "int (default 3)",
                "cols": "int (default 2)",
                "gutter": "int - space between panels (default 10)",
                "border": "int - panel border thickness",
                "border_color": "string"
            },
            "speed_lines": {
                "cx": "float - center x (focal point)",
                "cy": "float - center y",
                "inner_radius": "float - where lines start",
                "outer_radius": "float - where lines end",
                "num_lines": "int (default 24)",
                "stroke": "string",
                "stroke_width": "float",
                "angle_offset": "float - starting angle in degrees",
                "angle_span": "float - arc to cover (default 360)",
                "randomize": "bool - vary line lengths",
                "seed": "int - random seed for consistency"
            },
            "impact_star": {
                "cx": "float - center x",
                "cy": "float - center y",
                "outer_radius": "float - spike tips",
                "inner_radius": "float - between spikes",
                "points": "int - number of spikes (default 8)",
                "fill": "string (default #ffff00)",
                "stroke": "string",
                "stroke_width": "float"
            },
            "comic_text": {
                "x": "float", "y": "float",
                "text": "string",
                "max_width": "float - word wrap width",
                "font_size": "int",
                "fill": "string",
                "align": "left | center | right",
                "line_height": "float - multiplier (default 1.2)",
                "style": "normal | bold | sound_effect",
                "outline": "string - outline color",
                "outline_width": "int - outline thickness"
            },
            "motion_blur": {
                "x": "float - object position",
                "y": "float",
                "width": "float - object width",
                "height": "float - object height",
                "num_lines": "int - blur lines (default 8)",
                "line_length": "float - max blur length",
                "stroke": "string",
                "stroke_width": "float",
                "direction": "left | right",
                "seed": "int"
            },
            "image": {
                "x": "float", "y": "float",
                "width": "float - target width (optional)",
                "height": "float - target height (optional)",
                "src": "string - URL, file path, or base64 data URI",
                "fit": "contain | cover | fill | none",
                "opacity": "float 0-1"
            },
            "caption": {
                "x": "float", "y": "float",
                "width": "float - box width",
                "text": "string - narrator text",
                "font_size": "int (default 14)",
                "fill": "string - box background (default #ffffcc)",
                "stroke": "string - border color",
                "text_color": "string (default #000000)",
                "padding": "int (default 8)",
                "style": "rectangle | slant"
            }
        },
        "advanced_features": {
            "gradient": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "colors": "array of hex colors (at least 2)",
                "angle": "float - gradient angle in degrees (default 0)",
                "gradient_type": "linear | radial"
            },
            "halftone": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "spacing": "int - dot spacing (default 8)",
                "dot_size": "int - base dot size (default 3)",
                "color": "string (default #000000)",
                "pattern": "dots | lines | crosshatch",
                "angle": "float - pattern angle for lines",
                "density": "float 0-1 - affects dot size"
            },
            "clip": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "children": "array of elements - content to clip",
                "border": "int - optional border thickness",
                "border_color": "string",
                "corner_radius": "int - for rounded clipping"
            },
            "vignette": {
                "x": "float (default 0)", "y": "float (default 0)",
                "width": "float (default canvas width)",
                "height": "float (default canvas height)",
                "strength": "float 0-1 (default 0.5)",
                "color": "string (default #000000)"
            },
            "shadow": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "offset_x": "int - shadow offset (default 5)",
                "offset_y": "int - shadow offset (default 5)",
                "blur": "int - blur radius (default 5)",
                "color": "string (default #000000)",
                "opacity": "float 0-1 (default 0.5)",
                "shape": "rect | ellipse",
                "corner_radius": "int - for rounded shadow"
            }
        },
        "svg_path_commands": {
            "M x y": "Move to absolute position",
            "m dx dy": "Move relative",
            "L x y": "Line to absolute",
            "l dx dy": "Line relative",
            "H x": "Horizontal line to",
            "V y": "Vertical line to",
            "C x1 y1 x2 y2 x y": "Cubic bezier curve",
            "Q x1 y1 x y": "Quadratic bezier curve",
            "Z": "Close path"
        },
        "storybook_elements": {
            "decorative_frame": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "border_width": "int (default 20)",
                "style": "ornate | simple | vine | art_deco",
                "stroke": "string (default #8B4513)",
                "inner_color": "string (default #F5DEB3)"
            },
            "drop_cap": {
                "x": "float", "y": "float",
                "letter": "string - single character",
                "size": "int (default 100)",
                "fill": "string (default #8B0000)",
                "bg_fill": "string - optional background",
                "style": "simple | boxed | ornate"
            },
            "page_number": {
                "x": "float", "y": "float",
                "number": "int",
                "style": "simple | roman | circled | decorated",
                "font_size": "int (default 24)",
                "fill": "string",
                "align": "left | center | right",
                "width": "int - alignment width"
            },
            "chapter_header": {
                "x": "float", "y": "float",
                "width": "float",
                "chapter": "int - chapter number",
                "title": "string - chapter title",
                "style": "classic | modern | ornate",
                "num_size": "int (default 48)",
                "title_size": "int (default 32)",
                "fill": "string", "accent": "string"
            }
        },
        "technical_drawing": {
            "arrow": {
                "x1": "float", "y1": "float",
                "x2": "float", "y2": "float",
                "stroke": "string", "stroke_width": "int",
                "head_style": "triangle | open | diamond | circle | none",
                "head_size": "int (default 15)",
                "double_headed": "bool"
            },
            "dimension_line": {
                "x1": "float", "y1": "float",
                "x2": "float", "y2": "float",
                "offset": "int - distance from points (default 20)",
                "measurement": "string - override auto-calculated",
                "unit": "string - px, mm, in, etc.",
                "font_size": "int (default 12)"
            },
            "callout": {
                "target_x": "float - point to annotate",
                "target_y": "float",
                "x": "float - label position",
                "y": "float",
                "text": "string",
                "style": "box | underline | bubble",
                "bg_fill": "string (default #FFFFCC)",
                "padding": "int (default 5)"
            },
            "grid_background": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "cell_size": "int (default 20)",
                "major_every": "int - major line interval (default 5)",
                "stroke": "string - minor color",
                "major_stroke": "string - major color",
                "style": "lines | dots | crosses"
            },
            "flowchart_shape": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "shape": "process | decision | terminal | io | document | database | predefined",
                "fill": "string", "stroke": "string",
                "text": "string - label inside shape",
                "text_fill": "string", "font_size": "int"
            },
            "connector": {
                "x1": "float", "y1": "float",
                "x2": "float", "y2": "float",
                "style": "straight | orthogonal | curved",
                "stroke": "string", "stroke_width": "int",
                "arrow": "bool (default true)",
                "arrow_size": "int (default 10)"
            }
        },
        "cartoon_elements": {
            "emanata": {
                "cx": "float", "cy": "float",
                "style": "sweat | anger | confusion | surprise | love | sleep",
                "size": "int (default 20)",
                "fill": "string - optional override",
                "stroke": "string",
                "count": "int (default 3)"
            },
            "cartoon_strip": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "panels": "int - number of panels (default 3)",
                "gutter": "int (default 15)",
                "border": "int (default 3)",
                "border_color": "string",
                "fill": "string - panel background"
            }
        },
        "magazine_elements": {
            "headline": {
                "x": "float", "y": "float",
                "text": "string",
                "font_size": "int (default 72)",
                "fill": "string", "stroke": "string",
                "stroke_width": "int",
                "style": "bold | italic | outline | shadow",
                "letter_spacing": "int",
                "max_width": "float - word wrap width"
            },
            "cover_line": {
                "x": "float", "y": "float",
                "main_text": "string - primary teaser",
                "sub_text": "string - secondary text",
                "main_size": "int (default 24)",
                "sub_size": "int (default 14)",
                "main_fill": "string", "sub_fill": "string",
                "accent": "string - highlight color"
            },
            "barcode": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "code": "string - number to encode",
                "fill": "string - bar color",
                "bg": "string - background"
            },
            "badge": {
                "cx": "float", "cy": "float",
                "radius": "int (default 40)",
                "text": "string",
                "fill": "string (default #FF0000)",
                "stroke": "string",
                "text_fill": "string",
                "style": "circle | star | ribbon",
                "font_size": "int"
            }
        },
        "charts": {
            "pie_chart": {
                "cx": "float", "cy": "float",
                "radius": "int",
                "data": "array of {value, label, color}",
                "stroke": "string - slice borders",
                "show_labels": "bool (default true)"
            },
            "bar_chart": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "data": "array of {value, label, color}",
                "orientation": "vertical | horizontal",
                "bar_gap": "int (default 10)",
                "show_values": "bool (default true)"
            },
            "line_chart": {
                "x": "float", "y": "float",
                "width": "float", "height": "float",
                "data": "array of values or {value, label}",
                "stroke": "string - line color",
                "line_width": "int (default 2)",
                "show_points": "bool (default true)",
                "fill_under": "bool - area fill"
            }
        },
        "utility_elements": {
            "divider": {
                "x": "float", "y": "float",
                "width": "float",
                "style": "line | dots | dashes | ornate",
                "stroke": "string",
                "stroke_width": "int"
            },
            "watermark": {
                "text": "string",
                "font_size": "int (default 48)",
                "fill": "string",
                "opacity": "float 0-1 (default 0.15)",
                "angle": "float - rotation (default -30)",
                "repeat": "bool - tile across image"
            },
            "qr_placeholder": {
                "x": "float", "y": "float",
                "size": "int (default 100)",
                "fill": "string - code color",
                "bg": "string - background"
            },
            "social_template": {
                "x": "float", "y": "float",
                "platform": "instagram | twitter | facebook",
                "style": "quote | announcement | stat",
                "bg_color": "string",
                "text": "string - main content",
                "author": "string - attribution"
            }
        }
    }
