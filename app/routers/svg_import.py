"""
SVG Import Module for Canvas API

Imports SVG files and renders them onto the canvas.
Supports:
- Basic shapes (rect, circle, ellipse, line, polygon, polyline, path)
- Transforms (translate, scale, rotate)
- Fill and stroke colors
- Scaling and positioning
"""

from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET
import re
import math
from typing import List, Tuple, Optional, Dict, Any


def parse_color(color_str: str) -> Optional[Tuple[int, int, int, int]]:
    """Parse SVG color to RGBA tuple"""
    if not color_str or color_str == 'none':
        return None
    
    # Named colors
    named_colors = {
        'black': (0, 0, 0, 255),
        'white': (255, 255, 255, 255),
        'red': (255, 0, 0, 255),
        'green': (0, 128, 0, 255),
        'blue': (0, 0, 255, 255),
        'yellow': (255, 255, 0, 255),
        'cyan': (0, 255, 255, 255),
        'magenta': (255, 0, 255, 255),
        'orange': (255, 165, 0, 255),
        'pink': (255, 192, 203, 255),
        'purple': (128, 0, 128, 255),
        'gray': (128, 128, 128, 255),
        'grey': (128, 128, 128, 255),
    }
    
    color_str = color_str.strip().lower()
    
    if color_str in named_colors:
        return named_colors[color_str]
    
    # Hex color
    if color_str.startswith('#'):
        color_str = color_str[1:]
        if len(color_str) == 3:
            color_str = ''.join(c*2 for c in color_str)
        if len(color_str) == 6:
            r = int(color_str[0:2], 16)
            g = int(color_str[2:4], 16)
            b = int(color_str[4:6], 16)
            return (r, g, b, 255)
        elif len(color_str) == 8:
            r = int(color_str[0:2], 16)
            g = int(color_str[2:4], 16)
            b = int(color_str[4:6], 16)
            a = int(color_str[6:8], 16)
            return (r, g, b, a)
    
    # RGB/RGBA
    rgb_match = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)', color_str)
    if rgb_match:
        r, g, b = int(rgb_match.group(1)), int(rgb_match.group(2)), int(rgb_match.group(3))
        a = int(float(rgb_match.group(4) or 1) * 255)
        return (r, g, b, a)
    
    return (0, 0, 0, 255)


def parse_transform(transform_str: str) -> List[Tuple[str, List[float]]]:
    """Parse SVG transform attribute into list of operations"""
    transforms = []
    if not transform_str:
        return transforms
    
    # Match transform functions
    pattern = r'(\w+)\s*\(([^)]+)\)'
    for match in re.finditer(pattern, transform_str):
        func = match.group(1)
        args = [float(x) for x in re.findall(r'[-+]?[\d.]+', match.group(2))]
        transforms.append((func, args))
    
    return transforms


def apply_transform(x: float, y: float, transforms: List[Tuple[str, List[float]]]) -> Tuple[float, float]:
    """Apply transforms to a point"""
    for func, args in transforms:
        if func == 'translate':
            tx = args[0] if len(args) > 0 else 0
            ty = args[1] if len(args) > 1 else 0
            x += tx
            y += ty
        elif func == 'scale':
            sx = args[0] if len(args) > 0 else 1
            sy = args[1] if len(args) > 1 else sx
            x *= sx
            y *= sy
        elif func == 'rotate':
            angle = math.radians(args[0])
            cx = args[1] if len(args) > 1 else 0
            cy = args[2] if len(args) > 2 else 0
            # Translate to origin, rotate, translate back
            x -= cx
            y -= cy
            new_x = x * math.cos(angle) - y * math.sin(angle)
            new_y = x * math.sin(angle) + y * math.cos(angle)
            x = new_x + cx
            y = new_y + cy
    
    return x, y


def parse_path_d(d: str) -> List[Tuple[float, float]]:
    """Parse SVG path 'd' attribute to list of points (simplified)"""
    points = []
    current_x, current_y = 0, 0
    start_x, start_y = 0, 0
    
    # Tokenize
    tokens = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?[\d.]+', d)
    
    i = 0
    command = None
    
    while i < len(tokens):
        token = tokens[i]
        
        if token.isalpha():
            command = token
            i += 1
            continue
        
        if command in ('M', 'm'):
            x, y = float(tokens[i]), float(tokens[i+1])
            if command == 'm':
                x += current_x
                y += current_y
            current_x, current_y = x, y
            start_x, start_y = x, y
            points.append((x, y))
            i += 2
            command = 'L' if command == 'M' else 'l'
            
        elif command in ('L', 'l'):
            x, y = float(tokens[i]), float(tokens[i+1])
            if command == 'l':
                x += current_x
                y += current_y
            current_x, current_y = x, y
            points.append((x, y))
            i += 2
            
        elif command in ('H', 'h'):
            x = float(tokens[i])
            if command == 'h':
                x += current_x
            current_x = x
            points.append((current_x, current_y))
            i += 1
            
        elif command in ('V', 'v'):
            y = float(tokens[i])
            if command == 'v':
                y += current_y
            current_y = y
            points.append((current_x, current_y))
            i += 1
            
        elif command in ('Z', 'z'):
            points.append((start_x, start_y))
            current_x, current_y = start_x, start_y
            i += 1
            
        elif command in ('C', 'c'):
            # Cubic bezier - approximate with line to endpoint
            if i + 5 < len(tokens):
                x, y = float(tokens[i+4]), float(tokens[i+5])
                if command == 'c':
                    x += current_x
                    y += current_y
                current_x, current_y = x, y
                points.append((x, y))
            i += 6
            
        elif command in ('S', 's', 'Q', 'q', 'T', 't'):
            # Simplified: just move to endpoint
            if command in ('S', 's') and i + 3 < len(tokens):
                x, y = float(tokens[i+2]), float(tokens[i+3])
                if command == 's':
                    x += current_x
                    y += current_y
                current_x, current_y = x, y
                points.append((x, y))
                i += 4
            elif command in ('Q', 'q') and i + 3 < len(tokens):
                x, y = float(tokens[i+2]), float(tokens[i+3])
                if command == 'q':
                    x += current_x
                    y += current_y
                current_x, current_y = x, y
                points.append((x, y))
                i += 4
            elif command in ('T', 't') and i + 1 < len(tokens):
                x, y = float(tokens[i]), float(tokens[i+1])
                if command == 't':
                    x += current_x
                    y += current_y
                current_x, current_y = x, y
                points.append((x, y))
                i += 2
            else:
                i += 1
        else:
            i += 1
    
    return points


def parse_gradient(elem: ET.Element, defs: Dict[str, ET.Element]) -> Optional[List[Tuple]]:
    """Parse gradient reference and return color stops"""
    fill = elem.get('fill', '')
    if fill.startswith('url(#'):
        grad_id = fill[5:-1]
        if grad_id in defs:
            grad_elem = defs[grad_id]
            stops = []
            for stop in grad_elem.findall('.//{http://www.w3.org/2000/svg}stop'):
                offset = float(stop.get('offset', '0').rstrip('%')) / 100
                color = stop.get('stop-color', '#000000')
                stops.append((offset, parse_color(color)))
            return stops
    return None


def get_element_style(elem: ET.Element, defs: Dict[str, ET.Element] = None) -> Dict[str, Any]:
    """Extract style properties from SVG element"""
    style = {}
    
    # Direct attributes
    style['fill'] = elem.get('fill')
    style['stroke'] = elem.get('stroke')
    style['stroke-width'] = elem.get('stroke-width', '1')
    style['opacity'] = elem.get('opacity', '1')
    style['fill-opacity'] = elem.get('fill-opacity', '1')
    style['stroke-opacity'] = elem.get('stroke-opacity', '1')
    
    # Parse style attribute
    style_attr = elem.get('style', '')
    for item in style_attr.split(';'):
        if ':' in item:
            key, value = item.split(':', 1)
            style[key.strip()] = value.strip()
    
    # Check for gradient
    if defs and style.get('fill', '').startswith('url(#'):
        style['gradient'] = parse_gradient(elem, defs)
    
    return style


def collect_defs(root: ET.Element) -> Dict[str, ET.Element]:
    """Collect all elements in <defs> for reference"""
    defs = {}
    for defs_elem in root.findall('.//{http://www.w3.org/2000/svg}defs'):
        for child in defs_elem:
            elem_id = child.get('id')
            if elem_id:
                defs[elem_id] = child
    return defs


def draw_svg_element(img: Image.Image, draw: ImageDraw.Draw, elem: ET.Element,
                     parent_transforms: List = None, scale: float = 1.0,
                     offset_x: float = 0, offset_y: float = 0,
                     defs: Dict[str, ET.Element] = None):
    """Draw a single SVG element"""
    if parent_transforms is None:
        parent_transforms = []
    if defs is None:
        defs = {}
    
    # Get this element's transform
    transform_str = elem.get('transform', '')
    transforms = parent_transforms + parse_transform(transform_str)
    
    tag = elem.tag.split('}')[-1]  # Remove namespace
    style = get_element_style(elem, defs)
    
    fill_color = parse_color(style.get('fill'))
    stroke_color = parse_color(style.get('stroke'))
    stroke_width = float(style.get('stroke-width', 1)) * scale
    
    def transform_point(x, y):
        x, y = apply_transform(x, y, transforms)
        return (x * scale + offset_x, y * scale + offset_y)
    
    if tag == 'rect':
        x = float(elem.get('x', 0))
        y = float(elem.get('y', 0))
        w = float(elem.get('width', 0))
        h = float(elem.get('height', 0))
        
        p1 = transform_point(x, y)
        p2 = transform_point(x + w, y + h)
        
        if fill_color:
            draw.rectangle([p1, p2], fill=fill_color[:3])
        if stroke_color:
            draw.rectangle([p1, p2], outline=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'circle':
        cx = float(elem.get('cx', 0))
        cy = float(elem.get('cy', 0))
        r = float(elem.get('r', 0)) * scale
        
        center = transform_point(cx, cy)
        bbox = [center[0] - r, center[1] - r, center[0] + r, center[1] + r]
        
        if fill_color:
            draw.ellipse(bbox, fill=fill_color[:3])
        if stroke_color:
            draw.ellipse(bbox, outline=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'ellipse':
        cx = float(elem.get('cx', 0))
        cy = float(elem.get('cy', 0))
        rx = float(elem.get('rx', 0)) * scale
        ry = float(elem.get('ry', 0)) * scale
        
        center = transform_point(cx, cy)
        bbox = [center[0] - rx, center[1] - ry, center[0] + rx, center[1] + ry]
        
        if fill_color:
            draw.ellipse(bbox, fill=fill_color[:3])
        if stroke_color:
            draw.ellipse(bbox, outline=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'line':
        x1, y1 = float(elem.get('x1', 0)), float(elem.get('y1', 0))
        x2, y2 = float(elem.get('x2', 0)), float(elem.get('y2', 0))
        
        p1 = transform_point(x1, y1)
        p2 = transform_point(x2, y2)
        
        if stroke_color:
            draw.line([p1, p2], fill=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'polygon':
        points_str = elem.get('points', '')
        coords = [float(x) for x in re.findall(r'[-+]?[\d.]+', points_str)]
        points = [(coords[i], coords[i+1]) for i in range(0, len(coords)-1, 2)]
        points = [transform_point(x, y) for x, y in points]
        
        if len(points) >= 3:
            if fill_color:
                draw.polygon(points, fill=fill_color[:3])
            if stroke_color:
                draw.polygon(points, outline=stroke_color[:3])
    
    elif tag == 'polyline':
        points_str = elem.get('points', '')
        coords = [float(x) for x in re.findall(r'[-+]?[\d.]+', points_str)]
        points = [(coords[i], coords[i+1]) for i in range(0, len(coords)-1, 2)]
        points = [transform_point(x, y) for x, y in points]
        
        if len(points) >= 2 and stroke_color:
            draw.line(points, fill=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'path':
        d = elem.get('d', '')
        points = parse_path_d(d)
        points = [transform_point(x, y) for x, y in points]
        
        if len(points) >= 3:
            if fill_color:
                draw.polygon(points, fill=fill_color[:3])
            if stroke_color:
                # Draw as lines
                for i in range(len(points) - 1):
                    draw.line([points[i], points[i+1]], fill=stroke_color[:3], width=int(stroke_width))
    
    elif tag == 'text':
        # Text element
        x = float(elem.get('x', 0))
        y = float(elem.get('y', 0))
        text_content = elem.text or ''
        
        # Also get text from tspan children
        for tspan in elem:
            if tspan.tag.endswith('tspan'):
                text_content += tspan.text or ''
        
        pos = transform_point(x, y)
        font_size = int(float(style.get('font-size', '16').rstrip('px')) * scale)
        
        try:
            from PIL import ImageFont
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            font = None
        
        if fill_color:
            draw.text(pos, text_content, fill=fill_color[:3], font=font)
    
    elif tag == 'g':
        # Group - recurse into children
        for child in elem:
            draw_svg_element(img, draw, child, transforms, scale, offset_x, offset_y, defs)
    
    # Process children for other container elements
    if tag in ('svg', 'defs', 'symbol'):
        for child in elem:
            draw_svg_element(img, draw, child, transforms, scale, offset_x, offset_y, defs)


def render_svg(svg_path: str, width: int = None, height: int = None,
               scale: float = 1.0, offset_x: float = 0, offset_y: float = 0,
               background: str = None) -> Image.Image:
    """
    Render an SVG file to a PIL Image
    
    Parameters:
    - svg_path: Path to SVG file
    - width, height: Output dimensions (uses SVG dimensions if not specified)
    - scale: Scale factor
    - offset_x, offset_y: Position offset
    - background: Background color (transparent if None)
    """
    tree = ET.parse(svg_path)
    root = tree.getroot()
    
    # Get SVG dimensions
    svg_width = root.get('width', '100')
    svg_height = root.get('height', '100')
    
    # Remove units
    svg_width = float(re.sub(r'[^\d.]', '', svg_width) or 100)
    svg_height = float(re.sub(r'[^\d.]', '', svg_height) or 100)
    
    # Check viewBox
    viewbox = root.get('viewBox')
    if viewbox:
        parts = [float(x) for x in viewbox.split()]
        if len(parts) == 4:
            svg_width = parts[2]
            svg_height = parts[3]
    
    # Calculate output size
    if width is None:
        width = int(svg_width * scale)
    if height is None:
        height = int(svg_height * scale)
    
    # Auto-calculate scale if dimensions provided
    if width and height:
        scale_x = width / svg_width
        scale_y = height / svg_height
        scale = min(scale_x, scale_y)  # Fit within bounds
    
    # Create image
    if background:
        bg_color = parse_color(background)
        img = Image.new('RGBA', (width, height), bg_color)
    else:
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    
    draw = ImageDraw.Draw(img)
    
    # Collect defs for gradients, patterns, etc.
    defs = collect_defs(root)
    
    # Draw all elements
    for child in root:
        draw_svg_element(img, draw, child, [], scale, offset_x, offset_y, defs)
    
    return img


def draw_svg(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Canvas API element handler for SVG import
    
    Parameters:
    - src: Path to SVG file (or URL)
    - x, y: Position on canvas
    - width, height: Size (optional, uses SVG size if not specified)
    - scale: Scale factor
    - opacity: Opacity (0-1)
    """
    import urllib.request
    import tempfile
    import os
    
    src = elem.get('src', elem.get('path', ''))
    x = elem.get('x', 0)
    y = elem.get('y', 0)
    width = elem.get('width')
    height = elem.get('height')
    scale = elem.get('scale', 1.0)
    opacity = elem.get('opacity', 1.0)
    
    # Handle URLs
    if src.startswith('http://') or src.startswith('https://'):
        # Download to temp file
        with tempfile.NamedTemporaryFile(suffix='.svg', delete=False) as f:
            temp_path = f.name
        try:
            urllib.request.urlretrieve(src, temp_path)
            svg_img = render_svg(temp_path, width, height, scale)
        finally:
            os.unlink(temp_path)
    else:
        # Local file
        svg_img = render_svg(src, width, height, scale)
    
    # Apply opacity
    if opacity < 1.0:
        alpha = svg_img.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        svg_img.putalpha(alpha)
    
    # Paste onto main image
    img.paste(svg_img, (int(x), int(y)), svg_img)
