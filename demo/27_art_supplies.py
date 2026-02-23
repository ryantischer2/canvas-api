#!/usr/bin/env python3
"""
Demo 27: Art Supplies - Pencil, Charcoal, Torn Paper, Arrows, Whiteboard, Chalkboard

Showcases the full hand-drawn toolkit with realistic artistic media.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig
import os

def create_art_supplies_demo():
    """Create a demo showing all the new art supply elements"""
    
    width, height = 1200, 900
    elements = []
    
    # Background - light gray
    elements.append({
        "type": "rect",
        "x": 0, "y": 0,
        "width": width, "height": height,
        "fill": "#e8e8e8"
    })
    
    # Title
    elements.append({
        "type": "text",
        "x": width // 2,
        "y": 30,
        "text": "Art Supplies Demo",
        "font_size": 36,
        "font": "Impact",
        "fill": "#333333",
        "align": "center"
    })
    
    # === SECTION 1: Pencil & Charcoal (left side) ===
    section_x = 50
    section_y = 90
    
    # Section label
    elements.append({
        "type": "text",
        "x": section_x + 100,
        "y": section_y,
        "text": "PENCIL & CHARCOAL",
        "font_size": 18,
        "font": "Helvetica-Bold",
        "fill": "#555555"
    })
    
    # Pencil strokes - various pressures
    pencil_y = section_y + 40
    elements.append({
        "type": "text",
        "x": section_x,
        "y": pencil_y,
        "text": "Pencil (light):",
        "font_size": 12,
        "fill": "#666666"
    })
    elements.append({
        "type": "pencil_brush",
        "x1": section_x + 100, "y1": pencil_y + 8,
        "x2": section_x + 280, "y2": pencil_y + 8,
        "width": 2,
        "pressure": 0.4,
        "color": "#444444"
    })
    
    elements.append({
        "type": "text",
        "x": section_x,
        "y": pencil_y + 30,
        "text": "Pencil (medium):",
        "font_size": 12,
        "fill": "#666666"
    })
    elements.append({
        "type": "pencil_brush",
        "x1": section_x + 100, "y1": pencil_y + 38,
        "x2": section_x + 280, "y2": pencil_y + 38,
        "width": 3,
        "pressure": 0.7,
        "color": "#333333"
    })
    
    elements.append({
        "type": "text",
        "x": section_x,
        "y": pencil_y + 60,
        "text": "Pencil (heavy):",
        "font_size": 12,
        "fill": "#666666"
    })
    elements.append({
        "type": "pencil_brush",
        "x1": section_x + 100, "y1": pencil_y + 68,
        "x2": section_x + 280, "y2": pencil_y + 68,
        "width": 4,
        "pressure": 0.95,
        "strokes": 3,
        "color": "#222222"
    })
    
    # Charcoal strokes
    charcoal_y = pencil_y + 100
    elements.append({
        "type": "text",
        "x": section_x,
        "y": charcoal_y,
        "text": "Charcoal (light):",
        "font_size": 12,
        "fill": "#666666"
    })
    elements.append({
        "type": "charcoal_brush",
        "x1": section_x + 100, "y1": charcoal_y + 8,
        "x2": section_x + 280, "y2": charcoal_y + 8,
        "width": 10,
        "pressure": 0.5,
        "chunky": 0.3
    })
    
    elements.append({
        "type": "text",
        "x": section_x,
        "y": charcoal_y + 35,
        "text": "Charcoal (heavy):",
        "font_size": 12,
        "fill": "#666666"
    })
    elements.append({
        "type": "charcoal_brush",
        "x1": section_x + 100, "y1": charcoal_y + 48,
        "x2": section_x + 280, "y2": charcoal_y + 48,
        "width": 15,
        "pressure": 0.9,
        "chunky": 0.7,
        "smudge": 0.5
    })
    
    # === SECTION 2: Torn Paper (center-left) ===
    torn_x = 50
    torn_y = 380
    
    elements.append({
        "type": "text",
        "x": torn_x + 80,
        "y": torn_y,
        "text": "TORN PAPER",
        "font_size": 18,
        "font": "Helvetica-Bold",
        "fill": "#555555"
    })
    
    # Torn paper with different edge configurations
    elements.append({
        "type": "torn_paper",
        "x": torn_x,
        "y": torn_y + 30,
        "width": 120,
        "height": 100,
        "color": "#fff8e7",
        "torn_edges": ["right", "bottom"],
        "tear_depth": 0.4,
        "shadow": True
    })
    
    elements.append({
        "type": "text",
        "x": torn_x + 15,
        "y": torn_y + 60,
        "text": "Note:\nMilk, eggs,\nbread",
        "font_size": 12,
        "fill": "#333333"
    })
    
    elements.append({
        "type": "torn_paper",
        "x": torn_x + 150,
        "y": torn_y + 50,
        "width": 140,
        "height": 80,
        "color": "#e7f0ff",
        "torn_edges": ["top", "left", "right", "bottom"],
        "tear_depth": 0.5,
        "roughness": 0.7
    })
    
    elements.append({
        "type": "text",
        "x": torn_x + 170,
        "y": torn_y + 75,
        "text": "Torn from\nnotebook",
        "font_size": 11,
        "fill": "#444444"
    })
    
    # === SECTION 3: Post-it Arrows (center) ===
    arrow_x = 360
    arrow_y = 90
    
    elements.append({
        "type": "text",
        "x": arrow_x + 60,
        "y": arrow_y,
        "text": "POST-IT ARROWS",
        "font_size": 18,
        "font": "Helvetica-Bold",
        "fill": "#555555"
    })
    
    # Sticky note with arrow pointing to it
    elements.append({
        "type": "sticky_note",
        "x": arrow_x + 100,
        "y": arrow_y + 40,
        "size": 100,
        "text": "Important!\nDon't forget\nthis!",
        "color": "yellow"
    })
    
    elements.append({
        "type": "postit_arrow",
        "x1": arrow_x + 20,
        "y1": arrow_y + 60,
        "x2": arrow_x + 95,
        "y2": arrow_y + 80,
        "color": "#e53935",
        "width": 3,
        "curve": 0.4,
        "head_size": 12,
        "wobble": 0.5
    })
    
    # Different arrow styles
    elements.append({
        "type": "text",
        "x": arrow_x,
        "y": arrow_y + 160,
        "text": "Filled:",
        "font_size": 11,
        "fill": "#666666"
    })
    elements.append({
        "type": "postit_arrow",
        "x1": arrow_x + 50,
        "y1": arrow_y + 165,
        "x2": arrow_x + 150,
        "y2": arrow_y + 165,
        "color": "#1e88e5",
        "style": "filled",
        "curve": 0.2
    })
    
    elements.append({
        "type": "text",
        "x": arrow_x,
        "y": arrow_y + 190,
        "text": "Open:",
        "font_size": 11,
        "fill": "#666666"
    })
    elements.append({
        "type": "postit_arrow",
        "x1": arrow_x + 50,
        "y1": arrow_y + 195,
        "x2": arrow_x + 150,
        "y2": arrow_y + 195,
        "color": "#43a047",
        "style": "open",
        "curve": -0.3
    })
    
    elements.append({
        "type": "text",
        "x": arrow_x,
        "y": arrow_y + 220,
        "text": "Double:",
        "font_size": 11,
        "fill": "#666666"
    })
    elements.append({
        "type": "postit_arrow",
        "x1": arrow_x + 50,
        "y1": arrow_y + 225,
        "x2": arrow_x + 150,
        "y2": arrow_y + 225,
        "color": "#8e24aa",
        "style": "double",
        "curve": 0
    })
    
    # === SECTION 4: Whiteboard (right side) ===
    wb_x = 620
    wb_y = 90
    
    elements.append({
        "type": "whiteboard",
        "x": wb_x,
        "y": wb_y,
        "width": 530,
        "height": 280,
        "frame": True,
        "tray": True,
        "content": [
            {"type": "text", "x": 20, "y": 20, "text": "Today's Agenda:", "color": "#2196f3", "size": 22},
            {"type": "text", "x": 30, "y": 55, "text": "1. Review designs", "color": "#333333", "size": 16},
            {"type": "text", "x": 30, "y": 80, "text": "2. API testing", "color": "#333333", "size": 16},
            {"type": "text", "x": 30, "y": 105, "text": "3. Deploy!", "color": "#e53935", "size": 16},
            {"type": "text", "x": 300, "y": 50, "text": "URGENT", "color": "#e53935", "size": 28},
            {"type": "text", "x": 300, "y": 100, "text": "Call client", "color": "#333333", "size": 14},
            {"type": "text", "x": 20, "y": 150, "text": "Notes:", "color": "#43a047", "size": 18},
            {"type": "text", "x": 30, "y": 180, "text": "• Use new API", "color": "#666666", "size": 14},
            {"type": "text", "x": 30, "y": 200, "text": "• Test edge cases", "color": "#666666", "size": 14},
        ]
    })
    
    # === SECTION 5: Chalkboard (bottom) ===
    chalk_x = 50
    chalk_y = 520
    
    elements.append({
        "type": "chalkboard",
        "x": chalk_x,
        "y": chalk_y,
        "width": 520,
        "height": 320,
        "color": "green",
        "frame": True,
        "dust": True,
        "eraser_marks": True,
        "content": [
            {"type": "text", "x": 30, "y": 30, "text": "LESSON 5: Canvas API", "color": "white", "size": 28},
            {"type": "text", "x": 40, "y": 80, "text": "Elements:", "color": "yellow", "size": 20},
            {"type": "text", "x": 60, "y": 115, "text": "• pencil_brush", "color": "white", "size": 16},
            {"type": "text", "x": 60, "y": 145, "text": "• charcoal_brush", "color": "white", "size": 16},
            {"type": "text", "x": 60, "y": 175, "text": "• torn_paper", "color": "white", "size": 16},
            {"type": "text", "x": 60, "y": 205, "text": "• chalkboard", "color": "pink", "size": 16},
            {"type": "text", "x": 300, "y": 80, "text": "Due: Monday", "color": "blue", "size": 18},
            {"type": "text", "x": 300, "y": 120, "text": "A+ work!", "color": "yellow", "size": 24},
        ]
    })
    
    # Black chalkboard variant
    elements.append({
        "type": "chalkboard",
        "x": 620,
        "y": 420,
        "width": 530,
        "height": 200,
        "color": "black",
        "frame": True,
        "content": [
            {"type": "text", "x": 30, "y": 30, "text": "BLACK CHALKBOARD", "color": "white", "size": 24},
            {"type": "text", "x": 30, "y": 80, "text": "E = mc²", "color": "yellow", "size": 36},
            {"type": "text", "x": 250, "y": 30, "text": "Math class", "color": "pink", "size": 18},
            {"type": "text", "x": 250, "y": 70, "text": "• Algebra", "color": "white", "size": 14},
            {"type": "text", "x": 250, "y": 95, "text": "• Geometry", "color": "white", "size": 14},
            {"type": "text", "x": 250, "y": 120, "text": "• Calculus", "color": "blue", "size": 14},
        ]
    })
    
    # Standalone chalk text
    elements.append({
        "type": "chalk_text",
        "x": 630,
        "y": 650,
        "text": "Chalk Text Effect",
        "color": "white",
        "size": 32,
        "roughness": 0.6
    })
    
    # Different chalk colors
    chalk_colors_y = 700
    for i, color in enumerate(["white", "yellow", "pink", "blue", "green", "orange"]):
        elements.append({
            "type": "chalk_text",
            "x": 630 + (i % 3) * 170,
            "y": chalk_colors_y + (i // 3) * 40,
            "text": color.upper(),
            "color": color,
            "size": 20,
            "roughness": 0.5
        })
    
    return elements

if __name__ == "__main__":
    elements = create_art_supplies_demo()
    
    request = DrawRequest(
        canvas=CanvasConfig(width=1200, height=900, background="#e8e8e8"),
        elements=elements
    )
    img = render_drawing(request)
    
    # Save outputs
    output_dir = os.path.dirname(__file__) + "/output"
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = f"{output_dir}/27_art_supplies.png"
    img.save(output_path)
    print(f"Saved: {output_path}")
    
    # Copy to workspace for easy viewing
    workspace_path = os.path.expanduser("~/.openclaw/workspace/art_supplies_demo.png")
    img.save(workspace_path)
    print(f"Saved: {workspace_path}")
