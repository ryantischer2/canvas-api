#!/usr/bin/env python3
"""
Demo 24: Hand-Drawn Sketch Mode
Shows the sketch/wobble effect on lines, rectangles, and circles
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

WIDTH = 800
HEIGHT = 600

def main():
    elements = []
    
    # Background
    elements.append({
        "type": "rect",
        "x": 0, "y": 0,
        "width": WIDTH, "height": HEIGHT,
        "fill": "#f5f5f0"  # Paper-like
    })
    
    # Title
    elements.append({
        "type": "text",
        "text": "SKETCH MODE",
        "x": WIDTH // 2,
        "y": 40,
        "font_size": 32,
        "fill": "#333333",
        "align": "center"
    })
    
    # === LEFT SIDE: Normal shapes ===
    elements.append({
        "type": "text",
        "text": "Normal",
        "x": 150,
        "y": 90,
        "font_size": 20,
        "fill": "#666666",
        "align": "center"
    })
    
    # Normal line
    elements.append({
        "type": "line",
        "x1": 50, "y1": 130,
        "x2": 250, "y2": 130,
        "stroke": "#333333",
        "stroke_width": 3
    })
    
    # Normal rectangle
    elements.append({
        "type": "rect",
        "x": 50, "y": 170,
        "width": 200, "height": 120,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e8e0"
    })
    
    # Normal circle
    elements.append({
        "type": "circle",
        "cx": 150, "cy": 400,
        "r": 60,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e0e8e8"
    })
    
    # Normal ellipse
    elements.append({
        "type": "ellipse",
        "cx": 150, "cy": 530,
        "rx": 80, "ry": 40,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e0e8"
    })
    
    # === MIDDLE: Sketch mode (default wobble) ===
    elements.append({
        "type": "text",
        "text": "Sketch (0.3)",
        "x": 400,
        "y": 90,
        "font_size": 20,
        "fill": "#666666",
        "align": "center"
    })
    
    # Sketch line
    elements.append({
        "type": "line",
        "x1": 300, "y1": 130,
        "x2": 500, "y2": 130,
        "stroke": "#333333",
        "stroke_width": 3,
        "sketch": True
    })
    
    # Sketch rectangle
    elements.append({
        "type": "rect",
        "x": 300, "y": 170,
        "width": 200, "height": 120,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e8e0",
        "sketch": True
    })
    
    # Sketch circle
    elements.append({
        "type": "circle",
        "cx": 400, "cy": 400,
        "r": 60,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e0e8e8",
        "sketch": True
    })
    
    # Sketch ellipse (testing if it inherits from circle)
    elements.append({
        "type": "ellipse",
        "cx": 400, "cy": 530,
        "rx": 80, "ry": 40,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e0e8"
    })
    
    # === RIGHT: More wobbly (0.6) ===
    elements.append({
        "type": "text",
        "text": "Wobbly (0.6)",
        "x": 650,
        "y": 90,
        "font_size": 20,
        "fill": "#666666",
        "align": "center"
    })
    
    # Very wobbly line
    elements.append({
        "type": "line",
        "x1": 550, "y1": 130,
        "x2": 750, "y2": 130,
        "stroke": "#333333",
        "stroke_width": 3,
        "sketch": True,
        "wobble": 0.6
    })
    
    # Very wobbly rectangle
    elements.append({
        "type": "rect",
        "x": 550, "y": 170,
        "width": 200, "height": 120,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e8e8e0",
        "sketch": True,
        "wobble": 0.6
    })
    
    # Very wobbly circle
    elements.append({
        "type": "circle",
        "cx": 650, "cy": 400,
        "r": 60,
        "stroke": "#333333",
        "stroke_width": 3,
        "fill": "#e0e8e8",
        "sketch": True,
        "wobble": 0.6
    })
    
    # Add some hand-drawn looking details
    # Arrow pointing right
    elements.append({
        "type": "line",
        "x1": 260, "y1": 230,
        "x2": 290, "y2": 230,
        "stroke": "#666666",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "line",
        "x1": 280, "y1": 220,
        "x2": 290, "y2": 230,
        "stroke": "#666666",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "line",
        "x1": 280, "y1": 240,
        "x2": 290, "y2": 230,
        "stroke": "#666666",
        "stroke_width": 2,
        "sketch": True
    })
    
    # Render
    print(f"Rendering {len(elements)} elements...")
    canvas = CanvasConfig(width=WIDTH, height=HEIGHT)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    
    output = Path(__file__).parent / "output" / "24_sketch_mode.png"
    img.save(output)
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
