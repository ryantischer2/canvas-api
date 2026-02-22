#!/usr/bin/env python3
"""
Demo 15: Accurate "Awesome!" Comic Style Replication

Matching the reference image with:
- Cyan/orange/red sunburst rays
- Jagged yellow explosion burst
- Pink text with dark 3D extrusion
- Halftone-filled cloud puffs
- Speed lines
- Scattered white dots
"""

import sys
import math
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from PIL import Image, ImageDraw, ImageFont, ImageFilter


def get_font(size, bold=True):
    """Get Impact or similar bold font"""
    font_paths = [
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
    ]
    for fp in font_paths:
        try:
            return ImageFont.truetype(fp, size)
        except:
            continue
    return ImageFont.load_default()


def draw_sunburst_rays(draw, cx, cy, radius, num_rays=24):
    """Draw alternating colored sunburst rays"""
    colors = ['#00bcd4', '#ff5722', '#e91e63', '#ff9800', '#00bcd4', '#f44336']
    
    for i in range(num_rays):
        angle1 = math.radians(i * (360 / num_rays) - 90)
        angle2 = math.radians((i + 1) * (360 / num_rays) - 90)
        
        # Extend rays beyond canvas
        points = [
            (cx, cy),
            (cx + radius * 1.5 * math.cos(angle1), cy + radius * 1.5 * math.sin(angle1)),
            (cx + radius * 1.5 * math.cos(angle2), cy + radius * 1.5 * math.sin(angle2))
        ]
        
        color = colors[i % len(colors)]
        draw.polygon(points, fill=color)


def draw_speed_lines(draw, cx, cy, radius, num_lines=60):
    """Draw thin black speed lines radiating outward"""
    for i in range(num_lines):
        angle = math.radians(random.uniform(0, 360))
        # Start from middle area, extend outward
        start_r = radius * 0.4 + random.uniform(0, radius * 0.3)
        end_r = radius * 0.9 + random.uniform(0, radius * 0.5)
        
        x1 = cx + start_r * math.cos(angle)
        y1 = cy + start_r * math.sin(angle)
        x2 = cx + end_r * math.cos(angle)
        y2 = cy + end_r * math.sin(angle)
        
        draw.line([(x1, y1), (x2, y2)], fill='#000000', width=1)


def draw_explosion_burst(draw, cx, cy, size):
    """Draw jagged comic explosion shape"""
    points = []
    num_points = 24
    
    for i in range(num_points):
        angle = math.radians(i * (360 / num_points) - 90)
        
        # Alternate between inner and outer radius with randomness
        if i % 2 == 0:
            r = size * (0.85 + random.uniform(-0.1, 0.15))
        else:
            r = size * (0.5 + random.uniform(-0.1, 0.1))
        
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        points.append((x, y))
    
    # Draw with black outline
    draw.polygon(points, fill='#ffeb3b', outline='#000000')
    # Thicker outline
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[(i + 1) % len(points)]
        draw.line([p1, p2], fill='#000000', width=3)


def draw_halftone_cloud(img, draw, cx, cy, width, height, angle=0):
    """Draw a cloud puff with halftone dots inside"""
    # Draw cloud shape (overlapping circles)
    cloud_color = '#fffde7'  # Cream/off-white
    
    # Main ellipse
    bbox = [cx - width//2, cy - height//2, cx + width//2, cy + height//2]
    draw.ellipse(bbox, fill=cloud_color, outline='#000000', width=2)
    
    # Add halftone dots inside
    dot_spacing = 8
    dot_radius = 2
    
    for dy in range(-height//2, height//2, dot_spacing):
        for dx in range(-width//2, width//2, dot_spacing):
            # Check if point is inside ellipse
            if (dx / (width/2))**2 + (dy / (height/2))**2 <= 0.85:
                dot_x = cx + dx + random.randint(-1, 1)
                dot_y = cy + dy + random.randint(-1, 1)
                draw.ellipse([dot_x - dot_radius, dot_y - dot_radius,
                             dot_x + dot_radius, dot_y + dot_radius],
                            fill='#000000')


def draw_awesome_text(img, draw, cx, cy, font_size=100):
    """Draw 'Awesome!' with pink fill and dark 3D extrusion"""
    text = "Awesome!"
    font = get_font(font_size)
    
    # Get text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = cx - text_width // 2
    y = cy - text_height // 2
    
    # Colors
    fill_color = '#e91e63'  # Pink
    extrude_color = '#880e4f'  # Dark magenta
    outline_color = '#000000'
    
    # 3D Extrusion (going down and left)
    depth = 8
    for i in range(depth, 0, -1):
        # Darker as we go back
        darken = 0.6 + (depth - i) / depth * 0.4
        layer_color = '#660033'  # Dark maroon
        draw.text((x - i*0.5, y + i), text, fill=layer_color, font=font)
    
    # Black outline
    outline_width = 4
    for ox in range(-outline_width, outline_width + 1):
        for oy in range(-outline_width, outline_width + 1):
            if ox != 0 or oy != 0:
                draw.text((x + ox, y + oy), text, fill=outline_color, font=font)
    
    # Main text fill
    draw.text((x, y), text, fill=fill_color, font=font)


def draw_scattered_dots(draw, width, height, num_dots=30):
    """Draw scattered white dots/circles"""
    for _ in range(num_dots):
        x = random.randint(50, width - 50)
        y = random.randint(50, height - 50)
        
        # Avoid center area where text is
        if 200 < x < 600 and 250 < y < 550:
            continue
            
        radius = random.randint(5, 20)
        draw.ellipse([x - radius, y - radius, x + radius, y + radius],
                    fill='#fffde7', outline='#000000', width=2)


def main():
    # Create canvas
    width, height = 800, 800
    img = Image.new('RGB', (width, height), '#ffffff')
    draw = ImageDraw.Draw(img)
    
    cx, cy = width // 2, height // 2
    
    # Layer 1: Sunburst rays
    print("Drawing sunburst rays...")
    draw_sunburst_rays(draw, cx, cy, 600, num_rays=32)
    
    # Layer 2: Speed lines
    print("Drawing speed lines...")
    draw_speed_lines(draw, cx, cy, 400, num_lines=80)
    
    # Layer 3: Halftone clouds (behind burst)
    print("Drawing halftone clouds...")
    cloud_positions = [
        (150, 150, 120, 80),
        (650, 120, 100, 70),
        (100, 500, 90, 60),
        (700, 450, 110, 75),
        (180, 680, 100, 65),
        (620, 680, 95, 60),
        (80, 300, 80, 55),
        (720, 280, 85, 58),
    ]
    for cx_c, cy_c, w, h in cloud_positions:
        draw_halftone_cloud(img, draw, cx_c, cy_c, w, h)
    
    # Layer 4: Explosion burst
    print("Drawing explosion burst...")
    draw_explosion_burst(draw, cx, cy, 280)
    
    # Layer 5: Scattered dots
    print("Drawing scattered dots...")
    draw_scattered_dots(draw, width, height, 25)
    
    # Layer 6: Text
    print("Drawing text...")
    draw_awesome_text(img, draw, cx, cy - 20, font_size=110)
    
    # Save
    output_path = Path(__file__).parent / 'output' / '15_awesome_reference.png'
    output_path.parent.mkdir(exist_ok=True)
    img.save(output_path)
    print(f"✅ Saved {output_path}")


if __name__ == '__main__':
    random.seed(42)  # Reproducible randomness
    main()
