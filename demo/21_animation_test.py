#!/usr/bin/env python3
"""Demo 21: Phase 6 - Animation Tests"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.animation import (
    create_gif, create_video_frames, render_animation_frame,
    animation_bounce, animation_fade_in, animation_slide_in
)

def test_simple_gif():
    """Test simple moving circle GIF"""
    canvas = {'width': 300, 'height': 200, 'background': '#1a1a2e'}
    elements = [
        {
            'type': 'circle',
            'cx': 50, 'cy': 100, 'r': 30,
            'fill': '#ff6b6b',
            'animate': {
                'property': 'cx',
                'from': 50,
                'to': 250,
                'easing': 'ease-in-out'
            }
        }
    ]
    
    output = create_gif(canvas, elements, 'output/21_moving_circle.gif', 
                        frames=30, fps=15)
    print(f'✅ Created {output}')


def test_keyframe_animation():
    """Test keyframe-based animation"""
    canvas = {'width': 400, 'height': 300, 'background': '#2d3436'}
    elements = [
        # Bouncing ball with keyframes
        {
            'type': 'circle',
            'cx': 200, 'cy': 50, 'r': 25,
            'fill': '#00cec9',
            'keyframes': [
                {'frame': 0, 'cy': 50},
                {'frame': 15, 'cy': 250, 'easing': 'ease-in-quad'},
                {'frame': 30, 'cy': 50, 'easing': 'ease-out-quad'},
            ]
        },
        # Static ground
        {
            'type': 'rect',
            'x': 0, 'y': 280,
            'width': 400, 'height': 20,
            'fill': '#636e72'
        }
    ]
    
    output = create_gif(canvas, elements, 'output/21_bouncing_ball.gif',
                        frames=30, fps=15)
    print(f'✅ Created {output}')


def test_color_animation():
    """Test color interpolation"""
    canvas = {'width': 300, 'height': 300, 'background': '#000000'}
    elements = [
        {
            'type': 'rect',
            'x': 50, 'y': 50,
            'width': 200, 'height': 200,
            'rx': 20,
            'keyframes': [
                {'frame': 0, 'fill': '#e74c3c'},
                {'frame': 15, 'fill': '#f1c40f'},
                {'frame': 30, 'fill': '#2ecc71'},
                {'frame': 45, 'fill': '#3498db'},
                {'frame': 60, 'fill': '#e74c3c', 'easing': 'linear'},
            ]
        }
    ]
    
    output = create_gif(canvas, elements, 'output/21_color_cycle.gif',
                        frames=60, fps=20)
    print(f'✅ Created {output}')


def test_text_animation():
    """Test animated text"""
    canvas = {'width': 500, 'height': 200, 'background': '#1a1a2e'}
    elements = [
        {
            'type': 'text_3d',
            'text': 'HELLO!',
            'x': 250, 'y': 100,
            'font_size': 60,
            'fill': '#ffcc00',
            'extrude_color': '#ff6600',
            'depth': 5,
            'align': 'center',
            'keyframes': [
                {'frame': 0, 'y': 150},
                {'frame': 15, 'y': 80, 'easing': 'ease-out-elastic'},
                {'frame': 45, 'y': 80},
                {'frame': 60, 'y': 150, 'easing': 'ease-in-quad'}
            ]
        }
    ]
    
    output = create_gif(canvas, elements, 'output/21_animated_text.gif',
                        frames=60, fps=20)
    print(f'✅ Created {output}')


def test_multiple_elements():
    """Test multiple animated elements"""
    canvas = {'width': 400, 'height': 400, 'background': '#2c3e50'}
    elements = [
        # Rotating star pattern using circles
        {
            'type': 'circle', 'cx': 200, 'cy': 100, 'r': 20, 'fill': '#e74c3c',
            'keyframes': [
                {'frame': 0, 'cx': 200, 'cy': 100},
                {'frame': 15, 'cx': 300, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 30, 'cx': 200, 'cy': 300, 'easing': 'ease-in-out'},
                {'frame': 45, 'cx': 100, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 60, 'cx': 200, 'cy': 100, 'easing': 'ease-in-out'},
            ]
        },
        {
            'type': 'circle', 'cx': 300, 'cy': 200, 'r': 20, 'fill': '#f1c40f',
            'keyframes': [
                {'frame': 0, 'cx': 300, 'cy': 200},
                {'frame': 15, 'cx': 200, 'cy': 300, 'easing': 'ease-in-out'},
                {'frame': 30, 'cx': 100, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 45, 'cx': 200, 'cy': 100, 'easing': 'ease-in-out'},
                {'frame': 60, 'cx': 300, 'cy': 200, 'easing': 'ease-in-out'},
            ]
        },
        {
            'type': 'circle', 'cx': 200, 'cy': 300, 'r': 20, 'fill': '#2ecc71',
            'keyframes': [
                {'frame': 0, 'cx': 200, 'cy': 300},
                {'frame': 15, 'cx': 100, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 30, 'cx': 200, 'cy': 100, 'easing': 'ease-in-out'},
                {'frame': 45, 'cx': 300, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 60, 'cx': 200, 'cy': 300, 'easing': 'ease-in-out'},
            ]
        },
        {
            'type': 'circle', 'cx': 100, 'cy': 200, 'r': 20, 'fill': '#3498db',
            'keyframes': [
                {'frame': 0, 'cx': 100, 'cy': 200},
                {'frame': 15, 'cx': 200, 'cy': 100, 'easing': 'ease-in-out'},
                {'frame': 30, 'cx': 300, 'cy': 200, 'easing': 'ease-in-out'},
                {'frame': 45, 'cx': 200, 'cy': 300, 'easing': 'ease-in-out'},
                {'frame': 60, 'cx': 100, 'cy': 200, 'easing': 'ease-in-out'},
            ]
        },
        # Center circle
        {'type': 'circle', 'cx': 200, 'cy': 200, 'r': 30, 'fill': '#9b59b6'}
    ]
    
    output = create_gif(canvas, elements, 'output/21_rotating_pattern.gif',
                        frames=60, fps=20)
    print(f'✅ Created {output}')


def test_video_frames():
    """Test video frame export"""
    import os
    canvas = {'width': 400, 'height': 300, 'background': '#1a1a2e'}
    elements = [
        {
            'type': 'sunburst',
            'cx': 200, 'cy': 150,
            'radius': 300,
            'num_rays': 16,
            'colors': ['#ff6b6b', '#4ecdc4']
        },
        {
            'type': 'text_3d',
            'text': 'VIDEO!',
            'x': 200, 'y': 150,
            'font_size': 50,
            'fill': '#ffffff',
            'extrude_color': '#333333',
            'depth': 4,
            'align': 'center',
            'animate': {
                'property': 'font_size',
                'from': 30,
                'to': 60,
                'easing': 'ease-in-out'
            }
        }
    ]
    
    os.makedirs('output/video_frames', exist_ok=True)
    paths = create_video_frames(canvas, elements, 'output/video_frames', 
                                frames=30, prefix='frame_')
    print(f'✅ Created {len(paths)} video frames in output/video_frames/')
    print(f'   Run: ffmpeg -framerate 15 -i output/video_frames/frame_%04d.png -c:v libx264 output/21_video.mp4')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🎬 Phase 6: Animation Tests\n')
    
    test_simple_gif()
    test_keyframe_animation()
    test_color_animation()
    test_text_animation()
    test_multiple_elements()
    test_video_frames()
    
    print('\n✅ Phase 6 complete!')


if __name__ == '__main__':
    main()
