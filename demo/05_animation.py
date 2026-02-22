#!/usr/bin/env python3
"""
Demo 06: Animation
Creates animated GIFs and APNGs from frame sequences.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig
from PIL import Image
import math


def render_frames(canvas_config, frame_defs, fps=15):
    """Render animation frames and return PIL images with duration"""
    frames = []
    for frame_data in frame_defs:
        elements = frame_data.get('elements', [])
        request = DrawRequest(canvas=canvas_config, elements=elements)
        img = render_drawing(request)
        frames.append(img)
    
    if not frames:
        return [], 100
    
    duration = int(1000 / fps) if fps > 0 else 100
    return frames, duration


def demo_bouncing_ball():
    """Create a bouncing ball animation"""
    print("🎬 Creating bouncing ball animation...")
    
    frames = []
    num_frames = 20
    
    for i in range(num_frames):
        # Calculate ball position (parabolic bounce)
        t = i / num_frames
        x = 100 + (t * 600)  # Move right
        # Bounce height using sine
        bounce = abs(math.sin(t * math.pi * 3)) * 200
        y = 350 - bounce
        
        # Ball squash at bottom
        squash = 1 - (bounce / 200) * 0.3 if bounce < 50 else 1
        
        frame = {
            'elements': [
                # Background
                {'type': 'gradient', 'x': 0, 'y': 0, 'width': 800, 'height': 400,
                 'colors': ['#1a1a2e', '#16213e'], 'angle': 180},
                
                # Ground
                {'type': 'rect', 'x': 0, 'y': 350, 'width': 800, 'height': 50, 'fill': '#2d4a22'},
                
                # Ball shadow
                {'type': 'ellipse', 'x': x - 30, 'y': 355, 'width': 60, 'height': 15,
                 'fill': '#00000050'},
                
                # Ball
                {'type': 'ellipse', 'x': x - 25, 'y': y - 25 * squash, 
                 'width': 50, 'height': 50 * squash, 'fill': '#e74c3c'},
                
                # Ball highlight
                {'type': 'circle', 'x': x - 10, 'y': y - 15 * squash, 'radius': 8, 'fill': '#ffffff50'},
            ]
        }
        frames.append(frame)
    
    canvas = CanvasConfig(width=800, height=400, background='#1a1a2e')
    rendered_frames, duration = render_frames(canvas, frames, fps=15)
    
    rendered_frames[0].save('output/05_bouncing_ball.gif', save_all=True, 
                            append_images=rendered_frames[1:], duration=duration, loop=0)
    print("   ✅ Saved output/05_bouncing_ball.gif")


def demo_spinner():
    """Create a loading spinner animation"""
    print("\n🎬 Creating loading spinner animation...")
    
    frames = []
    num_frames = 12
    
    for i in range(num_frames):
        angle = (i / num_frames) * 360
        elements = [
            # Background
            {'type': 'rect', 'x': 0, 'y': 0, 'width': 200, 'height': 200, 'fill': '#1e1e1e'},
        ]
        
        # Draw spinner segments
        for j in range(8):
            seg_angle = (j * 45 + angle) * math.pi / 180
            opacity = int(255 * (1 - j / 8))
            
            # Calculate segment position
            cx, cy = 100, 100
            inner_r, outer_r = 30, 60
            
            x1 = cx + inner_r * math.cos(seg_angle)
            y1 = cy + inner_r * math.sin(seg_angle)
            x2 = cx + outer_r * math.cos(seg_angle)
            y2 = cy + outer_r * math.sin(seg_angle)
            
            elements.append({
                'type': 'line',
                'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                'stroke': f'#3498db{opacity:02x}',
                'stroke_width': 8
            })
        
        frames.append({'elements': elements})
    
    canvas = CanvasConfig(width=200, height=200, background='#1e1e1e')
    rendered_frames, duration = render_frames(canvas, frames, fps=12)
    
    rendered_frames[0].save('output/05_spinner.gif', save_all=True,
                            append_images=rendered_frames[1:], duration=duration, loop=0)
    print("   ✅ Saved output/05_spinner.gif")


def demo_color_pulse():
    """Create a pulsing color animation"""
    print("\n🎬 Creating color pulse animation...")
    
    frames = []
    num_frames = 30
    colors = ['#e74c3c', '#f39c12', '#2ecc71', '#3498db', '#9b59b6']
    
    for i in range(num_frames):
        t = i / num_frames
        
        # Pulse scale
        scale = 0.7 + 0.3 * abs(math.sin(t * math.pi * 2))
        radius = int(100 * scale)
        
        # Color interpolation
        color_idx = int(t * len(colors)) % len(colors)
        next_idx = (color_idx + 1) % len(colors)
        
        frame = {
            'elements': [
                # Background
                {'type': 'rect', 'x': 0, 'y': 0, 'width': 400, 'height': 400, 'fill': '#0a0a0a'},
                
                # Glow effect (larger, dimmer circles behind)
                {'type': 'circle', 'x': 200, 'y': 200, 'radius': radius + 40, 
                 'fill': colors[color_idx] + '20'},
                {'type': 'circle', 'x': 200, 'y': 200, 'radius': radius + 20, 
                 'fill': colors[color_idx] + '40'},
                
                # Main circle
                {'type': 'circle', 'x': 200, 'y': 200, 'radius': radius, 
                 'fill': colors[color_idx]},
                
                # Highlight
                {'type': 'circle', 'x': 180, 'y': 180, 'radius': int(radius * 0.2), 
                 'fill': '#ffffff80'},
            ]
        }
        frames.append(frame)
    
    canvas = CanvasConfig(width=400, height=400, background='#0a0a0a')
    rendered_frames, duration = render_frames(canvas, frames, fps=30)
    
    rendered_frames[0].save('output/05_color_pulse.gif', save_all=True,
                            append_images=rendered_frames[1:], duration=duration, loop=0)
    print("   ✅ Saved output/05_color_pulse.gif")


def demo_text_typing():
    """Create a typing text animation"""
    print("\n🎬 Creating typing text animation...")
    
    text = "Hello, Canvas API!"
    frames = []
    
    for i in range(len(text) + 10):  # +10 for pause at end
        visible_text = text[:min(i, len(text))]
        show_cursor = (i % 2 == 0) or i < len(text)
        
        frame = {
            'elements': [
                # Background
                {'type': 'rect', 'x': 0, 'y': 0, 'width': 600, 'height': 150, 'fill': '#1e1e1e'},
                
                # Terminal-style prompt
                {'type': 'text', 'x': 20, 'y': 70, 'text': '>', 
                 'font_size': 32, 'fill': '#2ecc71'},
                
                # Typed text
                {'type': 'text', 'x': 50, 'y': 70, 'text': visible_text,
                 'font_size': 32, 'fill': '#ffffff'},
                
                # Cursor
                {'type': 'rect', 'x': 50 + len(visible_text) * 18, 'y': 50, 
                 'width': 15, 'height': 40, 
                 'fill': '#ffffff' if show_cursor else '#1e1e1e'},
            ]
        }
        frames.append(frame)
    
    canvas = CanvasConfig(width=600, height=150, background='#1e1e1e')
    rendered_frames, duration = render_frames(canvas, frames, fps=8)
    
    rendered_frames[0].save('output/05_typing.gif', save_all=True,
                            append_images=rendered_frames[1:], duration=duration, loop=0)
    print("   ✅ Saved output/05_typing.gif")


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("Canvas API - Animation Demos\n")
    
    demo_bouncing_ball()
    demo_spinner()
    demo_color_pulse()
    demo_text_typing()
    
    print("\n🎉 Animation demos complete!")
    print("   Check the output/ directory for animated GIFs.")


if __name__ == '__main__':
    main()
