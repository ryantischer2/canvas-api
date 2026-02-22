#!/usr/bin/env python3
"""
Demo 09: YouTube Thumbnail
Professional thumbnail template - actually usable for videos.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def create_thumbnail(title, subtitle="", style="tech"):
    """Create a professional YouTube thumbnail"""
    
    # Style presets
    styles = {
        "tech": {
            "gradient": ["#0f0c29", "#302b63", "#24243e"],
            "accent": "#00d4ff",
            "text": "#ffffff"
        },
        "gaming": {
            "gradient": ["#1a1a2e", "#16213e", "#0f3460"],
            "accent": "#e94560",
            "text": "#ffffff"
        },
        "business": {
            "gradient": ["#141e30", "#243b55"],
            "accent": "#f39c12",
            "text": "#ffffff"
        },
        "creative": {
            "gradient": ["#833ab4", "#fd1d1d", "#fcb045"],
            "accent": "#ffffff",
            "text": "#ffffff"
        }
    }
    
    s = styles.get(style, styles["tech"])
    
    elements = [
        # Background gradient
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': 1280, 'height': 720,
         'colors': s["gradient"], 'angle': 135},
        
        # Accent shapes
        {'type': 'circle', 'x': -100, 'y': 600, 'radius': 300, 'fill': s["accent"] + "20"},
        {'type': 'circle', 'x': 1200, 'y': -100, 'radius': 250, 'fill': s["accent"] + "15"},
        
        # Geometric accents
        {'type': 'polygon', 'points': [[0, 720], [0, 500], [200, 720]], 'fill': s["accent"] + "30"},
        {'type': 'polygon', 'points': [[1280, 0], [1080, 0], [1280, 200]], 'fill': s["accent"] + "25"},
        
        # Main title with shadow
        {'type': 'effect_text', 'x': 80, 'y': 280, 'text': title,
         'font_size': 82, 'fill': s["text"], 'effect': 'shadow',
         'shadow_color': '#00000080', 'shadow_offset': 6},
        
        # Accent bar
        {'type': 'rect', 'x': 80, 'y': 380, 'width': 200, 'height': 8, 
         'fill': s["accent"], 'corner_radius': 4},
        
        # Subtitle
        {'type': 'text', 'x': 80, 'y': 430, 'text': subtitle,
         'font_size': 36, 'fill': s["accent"]},
        
        # Bottom accent line
        {'type': 'rect', 'x': 0, 'y': 700, 'width': 1280, 'height': 20, 'fill': s["accent"]},
        
        # Play button hint (optional visual)
        {'type': 'circle', 'x': 1100, 'y': 600, 'radius': 50, 'fill': s["accent"]},
        {'type': 'triangle', 'x': 1085, 'y': 575, 'size': 50, 'fill': s["text"]},
    ]
    
    return {
        'canvas': {'width': 1280, 'height': 720, 'background': '#000000'},
        'elements': elements
    }


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("Creating YouTube thumbnails...\n")
    
    # Tech tutorial
    drawing = create_thumbnail("PYTHON API", "Build Your Own in 10 Minutes", "tech")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/07_thumb_tech.png')
    print("✅ output/07_thumb_tech.png")
    
    # Gaming
    drawing = create_thumbnail("EPIC WINS", "Best Moments 2024", "gaming")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/07_thumb_gaming.png')
    print("✅ output/07_thumb_gaming.png")
    
    # Business
    drawing = create_thumbnail("10X YOUR", "Productivity Secrets", "business")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/07_thumb_business.png')
    print("✅ output/07_thumb_business.png")
    
    # Creative
    drawing = create_thumbnail("CREATE ART", "With AI Tools", "creative")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/07_thumb_creative.png')
    print("✅ output/07_thumb_creative.png")


if __name__ == '__main__':
    main()
