#!/usr/bin/env python3
"""
Demo 13: BARK KNIGHT Comic - AI-Generated Panel Art with Canvas API Composition

This demo shows the hybrid workflow:
1. Generate panel artwork using AI (Stablehorde - free distributed SD)
2. Composite final comic page using Canvas API with borders, speech bubbles, captions

The result is a production-ready comic book page featuring a heroic dog.
"""

import sys
import os
import urllib.request
import urllib.parse
import json
import time
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

# ============================================================================
# CONFIGURATION
# ============================================================================

OUTPUT_DIR = Path(__file__).parent / "output"
PANELS_DIR = OUTPUT_DIR / "bark_knight_panels"
FINAL_OUTPUT = OUTPUT_DIR / "13_bark_knight_comic.png"

# Comic dimensions
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 1200

# Colors
DARK_BLUE = "#1a2744"
GOLD = "#d4a012"
WHITE = "#ffffff"
BLACK = "#000000"
RED = "#cc0000"

# Panel prompts for AI generation (max 576x576 for free tier)
PANEL_PROMPTS = {
    "panel1": {
        "prompt": "comic book art, heroic German Shepherd dog wearing red superhero cape, muscular stance, determined expression, dramatic lighting, dark city background, detailed fur, masterpiece, best quality",
        "width": 512,
        "height": 512,
        "speech": "The city needs me.\nI cannot fail them.",
    },
    "panel2": {
        "prompt": "comic book art, German Shepherd superhero dog leaping through night sky over city skyline, red cape flowing dramatically, dynamic action pose, moonlit cityscape, masterpiece, best quality",
        "width": 512,
        "height": 512,
        "caption": "HIGH\nABOVE\nTHE\nCITY...",
        "speech": "There! The hideout!",
    },
    "panel3": {
        "prompt": "comic book art, German Shepherd superhero dog bursting through brick wall, debris flying, confronting scared raccoon villains, dramatic impact scene, red cape billowing, masterpiece, best quality",
        "width": 576,
        "height": 512,  # Slightly wider for action panel, still within free tier
        "sfx": "CRASH!",
        "speech": "YOUR REIGN OF TERROR\nENDS NOW!",
    },
    "panel4": {
        "prompt": "comic book art, German Shepherd superhero dog standing heroically on rooftop, red cape flowing, golden sunset behind, city skyline silhouette, triumphant pose, masterpiece, best quality",
        "width": 512,
        "height": 512,
        "caption": "And so the Bark Knight watches over his city once more...",
    },
}

# ============================================================================
# IMAGE GENERATION VIA STABLEHORDE
# ============================================================================

STABLEHORDE_API = "https://stablehorde.net/api/v2"
# Anonymous API key (limited but free)
ANON_KEY = "0000000000"


def submit_generation(prompt: str, width: int, height: int) -> str:
    """Submit an image generation request to Stablehorde, returns job ID"""
    url = f"{STABLEHORDE_API}/generate/async"
    
    payload = {
        "prompt": prompt,
        "params": {
            "width": width,
            "height": height,
            "steps": 25,
            "cfg_scale": 7.5,
            "sampler_name": "k_euler_a",
            "n": 1,
        },
        "nsfw": False,
        "trusted_workers": False,
        "slow_workers": True,
        "models": ["Deliberate"],  # Good for stylized art
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, method='POST')
    req.add_header('Content-Type', 'application/json')
    req.add_header('apikey', ANON_KEY)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
        return result.get('id')
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"      API Error: {e.code} - {error_body}")
        raise


def check_generation(job_id: str) -> dict:
    """Check status of a generation job"""
    url = f"{STABLEHORDE_API}/generate/check/{job_id}"
    req = urllib.request.Request(url)
    
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode('utf-8'))


def get_generation(job_id: str) -> bytes:
    """Get the completed generation result (downloads image from URL)"""
    url = f"{STABLEHORDE_API}/generate/status/{job_id}"
    req = urllib.request.Request(url)
    
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
    
    if result.get('generations'):
        img_url = result['generations'][0].get('img')
        if img_url and img_url.startswith('http'):
            # Download image from URL
            img_req = urllib.request.Request(img_url, headers={'User-Agent': 'BarkKnight/1.0'})
            with urllib.request.urlopen(img_req, timeout=60) as img_response:
                return img_response.read()
        elif img_url:
            # Legacy base64 format
            import base64
            return base64.b64decode(img_url)
    return None


def generate_panel_image(prompt: str, output_path: Path, width: int = 512, height: int = 512) -> bool:
    """Generate a single panel image using Stablehorde"""
    
    if output_path.exists():
        print(f"  ⏭️  Panel exists, skipping: {output_path.name}")
        return True
    
    print(f"  🎨 Generating {output_path.name} ({width}x{height})...")
    
    try:
        # Submit job
        job_id = submit_generation(prompt, width, height)
        if not job_id:
            print(f"  ❌ Failed to submit job")
            return False
        
        print(f"      Job ID: {job_id}")
        
        # Poll for completion (max 5 minutes)
        for i in range(60):
            time.sleep(5)
            status = check_generation(job_id)
            
            queue_pos = status.get('queue_position', '?')
            wait_time = status.get('wait_time', '?')
            done = status.get('done', False)
            
            print(f"      Queue: {queue_pos}, ETA: {wait_time}s, Done: {done}")
            
            if done:
                break
        
        # Get result
        img_data = get_generation(job_id)
        if not img_data or len(img_data) < 1000:
            print(f"  ❌ No valid image returned")
            return False
        
        # Save image (might be WebP, convert to PNG)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Check if WebP and convert to PNG using PIL
        if img_data[:4] == b'RIFF':
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(img_data))
            img.save(output_path, 'PNG')
        else:
            output_path.write_bytes(img_data)
        
        print(f"  ✅ Saved: {output_path.name}")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        return False


def generate_all_panels() -> dict:
    """Generate all panel images, returns dict of panel_name -> path (absolute)"""
    print("\n📷 PHASE 1: Generating AI Panel Art via Stablehorde")
    print("=" * 50)
    print("  ℹ️  Using free distributed Stable Diffusion network")
    print("  ℹ️  This may take a few minutes depending on queue...\n")
    
    PANELS_DIR.mkdir(parents=True, exist_ok=True)
    panel_paths = {}
    
    for i, (panel_name, config) in enumerate(PANEL_PROMPTS.items()):
        # Add delay between requests to avoid rate limiting
        if i > 0:
            print("  ⏳ Waiting 10s between requests to avoid rate limits...")
            time.sleep(10)
        
        output_path = PANELS_DIR / f"{panel_name}.png"
        success = generate_panel_image(
            config["prompt"],
            output_path,
            config.get("width", 512),
            config.get("height", 512)
        )
        if success:
            # Use absolute path for Canvas API
            panel_paths[panel_name] = str(output_path.resolve())
        else:
            print(f"  ⚠️  Will use placeholder for {panel_name}")
            panel_paths[panel_name] = None
    
    return panel_paths


# ============================================================================
# COMIC COMPOSITION WITH CANVAS API
# ============================================================================

def create_speech_bubble(x: int, y: int, text: str, tail_dir: str = "bottom-left") -> list:
    """Create a speech bubble with text"""
    lines = text.split('\n')
    max_line = max(len(line) for line in lines)
    bubble_w = max(200, min(400, max_line * 14 + 60))
    bubble_h = max(75, len(lines) * 32 + 35)
    
    elements = []
    
    # Bubble background
    elements.append({
        "type": "ellipse",
        "cx": x + bubble_w // 2,
        "cy": y + bubble_h // 2,
        "rx": bubble_w // 2,
        "ry": bubble_h // 2,
        "fill": WHITE,
        "stroke": BLACK,
        "stroke_width": 2
    })
    
    # Tail
    if tail_dir == "bottom-left":
        tail_points = [
            [x + 20, y + bubble_h - 5],
            [x + 40, y + bubble_h - 5],
            [x + 10, y + bubble_h + 20]
        ]
    elif tail_dir == "bottom-right":
        tail_points = [
            [x + bubble_w - 40, y + bubble_h - 5],
            [x + bubble_w - 20, y + bubble_h - 5],
            [x + bubble_w - 10, y + bubble_h + 20]
        ]
    else:
        tail_points = [
            [x + 20, y + 5],
            [x + 40, y + 5],
            [x + 10, y - 15]
        ]
    
    elements.append({
        "type": "polygon",
        "points": tail_points,
        "fill": WHITE,
        "stroke": BLACK,
        "stroke_width": 2
    })
    
    # Cover tail base
    elements.append({
        "type": "rect",
        "x": tail_points[0][0] - 2,
        "y": y + bubble_h // 2,
        "width": tail_points[1][0] - tail_points[0][0] + 4,
        "height": bubble_h // 2,
        "fill": WHITE
    })
    
    # Text - comic style font, larger size
    text_y = y + 26
    for line in lines:
        elements.append({
            "type": "text",
            "text": line.upper(),  # Comics use uppercase
            "x": x + 12,
            "y": text_y,
            "font_size": 18,
            "font_family": "Comic Sans MS",
            "font_weight": "bold",
            "fill": BLACK,
            "align": "center",
            "max_width": bubble_w - 24
        })
        text_y += 28
    
    return elements


def create_caption_box(x: int, y: int, width: int, text: str, style: str = "narration") -> list:
    """Create a narrative caption box"""
    elements = []
    
    if style == "narration":
        elements.append({
            "type": "rect",
            "x": x,
            "y": y,
            "width": width,
            "height": 35,
            "fill": "rgba(0, 0, 0, 0.7)",
            "rx": 3
        })
        elements.append({
            "type": "text",
            "text": text,
            "x": x + 10,
            "y": y + 23,
            "font_size": 13,
            "font_family": "Georgia",
            "font_style": "italic",
            "fill": WHITE
        })
    else:
        # "top" style - compact centered box using text_box element
        lines = text.split('\n')
        box_w = 75
        box_h = len(lines) * 15 + 8
        box_x = x + 3  # Minimal margin from panel edge
        box_y = y + 3
        
        elements.append({
            "type": "text_box",
            "x": box_x,
            "y": box_y,
            "width": box_w,
            "height": box_h,
            "text": text,
            "font_size": 12,
            "font_family": "Comic Sans MS",
            "fill": BLACK,
            "bg": "#f5f5dc",
            "stroke": BLACK,
            "stroke_width": 1,
            "valign": "center"
        })
    
    return elements


def create_sfx(x: int, y: int, text: str) -> list:
    """Create comic sound effect text with starburst"""
    import math
    elements = []
    
    # Larger starburst background
    cx, cy = x + 55, y + 40
    points = []
    for i in range(16):
        angle = (i * 22.5) * math.pi / 180
        r = 70 if i % 2 == 0 else 40
        px = cx + r * math.cos(angle)
        py = cy + r * math.sin(angle)
        points.append([int(px), int(py)])
    
    elements.append({
        "type": "polygon",
        "points": points,
        "fill": "#ffcc00",
        "stroke": RED,
        "stroke_width": 4
    })
    
    # Bold SFX text
    elements.append({
        "type": "text",
        "text": text,
        "x": cx,
        "y": cy + 12,
        "font_size": 32,
        "font_family": "Impact",
        "font_weight": "bold",
        "fill": RED,
        "align": "center",
        "outline": {"color": "#000000", "width": 2}
    })
    
    return elements


def compose_comic(panel_paths: dict) -> None:
    """Compose the final comic page using Canvas API"""
    print("\n🎬 PHASE 2: Compositing Comic Page")
    print("=" * 50)
    
    elements = []
    
    # Margins and spacing
    margin = 15
    panel_gap = 8
    header_h = 70  # More space for title
    footer_h = 45
    
    # =========== BACKGROUND ===========
    elements.append({
        "type": "rect",
        "x": 0, "y": 0,
        "width": CANVAS_WIDTH, "height": CANVAS_HEIGHT,
        "fill": DARK_BLUE
    })
    
    # =========== HEADER ===========
    # Title with comic styling - centered in header area
    elements.append({
        "type": "text",
        "text": "BARK KNIGHT",
        "x": CANVAS_WIDTH // 2,
        "y": 15,
        "font_size": 40,
        "font_family": "Impact",
        "font_weight": "bold",
        "fill": GOLD,
        "align": "center",
        "outline": {"color": "#000000", "width": 3}
    })
    
    # Issue number - top right (give more margin)
    elements.append({
        "type": "text",
        "text": "ISSUE #1",
        "x": CANVAS_WIDTH - margin - 70,
        "y": 25,
        "font_size": 18,
        "font_family": "Arial",
        "font_weight": "bold",
        "fill": WHITE
    })
    
    # =========== PANEL LAYOUT ===========
    content_top = header_h + 5
    content_bottom = CANVAS_HEIGHT - footer_h
    content_height = content_bottom - content_top
    
    row1_h = int(content_height * 0.28)
    row2_h = int(content_height * 0.32)
    row3_h = content_height - row1_h - row2_h - panel_gap * 2
    
    panel_width_half = (CANVAS_WIDTH - margin * 2 - panel_gap) // 2
    panel_width_full = CANVAS_WIDTH - margin * 2
    
    row1_y = content_top
    row2_y = row1_y + row1_h + panel_gap
    row3_y = row2_y + row2_h + panel_gap
    
    # =========== ROW 1: Two panels ===========
    p1_x, p1_y = margin, row1_y
    p1_w, p1_h = panel_width_half, row1_h
    
    if panel_paths.get("panel1"):
        elements.append({
            "type": "image",
            "src": panel_paths["panel1"],
            "x": p1_x, "y": p1_y,
            "width": p1_w, "height": p1_h,
            "fit": "cover"
        })
    else:
        elements.append({"type": "rect", "x": p1_x, "y": p1_y, "width": p1_w, "height": p1_h, "fill": "#2a3a5f"})
    elements.append({
        "type": "rect",
        "x": p1_x, "y": p1_y, "width": p1_w, "height": p1_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    # Speech bubble for panel 1
    bubble1 = create_speech_bubble(p1_x + 30, p1_y + p1_h - 90, PANEL_PROMPTS["panel1"]["speech"], "bottom-left")
    elements.extend(bubble1)
    
    p2_x, p2_y = margin + panel_width_half + panel_gap, row1_y
    p2_w, p2_h = panel_width_half, row1_h
    
    if panel_paths.get("panel2"):
        elements.append({
            "type": "image",
            "src": panel_paths["panel2"],
            "x": p2_x, "y": p2_y,
            "width": p2_w, "height": p2_h,
            "fit": "cover"
        })
    else:
        elements.append({"type": "rect", "x": p2_x, "y": p2_y, "width": p2_w, "height": p2_h, "fill": "#2a3a5f"})
    elements.append({
        "type": "rect",
        "x": p2_x, "y": p2_y, "width": p2_w, "height": p2_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    cap2 = create_caption_box(p2_x + 2, p2_y + 2, p2_w - 10, PANEL_PROMPTS["panel2"]["caption"], "top")
    elements.extend(cap2)
    bubble2 = create_speech_bubble(p2_x + p2_w - 280, p2_y + p2_h - 90, PANEL_PROMPTS["panel2"]["speech"], "bottom-right")
    elements.extend(bubble2)
    
    # =========== ROW 2: Wide action panel ===========
    p3_x, p3_y = margin, row2_y
    p3_w, p3_h = panel_width_full, row2_h
    
    if panel_paths.get("panel3"):
        elements.append({
            "type": "image",
            "src": panel_paths["panel3"],
            "x": p3_x, "y": p3_y,
            "width": p3_w, "height": p3_h,
            "fit": "cover"
        })
    else:
        elements.append({"type": "rect", "x": p3_x, "y": p3_y, "width": p3_w, "height": p3_h, "fill": "#2a3a5f"})
    elements.append({
        "type": "rect",
        "x": p3_x, "y": p3_y, "width": p3_w, "height": p3_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    sfx3 = create_sfx(p3_x + 15, p3_y + 15, PANEL_PROMPTS["panel3"]["sfx"])
    elements.extend(sfx3)
    bubble3 = create_speech_bubble(p3_x + p3_w - 300, p3_y + 60, PANEL_PROMPTS["panel3"]["speech"], "bottom-left")
    elements.extend(bubble3)
    
    # =========== ROW 3: Two panels ===========
    p4_x, p4_y = margin, row3_y
    p4_w, p4_h = panel_width_half, row3_h
    
    if panel_paths.get("panel4"):
        elements.append({
            "type": "image",
            "src": panel_paths["panel4"],
            "x": p4_x, "y": p4_y,
            "width": p4_w, "height": p4_h,
            "fit": "cover"
        })
    else:
        elements.append({"type": "rect", "x": p4_x, "y": p4_y, "width": p4_w, "height": p4_h, "fill": "#2a3a5f"})
    elements.append({
        "type": "rect",
        "x": p4_x, "y": p4_y, "width": p4_w, "height": p4_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    cap4 = create_caption_box(p4_x + 5, p4_y + p4_h - 40, p4_w - 10, PANEL_PROMPTS["panel4"]["caption"], "narration")
    elements.extend(cap4)
    
    # Panel 5 - To Be Continued
    p5_x, p5_y = margin + panel_width_half + panel_gap, row3_y
    p5_w, p5_h = panel_width_half, row3_h
    
    elements.append({"type": "rect", "x": p5_x, "y": p5_y, "width": p5_w, "height": p5_h, "fill": "#1e3a5f"})
    
    for dy in range(0, p5_h, 8):
        for dx in range(0, p5_w, 8):
            elements.append({
                "type": "circle",
                "cx": p5_x + dx + 4,
                "cy": p5_y + dy + 4,
                "r": 1,
                "fill": "#2a4a6f"
            })
    
    elements.append({
        "type": "rect",
        "x": p5_x, "y": p5_y, "width": p5_w, "height": p5_h,
        "fill": "none", "stroke": BLACK, "stroke_width": 3
    })
    
    elements.append({
        "type": "text",
        "text": "TO BE CONTINUED",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 - 30,
        "font_size": 24,
        "font_family": "Impact",
        "fill": GOLD,
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "NEXT ISSUE:",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 + 10,
        "font_size": 14,
        "font_family": "Arial",
        "fill": WHITE,
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "THE CAT BURGLAR",
        "x": p5_x + p5_w // 2,
        "y": p5_y + p5_h // 2 + 40,
        "font_size": 18,
        "font_family": "Impact",
        "fill": "#ff6b6b",
        "align": "center"
    })
    
    # =========== FOOTER ===========
    footer_y = CANVAS_HEIGHT - footer_h + 10
    
    elements.append({
        "type": "text",
        "text": "BARK KNIGHT #1 - CREATED WITH STABLEHORDE + OPENCLAW CANVAS API",
        "x": CANVAS_WIDTH // 2,
        "y": footer_y + 12,
        "font_size": 10,
        "font_family": "Arial",
        "fill": "#888888",
        "align": "center"
    })
    elements.append({
        "type": "text",
        "text": "© 2026 RYAN TISCHER - ALL RIGHTS RESERVED",
        "x": CANVAS_WIDTH // 2,
        "y": footer_y + 28,
        "font_size": 9,
        "font_family": "Arial",
        "fill": "#666666",
        "align": "center"
    })
    
    # =========== RENDER ===========
    print(f"  📦 Compositing {len(elements)} elements...")
    
    canvas = CanvasConfig(width=CANVAS_WIDTH, height=CANVAS_HEIGHT, background=DARK_BLUE)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save(str(FINAL_OUTPUT))
    print(f"  ✅ Comic saved to: {FINAL_OUTPUT}")
    
    return img


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "=" * 60)
    print("  🐕 BARK KNIGHT: THE GOODEST BOY - Comic Generator")
    print("  Hybrid AI Image Gen + Canvas API Composition")
    print("=" * 60)
    
    # Phase 1: Generate panel images
    panel_paths = generate_all_panels()
    
    # Check if we have panels
    valid_panels = sum(1 for p in panel_paths.values() if p is not None)
    print(f"\n  Generated {valid_panels}/4 panels successfully")
    
    # Phase 2: Compose the comic (even with placeholders)
    compose_comic(panel_paths)
    
    print("\n" + "=" * 60)
    print("  🎉 BARK KNIGHT comic generation complete!")
    print(f"  📁 Panels: {PANELS_DIR}")
    print(f"  📄 Final: {FINAL_OUTPUT}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
