#!/usr/bin/env python3
"""
Demo 26: Notebook Effects
Highlighter, eraser smudges, coffee stains, graph paper
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

WIDTH = 800
HEIGHT = 600

def main():
    elements = []
    
    # Graph paper background
    elements.append({
        "type": "paper",
        "x": 0, "y": 0,
        "width": WIDTH, "height": HEIGHT,
        "color": "#f8f8f5",
        "grain": 0.2,
        "style": "graph",
        "grid_size": 25
    })
    
    # Title
    elements.append({
        "type": "sketch_text",
        "text": "Study Notes - Chapter 7",
        "x": 50,
        "y": 30,
        "font_size": 28,
        "fill": "#1a1a1a",
        "wobble": 0.3
    })
    
    # Underline with highlighter
    elements.append({
        "type": "highlighter",
        "x1": 45, "y1": 65,
        "x2": 380, "y2": 67,
        "width": 18,
        "color": "#ffff00",
        "opacity": 0.5
    })
    
    # Some notes
    notes = [
        "Key concepts:",
        "1. Sketch mode adds wobble",
        "2. Crosshatch for shading",
        "3. Paper textures rock!",
        "",
        "Remember: IMPORTANT TEST FRIDAY"
    ]
    
    for i, note in enumerate(notes):
        elements.append({
            "type": "sketch_text",
            "text": note,
            "x": 60,
            "y": 100 + i * 35,
            "font_size": 18,
            "fill": "#333333",
            "wobble": 0.25
        })
    
    # Highlight the important part
    elements.append({
        "type": "highlighter",
        "x1": 55, "y1": 285,
        "x2": 410, "y2": 287,
        "width": 22,
        "color": "#ff69b4",  # Pink highlighter
        "opacity": 0.4
    })
    
    # A diagram box
    elements.append({
        "type": "rect",
        "x": 450, "y": 100,
        "width": 300, "height": 200,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    
    elements.append({
        "type": "sketch_text",
        "text": "Diagram:",
        "x": 470,
        "y": 115,
        "font_size": 16,
        "fill": "#333333",
        "wobble": 0.3
    })
    
    # Circle in diagram
    elements.append({
        "type": "circle",
        "cx": 550, "cy": 200,
        "r": 40,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    
    # Arrow
    elements.append({
        "type": "line",
        "x1": 595, "y1": 200,
        "x2": 680, "y2": 200,
        "stroke": "#333333",
        "stroke_width": 2,
        "sketch": True
    })
    elements.append({
        "type": "polygon",
        "points": [[680, 190], [700, 200], [680, 210]],
        "fill": "#333333",
        "sketch": True
    })
    
    # Square
    elements.append({
        "type": "rect",
        "x": 700, "y": 175,
        "width": 50, "height": 50,
        "stroke": "#333333",
        "stroke_width": 2,
        "fill": "#e8e8e8",
        "sketch": True
    })
    
    # Highlighter on diagram
    elements.append({
        "type": "highlighter",
        "x1": 540, "y1": 260,
        "x2": 670, "y2": 262,
        "width": 15,
        "color": "#00ff00",  # Green
        "opacity": 0.35
    })
    
    elements.append({
        "type": "sketch_text",
        "text": "flow direction",
        "x": 545,
        "y": 265,
        "font_size": 12,
        "fill": "#333333",
        "wobble": 0.3
    })
    
    # Eraser smudge where something was erased
    elements.append({
        "type": "eraser",
        "x": 200,
        "y": 380,
        "width": 80,
        "height": 25,
        "intensity": 0.6,
        "texture": 0.5
    })
    
    elements.append({
        "type": "sketch_text",
        "text": "(erased mistake here)",
        "x": 155,
        "y": 410,
        "font_size": 11,
        "fill": "#999999",
        "wobble": 0.4
    })
    
    # Coffee stain in corner - oops!
    elements.append({
        "type": "coffee_stain",
        "cx": 700,
        "cy": 480,
        "radius": 50,
        "intensity": 0.35,
        "ring_only": False,
        "drip": True,
        "drip_angle": 200
    })
    
    # Another smaller stain
    elements.append({
        "type": "coffee_stain",
        "cx": 100,
        "cy": 520,
        "radius": 30,
        "intensity": 0.25,
        "ring_only": True
    })
    
    # Page number
    elements.append({
        "type": "sketch_text",
        "text": "pg. 42",
        "x": 720,
        "y": 560,
        "font_size": 14,
        "fill": "#666666",
        "wobble": 0.3
    })
    
    # A doodle in the margin
    elements.append({
        "type": "circle",
        "cx": 30, "cy": 450,
        "r": 15,
        "stroke": "#666666",
        "stroke_width": 1,
        "sketch": True,
        "wobble": 0.5
    })
    # Smiley face
    elements.append({
        "type": "circle",
        "cx": 25, "cy": 447,
        "r": 2,
        "fill": "#666666"
    })
    elements.append({
        "type": "circle",
        "cx": 35, "cy": 447,
        "r": 2,
        "fill": "#666666"
    })
    elements.append({
        "type": "arc",
        "cx": 30, "cy": 452,
        "rx": 8, "ry": 5,
        "start": 0, "end": 180,
        "stroke": "#666666",
        "stroke_width": 1
    })
    
    # Render
    print(f"Rendering {len(elements)} elements...")
    canvas = CanvasConfig(width=WIDTH, height=HEIGHT)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    
    output = Path(__file__).parent / "output" / "26_notebook_effects.png"
    img.save(output)
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
