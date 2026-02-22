"""
Animation Module for Canvas API

Create animated GIFs and video frames from Canvas API drawings.
Supports:
- Frame-by-frame animation
- Easing functions
- Keyframe interpolation
- GIF export
- Video frame export (for ffmpeg)
"""

from PIL import Image, ImageDraw
import math
import os
from pathlib import Path
from typing import List, Dict, Any, Callable, Tuple, Optional
import json


# ============================================================================
# EASING FUNCTIONS
# ============================================================================

def ease_linear(t: float) -> float:
    """Linear interpolation"""
    return t

def ease_in_quad(t: float) -> float:
    """Quadratic ease in"""
    return t * t

def ease_out_quad(t: float) -> float:
    """Quadratic ease out"""
    return t * (2 - t)

def ease_in_out_quad(t: float) -> float:
    """Quadratic ease in-out"""
    return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t

def ease_in_cubic(t: float) -> float:
    """Cubic ease in"""
    return t * t * t

def ease_out_cubic(t: float) -> float:
    """Cubic ease out"""
    return 1 - (1 - t) ** 3

def ease_in_out_cubic(t: float) -> float:
    """Cubic ease in-out"""
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

def ease_in_elastic(t: float) -> float:
    """Elastic ease in"""
    if t == 0 or t == 1:
        return t
    return -math.pow(2, 10 * t - 10) * math.sin((t * 10 - 10.75) * (2 * math.pi / 3))

def ease_out_elastic(t: float) -> float:
    """Elastic ease out"""
    if t == 0 or t == 1:
        return t
    return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1

def ease_out_bounce(t: float) -> float:
    """Bounce ease out"""
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    elif t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    elif t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    else:
        t -= 2.625 / d1
        return n1 * t * t + 0.984375

EASING_FUNCTIONS = {
    'linear': ease_linear,
    'ease-in': ease_in_quad,
    'ease-out': ease_out_quad,
    'ease-in-out': ease_in_out_quad,
    'ease-in-cubic': ease_in_cubic,
    'ease-out-cubic': ease_out_cubic,
    'ease-in-out-cubic': ease_in_out_cubic,
    'ease-in-elastic': ease_in_elastic,
    'ease-out-elastic': ease_out_elastic,
    'ease-out-bounce': ease_out_bounce,
}


# ============================================================================
# INTERPOLATION
# ============================================================================

def interpolate_value(start: Any, end: Any, t: float) -> Any:
    """Interpolate between two values"""
    if isinstance(start, (int, float)) and isinstance(end, (int, float)):
        return start + (end - start) * t
    elif isinstance(start, str) and start.startswith('#'):
        # Color interpolation
        return interpolate_color(start, end, t)
    elif isinstance(start, (list, tuple)):
        return [interpolate_value(s, e, t) for s, e in zip(start, end)]
    else:
        # Can't interpolate, return start or end based on t
        return start if t < 0.5 else end


def interpolate_color(c1: str, c2: str, t: float) -> str:
    """Interpolate between two hex colors"""
    def hex_to_rgb(h):
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    
    def rgb_to_hex(r, g, b):
        return f'#{int(r):02x}{int(g):02x}{int(b):02x}'
    
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    
    r = r1 + (r2 - r1) * t
    g = g1 + (g2 - g1) * t
    b = b1 + (b2 - b1) * t
    
    return rgb_to_hex(r, g, b)


def interpolate_element(elem: dict, keyframes: List[dict], frame: int, total_frames: int) -> dict:
    """
    Interpolate element properties based on keyframes
    
    keyframes format:
    [
        {"frame": 0, "x": 0, "y": 0},
        {"frame": 30, "x": 100, "y": 50},
        {"frame": 60, "x": 0, "y": 0}
    ]
    """
    if not keyframes:
        return elem
    
    # Find surrounding keyframes
    prev_kf = keyframes[0]
    next_kf = keyframes[-1]
    
    for i, kf in enumerate(keyframes):
        if kf.get('frame', 0) <= frame:
            prev_kf = kf
            next_kf = keyframes[min(i + 1, len(keyframes) - 1)]
    
    # Calculate interpolation factor
    start_frame = prev_kf.get('frame', 0)
    end_frame = next_kf.get('frame', total_frames)
    
    if end_frame == start_frame:
        t = 1.0
    else:
        t = (frame - start_frame) / (end_frame - start_frame)
        t = max(0, min(1, t))
    
    # Apply easing
    easing = next_kf.get('easing', 'linear')
    ease_fn = EASING_FUNCTIONS.get(easing, ease_linear)
    t = ease_fn(t)
    
    # Interpolate each property
    result = elem.copy()
    for key in prev_kf:
        if key in ('frame', 'easing'):
            continue
        if key in next_kf:
            result[key] = interpolate_value(prev_kf[key], next_kf[key], t)
        else:
            result[key] = prev_kf[key]
    
    return result


# ============================================================================
# ANIMATION RENDERING
# ============================================================================

def render_animation_frame(canvas_config: dict, elements: List[dict], 
                          frame: int, total_frames: int) -> Image.Image:
    """Render a single animation frame"""
    from .draw import render_drawing, DrawRequest, CanvasConfig
    
    # Process elements with animations
    processed_elements = []
    for elem in elements:
        if 'keyframes' in elem:
            # Animated element
            processed = interpolate_element(elem, elem['keyframes'], frame, total_frames)
            processed_elements.append(processed)
        elif 'animate' in elem:
            # Simple animation shorthand
            anim = elem['animate']
            prop = anim.get('property', 'x')
            start = anim.get('from', elem.get(prop, 0))
            end = anim.get('to', start)
            easing = anim.get('easing', 'linear')
            
            t = frame / max(total_frames - 1, 1)
            ease_fn = EASING_FUNCTIONS.get(easing, ease_linear)
            t = ease_fn(t)
            
            processed = elem.copy()
            del processed['animate']
            processed[prop] = interpolate_value(start, end, t)
            processed_elements.append(processed)
        else:
            processed_elements.append(elem)
    
    # Render frame
    canvas = CanvasConfig(**canvas_config)
    request = DrawRequest(canvas=canvas, elements=processed_elements)
    return render_drawing(request)


def create_gif(canvas_config: dict, elements: List[dict], 
               output_path: str, frames: int = 30, fps: int = 10,
               loop: int = 0) -> str:
    """
    Create an animated GIF
    
    Parameters:
    - canvas_config: Canvas configuration dict
    - elements: List of elements (with optional keyframes/animate)
    - output_path: Output GIF path
    - frames: Total number of frames
    - fps: Frames per second
    - loop: Loop count (0 = infinite)
    
    Returns: Output path
    """
    images = []
    
    for frame in range(frames):
        img = render_animation_frame(canvas_config, elements, frame, frames)
        # Convert to palette mode for GIF
        img = img.convert('P', palette=Image.ADAPTIVE, colors=256)
        images.append(img)
    
    # Save GIF
    duration = 1000 // fps  # ms per frame
    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=loop
    )
    
    return output_path


def create_video_frames(canvas_config: dict, elements: List[dict],
                        output_dir: str, frames: int = 60, 
                        prefix: str = "frame_") -> List[str]:
    """
    Create individual frame images for video encoding
    
    Use with ffmpeg:
    ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p output.mp4
    
    Returns: List of frame paths
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    frame_paths = []
    
    for frame in range(frames):
        img = render_animation_frame(canvas_config, elements, frame, frames)
        frame_path = output_path / f"{prefix}{frame:04d}.png"
        img.save(frame_path)
        frame_paths.append(str(frame_path))
    
    return frame_paths


def create_video(canvas_config: dict, elements: List[dict],
                 output_path: str, frames: int = 60, fps: int = 30,
                 codec: str = "libx264") -> str:
    """
    Create video using ffmpeg
    
    Requires ffmpeg installed
    """
    import subprocess
    import tempfile
    
    # Create temp directory for frames
    with tempfile.TemporaryDirectory() as tmpdir:
        # Generate frames
        frame_paths = create_video_frames(canvas_config, elements, tmpdir, frames)
        
        # Run ffmpeg
        cmd = [
            'ffmpeg', '-y',
            '-framerate', str(fps),
            '-i', os.path.join(tmpdir, 'frame_%04d.png'),
            '-c:v', codec,
            '-pix_fmt', 'yuv420p',
            output_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
    
    return output_path


# ============================================================================
# PRESET ANIMATIONS
# ============================================================================

def animation_bounce(elem: dict, duration_frames: int = 30) -> dict:
    """Add bounce animation to element"""
    start_y = elem.get('y', 0)
    elem['keyframes'] = [
        {'frame': 0, 'y': start_y},
        {'frame': duration_frames // 2, 'y': start_y - 50, 'easing': 'ease-out-quad'},
        {'frame': duration_frames, 'y': start_y, 'easing': 'ease-out-bounce'}
    ]
    return elem


def animation_fade_in(elem: dict, duration_frames: int = 30) -> dict:
    """Add fade-in animation"""
    elem['keyframes'] = [
        {'frame': 0, 'opacity': 0},
        {'frame': duration_frames, 'opacity': 1, 'easing': 'ease-out'}
    ]
    return elem


def animation_slide_in(elem: dict, direction: str = 'left', 
                       distance: int = 100, duration_frames: int = 30) -> dict:
    """Add slide-in animation"""
    start_x = elem.get('x', 0)
    start_y = elem.get('y', 0)
    
    if direction == 'left':
        elem['keyframes'] = [
            {'frame': 0, 'x': start_x - distance},
            {'frame': duration_frames, 'x': start_x, 'easing': 'ease-out-cubic'}
        ]
    elif direction == 'right':
        elem['keyframes'] = [
            {'frame': 0, 'x': start_x + distance},
            {'frame': duration_frames, 'x': start_x, 'easing': 'ease-out-cubic'}
        ]
    elif direction == 'top':
        elem['keyframes'] = [
            {'frame': 0, 'y': start_y - distance},
            {'frame': duration_frames, 'y': start_y, 'easing': 'ease-out-cubic'}
        ]
    elif direction == 'bottom':
        elem['keyframes'] = [
            {'frame': 0, 'y': start_y + distance},
            {'frame': duration_frames, 'y': start_y, 'easing': 'ease-out-cubic'}
        ]
    
    return elem


def animation_pulse(elem: dict, scale: float = 1.2, duration_frames: int = 30) -> dict:
    """Add pulse/scale animation"""
    elem['keyframes'] = [
        {'frame': 0, 'scale': 1.0},
        {'frame': duration_frames // 2, 'scale': scale, 'easing': 'ease-in-out'},
        {'frame': duration_frames, 'scale': 1.0, 'easing': 'ease-in-out'}
    ]
    return elem


def animation_rotate(elem: dict, degrees: float = 360, duration_frames: int = 30) -> dict:
    """Add rotation animation"""
    elem['keyframes'] = [
        {'frame': 0, 'rotation': 0},
        {'frame': duration_frames, 'rotation': degrees, 'easing': 'linear'}
    ]
    return elem


def animation_color_cycle(elem: dict, colors: List[str], duration_frames: int = 60) -> dict:
    """Cycle through colors"""
    frames_per_color = duration_frames // len(colors)
    keyframes = []
    
    for i, color in enumerate(colors):
        keyframes.append({
            'frame': i * frames_per_color,
            'fill': color,
            'easing': 'ease-in-out'
        })
    
    # Loop back to first color
    keyframes.append({
        'frame': duration_frames,
        'fill': colors[0],
        'easing': 'ease-in-out'
    })
    
    elem['keyframes'] = keyframes
    return elem


PRESET_ANIMATIONS = {
    'bounce': animation_bounce,
    'fade-in': animation_fade_in,
    'slide-in': animation_slide_in,
    'pulse': animation_pulse,
    'rotate': animation_rotate,
    'color-cycle': animation_color_cycle,
}
