#!/usr/bin/env python3
"""
Demo 22: BARK KNIGHT Comic - FIXED VERSION

Fixes:
- Title properly positioned
- Speech bubbles sized correctly
- Text not cut off
- Better layout spacing
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

# Configuration
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 1200

# Colors
DARK_BLUE = "#1a2744"
GOLD = "#d4a012"
WHITE = "#ffffff"
BLACK = "#000000"
RED = "#cc0000"

# Panel paths (use existing generated panels)
PANELS_DIR = Path(__file__).parent / "output" / "bark_knight_panels"

# Panel content - simplified to fit
PANEL_CONTENT = {
    "panel1": {
        "speech": "The city needs me.\nI will not fail.",
    },
    "panel2": {
        "caption": "High above the city...",
        "speech": "Found it!",
    },
    "panel3": {
        "sfx": "CRASH!",
        "speech": "Your terror\nends NOW!",
    },
    "panel4": {
        "caption": "And so the Bark Knight watches over his city...",
    },
}


def create_speech_bubble(x: int, y: int, text: str, tail_dir: str = "bottom-left", 
                         max_width: int = 180) -> list:
    """Create a properly sized speech bubble with visible text"""
    lines = text.split('\n')
    max_line_len = max(len(line) for line in lines)
    
    # Calculate bubble size - make it bigger to fit text
    bubble_w = min(max_width, max(120, max_line_len * 9 + 50))
    bubble_h = len(lines) * 22 + 35
    
    elements = []
    
    # Use rounded rectangle instead of ellipse for better text fit
    elements.append({
        "type": "rect",
        "x": x,
        "y": y,
        "width": bubble_w,
        "height": bubble_h,
        "rx": 15,
        "fill": WHITE,
        "stroke": BLACK,
        "stroke_width": 2
    })
    
    # Tail pointing to speaker
    if tail_dir == "bottom-left":
        tail_points = [
            [x + 20, y + bubble_h - 2],
            [x + 40, y + bubble_h - 2],
            [x + 10, y + bubble_h + 20]
        ]
    elif tail_dir == "bottom-right":
        tail_points = [
            [x + bubble_w - 40, y + bubble_h - 2],
            [x + bubble_w - 20, y + bubble_h - 2],
            [x + bubble_w - 10, y + bubble_h + 20]
        ]
    else:
        tail_points = [
            [x + 20, y + 2],
            [x + 40, y + 2],
            [x + 10, y - 18]
        ]
    
    elements.append({
        "type": "polygon",
        "points": tail_points,
        "fill": WHITE,
        "stroke": BLACK,
        "stroke_width": 2
    })
    
    # Cover the line where tail meets bubble
    elements.append({
        "type": "rect",
        "x": tail_points[0][0],
        "y": y + bubble_h - 4 if "bottom" in tail_dir else y,
        "width": tail_points[1][0] - tail_points[0][0],
        "height": 6,
        "fill": WHITE
    })
    
    # Text lines centered in bubble
    text_start_y = y + 22
    for line in lines:
        elements.append({
            "type": "text",
            "text": line,
            "x": x + bubble_w // 2,
            "y": text_start_y,
            "font_size": 14,
            "font_family": "Arial",
            "fill": BLACK,
            "align": "center"
        })
        text_start_y += 20
    
    return elements, bubble_w, bubble_h


def create_caption_box(x: int, y: int, width: int, text: str, style: str = "narration") -> list:
    """Create a narrative caption box"""
    elements = []
    
    # Calculate height based on text
    height = 32
    
    if style == "narration":
        # Dark semi-transparent box at bottom
        elements.append({
            "type": "rect",
            "x": x, "y": y,
            "width": width, "height": height,
            "fill": "rgba(0, 0, 0, 0.75)",
            "rx": 3
        })
        elements.append({
            "type": "text",
            "text": text,
            "x": x + 8,
            "y": y + 21,
            "font_size": 11,
            "font_family": "Georgia",
            "fill": WHITE
        })
    else:
        # Light box at top
        elements.append({
            "type": "rect",
            "x": x, "y": y,
            "width": width, "height": height,
            "fill": "#f5f5dc",
            "stroke": BLACK,
            "stroke_width": 1
        })
        elements.append({
            "type": "text",
            "text": text,
            "x": x + 8,
            "y": y + 20,
            "font_size": 12,
            "font_family": "Georgia",
            "fill": BLACK
        })
    
    return elements


def create_sfx(x: int, y: int, text: str) -> list:
    """Create comic sound effect with starburst"""
    import math
    elements = []
    
    # Starburst
    cx, cy = x + 45, y + 30
    points = []
    for i in range(16):
        angle = (i * 22.5) * math.pi / 180
        r = 55 if i % 2 == 0 else 30
        px = cx + r * math.cos(angle)
        py = cy + r * math.sin(angle)
        points.append([int(px), int(py)])
    
    elements.append({
        "type": "polygon",
        "points": points,
        "fill": "#ffcc00",
        "stroke": RED,
        "stroke_width": 3
    })
    
    # SFX text
    elements.append({
        "type": "text",
        "text": text,
        "x": cx,
        "y": cy + 8,
        "font_size": 24,
        "font_family": "Impact",
        "fill": RED,
        "align": "center"
    })
    
    return elements


def compose_comic():
    """Compose the fixed comic page"""
    elements = []
    
    # Layout constants
    margin = 15
    gap = 8
    header_h = 60  # Increased for title
    footer_h = 50
    
    # =========== BACKGROUND ===========
    elements.append({
        "type": "rect",
        "x": 0, "y": 0,
        "width": CANVAS_WIDTH, "height": CANVAS_HEIGHT,
        "fill": DARK_BLUE
    })
    
    # =========== HEADER ===========
    # Title - positioned properly with 3D effect
    elements.append({
        "type": "text_3d",
        "text": "BARK KNIGHT",
        "x": margin + 5,
        "y": 38,
        "font_size": 34,
        "font_family": "Impact",
        "fill": GOLD,
        "extrude_color": "#8b6914",
        "depth": 3,
        "outlines": [{"color": "#000000", "width": 1}]
    })
    
    # Issue number - left aligned from right edge
    elements.append({
        "type": "text",
        "text": "ISSUE #1",
        "x": CANVAS_WIDTH - margin - 70,
        "y": 38,
        "font_size": 16,
        "font_family": "Arial",
        "fill": WHITE
    })
    
    # =========== PANEL LAYOUT ===========
    content_top = header_h
    content_bottom = CANVAS_HEIGHT - footer_h
    content_h = content_bottom - content_top
    
    # Row heights
    row1_h = int(content_h * 0.27)
    row2_h = int(content_h * 0.34)
    row3_h = content_h - row1_h - row2_h - gap * 2
    
    panel_w_half = (CANVAS_WIDTH - margin * 2 - gap) // 2
    panel_w_full = CANVAS_WIDTH - margin * 2
    
    row1_y = content_top
    row2_y = row1_y + row1_h + gap
    row3_y = row2_y + row2_h + gap
    
    # =========== PANEL 1 (Top Left) ===========
    p1_x, p1_y = margin, row1_y
    p1_w, p1_h = panel_w_half, row1_h
    
    panel1_path = PANELS_DIR / "panel1.png"
    if panel1_path.exists():
        elements.append({
            "type": "image",
            "src": str(panel1_path.resolve()),
            "x": p1_x, "y": p1_y,
            "width": p1_w, "height": p1_h,
            "fit": "cover"
        })
    
    elements.append({
        "type": "rect",
        "x": p1_x, "y": p1_y, "width": p1_w, "height": p1_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    # Speech bubble - bottom of panel (inside panel bounds)
    bubble1, bw1, bh1 = create_speech_bubble(
        p1_x + 20, p1_y + p1_h - 90,
        PANEL_CONTENT["panel1"]["speech"], "bottom-left"
    )
    elements.extend(bubble1)
    
    # =========== PANEL 2 (Top Right) ===========
    p2_x, p2_y = margin + panel_w_half + gap, row1_y
    p2_w, p2_h = panel_w_half, row1_h
    
    panel2_path = PANELS_DIR / "panel2.png"
    if panel2_path.exists():
        elements.append({
            "type": "image",
            "src": str(panel2_path.resolve()),
            "x": p2_x, "y": p2_y,
            "width": p2_w, "height": p2_h,
            "fit": "cover"
        })
    
    elements.append({
        "type": "rect",
        "x": p2_x, "y": p2_y, "width": p2_w, "height": p2_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    # Caption at top
    cap2 = create_caption_box(p2_x + 5, p2_y + 5, p2_w - 10, 
                               PANEL_CONTENT["panel2"]["caption"], "top")
    elements.extend(cap2)
    
    # Speech bubble - far enough from edge
    bubble2, bw2, bh2 = create_speech_bubble(
        p2_x + p2_w - 150, p2_y + p2_h - 70,
        PANEL_CONTENT["panel2"]["speech"], "bottom-right", max_width=130
    )
    elements.extend(bubble2)
    
    # =========== PANEL 3 (Wide Middle) ===========
    p3_x, p3_y = margin, row2_y
    p3_w, p3_h = panel_w_full, row2_h
    
    panel3_path = PANELS_DIR / "panel3.png"
    if panel3_path.exists():
        elements.append({
            "type": "image",
            "src": str(panel3_path.resolve()),
            "x": p3_x, "y": p3_y,
            "width": p3_w, "height": p3_h,
            "fit": "cover"
        })
    
    elements.append({
        "type": "rect",
        "x": p3_x, "y": p3_y, "width": p3_w, "height": p3_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    # SFX starburst
    sfx3 = create_sfx(p3_x + 10, p3_y + 10, PANEL_CONTENT["panel3"]["sfx"])
    elements.extend(sfx3)
    
    # Speech bubble - positioned fully inside panel
    bubble3, bw3, bh3 = create_speech_bubble(
        p3_x + p3_w - 235, p3_y + p3_h // 2 - 40,
        PANEL_CONTENT["panel3"]["speech"], "bottom-left", max_width=220
    )
    elements.extend(bubble3)
    
    # =========== PANEL 4 (Bottom Left) ===========
    p4_x, p4_y = margin, row3_y
    p4_w, p4_h = panel_w_half, row3_h
    
    panel4_path = PANELS_DIR / "panel4.png"
    if panel4_path.exists():
        elements.append({
            "type": "image",
            "src": str(panel4_path.resolve()),
            "x": p4_x, "y": p4_y,
            "width": p4_w, "height": p4_h,
            "fit": "cover"
        })
    
    elements.append({
        "type": "rect",
        "x": p4_x, "y": p4_y, "width": p4_w, "height": p4_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    # Narration caption at bottom
    cap4 = create_caption_box(p4_x + 5, p4_y + p4_h - 37, p4_w - 10,
                               PANEL_CONTENT["panel4"]["caption"], "narration")
    elements.extend(cap4)
    
    # =========== PANEL 5 (To Be Continued) ===========
    p5_x, p5_y = margin + panel_w_half + gap, row3_y
    p5_w, p5_h = panel_w_half, row3_h
    
    # Pattern background
    elements.append({
        "type": "rect",
        "x": p5_x, "y": p5_y, "width": p5_w, "height": p5_h,
        "fill": "#1e3a5f"
    })
    
    # Dot pattern (fewer dots for performance)
    for dy in range(0, p5_h, 12):
        for dx in range(0, p5_w, 12):
            elements.append({
                "type": "circle",
                "cx": p5_x + dx + 6,
                "cy": p5_y + dy + 6,
                "r": 1.5,
                "fill": "#2a4a6f"
            })
    
    elements.append({
        "type": "rect",
        "x": p5_x, "y": p5_y, "width": p5_w, "height": p5_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    # "To Be Continued" text
    elements.append({
        "type": "text",
        "text": "TO BE CONTINUED",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 - 35,
        "font_size": 26,
        "font_family": "Impact",
        "fill": GOLD,
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "NEXT ISSUE:",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 + 5,
        "font_size": 14,
        "font_family": "Arial",
        "fill": WHITE,
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "THE CAT BURGLAR",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 + 35,
        "font_size": 20,
        "font_family": "Impact",
        "fill": "#ff6b6b",
        "align": "center"
    })
    
    # =========== FOOTER ===========
    elements.append({
        "type": "text",
        "text": "BARK KNIGHT #1 - CREATED WITH STABLEHORDE + OPENCLAW CANVAS API",
        "x": CANVAS_WIDTH // 2,
        "y": CANVAS_HEIGHT - 30,
        "font_size": 10,
        "font_family": "Arial",
        "fill": "#888888",
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "© 2026 RYAN TISCHER - ALL RIGHTS RESERVED",
        "x": CANVAS_WIDTH // 2,
        "y": CANVAS_HEIGHT - 15,
        "font_size": 9,
        "font_family": "Arial",
        "fill": "#666666",
        "align": "center"
    })
    
    # =========== RENDER ===========
    print(f"Compositing {len(elements)} elements...")
    
    canvas = CanvasConfig(width=CANVAS_WIDTH, height=CANVAS_HEIGHT, background=DARK_BLUE)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    
    output_path = Path(__file__).parent / "output" / "22_bark_knight_fixed.png"
    img.save(str(output_path))
    print(f"✅ Saved {output_path}")
    
    return str(output_path)


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🐕 BARK KNIGHT - FIXED VERSION\n')
    
    # Check if panels exist
    if not PANELS_DIR.exists():
        print(f"⚠️  Panel directory not found: {PANELS_DIR}")
        print("   Run 13_bark_knight_comic.py first to generate panels")
        return
    
    compose_comic()
    print('\n✨ Done!')


if __name__ == '__main__':
    main()
