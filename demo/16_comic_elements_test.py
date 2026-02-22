#!/usr/bin/env python3
"""
Demo 16: Test New Comic Elements via Canvas API

Tests the declarative use of:
- sunburst
- speed_lines
- explosion_burst
- halftone_cloud
- comic_awesome (all-in-one)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def test_individual_elements():
    """Test each element individually"""
    drawing = {
        'canvas': {'width': 800, 'height': 600, 'background': '#ffffff'},
        'elements': [
            # Sunburst background
            {
                'type': 'sunburst',
                'cx': 400, 'cy': 300,
                'radius': 500,
                'num_rays': 24,
                'colors': ['#00bcd4', '#ff5722', '#e91e63']
            },
            
            # Speed lines
            {
                'type': 'speed_lines',
                'cx': 400, 'cy': 300,
                'inner_radius': 100,
                'outer_radius': 350,
                'num_lines': 50,
                'color': '#000000',
                'seed': 42
            },
            
            # Halftone clouds
            {'type': 'halftone_cloud', 'cx': 100, 'cy': 100, 'width': 80, 'height': 60},
            {'type': 'halftone_cloud', 'cx': 700, 'cy': 100, 'width': 90, 'height': 55},
            {'type': 'halftone_cloud', 'cx': 100, 'cy': 500, 'width': 85, 'height': 58},
            {'type': 'halftone_cloud', 'cx': 700, 'cy': 500, 'width': 75, 'height': 50},
            
            # Explosion burst
            {
                'type': 'explosion_burst',
                'cx': 400, 'cy': 300,
                'size': 180,
                'fill': '#ffeb3b',
                'outline': '#000000',
                'outline_width': 3,
                'points': 20,
                'seed': 42
            },
            
            # 3D Text on top
            {
                'type': 'text_3d',
                'text': 'POW!',
                'x': 400, 'y': 280,
                'font_size': 90,
                'fill': '#e91e63',
                'extrude_color': '#880e4f',
                'depth': 8,
                'outlines': [{'color': '#000000', 'width': 4}],
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(width=800, height=600, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/16_comic_elements.png')
    print('✅ Saved output/16_comic_elements.png')


def test_comic_awesome():
    """Test the all-in-one comic_awesome element"""
    drawing = {
        'canvas': {'width': 800, 'height': 800, 'background': '#ffffff'},
        'elements': [
            {
                'type': 'comic_awesome',
                'cx': 400, 'cy': 400,
                'text': 'BOOM!',
                'font_size': 120,
                'ray_colors': ['#2196f3', '#ff9800', '#e91e63', '#4caf50'],
                'text_fill': '#ffeb3b',
                'text_extrude': '#ff6f00',
                'seed': 123
            }
        ]
    }
    
    canvas = CanvasConfig(width=800, height=800, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/16_comic_awesome_boom.png')
    print('✅ Saved output/16_comic_awesome_boom.png')


def test_awesome_original():
    """Recreate the original Awesome! reference"""
    drawing = {
        'canvas': {'width': 800, 'height': 800, 'background': '#ffffff'},
        'elements': [
            {
                'type': 'comic_awesome',
                'cx': 400, 'cy': 400,
                'text': 'Awesome!',
                'font_size': 110,
                'ray_colors': ['#00bcd4', '#ff5722', '#e91e63', '#ff9800'],
                'text_fill': '#e91e63',
                'text_extrude': '#880e4f',
                'seed': 42
            }
        ]
    }
    
    canvas = CanvasConfig(width=800, height=800, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/16_comic_awesome_original.png')
    print('✅ Saved output/16_comic_awesome_original.png')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🎨 Testing Comic Elements via Canvas API\n')
    
    test_individual_elements()
    test_comic_awesome()
    test_awesome_original()
    
    print('\n✨ All tests complete!')


if __name__ == '__main__':
    main()
