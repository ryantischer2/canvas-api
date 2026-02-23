#!/usr/bin/env python3
"""
Demo 23: Laser Elephant - High Fidelity Recreation
Detailed recreation of the artistic elephant with RGB laser eyes and scale pattern
"""

import sys
import math
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

WIDTH = 800
HEIGHT = 800
random.seed(42)

def create_raindrops():
    """Create teardrop-shaped raindrops scattered across canvas"""
    elements = []
    for _ in range(180):
        x = random.randint(10, WIDTH-10)
        y = random.randint(10, HEIGHT-10)
        size = random.uniform(2, 4)
        
        # Teardrop shape - pointed at top, round at bottom
        elements.append({
            "type": "ellipse",
            "cx": x,
            "cy": y,
            "rx": size * 0.6,
            "ry": size,
            "fill": "#e8e8e8"
        })
    return elements

def create_scale(x, y, w, h, stroke_color="#3a3a3a", fill_color=None):
    """Create a single fish scale using arc element"""
    # Use real arc - semicircle pointing downward
    # Arc angles: 0 = right, 90 = bottom, 180 = left, 270 = top
    # For a scale curving down, we want 0 to 180 (right to left across bottom)
    return {
        "type": "arc",
        "cx": x,
        "cy": y,
        "rx": w / 2,
        "ry": h * 0.55,
        "start": 0,
        "end": 180,
        "stroke": stroke_color,
        "stroke_width": 1
    }

def create_body_scales(cx, cy, radius):
    """Create the intricate overlapping scale pattern - denser for more detail"""
    elements = []
    
    scale_h = 14  # Smaller scales
    scale_w = 17  
    rows = int((radius * 2) / (scale_h * 0.65))
    
    for row in range(rows):
        y = cy - radius + row * scale_h * 0.65
        dy = y - cy
        
        if abs(dy) < radius * 0.98:
            half_width = math.sqrt(max(0, radius**2 - dy**2))
            num_scales = int((half_width * 2) / (scale_w * 0.7))
            
            for i in range(num_scales + 1):
                x = cx - half_width + i * scale_w * 0.7
                
                if row % 2 == 1:
                    x += scale_w * 0.35
                
                dx = x - cx
                dist_sq = dx*dx + dy*dy
                if dist_sq < (radius - 8)**2:
                    # Brighter strokes for visibility
                    shade = 0x4a + random.randint(-5, 5)
                    stroke = f"#{shade:02x}{shade:02x}{shade:02x}"
                    
                    elements.append(create_scale(x, y, scale_w, scale_h, stroke))
    
    return elements

def create_cloud_face(cx, cy, size):
    """Create the white cloud-shaped face"""
    elements = []
    
    # Build cloud from overlapping circles
    cloud_parts = [
        (0, 0, size * 0.45),           # Center
        (-size*0.28, -size*0.08, size*0.32),  # Left
        (size*0.28, -size*0.08, size*0.32),   # Right
        (-size*0.15, size*0.28, size*0.28),   # Bottom left
        (size*0.15, size*0.28, size*0.28),    # Bottom right
        (0, -size*0.32, size*0.28),           # Top
        (-size*0.38, size*0.12, size*0.22),   # Far left
        (size*0.38, size*0.12, size*0.22),    # Far right
    ]
    
    for dx, dy, r in cloud_parts:
        elements.append({
            "type": "circle",
            "cx": cx + dx,
            "cy": cy + dy,
            "r": r,
            "fill": "#f0efe8"
        })
    
    # Left eye - simple curved closed eye
    eye_y = cy - size * 0.02
    left_eye_x = cx - size * 0.14
    
    # Curved closed eye (arc)
    eye_points = []
    for i in range(11):
        angle = math.pi * 0.2 + (math.pi * 0.6 * i / 10)
        ex = left_eye_x + size * 0.1 * math.cos(angle)
        ey = eye_y - size * 0.04 * math.sin(angle)
        eye_points.append([int(ex), int(ey)])
    
    # Draw as connected lines for smoother curve
    for i in range(len(eye_points) - 1):
        elements.append({
            "type": "line",
            "x1": eye_points[i][0], "y1": eye_points[i][1],
            "x2": eye_points[i+1][0], "y2": eye_points[i+1][1],
            "stroke": "#2a2a2a",
            "stroke_width": 2
        })
    
    # Right eye - small triangular mark (where lasers emanate)
    right_eye_x = cx + size * 0.14
    elements.append({
        "type": "polygon",
        "points": [
            [int(right_eye_x - size*0.035), int(eye_y)],
            [int(right_eye_x), int(eye_y + size*0.05)],
            [int(right_eye_x + size*0.035), int(eye_y)]
        ],
        "fill": "#2a2a2a"
    })
    
    # Tear drop below left eye  
    tear_x = cx - size * 0.1
    tear_y = cy + size * 0.15
    elements.append({
        "type": "ellipse",
        "cx": tear_x,
        "cy": tear_y,
        "rx": size * 0.022,
        "ry": size * 0.038,
        "fill": "#2a2a2a"
    })
    
    # Tiny nose detail
    elements.append({
        "type": "line",
        "x1": cx - size * 0.01,
        "y1": cy + size * 0.03,
        "x2": cx + size * 0.02,
        "y2": cy + size * 0.055,
        "stroke": "#2a2a2a",
        "stroke_width": 1
    })
    
    return elements

def create_laser_beams(start_x, start_y):
    """Create RGB laser beams - thin triangular beams"""
    elements = []
    
    # Colors and angles for each beam (top to bottom: red, green, cyan)
    beams = [
        ("#dd0000", -45),   # Red (top)
        ("#00cc00", -32),   # Green (middle)  
        ("#00c8c8", -19),   # Cyan (bottom)
    ]
    
    length = 220
    
    for color, angle_deg in beams:
        angle = math.radians(angle_deg)
        
        # End point
        end_x = start_x - length * math.cos(angle)
        end_y = start_y - length * math.sin(angle)
        
        # Beam spreads slightly
        spread = 12
        perp_angle = angle + math.pi/2
        
        points = [
            [int(start_x), int(start_y)],
            [int(end_x + spread * math.cos(perp_angle)), int(end_y + spread * math.sin(perp_angle))],
            [int(end_x - spread * math.cos(perp_angle)), int(end_y - spread * math.sin(perp_angle))]
        ]
        
        elements.append({
            "type": "polygon",
            "points": points,
            "fill": color
        })
    
    return elements

def create_trunk(start_x, start_y):
    """Create curled elephant trunk"""
    elements = []
    
    # Trunk curves down and curls inward at the end
    trunk_points = []
    
    # Generate trunk path
    for t in range(50):
        progress = t / 49
        
        # Main curve going down and slightly left
        x = start_x - progress * 50 - math.sin(progress * 1.5) * 30
        y = start_y + progress * 120
        
        # Tight curl at the end
        if progress > 0.65:
            curl_progress = (progress - 0.65) / 0.35
            curl_angle = curl_progress * math.pi * 1.8
            curl_radius = 25 * (1 - curl_progress * 0.3)
            x += math.sin(curl_angle) * curl_radius
            y -= (1 - math.cos(curl_angle)) * curl_radius * 0.6
        
        trunk_points.append((x, y))
    
    # Draw trunk with tapering width
    base_width = 16
    for i in range(len(trunk_points) - 1):
        x1, y1 = trunk_points[i]
        x2, y2 = trunk_points[i + 1]
        
        # Taper from base to tip
        taper = 1 - (i / len(trunk_points)) * 0.6
        width = max(3, int(base_width * taper))
        
        elements.append({
            "type": "line",
            "x1": int(x1), "y1": int(y1),
            "x2": int(x2), "y2": int(y2),
            "stroke": "#f0efe8",
            "stroke_width": width
        })
    
    # Texture lines across trunk
    for i in range(5, len(trunk_points) - 10, 8):
        x, y = trunk_points[i]
        taper = 1 - (i / len(trunk_points)) * 0.5
        line_len = 6 * taper
        elements.append({
            "type": "line",
            "x1": int(x - line_len), "y1": int(y),
            "x2": int(x + line_len), "y2": int(y + 1),
            "stroke": "#b8b8b0",
            "stroke_width": 1
        })
    
    return elements

def main():
    elements = []
    
    # 1. Dark background
    elements.append({
        "type": "rect",
        "x": 0, "y": 0,
        "width": WIDTH, "height": HEIGHT,
        "fill": "#1a1a1a"
    })
    
    # 2. Raindrops (background layer)
    elements.extend(create_raindrops())
    
    # 3. Elephant body
    body_cx = WIDTH * 0.6
    body_cy = HEIGHT * 0.55
    body_radius = 290
    
    # Body base
    elements.append({
        "type": "circle",
        "cx": body_cx,
        "cy": body_cy,
        "r": body_radius,
        "fill": "#1e1e1e"
    })
    
    # Scale pattern
    elements.extend(create_body_scales(body_cx, body_cy, body_radius))
    
    # 4. Face (positioned to overlap left edge of body slightly)
    face_cx = WIDTH * 0.30
    face_cy = HEIGHT * 0.38
    face_size = 135
    elements.extend(create_cloud_face(face_cx, face_cy, face_size))
    
    # 5. Laser beams (from right eye)
    laser_start_x = face_cx + face_size * 0.14
    laser_start_y = face_cy - face_size * 0.02
    elements.extend(create_laser_beams(laser_start_x, laser_start_y))
    
    # 6. Trunk (curves down from bottom of face)
    trunk_start_x = face_cx - face_size * 0.22
    trunk_start_y = face_cy + face_size * 0.42
    elements.extend(create_trunk(trunk_start_x, trunk_start_y))
    
    # 7. More raindrops in foreground
    for _ in range(40):
        x = random.randint(10, WIDTH-10)
        y = random.randint(10, HEIGHT-10)
        elements.append({
            "type": "ellipse",
            "cx": x, "cy": y,
            "rx": 2, "ry": 3.5,
            "fill": "#e8e8e8"
        })
    
    # Render
    print(f"Rendering {len(elements)} elements...")
    canvas = CanvasConfig(width=WIDTH, height=HEIGHT)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    
    output = Path(__file__).parent / "output" / "23_laser_elephant.png"
    img.save(output)
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
