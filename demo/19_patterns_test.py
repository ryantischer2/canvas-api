#!/usr/bin/env python3
"""
Demo 19: Pattern Tests
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def test_patterns():
    """Test all pattern types"""
    patterns = [
        ('stripes', {'pattern': 'stripes', 'colors': ['#e74c3c', '#f39c12', '#f1c40f'], 'width': 30, 'angle': 45}),
        ('checkerboard', {'pattern': 'checkerboard', 'colors': ['#2c3e50', '#ecf0f1'], 'size': 40}),
        ('polka_dots', {'pattern': 'polka_dots', 'dot_color': '#ffffff', 'bg_color': '#e91e63', 'radius': 12, 'spacing': 40}),
        ('zigzag', {'pattern': 'zigzag', 'colors': ['#3498db', '#2ecc71', '#f1c40f'], 'amplitude': 25, 'period': 50}),
        ('waves', {'pattern': 'waves', 'colors': ['#1abc9c', '#16a085', '#0e6655'], 'amplitude': 40, 'wavelength': 120}),
        ('geometric', {'pattern': 'geometric', 'shape': 'triangles', 'colors': ['#9b59b6', '#8e44ad', '#6c3483'], 'size': 60}),
        ('radial', {'pattern': 'gradient_radial', 'colors': ['#f39c12', '#e74c3c', '#9b59b6', '#2c3e50'], 'cx': 150, 'cy': 150}),
    ]
    
    for name, config in patterns:
        elements = [{'type': 'pattern', **config}]
        canvas = CanvasConfig(width=300, height=300)
        request = DrawRequest(canvas=canvas, elements=elements)
        img = render_drawing(request)
        img.save(f'output/19_pattern_{name}.png')
        print(f'✅ Saved output/19_pattern_{name}.png')


def test_pattern_with_text():
    """Test pattern as background with text overlay"""
    elements = [
        {'type': 'pattern', 'pattern': 'stripes', 'colors': ['#00bcd4', '#ff5722'], 'width': 40, 'angle': -45},
        {'type': 'text_3d', 'text': 'SALE!', 'x': 300, 'y': 200, 'font_size': 100,
         'fill': '#ffffff', 'extrude_color': '#000000', 'depth': 8,
         'outlines': [{'color': '#000000', 'width': 4}], 'align': 'center'}
    ]
    
    canvas = CanvasConfig(width=600, height=400)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/19_pattern_with_text.png')
    print('✅ Saved output/19_pattern_with_text.png')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🎨 Pattern Tests\n')
    test_patterns()
    test_pattern_with_text()
    print('\n✨ Done!')


if __name__ == '__main__':
    main()
