#!/usr/bin/env python3
"""
Demo 24: Hand-Drawn Sketch Mode
Shows sketch/wobble effect on shapes + crosshatch shading
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

WIDTH = 900
HEIGHT = 700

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
    
    # === CROSSHATCH SHADING ===
    elements.append({
        "type": "text",
        "text": "Crosshatch Shading",
        "x": WIDTH // 2,
        "y": 490,
        "font_size": 18,
        "fill": "#666666",
        "align": "center"
    })
    
    # Light crosshatch
    elements.append({
        "type": "rect",
        "x": 50, "y": 520,
        "width": 100, "height": 60,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "crosshatch",
        "x": 52, "y": 522,
        "width": 96, "height": 56,
        "spacing": 12,
        "stroke": "#555555",
        "stroke_width": 1
    })
    
    # Medium density
    elements.append({
        "type": "rect",
        "x": 180, "y": 520,
        "width": 100, "height": 60,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "crosshatch",
        "x": 182, "y": 522,
        "width": 96, "height": 56,
        "spacing": 8,
        "stroke": "#555555",
        "stroke_width": 1,
        "density": 2
    })
    
    # Heavy shading
    elements.append({
        "type": "rect",
        "x": 310, "y": 520,
        "width": 100, "height": 60,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "crosshatch",
        "x": 312, "y": 522,
        "width": 96, "height": 56,
        "spacing": 6,
        "stroke": "#333333",
        "stroke_width": 1,
        "density": 3
    })
    
    # Single direction hatch
    elements.append({
        "type": "circle",
        "cx": 500, "cy": 550,
        "r": 35,
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#f0f0e8",
        "sketch": True
    })
    elements.append({
        "type": "crosshatch",
        "x": 465, "y": 515,
        "width": 70, "height": 70,
        "spacing": 6,
        "angle": 30,
        "cross": False,
        "stroke": "#666666",
        "stroke_width": 1
    })
    
    # Sketchy polygon
    elements.append({
        "type": "text",
        "text": "Sketch Polygon",
        "x": 580,
        "y": 490,
        "font_size": 16,
        "fill": "#666666",
        "align": "center"
    })
    elements.append({
        "type": "polygon",
        "points": [[580, 520], [640, 540], [620, 590], [540, 590], [520, 540]],
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#e8e0e8",
        "sketch": True,
        "wobble": 0.4
    })
    
    # === MULTI-STROKE (Gone over effect) ===
    elements.append({
        "type": "text",
        "text": "Multi-Stroke",
        "x": 780,
        "y": 490,
        "font_size": 16,
        "fill": "#666666",
        "align": "center"
    })
    
    # Single stroke
    elements.append({
        "type": "line",
        "x1": 700, "y1": 530,
        "x2": 860, "y2": 530,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "strokes": 1
    })
    elements.append({
        "type": "text",
        "text": "1x",
        "x": 870, "y": 525,
        "font_size": 12,
        "fill": "#888888"
    })
    
    # Double stroke
    elements.append({
        "type": "line",
        "x1": 700, "y1": 560,
        "x2": 860, "y2": 560,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "strokes": 2
    })
    elements.append({
        "type": "text",
        "text": "2x",
        "x": 870, "y": 555,
        "font_size": 12,
        "fill": "#888888"
    })
    
    # Triple stroke
    elements.append({
        "type": "line",
        "x1": 700, "y1": 590,
        "x2": 860, "y2": 590,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True,
        "strokes": 3
    })
    elements.append({
        "type": "text",
        "text": "3x",
        "x": 870, "y": 585,
        "font_size": 12,
        "fill": "#888888"
    })
    
    # Multi-stroke box
    elements.append({
        "type": "rect",
        "x": 700, "y": 620,
        "width": 160, "height": 60,
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#f0e8e8",
        "sketch": True,
        "wobble": 0.4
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
