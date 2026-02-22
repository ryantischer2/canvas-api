"""
Pattern and Effect Generators for Canvas API

Reusable patterns:
- Stripes
- Checkerboard
- Polka dots
- Zigzag
- Waves
- Geometric
"""

from PIL import Image, ImageDraw
import math
import random
from typing import Tuple


def parse_color(color) -> Tuple[int, int, int, int]:
    """Parse color to RGBA tuple"""
    if isinstance(color, tuple):
        return color if len(color) == 4 else color + (255,)
    if isinstance(color, str):
        if color.startswith('#'):
            color = color[1:]
        if len(color) == 6:
            return (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16), 255)
        elif len(color) == 8:
            return (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16), int(color[6:8], 16))
    return (0, 0, 0, 255)


def draw_stripes(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw stripe pattern
    
    Parameters:
    - colors: List of colors to alternate
    - width: Stripe width
    - angle: Rotation angle (0 = horizontal, 90 = vertical)
    - spacing: Gap between stripes (0 = no gap)
    """
    width, height = img.size
    colors = [parse_color(c) for c in elem.get("colors", ["#ff0000", "#ffffff"])]
    stripe_width = elem.get("width", 20)
    angle = elem.get("angle", 0)
    spacing = elem.get("spacing", 0)
    
    # For angled stripes, we need to draw longer
    diagonal = int(math.sqrt(width**2 + height**2))
    
    # Create pattern on larger canvas
    pattern = Image.new("RGBA", (diagonal * 2, diagonal * 2), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(pattern)
    
    # Draw horizontal stripes
    y = 0
    i = 0
    while y < diagonal * 2:
        color = colors[i % len(colors)]
        pdraw.rectangle([0, y, diagonal * 2, y + stripe_width], fill=color[:3])
        y += stripe_width + spacing
        i += 1
    
    # Rotate if needed
    if angle != 0:
        pattern = pattern.rotate(angle, expand=False, center=(diagonal, diagonal))
    
    # Crop to original size and paste
    left = (diagonal * 2 - width) // 2
    top = (diagonal * 2 - height) // 2
    cropped = pattern.crop((left, top, left + width, top + height))
    img.paste(cropped, (0, 0), cropped)


def draw_checkerboard(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw checkerboard pattern
    
    Parameters:
    - colors: Two colors for the squares
    - size: Square size
    """
    width, height = img.size
    colors = [parse_color(c) for c in elem.get("colors", ["#000000", "#ffffff"])]
    size = elem.get("size", 50)
    
    for y in range(0, height, size):
        for x in range(0, width, size):
            color_idx = ((x // size) + (y // size)) % 2
            draw.rectangle([x, y, x + size, y + size], fill=colors[color_idx][:3])


def draw_polka_dots(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw polka dot pattern
    
    Parameters:
    - dot_color: Color of dots
    - bg_color: Background color
    - radius: Dot radius
    - spacing: Space between dots
    - offset: Offset every other row
    """
    width, height = img.size
    dot_color = parse_color(elem.get("dot_color", "#ffffff"))
    bg_color = parse_color(elem.get("bg_color", "#e91e63"))
    radius = elem.get("radius", 15)
    spacing = elem.get("spacing", 50)
    offset = elem.get("offset", True)
    
    # Background
    draw.rectangle([0, 0, width, height], fill=bg_color[:3])
    
    # Dots
    row = 0
    for y in range(radius, height + spacing, spacing):
        x_offset = (spacing // 2) if (offset and row % 2 == 1) else 0
        for x in range(radius + x_offset, width + spacing, spacing):
            draw.ellipse([x - radius, y - radius, x + radius, y + radius],
                        fill=dot_color[:3])
        row += 1


def draw_zigzag(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw zigzag/chevron pattern
    
    Parameters:
    - colors: Colors to alternate
    - amplitude: Height of zigzag
    - period: Width of one zigzag
    - line_width: Thickness
    """
    width, height = img.size
    colors = [parse_color(c) for c in elem.get("colors", ["#ff6b6b", "#4ecdc4"])]
    amplitude = elem.get("amplitude", 30)
    period = elem.get("period", 60)
    line_width = elem.get("line_width", 20)
    
    # Fill background with first color
    draw.rectangle([0, 0, width, height], fill=colors[0][:3])
    
    # Draw zigzag lines
    for row, y in enumerate(range(-amplitude, height + amplitude * 2, amplitude * 2 + line_width)):
        points = []
        for x in range(0, width + period, period // 2):
            if (x // (period // 2)) % 2 == 0:
                py = y
            else:
                py = y + amplitude
            points.append((x, py))
        
        if len(points) >= 2:
            color = colors[(row + 1) % len(colors)]
            draw.line(points, fill=color[:3], width=line_width)


def draw_waves(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw wave pattern
    
    Parameters:
    - colors: Wave colors
    - amplitude: Wave height
    - wavelength: Wave period
    - layers: Number of wave layers
    """
    width, height = img.size
    colors = [parse_color(c) for c in elem.get("colors", ["#3498db", "#2980b9", "#1a5276"])]
    amplitude = elem.get("amplitude", 30)
    wavelength = elem.get("wavelength", 100)
    layers = elem.get("layers", 3)
    
    # Background (first color)
    draw.rectangle([0, 0, width, height], fill=colors[0][:3])
    
    # Draw waves from back to front
    for layer in range(layers):
        color = colors[(layer + 1) % len(colors)]
        base_y = height * (layer + 1) / (layers + 1)
        phase = layer * math.pi / 3
        
        points = [(0, height)]
        for x in range(0, width + 1, 5):
            y = base_y + amplitude * math.sin(2 * math.pi * x / wavelength + phase)
            points.append((x, y))
        points.append((width, height))
        
        draw.polygon(points, fill=color[:3])


def draw_geometric(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw geometric pattern (triangles, hexagons)
    
    Parameters:
    - shape: "triangles", "hexagons", "diamonds"
    - colors: Colors to use
    - size: Shape size
    """
    width, height = img.size
    shape = elem.get("shape", "triangles")
    colors = [parse_color(c) for c in elem.get("colors", ["#1abc9c", "#16a085", "#2c3e50"])]
    size = elem.get("size", 50)
    
    if shape == "triangles":
        row = 0
        for y in range(0, height + size, int(size * 0.866)):
            offset = (size // 2) if row % 2 else 0
            for x in range(-size, width + size, size):
                # Upward triangle
                color = colors[random.randint(0, len(colors) - 1)]
                points = [
                    (x + offset, y + int(size * 0.866)),
                    (x + size // 2 + offset, y),
                    (x + size + offset, y + int(size * 0.866))
                ]
                draw.polygon(points, fill=color[:3])
            row += 1
    
    elif shape == "diamonds":
        for y in range(-size, height + size * 2, size):
            for x in range(-size, width + size, size):
                color = colors[random.randint(0, len(colors) - 1)]
                points = [
                    (x + size // 2, y),
                    (x + size, y + size // 2),
                    (x + size // 2, y + size),
                    (x, y + size // 2)
                ]
                draw.polygon(points, fill=color[:3], outline=(0, 0, 0))
    
    elif shape == "hexagons":
        h = size * math.sqrt(3) / 2
        for row, y in enumerate(range(int(-h), int(height + h * 2), int(h * 1.5))):
            offset = size * 0.75 if row % 2 else 0
            for x in range(int(-size), int(width + size * 2), int(size * 1.5)):
                cx = x + offset
                cy = y
                color = colors[random.randint(0, len(colors) - 1)]
                points = []
                for i in range(6):
                    angle = math.radians(60 * i - 30)
                    px = cx + size * 0.5 * math.cos(angle)
                    py = cy + size * 0.5 * math.sin(angle)
                    points.append((px, py))
                draw.polygon(points, fill=color[:3], outline=(50, 50, 50))


def draw_gradient_radial(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw radial gradient
    
    Parameters:
    - cx, cy: Center point
    - colors: Colors from center outward
    - radius: Max radius (defaults to canvas diagonal)
    """
    width, height = img.size
    cx = elem.get("cx", width // 2)
    cy = elem.get("cy", height // 2)
    colors = [parse_color(c) for c in elem.get("colors", ["#ffffff", "#000000"])]
    max_radius = elem.get("radius", int(math.sqrt(width**2 + height**2) / 2))
    
    # Draw from outside in for proper layering
    for r in range(max_radius, 0, -1):
        t = r / max_radius
        # Interpolate through colors
        segment = t * (len(colors) - 1)
        idx = min(int(segment), len(colors) - 2)
        frac = segment - idx
        
        c1, c2 = colors[idx], colors[idx + 1]
        color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(3))
        
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


# Register all patterns
PATTERNS = {
    'stripes': draw_stripes,
    'checkerboard': draw_checkerboard,
    'polka_dots': draw_polka_dots,
    'zigzag': draw_zigzag,
    'waves': draw_waves,
    'geometric': draw_geometric,
    'gradient_radial': draw_gradient_radial,
}


def draw_pattern(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Main pattern handler"""
    pattern_name = elem.get('pattern', elem.get('name', 'stripes'))
    
    if pattern_name in PATTERNS:
        PATTERNS[pattern_name](img, draw, elem)
