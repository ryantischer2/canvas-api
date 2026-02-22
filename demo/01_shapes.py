#!/usr/bin/env python3
"""
Demo 01: Basic Shapes
Shows all supported shape types with labels.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def main():
    drawing = {
        'canvas': {'width': 1000, 'height': 600, 'background': '#1a1a2e'},
        'elements': [
            # Title
            {'type': 'text', 'x': 500, 'y': 40, 'text': 'Canvas API - Shape Gallery', 
             'font_size': 36, 'fill': '#ffffff', 'align': 'center'},
            
            # Row 1: Basic shapes
            {'type': 'rect', 'x': 50, 'y': 100, 'width': 100, 'height': 80, 'fill': '#e74c3c'},
            {'type': 'text', 'x': 100, 'y': 200, 'text': 'rect', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'circle', 'x': 250, 'y': 140, 'radius': 45, 'fill': '#3498db'},
            {'type': 'text', 'x': 250, 'y': 200, 'text': 'circle', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'ellipse', 'x': 330, 'y': 100, 'width': 120, 'height': 70, 'fill': '#2ecc71'},
            {'type': 'text', 'x': 390, 'y': 200, 'text': 'ellipse', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'triangle', 'x': 480, 'y': 100, 'size': 100, 'fill': '#9b59b6'},
            {'type': 'text', 'x': 530, 'y': 200, 'text': 'triangle', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'square', 'x': 620, 'y': 100, 'size': 80, 'fill': '#f39c12'},
            {'type': 'text', 'x': 660, 'y': 200, 'text': 'square', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'diamond', 'x': 740, 'y': 100, 'width': 80, 'height': 90, 'fill': '#1abc9c'},
            {'type': 'text', 'x': 780, 'y': 200, 'text': 'diamond', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'pentagon', 'x': 860, 'y': 95, 'size': 90, 'fill': '#e91e63'},
            {'type': 'text', 'x': 905, 'y': 200, 'text': 'pentagon', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            # Row 2: More shapes
            {'type': 'hexagon', 'x': 50, 'y': 250, 'size': 90, 'fill': '#00bcd4'},
            {'type': 'text', 'x': 95, 'y': 360, 'text': 'hexagon', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'octagon', 'x': 180, 'y': 250, 'size': 90, 'fill': '#ff5722'},
            {'type': 'text', 'x': 225, 'y': 360, 'text': 'octagon', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'star', 'x': 310, 'y': 250, 'size': 90, 'fill': '#ffeb3b'},
            {'type': 'text', 'x': 355, 'y': 360, 'text': 'star', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'star', 'x': 440, 'y': 250, 'size': 90, 'points_count': 6, 'fill': '#cddc39'},
            {'type': 'text', 'x': 485, 'y': 360, 'text': 'star (6pt)', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'polygon', 'points': [[600, 250], [680, 280], [660, 340], [620, 340], [580, 280]], 'fill': '#795548'},
            {'type': 'text', 'x': 630, 'y': 360, 'text': 'polygon', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'line', 'x1': 720, 'y1': 260, 'x2': 820, 'y2': 340, 'stroke': '#ffffff', 'stroke_width': 4},
            {'type': 'text', 'x': 770, 'y': 360, 'text': 'line', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'arrow', 'x1': 860, 'y1': 340, 'x2': 960, 'y2': 260, 'stroke': '#4caf50', 'stroke_width': 3, 'head_size': 15},
            {'type': 'text', 'x': 910, 'y': 360, 'text': 'arrow', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            # Row 3: Comic elements
            {'type': 'speech_bubble', 'x': 50, 'y': 400, 'width': 150, 'height': 80, 'style': 'speech',
             'tail_x': 100, 'tail_y': 520, 'fill': '#ffffff', 'stroke': '#000000'},
            {'type': 'text', 'x': 125, 'y': 440, 'text': 'Hello!', 'font_size': 18, 'fill': '#000', 'align': 'center'},
            {'type': 'text', 'x': 125, 'y': 540, 'text': 'speech_bubble', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'speech_bubble', 'x': 250, 'y': 400, 'width': 140, 'height': 70, 'style': 'thought',
             'tail_x': 320, 'tail_y': 510, 'fill': '#ffffff', 'stroke': '#000000'},
            {'type': 'text', 'x': 320, 'y': 435, 'text': 'Hmm...', 'font_size': 16, 'fill': '#000', 'align': 'center'},
            {'type': 'text', 'x': 320, 'y': 540, 'text': 'thought', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'speech_bubble', 'x': 440, 'y': 400, 'width': 150, 'height': 80, 'style': 'shout',
             'tail_x': 515, 'tail_y': 520, 'fill': '#ffff00', 'stroke': '#ff0000', 'stroke_width': 3},
            {'type': 'text', 'x': 515, 'y': 440, 'text': 'WOW!', 'font_size': 22, 'fill': '#ff0000', 'align': 'center'},
            {'type': 'text', 'x': 515, 'y': 540, 'text': 'shout', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'panel', 'x': 640, 'y': 400, 'width': 140, 'height': 100, 'fill': '#2c3e50', 'border': 3, 'border_color': '#ecf0f1'},
            {'type': 'text', 'x': 710, 'y': 450, 'text': 'Scene', 'font_size': 18, 'fill': '#ecf0f1', 'align': 'center'},
            {'type': 'text', 'x': 710, 'y': 540, 'text': 'panel', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
            
            {'type': 'caption', 'x': 820, 'y': 400, 'width': 140, 'text': 'Meanwhile, in the city...', 
             'font_size': 12, 'fill': '#ffffcc', 'text_color': '#333333'},
            {'type': 'text', 'x': 890, 'y': 540, 'text': 'caption', 'font_size': 14, 'fill': '#aaa', 'align': 'center'},
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    
    img.save('output/01_shapes.png')
    print('✅ Saved output/01_shapes.png')

if __name__ == '__main__':
    import os
    os.makedirs('output', exist_ok=True)
    main()
