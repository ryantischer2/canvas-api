#!/usr/bin/env python3
"""
Demo 11: Dog Hero Comic Page
A complete, production-ready comic book page featuring a heroic dog.
8-panel layout with dynamic composition and professional storytelling.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def draw_dog_silhouette(x, y, scale=1.0, facing="right", pose="standing"):
    """Generate elements for a dog silhouette"""
    elements = []
    s = scale
    flip = -1 if facing == "left" else 1
    
    if pose == "standing":
        # Body
        elements.append({'type': 'ellipse', 'x': x, 'y': y, 'width': 80*s, 'height': 50*s, 'fill': '#2c1810'})
        # Head
        elements.append({'type': 'circle', 'x': x + (60*s*flip), 'y': y - 15*s, 'radius': 25*s, 'fill': '#2c1810'})
        # Ears
        elements.append({'type': 'triangle', 'x': x + (45*s*flip), 'y': y - 50*s, 'size': 20*s, 'fill': '#2c1810'})
        elements.append({'type': 'triangle', 'x': x + (65*s*flip), 'y': y - 50*s, 'size': 20*s, 'fill': '#2c1810'})
        # Snout
        elements.append({'type': 'ellipse', 'x': x + (75*s*flip), 'y': y - 10*s, 'width': 25*s, 'height': 15*s, 'fill': '#3d2317'})
        # Eye
        elements.append({'type': 'circle', 'x': x + (55*s*flip), 'y': y - 20*s, 'radius': 5*s, 'fill': '#ffffff'})
        elements.append({'type': 'circle', 'x': x + (57*s*flip), 'y': y - 20*s, 'radius': 3*s, 'fill': '#000000'})
        # Legs
        elements.append({'type': 'rect', 'x': x - 25*s, 'y': y + 20*s, 'width': 12*s, 'height': 35*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 5*s, 'y': y + 20*s, 'width': 12*s, 'height': 35*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 35*s, 'y': y + 20*s, 'width': 12*s, 'height': 35*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 55*s, 'y': y + 20*s, 'width': 12*s, 'height': 35*s, 'fill': '#2c1810'})
        # Tail
        elements.append({'type': 'arc', 'x': x - 40*s, 'y': y - 10*s, 'width': 30*s, 'height': 40*s, 
                        'start': 180, 'end': 270, 'stroke': '#2c1810', 'stroke_width': int(8*s)})
    
    elif pose == "running":
        # Body (stretched)
        elements.append({'type': 'ellipse', 'x': x, 'y': y, 'width': 100*s, 'height': 40*s, 'fill': '#2c1810'})
        # Head
        elements.append({'type': 'circle', 'x': x + (80*s*flip), 'y': y - 10*s, 'radius': 22*s, 'fill': '#2c1810'})
        # Ears (flying back)
        elements.append({'type': 'ellipse', 'x': x + (50*s*flip), 'y': y - 25*s, 'width': 25*s, 'height': 12*s, 'fill': '#2c1810'})
        # Snout
        elements.append({'type': 'ellipse', 'x': x + (95*s*flip), 'y': y - 5*s, 'width': 22*s, 'height': 12*s, 'fill': '#3d2317'})
        # Eye
        elements.append({'type': 'circle', 'x': x + (78*s*flip), 'y': y - 15*s, 'radius': 4*s, 'fill': '#ffffff'})
        # Legs (extended)
        elements.append({'type': 'line', 'x1': x - 20*s, 'y1': y + 15*s, 'x2': x - 50*s, 'y2': y + 45*s, 
                        'stroke': '#2c1810', 'stroke_width': int(10*s)})
        elements.append({'type': 'line', 'x1': x + 10*s, 'y1': y + 15*s, 'x2': x - 10*s, 'y2': y + 50*s, 
                        'stroke': '#2c1810', 'stroke_width': int(10*s)})
        elements.append({'type': 'line', 'x1': x + 50*s, 'y1': y + 15*s, 'x2': x + 80*s, 'y2': y + 45*s, 
                        'stroke': '#2c1810', 'stroke_width': int(10*s)})
        elements.append({'type': 'line', 'x1': x + 70*s, 'y1': y + 15*s, 'x2': x + 100*s, 'y2': y + 40*s, 
                        'stroke': '#2c1810', 'stroke_width': int(10*s)})
        # Tail (streaming)
        elements.append({'type': 'line', 'x1': x - 40*s, 'y1': y, 'x2': x - 70*s, 'y2': y - 20*s, 
                        'stroke': '#2c1810', 'stroke_width': int(8*s)})
    
    elif pose == "sitting":
        # Body
        elements.append({'type': 'ellipse', 'x': x, 'y': y, 'width': 60*s, 'height': 70*s, 'fill': '#2c1810'})
        # Head
        elements.append({'type': 'circle', 'x': x + (20*s*flip), 'y': y - 50*s, 'radius': 28*s, 'fill': '#2c1810'})
        # Ears
        elements.append({'type': 'triangle', 'x': x + (5*s*flip), 'y': y - 85*s, 'size': 22*s, 'fill': '#2c1810'})
        elements.append({'type': 'triangle', 'x': x + (30*s*flip), 'y': y - 85*s, 'size': 22*s, 'fill': '#2c1810'})
        # Snout
        elements.append({'type': 'ellipse', 'x': x + (40*s*flip), 'y': y - 45*s, 'width': 22*s, 'height': 14*s, 'fill': '#3d2317'})
        # Eyes
        elements.append({'type': 'circle', 'x': x + (15*s*flip), 'y': y - 55*s, 'radius': 6*s, 'fill': '#ffffff'})
        elements.append({'type': 'circle', 'x': x + (17*s*flip), 'y': y - 55*s, 'radius': 3*s, 'fill': '#000000'})
        # Front legs
        elements.append({'type': 'rect', 'x': x - 15*s, 'y': y + 30*s, 'width': 14*s, 'height': 30*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 15*s, 'y': y + 30*s, 'width': 14*s, 'height': 30*s, 'fill': '#2c1810'})
    
    elif pose == "heroic":
        # Heroic standing pose with cape
        # Body
        elements.append({'type': 'ellipse', 'x': x, 'y': y, 'width': 70*s, 'height': 55*s, 'fill': '#2c1810'})
        # Cape
        elements.append({'type': 'polygon', 'points': [
            [x - 20*s, y - 10*s], [x - 60*s, y + 60*s], [x - 30*s, y + 70*s], 
            [x + 10*s, y + 60*s], [x + 20*s, y + 10*s]
        ], 'fill': '#c0392b'})
        # Head (looking up heroically)
        elements.append({'type': 'circle', 'x': x + (50*s*flip), 'y': y - 25*s, 'radius': 28*s, 'fill': '#2c1810'})
        # Ears
        elements.append({'type': 'triangle', 'x': x + (35*s*flip), 'y': y - 60*s, 'size': 22*s, 'fill': '#2c1810'})
        elements.append({'type': 'triangle', 'x': x + (55*s*flip), 'y': y - 60*s, 'size': 22*s, 'fill': '#2c1810'})
        # Snout
        elements.append({'type': 'ellipse', 'x': x + (70*s*flip), 'y': y - 20*s, 'width': 25*s, 'height': 15*s, 'fill': '#3d2317'})
        # Determined eye
        elements.append({'type': 'circle', 'x': x + (48*s*flip), 'y': y - 30*s, 'radius': 6*s, 'fill': '#ffffff'})
        elements.append({'type': 'circle', 'x': x + (50*s*flip), 'y': y - 30*s, 'radius': 4*s, 'fill': '#4a90d9'})
        # Legs
        elements.append({'type': 'rect', 'x': x - 20*s, 'y': y + 25*s, 'width': 14*s, 'height': 40*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 5*s, 'y': y + 25*s, 'width': 14*s, 'height': 40*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 40*s, 'y': y + 25*s, 'width': 14*s, 'height': 40*s, 'fill': '#2c1810'})
        elements.append({'type': 'rect', 'x': x + 60*s, 'y': y + 25*s, 'width': 14*s, 'height': 40*s, 'fill': '#2c1810'})
    
    return elements


def create_dog_hero_comic():
    """Create the full dog hero comic page"""
    
    W, H = 850, 1200
    margin = 20
    gutter = 10
    
    elements = [
        # === PAGE BACKGROUND ===
        {'type': 'rect', 'x': 0, 'y': 0, 'width': W, 'height': H, 'fill': '#f8f5f0'},
        
        # === TITLE BANNER ===
        {'type': 'rect', 'x': 0, 'y': 0, 'width': W, 'height': 70, 'fill': '#c0392b'},
        {'type': 'comic_text', 'x': W//2, 'y': 45, 'text': 'BARK KNIGHT',
         'font_size': 42, 'fill': '#ffd700', 'stroke': '#000000', 'stroke_width': 3, 'align': 'center'},
        {'type': 'text', 'x': W//2, 'y': 62, 'text': 'THE GOODEST BOY',
         'font_size': 14, 'fill': '#ffffff', 'align': 'center'},
        
        # === PANEL 1: ESTABLISHING SHOT (Full width) ===
        {'type': 'rect', 'x': margin, 'y': 80, 'width': W - 2*margin, 'height': 200,
         'fill': '#1a1a2e', 'stroke': '#000000', 'stroke_width': 3},
        # Sunset sky
        {'type': 'gradient', 'x': margin+3, 'y': 83, 'width': W - 2*margin - 6, 'height': 120,
         'colors': ['#ff6b35', '#f7c59f', '#efefd0'], 'angle': 180},
        # City silhouette
        {'type': 'polygon', 'points': [
            [23, 277], [23, 200], [80, 200], [80, 170], [130, 170], [130, 190],
            [180, 190], [180, 150], [230, 150], [230, 180], [300, 180], [300, 140],
            [350, 140], [350, 170], [420, 170], [420, 130], [470, 130], [470, 160],
            [540, 160], [540, 180], [600, 180], [600, 150], [670, 150], [670, 175],
            [750, 175], [750, 195], [827, 195], [827, 277]
        ], 'fill': '#2d3436'},
        # Dog on rooftop
    ]
    elements.extend(draw_dog_silhouette(700, 170, scale=0.8, facing="left", pose="heroic"))
    elements.extend([
        # Caption
        {'type': 'rect', 'x': 35, 'y': 95, 'width': 240, 'height': 55,
         'fill': '#fef3c7', 'stroke': '#000000', 'stroke_width': 1},
        {'type': 'text', 'x': 45, 'y': 115, 'text': 'EVERY NIGHT, HE WATCHES.', 'font_size': 12, 'fill': '#000'},
        {'type': 'text', 'x': 45, 'y': 135, 'text': 'EVERY NIGHT, HE PROTECTS.', 'font_size': 12, 'fill': '#000'},
        
        # === PANEL 2: THE CALL (Left) ===
        {'type': 'rect', 'x': margin, 'y': 290, 'width': 400, 'height': 180,
         'fill': '#34495e', 'stroke': '#000000', 'stroke_width': 3},
        # Indoor scene - dog bed
        {'type': 'rect', 'x': margin+3, 'y': 390, 'width': 394, 'height': 77, 'fill': '#2c3e50'},
        {'type': 'ellipse', 'x': 80, 'y': 400, 'width': 120, 'height': 50, 'fill': '#8e44ad'},
    ])
    elements.extend(draw_dog_silhouette(120, 380, scale=0.7, facing="right", pose="sitting"))
    elements.extend([
        # Sound effect
        {'type': 'comic_text', 'x': 300, 'y': 340, 'text': 'AROOO!',
         'font_size': 32, 'fill': '#e74c3c', 'stroke': '#ffffff', 'stroke_width': 2},
        # Thought bubble
        {'type': 'ellipse', 'x': 220, 'y': 400, 'width': 150, 'height': 50,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'circle', 'x': 180, 'y': 420, 'radius': 8, 'fill': '#ffffff', 'stroke': '#000'},
        {'type': 'circle', 'x': 165, 'y': 435, 'radius': 5, 'fill': '#ffffff', 'stroke': '#000'},
        {'type': 'text', 'x': 295, 'y': 405, 'text': 'Trouble...', 'font_size': 14, 'fill': '#000', 'align': 'center'},
        
        # === PANEL 3: ACTION (Right) ===
        {'type': 'rect', 'x': 430, 'y': 290, 'width': 400, 'height': 180,
         'fill': '#27ae60', 'stroke': '#000000', 'stroke_width': 3},
        # Park at night
        {'type': 'gradient', 'x': 433, 'y': 293, 'width': 394, 'height': 100,
         'colors': ['#1a1a2e', '#2d3436'], 'angle': 180},
        # Trees
        {'type': 'triangle', 'x': 480, 'y': 340, 'size': 80, 'fill': '#1e3d2f'},
        {'type': 'triangle', 'x': 750, 'y': 350, 'size': 70, 'fill': '#1e3d2f'},
        # Ground
        {'type': 'rect', 'x': 433, 'y': 410, 'width': 394, 'height': 57, 'fill': '#27ae60'},
    ])
    elements.extend(draw_dog_silhouette(600, 390, scale=0.9, facing="right", pose="running"))
    elements.extend([
        # Speed lines
        {'type': 'line', 'x1': 450, 'y1': 380, 'x2': 550, 'y2': 390, 'stroke': '#ffffff40', 'stroke_width': 3},
        {'type': 'line', 'x1': 460, 'y1': 400, 'x2': 540, 'y2': 405, 'stroke': '#ffffff40', 'stroke_width': 3},
        {'type': 'line', 'x1': 455, 'y1': 420, 'x2': 530, 'y2': 415, 'stroke': '#ffffff40', 'stroke_width': 3},
        
        # === PANEL 4: CONFRONTATION (Full width, dramatic) ===
        {'type': 'rect', 'x': margin, 'y': 480, 'width': W - 2*margin, 'height': 200,
         'fill': '#2c3e50', 'stroke': '#000000', 'stroke_width': 3},
        # Alley background
        {'type': 'gradient', 'x': margin+3, 'y': 483, 'width': W - 2*margin - 6, 'height': 194,
         'colors': ['#1a1a2e', '#2c3e50', '#34495e'], 'angle': 180},
        # Brick wall hints
        {'type': 'rect', 'x': 30, 'y': 500, 'width': 150, 'height': 170, 'fill': '#4a3728'},
        {'type': 'rect', 'x': 670, 'y': 500, 'width': 150, 'height': 170, 'fill': '#4a3728'},
    ])
    # Scared cat (the one in trouble)
    elements.extend([
        {'type': 'ellipse', 'x': 200, 'y': 600, 'width': 35, 'height': 25, 'fill': '#f39c12'},  # Cat body
        {'type': 'circle', 'x': 230, 'y': 590, 'radius': 15, 'fill': '#f39c12'},  # Cat head
        {'type': 'triangle', 'x': 218, 'y': 565, 'size': 12, 'fill': '#f39c12'},  # Ear
        {'type': 'triangle', 'x': 232, 'y': 565, 'size': 12, 'fill': '#f39c12'},  # Ear
    ])
    elements.extend(draw_dog_silhouette(550, 580, scale=1.0, facing="left", pose="heroic"))
    # Menacing raccoon silhouettes
    elements.extend([
        {'type': 'circle', 'x': 350, 'y': 620, 'radius': 25, 'fill': '#1a1a1a'},
        {'type': 'circle', 'x': 400, 'y': 630, 'radius': 22, 'fill': '#1a1a1a'},
        {'type': 'circle', 'x': 450, 'y': 620, 'radius': 25, 'fill': '#1a1a1a'},
        # Glowing eyes
        {'type': 'circle', 'x': 345, 'y': 615, 'radius': 4, 'fill': '#ff0000'},
        {'type': 'circle', 'x': 355, 'y': 615, 'radius': 4, 'fill': '#ff0000'},
        {'type': 'circle', 'x': 395, 'y': 625, 'radius': 4, 'fill': '#ff0000'},
        {'type': 'circle', 'x': 405, 'y': 625, 'radius': 4, 'fill': '#ff0000'},
        {'type': 'circle', 'x': 445, 'y': 615, 'radius': 4, 'fill': '#ff0000'},
        {'type': 'circle', 'x': 455, 'y': 615, 'radius': 4, 'fill': '#ff0000'},
        # Speech bubble from dog
        {'type': 'ellipse', 'x': 550, 'y': 510, 'width': 200, 'height': 50,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'polygon', 'points': [[580, 555], [560, 575], [610, 560]], 'fill': '#ffffff'},
        {'type': 'line', 'x1': 580, 'y1': 555, 'x2': 560, 'y2': 575, 'stroke': '#000', 'stroke_width': 2},
        {'type': 'text', 'x': 650, 'y': 540, 'text': "BACK OFF.", 'font_size': 18, 'fill': '#000', 'align': 'center'},
        
        # === PANEL 5: THE BARK (Left bottom) ===
        {'type': 'rect', 'x': margin, 'y': 690, 'width': 280, 'height': 180,
         'fill': '#e74c3c', 'stroke': '#000000', 'stroke_width': 3},
        # Action zoom
        {'type': 'gradient', 'x': margin+3, 'y': 693, 'width': 274, 'height': 174,
         'colors': ['#c0392b', '#e74c3c', '#f39c12'], 'angle': 45},
        # Speed lines radiating
        {'type': 'line', 'x1': 160, 'y1': 780, 'x2': 30, 'y2': 700, 'stroke': '#ffffff60', 'stroke_width': 4},
        {'type': 'line', 'x1': 160, 'y1': 780, 'x2': 50, 'y2': 800, 'stroke': '#ffffff60', 'stroke_width': 4},
        {'type': 'line', 'x1': 160, 'y1': 780, 'x2': 280, 'y2': 700, 'stroke': '#ffffff60', 'stroke_width': 4},
        {'type': 'line', 'x1': 160, 'y1': 780, 'x2': 290, 'y2': 850, 'stroke': '#ffffff60', 'stroke_width': 4},
    ])
    elements.extend(draw_dog_silhouette(100, 760, scale=0.8, facing="right", pose="standing"))
    elements.extend([
        # WOOF text
        {'type': 'comic_text', 'x': 160, 'y': 730, 'text': 'WOOF!',
         'font_size': 48, 'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 4, 'align': 'center'},
        
        # === PANEL 6: RACCOONS FLEE (Right bottom) ===
        {'type': 'rect', 'x': 310, 'y': 690, 'width': 260, 'height': 180,
         'fill': '#2c3e50', 'stroke': '#000000', 'stroke_width': 3},
        # Scared raccoons running
        {'type': 'circle', 'x': 380, 'y': 780, 'radius': 20, 'fill': '#555'},
        {'type': 'circle', 'x': 450, 'y': 790, 'radius': 18, 'fill': '#555'},
        {'type': 'circle', 'x': 510, 'y': 775, 'radius': 20, 'fill': '#555'},
        # Motion lines
        {'type': 'line', 'x1': 350, 'y1': 780, 'x2': 320, 'y2': 780, 'stroke': '#ffffff40', 'stroke_width': 3},
        {'type': 'line', 'x1': 420, 'y1': 790, 'x2': 380, 'y2': 785, 'stroke': '#ffffff40', 'stroke_width': 3},
        {'type': 'line', 'x1': 480, 'y1': 775, 'x2': 450, 'y2': 780, 'stroke': '#ffffff40', 'stroke_width': 3},
        # SFX
        {'type': 'comic_text', 'x': 440, 'y': 730, 'text': 'SCATTER!',
         'font_size': 24, 'fill': '#f39c12', 'stroke': '#000', 'stroke_width': 2, 'align': 'center'},
        
        # === PANEL 7: GRATITUDE (Far right bottom) ===
        {'type': 'rect', 'x': 580, 'y': 690, 'width': 250, 'height': 180,
         'fill': '#9b59b6', 'stroke': '#000000', 'stroke_width': 3},
        # Soft purple glow
        {'type': 'gradient', 'x': 583, 'y': 693, 'width': 244, 'height': 174,
         'colors': ['#8e44ad', '#9b59b6', '#a569bd'], 'angle': 180},
    ])
    # Cat and dog together
    elements.extend([
        {'type': 'ellipse', 'x': 650, 'y': 800, 'width': 35, 'height': 25, 'fill': '#f39c12'},  # Cat
        {'type': 'circle', 'x': 680, 'y': 790, 'radius': 15, 'fill': '#f39c12'},
    ])
    elements.extend(draw_dog_silhouette(720, 780, scale=0.6, facing="left", pose="sitting"))
    elements.extend([
        # Heart
        {'type': 'text', 'x': 700, 'y': 740, 'text': '❤', 'font_size': 28, 'fill': '#e74c3c'},
        # Speech from cat
        {'type': 'ellipse', 'x': 620, 'y': 730, 'width': 90, 'height': 40,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'text', 'x': 665, 'y': 735, 'text': 'Thank you!', 'font_size': 11, 'fill': '#000', 'align': 'center'},
        
        # === PANEL 8: OUTRO (Full width footer) ===
        {'type': 'rect', 'x': margin, 'y': 880, 'width': W - 2*margin, 'height': 180,
         'fill': '#1a1a2e', 'stroke': '#000000', 'stroke_width': 3},
        # Dawn sky
        {'type': 'gradient', 'x': margin+3, 'y': 883, 'width': W - 2*margin - 6, 'height': 100,
         'colors': ['#1a1a2e', '#2d3436', '#4a69bd', '#f39c12'], 'angle': 180},
        # Rooftop silhouette
        {'type': 'rect', 'x': margin+3, 'y': 980, 'width': W - 2*margin - 6, 'height': 77, 'fill': '#1a1a2e'},
    ])
    elements.extend(draw_dog_silhouette(400, 950, scale=1.0, facing="right", pose="heroic"))
    elements.extend([
        # Closing caption
        {'type': 'rect', 'x': 520, 'y': 1000, 'width': 280, 'height': 50,
         'fill': '#fef3c7', 'stroke': '#000000', 'stroke_width': 1},
        {'type': 'text', 'x': 530, 'y': 1018, 'text': '"A HERO DOESN\'T NEED WORDS.', 'font_size': 11, 'fill': '#000'},
        {'type': 'text', 'x': 530, 'y': 1035, 'text': 'JUST A GOOD HEART... AND A LOUD BARK."', 'font_size': 11, 'fill': '#000'},
        
        # === FOOTER ===
        {'type': 'rect', 'x': 0, 'y': 1070, 'width': W, 'height': 130, 'fill': '#c0392b'},
        {'type': 'text', 'x': W//2, 'y': 1130, 'text': 'TO BE CONTINUED...',
         'font_size': 24, 'fill': '#ffd700', 'align': 'center'},
        {'type': 'text', 'x': W//2, 'y': 1160, 'text': '— 1 —',
         'font_size': 14, 'fill': '#ffffff', 'align': 'center'},
    ])
    
    return {
        'canvas': {'width': W, 'height': H, 'background': '#f8f5f0'},
        'elements': elements
    }


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("🐕 Creating Dog Hero Comic Page...\n")
    
    drawing = create_dog_hero_comic()
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/11_comic_dog_hero.png')
    print("✅ Saved output/11_comic_dog_hero.png")
    
    print("\n🎨 Dog hero comic complete!")


if __name__ == '__main__':
    main()
