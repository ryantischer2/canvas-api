#!/usr/bin/env python3
"""
Demo 02: Gradients & Backgrounds
Shows various gradient types and background patterns.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def main():
    drawing = {
        'canvas': {'width': 1000, 'height': 700, 'background': '#0a0a0a'},
        'elements': [
            # Title
            {'type': 'text', 'x': 500, 'y': 40, 'text': 'Canvas API - Gradients & Backgrounds', 
             'font_size': 32, 'fill': '#ffffff', 'align': 'center'},
            
            # Row 1: Linear gradients at different angles
            {'type': 'gradient', 'x': 50, 'y': 80, 'width': 200, 'height': 120,
             'colors': ['#ff7e5f', '#feb47b'], 'angle': 0},
            {'type': 'text', 'x': 150, 'y': 220, 'text': 'Sunset (0°)', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'gradient', 'x': 280, 'y': 80, 'width': 200, 'height': 120,
             'colors': ['#2193b0', '#6dd5ed'], 'angle': 45},
            {'type': 'text', 'x': 380, 'y': 220, 'text': 'Ocean (45°)', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'gradient', 'x': 510, 'y': 80, 'width': 200, 'height': 120,
             'colors': ['#834d9b', '#d04ed6'], 'angle': 90},
            {'type': 'text', 'x': 610, 'y': 220, 'text': 'Purple (90°)', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'gradient', 'x': 740, 'y': 80, 'width': 200, 'height': 120,
             'colors': ['#134e5e', '#71b280'], 'angle': 135},
            {'type': 'text', 'x': 840, 'y': 220, 'text': 'Forest (135°)', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            # Row 2: Multi-color gradients
            {'type': 'gradient', 'x': 50, 'y': 260, 'width': 280, 'height': 120,
             'colors': ['#ff0000', '#ff7f00', '#ffff00', '#00ff00', '#0000ff', '#8b00ff'], 'angle': 0},
            {'type': 'text', 'x': 190, 'y': 400, 'text': 'Rainbow', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'gradient', 'x': 360, 'y': 260, 'width': 280, 'height': 120,
             'colors': ['#0f0c29', '#302b63', '#24243e'], 'angle': 180},
            {'type': 'text', 'x': 500, 'y': 400, 'text': 'Night Sky', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'gradient', 'x': 670, 'y': 260, 'width': 280, 'height': 120,
             'colors': ['#f12711', '#f5af19'], 'angle': 45},
            {'type': 'text', 'x': 810, 'y': 400, 'text': 'Fire', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            # Row 3: Background patterns
            {'type': 'grid_background', 'x': 50, 'y': 440, 'width': 200, 'height': 120, 
             'cell_size': 20, 'stroke': '#333333', 'fill': '#1a1a1a'},
            {'type': 'text', 'x': 150, 'y': 580, 'text': 'Grid', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'halftone', 'x': 280, 'y': 440, 'width': 200, 'height': 120,
             'pattern': 'dots', 'spacing': 12, 'dot_size': 4, 'color': '#4a90d9'},
            {'type': 'rect', 'x': 280, 'y': 440, 'width': 200, 'height': 120, 'stroke': '#333', 'stroke_width': 1},
            {'type': 'text', 'x': 380, 'y': 580, 'text': 'Halftone Dots', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'halftone', 'x': 510, 'y': 440, 'width': 200, 'height': 120,
             'pattern': 'lines', 'spacing': 8, 'dot_size': 2, 'color': '#e74c3c', 'angle': 45},
            {'type': 'rect', 'x': 510, 'y': 440, 'width': 200, 'height': 120, 'stroke': '#333', 'stroke_width': 1},
            {'type': 'text', 'x': 610, 'y': 580, 'text': 'Halftone Lines', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            {'type': 'halftone', 'x': 740, 'y': 440, 'width': 200, 'height': 120,
             'pattern': 'crosshatch', 'spacing': 10, 'dot_size': 1, 'color': '#2ecc71', 'angle': 30},
            {'type': 'rect', 'x': 740, 'y': 440, 'width': 200, 'height': 120, 'stroke': '#333', 'stroke_width': 1},
            {'type': 'text', 'x': 840, 'y': 580, 'text': 'Crosshatch', 'font_size': 14, 'fill': '#888', 'align': 'center'},
            
            # Gradient text example
            {'type': 'text', 'x': 500, 'y': 650, 'text': 'Gradient backgrounds power modern UI design', 
             'font_size': 20, 'fill': '#666', 'align': 'center'},
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    
    img.save('output/02_gradients.png')
    print('✅ Saved output/02_gradients.png')

if __name__ == '__main__':
    import os
    os.makedirs('output', exist_ok=True)
    main()
