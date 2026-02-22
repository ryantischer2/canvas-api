#!/usr/bin/env python3
"""
Demo 17: SVG Import Test

Tests the new SVG import capability for bringing in vector art.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def test_svg_star():
    """Test simple SVG star import"""
    svg_path = str(Path(__file__).parent / 'test_assets' / 'simple_star.svg')
    
    drawing = {
        'canvas': {'width': 400, 'height': 400, 'background': '#1a1a2e'},
        'elements': [
            # Import SVG at different positions and scales
            {'type': 'svg', 'src': svg_path, 'x': 50, 'y': 50, 'scale': 1.0},
            {'type': 'svg', 'src': svg_path, 'x': 200, 'y': 50, 'scale': 1.5},
            {'type': 'svg', 'src': svg_path, 'x': 50, 'y': 200, 'scale': 2.0},
            {'type': 'svg', 'src': svg_path, 'x': 220, 'y': 180, 'scale': 2.5},
            
            # Title
            {'type': 'text', 'x': 200, 'y': 380, 'text': 'SVG Import Test - Stars',
             'font_size': 20, 'fill': '#ffffff', 'align': 'center'}
        ]
    }
    
    canvas = CanvasConfig(width=400, height=400, background='#1a1a2e')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/17_svg_stars.png')
    print('✅ Saved output/17_svg_stars.png')


def test_svg_robot():
    """Test complex SVG robot import"""
    svg_path = str(Path(__file__).parent / 'test_assets' / 'robot.svg')
    
    drawing = {
        'canvas': {'width': 800, 'height': 600, 'background': '#2d2d44'},
        'elements': [
            # Sunburst background
            {
                'type': 'sunburst',
                'cx': 400, 'cy': 300,
                'radius': 500,
                'num_rays': 20,
                'colors': ['#3d3d5c', '#2d2d44']
            },
            
            # Import robot at different scales
            {'type': 'svg', 'src': svg_path, 'x': 50, 'y': 100, 'scale': 0.8},
            {'type': 'svg', 'src': svg_path, 'x': 300, 'y': 50, 'scale': 1.5},
            {'type': 'svg', 'src': svg_path, 'x': 580, 'y': 150, 'scale': 1.0},
            
            # Title with comic style
            {
                'type': 'text_3d',
                'text': 'ROBOT ARMY!',
                'x': 400, 'y': 550,
                'font_size': 50,
                'fill': '#ff6600',
                'extrude_color': '#993300',
                'depth': 5,
                'outlines': [{'color': '#000000', 'width': 3}],
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(width=800, height=600, background='#2d2d44')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/17_svg_robot.png')
    print('✅ Saved output/17_svg_robot.png')


def test_svg_with_comic():
    """Test SVG combined with comic effects"""
    svg_path = str(Path(__file__).parent / 'test_assets' / 'robot.svg')
    
    drawing = {
        'canvas': {'width': 600, 'height': 600, 'background': '#ffffff'},
        'elements': [
            # Comic background elements
            {
                'type': 'sunburst',
                'cx': 300, 'cy': 300,
                'radius': 500,
                'num_rays': 24,
                'colors': ['#00bcd4', '#ff5722', '#e91e63']
            },
            
            # Speed lines
            {
                'type': 'speed_lines',
                'cx': 300, 'cy': 300,
                'inner_radius': 150,
                'outer_radius': 400,
                'num_lines': 60,
                'seed': 42
            },
            
            # Explosion burst behind robot
            {
                'type': 'explosion_burst',
                'cx': 300, 'cy': 280,
                'size': 200,
                'fill': '#ffeb3b',
                'points': 20,
                'seed': 42
            },
            
            # Robot in center
            {'type': 'svg', 'src': svg_path, 'x': 200, 'y': 80, 'scale': 1.5},
            
            # Halftone clouds
            {'type': 'halftone_cloud', 'cx': 80, 'cy': 100, 'width': 90, 'height': 60},
            {'type': 'halftone_cloud', 'cx': 520, 'cy': 120, 'width': 85, 'height': 55},
            {'type': 'halftone_cloud', 'cx': 100, 'cy': 500, 'width': 80, 'height': 50},
            {'type': 'halftone_cloud', 'cx': 500, 'cy': 480, 'width': 95, 'height': 65},
            
            # Comic text
            {
                'type': 'text_3d',
                'text': 'BEEP BOOP!',
                'x': 300, 'y': 520,
                'font_size': 60,
                'fill': '#e91e63',
                'extrude_color': '#880e4f',
                'depth': 8,
                'outlines': [
                    {'color': '#ffffff', 'width': 5},
                    {'color': '#000000', 'width': 2}
                ],
                'align': 'center'
            }
        ]
    }
    
    canvas = CanvasConfig(width=600, height=600, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    img = render_drawing(request)
    img.save('output/17_svg_comic_robot.png')
    print('✅ Saved output/17_svg_comic_robot.png')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    os.makedirs('test_assets', exist_ok=True)
    
    print('\n🎨 SVG Import Tests\n')
    
    test_svg_star()
    test_svg_robot()
    test_svg_with_comic()
    
    print('\n✨ All SVG tests complete!')


if __name__ == '__main__':
    main()
