#!/usr/bin/env python3
"""
Demo 12: 10-Second Movie Generator
Generates a complete animated movie by rendering individual frames.
Creates a story: "Dawn to Dusk" - a day in a peaceful landscape.

Output: MP4 video (requires ffmpeg) or GIF fallback
Frames: 120 frames @ 12fps = 10 seconds
"""
import sys
import os
import math
import subprocess
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def lerp(a, b, t):
    """Linear interpolation"""
    return a + (b - a) * t


def ease_in_out(t):
    """Smooth easing function"""
    return t * t * (3 - 2 * t)


def hex_lerp(hex1, hex2, t):
    """Interpolate between two hex colors"""
    r1, g1, b1 = int(hex1[1:3], 16), int(hex1[3:5], 16), int(hex1[5:7], 16)
    r2, g2, b2 = int(hex2[1:3], 16), int(hex2[3:5], 16), int(hex2[5:7], 16)
    r = int(lerp(r1, r2, t))
    g = int(lerp(g1, g2, t))
    b = int(lerp(b1, b2, t))
    return f"#{r:02x}{g:02x}{b:02x}"


def generate_frame(frame_num, total_frames, width=1280, height=720):
    """Generate a single frame of the movie"""
    
    t = frame_num / total_frames  # 0 to 1 progress
    
    # === TIME OF DAY PHASES ===
    # 0.0-0.2: Dawn (dark blue → orange)
    # 0.2-0.4: Morning (orange → light blue)
    # 0.4-0.6: Midday (light blue, sun high)
    # 0.6-0.8: Afternoon (light blue → orange)
    # 0.8-1.0: Dusk (orange → dark purple)
    
    # Sky colors for different times
    sky_phases = [
        (0.0, ['#0d1b2a', '#1b263b', '#415a77']),      # Night
        (0.15, ['#1b263b', '#415a77', '#ff6b35']),     # Pre-dawn
        (0.25, ['#ff6b35', '#f7c59f', '#87ceeb']),     # Dawn
        (0.4, ['#87ceeb', '#b0e0e6', '#f0f8ff']),      # Morning
        (0.5, ['#87ceeb', '#add8e6', '#f0f8ff']),      # Midday
        (0.65, ['#87ceeb', '#f7c59f', '#ff6b35']),     # Late afternoon
        (0.8, ['#ff6b35', '#e63946', '#6a0572']),      # Sunset
        (0.9, ['#6a0572', '#240046', '#10002b']),      # Dusk
        (1.0, ['#0d1b2a', '#1b263b', '#10002b']),      # Night again
    ]
    
    # Find current sky colors
    sky_colors = sky_phases[0][1]
    for i, (phase_t, colors) in enumerate(sky_phases[:-1]):
        next_t, next_colors = sky_phases[i + 1]
        if phase_t <= t < next_t:
            local_t = (t - phase_t) / (next_t - phase_t)
            sky_colors = [
                hex_lerp(colors[j], next_colors[j], ease_in_out(local_t))
                for j in range(3)
            ]
            break
    
    # === SUN/MOON POSITION ===
    # Sun rises from left, arcs across sky, sets on right
    sun_progress = t
    sun_x = lerp(100, width - 100, sun_progress)
    # Parabolic arc for sun height
    sun_y = 500 - 400 * math.sin(sun_progress * math.pi)
    sun_visible = 0.1 < t < 0.9
    
    # Moon (visible at night)
    moon_visible = t < 0.15 or t > 0.85
    moon_x = lerp(width - 150, 150, t) if t < 0.5 else lerp(width - 150, 150, t)
    moon_y = 120
    
    # === SUN SIZE AND COLOR ===
    if t < 0.3:
        sun_color = '#ff6b35'
        sun_radius = 50
    elif t < 0.7:
        sun_color = '#ffd93d'
        sun_radius = 45
    else:
        sun_color = '#ff6b35'
        sun_radius = 55
    
    elements = [
        # Sky gradient
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': width, 'height': height,
         'colors': sky_colors, 'angle': 180},
    ]
    
    # Stars (visible at night)
    if t < 0.2 or t > 0.8:
        star_opacity = min((0.2 - t) / 0.2, (t - 0.8) / 0.2) if t < 0.2 else (t - 0.8) / 0.2
        star_opacity = max(0, min(1, star_opacity))
        star_alpha = hex(int(255 * star_opacity * 0.8))[2:].zfill(2)
        for i in range(30):
            sx = (i * 137 + frame_num * 0.5) % width
            sy = (i * 89) % (height // 2)
            size = 1 + (i % 3)
            elements.append({'type': 'circle', 'x': int(sx), 'y': int(sy), 
                           'radius': size, 'fill': f'#ffffff{star_alpha}'})
    
    # Moon
    if moon_visible:
        moon_alpha = min((0.15 - t) / 0.15, (t - 0.85) / 0.15) if t < 0.15 else (t - 0.85) / 0.15
        moon_alpha = max(0, min(1, abs(moon_alpha)))
        elements.append({'type': 'circle', 'x': int(moon_x), 'y': moon_y, 
                        'radius': 40, 'fill': f'#e8e4d9'})
        # Moon craters
        elements.append({'type': 'circle', 'x': int(moon_x) - 10, 'y': moon_y - 10, 
                        'radius': 8, 'fill': '#d4d0c5'})
        elements.append({'type': 'circle', 'x': int(moon_x) + 15, 'y': moon_y + 5, 
                        'radius': 6, 'fill': '#d4d0c5'})
    
    # Sun with glow
    if sun_visible and sun_y < height - 50:
        # Glow
        glow_alpha = '30'
        elements.append({'type': 'circle', 'x': int(sun_x), 'y': int(sun_y), 
                        'radius': sun_radius + 40, 'fill': f'{sun_color}{glow_alpha}'})
        elements.append({'type': 'circle', 'x': int(sun_x), 'y': int(sun_y), 
                        'radius': sun_radius + 20, 'fill': f'{sun_color}50'})
        # Sun
        elements.append({'type': 'circle', 'x': int(sun_x), 'y': int(sun_y), 
                        'radius': sun_radius, 'fill': sun_color})
    
    # === CLOUDS ===
    # Clouds drift slowly across the sky
    cloud_offset = (frame_num * 2) % (width + 400)
    cloud_color = '#ffffff' if 0.2 < t < 0.8 else '#cccccc'
    cloud_alpha = '80' if 0.3 < t < 0.7 else '50'
    
    for i, (cx, cy, scale) in enumerate([(200, 150, 1.0), (600, 100, 0.8), (900, 180, 1.2), (1200, 120, 0.9)]):
        cloud_x = (cx + cloud_offset) % (width + 300) - 150
        # Cloud puffs
        elements.append({'type': 'ellipse', 'x': int(cloud_x), 'y': cy, 
                        'width': int(120 * scale), 'height': int(50 * scale), 
                        'fill': f'{cloud_color}{cloud_alpha}'})
        elements.append({'type': 'ellipse', 'x': int(cloud_x + 40 * scale), 'y': cy - 20, 
                        'width': int(80 * scale), 'height': int(40 * scale), 
                        'fill': f'{cloud_color}{cloud_alpha}'})
        elements.append({'type': 'ellipse', 'x': int(cloud_x - 30 * scale), 'y': cy + 10, 
                        'width': int(60 * scale), 'height': int(30 * scale), 
                        'fill': f'{cloud_color}{cloud_alpha}'})
    
    # === MOUNTAINS (Background) ===
    mountain_color = '#2d3436' if t < 0.25 or t > 0.75 else '#4a5568'
    elements.append({
        'type': 'polygon',
        'points': [
            [0, height], [0, 500], [150, 380], [300, 450], [400, 350], 
            [550, 420], [700, 300], [850, 400], [1000, 320], [1150, 420], 
            [width, 380], [width, height]
        ],
        'fill': mountain_color
    })
    
    # Snow caps (visible during day)
    if 0.2 < t < 0.8:
        elements.append({'type': 'polygon', 'points': [[380, 350], [400, 350], [420, 370], [380, 370]], 'fill': '#ffffff80'})
        elements.append({'type': 'polygon', 'points': [[680, 300], [700, 300], [720, 330], [680, 330]], 'fill': '#ffffff80'})
        elements.append({'type': 'polygon', 'points': [[980, 320], [1000, 320], [1020, 350], [980, 350]], 'fill': '#ffffff80'})
    
    # === HILLS (Midground) ===
    hill_color = '#1e3d2f' if t < 0.25 or t > 0.75 else '#2d5a3f'
    elements.append({
        'type': 'polygon',
        'points': [
            [0, height], [0, 550], [200, 480], [400, 520], [600, 470], 
            [800, 510], [1000, 460], [1200, 500], [width, 480], [width, height]
        ],
        'fill': hill_color
    })
    
    # === GROUND/GRASS ===
    grass_color = '#1a3d1a' if t < 0.25 or t > 0.75 else '#2d5a2d'
    elements.append({
        'type': 'rect', 'x': 0, 'y': 550, 'width': width, 'height': height - 550,
        'fill': grass_color
    })
    
    # === TREES ===
    tree_positions = [(100, 520), (300, 530), (550, 510), (800, 540), (1050, 515), (1200, 535)]
    tree_color = '#0d260d' if t < 0.25 or t > 0.75 else '#1a4d1a'
    trunk_color = '#3d2314'
    
    for tx, ty in tree_positions:
        # Trunk
        elements.append({'type': 'rect', 'x': tx - 8, 'y': ty, 'width': 16, 'height': 60, 'fill': trunk_color})
        # Foliage
        elements.append({'type': 'triangle', 'x': tx - 40, 'y': ty - 60, 'size': 80, 'fill': tree_color})
        elements.append({'type': 'triangle', 'x': tx - 35, 'y': ty - 30, 'size': 70, 'fill': tree_color})
    
    # === WATER/LAKE ===
    water_color = '#1a3d5c' if t < 0.25 or t > 0.75 else '#3498db'
    # Lake reflection varies with sun position
    reflection_color = sun_color if sun_visible else '#ffffff20'
    
    elements.append({
        'type': 'ellipse', 'x': 500, 'y': 620, 'width': 400, 'height': 100,
        'fill': water_color
    })
    # Sun/moon reflection
    if sun_visible and sun_y < 500:
        ref_width = 60 + int(30 * math.sin(frame_num * 0.2))  # Shimmering
        elements.append({
            'type': 'ellipse', 'x': int(sun_x), 'y': 630, 'width': ref_width, 'height': 20,
            'fill': f'{sun_color}60'
        })
    
    # === ANIMATED ELEMENTS ===
    
    # Birds flying (during day)
    if 0.15 < t < 0.85:
        bird_offset = (frame_num * 5) % (width + 200)
        wing_flap = math.sin(frame_num * 0.5) * 5
        for i, (bx, by) in enumerate([(0, 200), (100, 180), (50, 220)]):
            bx = (bx + bird_offset) % (width + 100) - 50
            # Simple bird shape
            elements.append({'type': 'line', 'x1': bx, 'y1': by, 'x2': bx - 10, 'y2': by - 5 + wing_flap,
                           'stroke': '#000000', 'stroke_width': 2})
            elements.append({'type': 'line', 'x1': bx, 'y1': by, 'x2': bx + 10, 'y2': by - 5 + wing_flap,
                           'stroke': '#000000', 'stroke_width': 2})
    
    # Grass swaying
    sway = math.sin(frame_num * 0.1) * 3
    for i in range(0, width, 40):
        grass_height = 15 + (i % 10)
        elements.append({
            'type': 'line', 
            'x1': i, 'y1': 560, 
            'x2': i + sway + (i % 5), 'y2': 560 - grass_height,
            'stroke': '#1a4d1a', 'stroke_width': 2
        })
    
    # === TITLE CARD (first 30 frames) ===
    if frame_num < 30:
        fade = frame_num / 30
        alpha = hex(int(255 * fade))[2:].zfill(2)
        elements.extend([
            {'type': 'rect', 'x': width//2 - 200, 'y': height//2 - 50, 'width': 400, 'height': 100,
             'fill': f'#000000{alpha}'},
            {'type': 'text', 'x': width//2, 'y': height//2, 'text': 'DAWN TO DUSK',
             'font_size': 48, 'fill': f'#ffffff{alpha}', 'align': 'center'},
            {'type': 'text', 'x': width//2, 'y': height//2 + 30, 'text': 'A Canvas API Film',
             'font_size': 18, 'fill': f'#cccccc{alpha}', 'align': 'center'},
        ])
    
    # === END CARD (last 24 frames) ===
    if frame_num > total_frames - 24:
        fade = (total_frames - frame_num) / 24
        fade = 1 - fade  # Fade in
        alpha = hex(int(255 * fade))[2:].zfill(2)
        elements.extend([
            {'type': 'rect', 'x': 0, 'y': 0, 'width': width, 'height': height,
             'fill': f'#000000{alpha}'},
            {'type': 'text', 'x': width//2, 'y': height//2 - 20, 'text': 'THE END',
             'font_size': 64, 'fill': f'#ffffff{alpha}', 'align': 'center'},
            {'type': 'text', 'x': width//2, 'y': height//2 + 30, 'text': 'Made with Canvas API',
             'font_size': 24, 'fill': f'#888888{alpha}', 'align': 'center'},
        ])
    
    return {
        'canvas': {'width': width, 'height': height, 'background': '#000000'},
        'elements': elements
    }


def main():
    os.makedirs('output', exist_ok=True)
    os.makedirs('output/frames', exist_ok=True)
    
    # Movie settings
    fps = 12
    duration = 10  # seconds
    total_frames = fps * duration
    width, height = 1280, 720
    
    print(f"🎬 Generating {duration}-second movie...")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   Total frames: {total_frames}")
    print()
    
    # Generate all frames
    print("Rendering frames...")
    for i in range(total_frames):
        drawing = generate_frame(i, total_frames, width, height)
        canvas = CanvasConfig(**drawing['canvas'])
        img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
        img.save(f'output/frames/frame_{i:04d}.png')
        
        # Progress indicator
        if (i + 1) % 12 == 0 or i == total_frames - 1:
            pct = int((i + 1) / total_frames * 100)
            print(f"   [{pct:3d}%] Frame {i + 1}/{total_frames}")
    
    print()
    
    # Try to create MP4 with ffmpeg
    output_mp4 = 'output/12_dawn_to_dusk.mp4'
    output_gif = 'output/12_dawn_to_dusk.gif'
    
    try:
        print("Creating MP4 video...")
        subprocess.run([
            'ffmpeg', '-y', '-framerate', str(fps),
            '-i', 'output/frames/frame_%04d.png',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
            '-crf', '18',  # High quality
            output_mp4
        ], check=True, capture_output=True)
        print(f"✅ Saved {output_mp4}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  ffmpeg not available, creating GIF instead...")
        # Fallback to GIF (using PIL)
        from PIL import Image
        frames = []
        for i in range(total_frames):
            img = Image.open(f'output/frames/frame_{i:04d}.png')
            frames.append(img.copy())
        
        frames[0].save(
            output_gif, 
            save_all=True, 
            append_images=frames[1:], 
            duration=int(1000/fps), 
            loop=0
        )
        print(f"✅ Saved {output_gif}")
    
    # Clean up frames (optional - keep for debugging)
    # import shutil
    # shutil.rmtree('output/frames')
    
    print()
    print("🎬 Movie generation complete!")
    print(f"   Frames saved to: output/frames/")


if __name__ == '__main__':
    main()
