#!/usr/bin/env python3
"""
Demo 14: Enhanced Text Effects Showcase

Demonstrates the new text rendering capabilities:
- 3D extruded text
- Comic book style text
- Gradient text
- Grunge/texture overlays
- Halftone patterns
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def demo_3d_text():
    """Demo: 3D Extruded Text"""
    drawing = {
        'canvas': {'width': 800, 'height': 400, 'background': '#1a1a2e'},
        'elements': [
            # Title
            {'type': 'text', 'x': 400, 'y': 30, 'text': '3D Extruded Text', 
             'font_size': 24, 'fill': '#ffffff', 'align': 'center'},
            
            # 3D Text with depth
            {
                'type': 'text_3d',
                'text': 'AWESOME!',
                'x': 400,
                'y': 150,
                'font_size': 80,
                'font_family': 'Impact',
                'fill': '#ffcc00',           # Yellow face
                'extrude_color': '#cc6600',  # Orange/brown depth
                'depth': 12,
                'angle': 135,                # Down-right
                'outlines': [
                    {'color': '#000000', 'width': 4}
                ],
                'shadow': {
                    'color': '#000000',
                    'blur': 10,
                    'offset_x': 8,
                    'offset_y': 8
                },
                'align': 'center'
            },
            
            # Another example with glow
            {
                'type': 'text_3d',
                'text': 'EPIC',
                'x': 400,
                'y': 300,
                'font_size': 60,
                'font_family': 'Impact',
                'fill': '#ff3366',
                'extrude_color': '#660033',
                'depth': 8,
                'angle': 120,
                'outlines': [
                    {'color': '#ffffff', 'width': 5},
                    {'color': '#000000', 'width': 2}
                ],
                'glow': {
                    'color': '#ff6699',
                    'radius': 15
                },
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/14_text_3d.png')
    print('✅ Saved output/14_text_3d.png')


def demo_comic_text():
    """Demo: Comic Book Style Text"""
    drawing = {
        'canvas': {'width': 800, 'height': 600, 'background': '#2196F3'},
        'elements': [
            # Sunburst background
            *[{
                'type': 'polygon',
                'points': [
                    [400, 300],
                    [400 + 600 * __import__('math').cos(__import__('math').radians(i * 15)),
                     300 + 600 * __import__('math').sin(__import__('math').radians(i * 15))],
                    [400 + 600 * __import__('math').cos(__import__('math').radians((i + 1) * 15)),
                     300 + 600 * __import__('math').sin(__import__('math').radians((i + 1) * 15))]
                ],
                'fill': '#ff5722' if i % 2 == 0 else '#2196F3'
            } for i in range(24)],
            
            # Comic text with rotation
            {
                'type': 'text_comic',
                'text': 'POW!',
                'x': 400,
                'y': 200,
                'font_size': 120,
                'fill': '#ffeb3b',
                'outline_primary': '#000000',
                'outline_secondary': '#ffffff',
                'extrude': True,
                'extrude_color': '#ff9800',
                'depth': 8,
                'rotation': -10,
                'align': 'center'
            },
            
            # Another comic text
            {
                'type': 'text_comic',
                'text': 'WHAM!',
                'x': 400,
                'y': 420,
                'font_size': 90,
                'fill': '#e91e63',
                'outline_primary': '#000000',
                'outline_secondary': '#ffffff',
                'extrude': True,
                'extrude_color': '#880e4f',
                'depth': 6,
                'rotation': 8,
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/14_text_comic.png')
    print('✅ Saved output/14_text_comic.png')


def demo_gradient_text():
    """Demo: Gradient Text"""
    drawing = {
        'canvas': {'width': 800, 'height': 400, 'background': '#1a1a2e'},
        'elements': [
            # Horizontal gradient
            {
                'type': 'text_gradient',
                'text': 'GRADIENT',
                'x': 400,
                'y': 80,
                'font_size': 72,
                'gradient_colors': ['#ff0000', '#ffff00', '#00ff00', '#00ffff', '#0000ff', '#ff00ff'],
                'gradient_angle': 0,
                'outlines': [{'color': '#000000', 'width': 3}],
                'align': 'center'
            },
            
            # Vertical gradient with shadow
            {
                'type': 'text_gradient',
                'text': 'CHROME',
                'x': 400,
                'y': 200,
                'font_size': 80,
                'gradient_colors': ['#ffffff', '#c0c0c0', '#808080', '#c0c0c0', '#ffffff'],
                'gradient_angle': 90,
                'outlines': [
                    {'color': '#ffffff', 'width': 4},
                    {'color': '#000000', 'width': 2}
                ],
                'shadow': {
                    'color': '#000000',
                    'offset_x': 4,
                    'offset_y': 4,
                    'blur': 3
                },
                'align': 'center'
            },
            
            # Fire gradient
            {
                'type': 'text_gradient',
                'text': 'FIRE',
                'x': 400,
                'y': 320,
                'font_size': 72,
                'gradient_colors': ['#ffff00', '#ff9900', '#ff0000', '#990000'],
                'gradient_angle': 90,
                'outlines': [{'color': '#000000', 'width': 4}],
                'bevel': True,
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/14_text_gradient.png')
    print('✅ Saved output/14_text_gradient.png')


def demo_movie_poster():
    """Demo: Movie Poster Style with Grunge"""
    drawing = {
        'canvas': {'width': 600, 'height': 900, 'background': '#8b0000'},
        'elements': [
            # Grunge texture overlay
            {
                'type': 'grunge',
                'style': 'noise',
                'intensity': 0.4,
                'color': '#000000'
            },
            
            # Scratches
            {
                'type': 'grunge',
                'style': 'scratches',
                'intensity': 0.2,
                'color': '#ffffff'
            },
            
            # Movie title
            {
                'type': 'text_3d',
                'text': 'SMURF',
                'x': 300,
                'y': 500,
                'font_size': 90,
                'fill': '#ffffff',
                'extrude_color': '#333333',
                'depth': 6,
                'outlines': [{'color': '#000000', 'width': 3}],
                'align': 'center'
            },
            {
                'type': 'text_3d',
                'text': 'WARS',
                'x': 300,
                'y': 600,
                'font_size': 90,
                'fill': '#ffffff',
                'extrude_color': '#333333',
                'depth': 6,
                'outlines': [{'color': '#000000', 'width': 3}],
                'align': 'center'
            },
            
            # Tagline
            {
                'type': 'text',
                'text': 'THIS SUMMER... THE SMURFS FIGHT BACK',
                'x': 300,
                'y': 720,
                'font_size': 16,
                'fill': '#cccccc',
                'align': 'center'
            },
            
            # Credits block (simplified)
            {
                'type': 'text',
                'text': 'A DARK SMURF PRODUCTION',
                'x': 300,
                'y': 850,
                'font_size': 10,
                'fill': '#888888',
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/14_movie_poster.png')
    print('✅ Saved output/14_movie_poster.png')


def demo_you_are_awesome():
    """Demo: Replicate the 'You Are Awesome' Shutterstock style"""
    import math
    
    # Create starburst rays
    rays = []
    center_x, center_y = 400, 400
    num_rays = 32
    ray_colors = ['#ffcc00', '#ff9900']  # Alternating yellow/orange
    
    for i in range(num_rays):
        angle1 = math.radians(i * (360 / num_rays))
        angle2 = math.radians((i + 1) * (360 / num_rays))
        
        rays.append({
            'type': 'polygon',
            'points': [
                [center_x, center_y],
                [center_x + 600 * math.cos(angle1), center_y + 600 * math.sin(angle1)],
                [center_x + 600 * math.cos(angle2), center_y + 600 * math.sin(angle2)]
            ],
            'fill': ray_colors[i % 2]
        })
    
    drawing = {
        'canvas': {'width': 800, 'height': 800, 'background': '#cc0000'},
        'elements': [
            # Background rays
            *rays,
            
            # Halftone dots overlay
            {
                'type': 'halftone_overlay',
                'dot_size': 3,
                'spacing': 12,
                'color': '#000000',
                'opacity': 0.1,
                'angle': 45
            },
            
            # "YOU ARE" text
            {
                'type': 'text_3d',
                'text': 'YOU ARE',
                'x': 400,
                'y': 280,
                'font_size': 70,
                'fill': '#ffffff',
                'extrude_color': '#cc0000',
                'depth': 8,
                'outlines': [
                    {'color': '#cc0000', 'width': 6},
                    {'color': '#000000', 'width': 2}
                ],
                'shadow': {'color': '#000000', 'blur': 8, 'offset_x': 6, 'offset_y': 6},
                'align': 'center'
            },
            
            # "AWESOME" text - main attraction
            {
                'type': 'text_3d',
                'text': 'AWESOME',
                'x': 400,
                'y': 400,
                'font_size': 100,
                'fill': '#ffff00',
                'extrude_color': '#ff6600',
                'depth': 15,
                'angle': 135,
                'outlines': [
                    {'color': '#ffffff', 'width': 6},
                    {'color': '#cc0000', 'width': 3}
                ],
                'shadow': {'color': '#000000', 'blur': 12, 'offset_x': 10, 'offset_y': 10},
                'glow': {'color': '#ffff00', 'radius': 20},
                'align': 'center'
            },
            
            # Decorative stars
            {'type': 'star', 'cx': 100, 'cy': 100, 'outer_r': 30, 'inner_r': 15, 'points': 5, 'fill': '#ffffff'},
            {'type': 'star', 'cx': 700, 'cy': 150, 'outer_r': 25, 'inner_r': 12, 'points': 5, 'fill': '#ffffff'},
            {'type': 'star', 'cx': 150, 'cy': 650, 'outer_r': 20, 'inner_r': 10, 'points': 5, 'fill': '#ffffff'},
            {'type': 'star', 'cx': 680, 'cy': 600, 'outer_r': 35, 'inner_r': 17, 'points': 5, 'fill': '#ffffff'},
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/14_you_are_awesome.png')
    print('✅ Saved output/14_you_are_awesome.png')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🎨 Enhanced Text Effects Showcase\n')
    
    demo_3d_text()
    demo_comic_text()
    demo_gradient_text()
    demo_movie_poster()
    demo_you_are_awesome()
    
    print('\n✨ All demos complete!')


if __name__ == '__main__':
    main()
