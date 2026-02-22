#!/usr/bin/env python3
"""
Demo 03: Text Effects
Shows various text styling options: shadows, outlines, gradients, effects.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def main():
    drawing = {
        'canvas': {'width': 900, 'height': 700, 'background': '#16213e'},
        'elements': [
            # Title
            {'type': 'effect_text', 'x': 450, 'y': 50, 'text': 'Text Effects Gallery',
             'font_size': 42, 'fill': '#ffffff', 'effect': 'shadow', 'align': 'center',
             'shadow_color': '#000000', 'shadow_offset': 4},
            
            # Basic text
            {'type': 'text', 'x': 50, 'y': 130, 'text': 'Basic Text', 
             'font_size': 32, 'fill': '#e94560'},
            
            # Shadow text
            {'type': 'effect_text', 'x': 50, 'y': 190, 'text': 'Shadow Effect',
             'font_size': 32, 'fill': '#ffffff', 'effect': 'shadow',
             'shadow_color': '#e94560', 'shadow_offset': 3},
            
            # Outline text
            {'type': 'effect_text', 'x': 50, 'y': 250, 'text': 'Outline Effect',
             'font_size': 32, 'fill': '#16213e', 'effect': 'outline',
             'outline_color': '#00ff88', 'outline_width': 2},
            
            # Glow text
            {'type': 'effect_text', 'x': 50, 'y': 310, 'text': 'Glow Effect',
             'font_size': 32, 'fill': '#ffffff', 'effect': 'glow',
             'glow_color': '#00d4ff', 'glow_radius': 8},
            
            # Gradient text
            {'type': 'text', 'x': 50, 'y': 370, 'text': 'Gradient Fill Text',
             'font_size': 32, 'fill': '#ffffff',
             'gradient': {'colors': ['#ff6b6b', '#feca57', '#48dbfb'], 'angle': 0}},
            
            # 3D text
            {'type': 'effect_text', 'x': 50, 'y': 430, 'text': '3D Depth Effect',
             'font_size': 32, 'fill': '#feca57', 'effect': '3d',
             'depth': 5, 'depth_color': '#c9890a'},
            
            # Comic text
            {'type': 'comic_text', 'x': 450, 'y': 130, 'text': 'COMIC STYLE!',
             'font_size': 36, 'fill': '#ffff00', 'stroke': '#000000', 'stroke_width': 3},
            
            # Comic text with rotation
            {'type': 'comic_text', 'x': 700, 'y': 200, 'text': 'POW!',
             'font_size': 48, 'fill': '#ff0000', 'stroke': '#ffffff', 'stroke_width': 4,
             'rotation': -15},
            
            # Different alignments
            {'type': 'rect', 'x': 450, 'y': 280, 'width': 400, 'height': 2, 'fill': '#333'},
            {'type': 'text', 'x': 450, 'y': 300, 'text': 'Left aligned', 
             'font_size': 20, 'fill': '#888', 'align': 'left'},
            {'type': 'text', 'x': 650, 'y': 330, 'text': 'Center aligned', 
             'font_size': 20, 'fill': '#888', 'align': 'center'},
            {'type': 'text', 'x': 850, 'y': 360, 'text': 'Right aligned', 
             'font_size': 20, 'fill': '#888', 'align': 'right'},
            
            # Wrapped text
            {'type': 'rect', 'x': 450, 'y': 400, 'width': 400, 'height': 100, 
             'fill': '#1f3460', 'stroke': '#334477', 'stroke_width': 2},
            {'type': 'text', 'x': 460, 'y': 415, 
             'text': 'This is an example of wrapped text that automatically breaks into multiple lines when it exceeds the specified maximum width.',
             'font_size': 16, 'fill': '#aabbcc', 'max_width': 380, 'line_height': 1.4},
            
            # Letter spacing
            {'type': 'text', 'x': 450, 'y': 530, 'text': 'LETTER SPACING',
             'font_size': 24, 'fill': '#e94560', 'letter_spacing': 8},
            
            {'type': 'text', 'x': 450, 'y': 570, 'text': 'Tight spacing',
             'font_size': 24, 'fill': '#48dbfb', 'letter_spacing': -1},
            
            # Multiple effects combined
            {'type': 'effect_text', 'x': 450, 'y': 640, 'text': 'CANVAS API',
             'font_size': 48, 'fill': '#ffffff', 'effect': 'outline', 'align': 'center',
             'outline_color': '#e94560', 'outline_width': 3},
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    
    img.save('output/03_text_effects.png')
    print('✅ Saved output/03_text_effects.png')

if __name__ == '__main__':
    import os
    os.makedirs('output', exist_ok=True)
    main()
