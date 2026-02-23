#!/usr/bin/env python3
"""
Demo 25: Complete Hand-Drawn Style
Combines all sketch features: paper texture, sketch shapes, crosshatch, wobbly text
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

WIDTH = 800
HEIGHT = 600

def main():
    elements = []
    
    # Paper texture background
    elements.append({
        "type": "paper",
        "x": 0, "y": 0,
        "width": WIDTH, "height": HEIGHT,
        "color": "#f8f6f0",
        "grain": 0.4,
        "style": "rough"
    })
    
    # Hand-drawn title
    elements.append({
        "type": "sketch_text",
        "text": "My Sketch Notes",
        "x": WIDTH // 2 - 150,
        "y": 30,
        "font_size": 36,
        "fill": "#2a2a2a",
        "wobble": 0.4
    })
    
    # Underline
    elements.append({
        "type": "line",
        "x1": 150, "y1": 75,
        "x2": 650, "y2": 78,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "wobble": 0.5,
        "strokes": 2
    })
    
    # === House drawing ===
    # House body
    elements.append({
        "type": "rect",
        "x": 80, "y": 200,
        "width": 180, "height": 150,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#faf8f2",
        "sketch": True,
        "wobble": 0.35
    })
    
    # Roof
    elements.append({
        "type": "polygon",
        "points": [[70, 200], [170, 120], [270, 200]],
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e0d8",
        "sketch": True,
        "wobble": 0.35
    })
    
    # Door
    elements.append({
        "type": "rect",
        "x": 140, "y": 280,
        "width": 50, "height": 70,
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#d4c8b8",
        "sketch": True
    })
    
    # Windows
    for wx in [100, 200]:
        elements.append({
            "type": "rect",
            "x": wx, "y": 230,
            "width": 35, "height": 35,
            "stroke": "#333333",
            "stroke_width": 2,
            "fill": "#c8d8e8",
            "sketch": True
        })
        # Window cross
        elements.append({
            "type": "line",
            "x1": wx, "y1": 247,
            "x2": wx + 35, "y2": 247,
            "stroke": "#333333",
            "stroke_width": 1,
            "sketch": True
        })
        elements.append({
            "type": "line",
            "x1": wx + 17, "y1": 230,
            "x2": wx + 17, "y2": 265,
            "stroke": "#333333",
            "stroke_width": 1,
            "sketch": True
        })
    
    # Smoke from chimney
    elements.append({
        "type": "line",
        "x1": 220, "y1": 140,
        "x2": 230, "y2": 100,
        "stroke": "#888888",
        "stroke_width": 2,
        "sketch": True,
        "wobble": 0.8
    })
    elements.append({
        "type": "line",
        "x1": 230, "y1": 100,
        "x2": 220, "y2": 60,
        "stroke": "#aaaaaa",
        "stroke_width": 2,
        "sketch": True,
        "wobble": 0.9
    })
    
    # Sun
    elements.append({
        "type": "circle",
        "cx": 700, "cy": 100,
        "r": 40,
        "stroke": "#d4a020",
        "stroke_width": 3,
        "fill": "#fff8d0",
        "sketch": True,
        "wobble": 0.3
    })
    # Sun rays
    import math
    for i in range(8):
        angle = i * math.pi / 4
        x1 = 700 + 50 * math.cos(angle)
        y1 = 100 + 50 * math.sin(angle)
        x2 = 700 + 70 * math.cos(angle)
        y2 = 100 + 70 * math.sin(angle)
        elements.append({
            "type": "line",
            "x1": x1, "y1": y1,
            "x2": x2, "y2": y2,
            "stroke": "#d4a020",
            "stroke_width": 2,
            "sketch": True
        })
    
    # === Notes section ===
    # Note box
    elements.append({
        "type": "rect",
        "x": 350, "y": 150,
        "width": 200, "height": 180,
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#fffef8",
        "sketch": True
    })
    
    # Note text
    notes = ["Ideas:", "- sketch mode", "- crosshatch", "- paper texture", "- wobbly text"]
    for i, note in enumerate(notes):
        elements.append({
            "type": "sketch_text",
            "text": note,
            "x": 365,
            "y": 165 + i * 32,
            "font_size": 18,
            "fill": "#333333",
            "wobble": 0.3
        })
    
    # === Diagram with shading ===
    # Shaded circle
    elements.append({
        "type": "circle",
        "cx": 650, "cy": 280,
        "r": 50,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "crosshatch",
        "x": 600, "y": 230,
        "width": 100, "height": 100,
        "spacing": 8,
        "angle": 45,
        "stroke": "#555555",
        "stroke_width": 1
    })
    
    # Arrow pointing to it
    elements.append({
        "type": "line",
        "x1": 570, "y1": 200,
        "x2": 610, "y2": 250,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "strokes": 2
    })
    elements.append({
        "type": "sketch_text",
        "text": "shaded!",
        "x": 530,
        "y": 180,
        "font_size": 16,
        "fill": "#666666",
        "wobble": 0.5
    })
    
    # Ground line
    elements.append({
        "type": "line",
        "x1": 30, "y1": 380,
        "x2": 770, "y2": 385,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "strokes": 2
    })
    
    # Trees
    for tx in [400, 500, 600]:
        # Trunk
        elements.append({
            "type": "rect",
            "x": tx - 8, "y": 340,
            "width": 16, "height": 40,
            "stroke": "#5a4030",
            "stroke_width": 2,
            "fill": "#8b6c50",
            "sketch": True
        })
        # Foliage
        elements.append({
            "type": "circle",
            "cx": tx, "cy": 310,
            "r": 35,
            "stroke": "#2a6020",
            "stroke_width": 2,
            "fill": "#4a9040",
            "sketch": True,
            "wobble": 0.4
        })
    
    # Footer text
    elements.append({
        "type": "sketch_text",
        "text": "~ drawn by hand (sort of) ~",
        "x": WIDTH // 2 - 140,
        "y": 420,
        "font_size": 20,
        "fill": "#888888",
        "wobble": 0.4
    })
    
    # Signature scribble
    elements.append({
        "type": "line",
        "x1": 650, "y1": 430,
        "x2": 750, "y2": 425,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "wobble": 0.7,
        "strokes": 3
    })
    
    # Render
    print(f"Rendering {len(elements)} elements...")
    canvas = CanvasConfig(width=WIDTH, height=HEIGHT)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    
    output = Path(__file__).parent / "output" / "25_hand_drawn.png"
    img.save(output)
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
