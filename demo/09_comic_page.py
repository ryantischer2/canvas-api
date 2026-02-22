#!/usr/bin/env python3
"""
Demo 11: Professional Comic Page
A polished, actually usable comic page layout with proper composition.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def create_pro_comic():
    """Create a professional-quality comic page"""
    
    W, H = 850, 1100
    margin = 25
    gutter = 12
    
    elements = [
        # === PAGE BACKGROUND ===
        {'type': 'rect', 'x': 0, 'y': 0, 'width': W, 'height': H, 'fill': '#f5f5f0'},
        
        # === PANEL 1: ESTABLISHING SHOT (Full width, top) ===
        # Panel frame
        {'type': 'rect', 'x': margin, 'y': margin, 'width': W - 2*margin, 'height': 260,
         'fill': '#000000', 'stroke': '#000000', 'stroke_width': 3},
        # Night sky
        {'type': 'gradient', 'x': margin + 3, 'y': margin + 3, 'width': W - 2*margin - 6, 'height': 180,
         'colors': ['#0d1b2a', '#1b263b', '#415a77'], 'angle': 180},
        # Stars
        {'type': 'circle', 'x': 100, 'y': 60, 'radius': 2, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 250, 'y': 80, 'radius': 1, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 400, 'y': 50, 'radius': 2, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 550, 'y': 90, 'radius': 1, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 700, 'y': 65, 'radius': 2, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 180, 'y': 100, 'radius': 1, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 620, 'y': 45, 'radius': 1, 'fill': '#ffffff'},
        # Moon
        {'type': 'circle', 'x': 720, 'y': 80, 'radius': 35, 'fill': '#e8e4d9'},
        {'type': 'circle', 'x': 730, 'y': 75, 'radius': 30, 'fill': '#0d1b2a'},  # Moon shadow
        # City skyline
        {'type': 'polygon', 'points': [
            [28, 285], [28, 220], [80, 220], [80, 180], [120, 180], [120, 200],
            [160, 200], [160, 160], [200, 160], [200, 190], [240, 190], [240, 140],
            [280, 140], [280, 170], [320, 170], [320, 150], [380, 150], [380, 130],
            [420, 130], [420, 160], [480, 160], [480, 180], [520, 180], [520, 120],
            [560, 120], [560, 150], [620, 150], [620, 170], [680, 170], [680, 140],
            [720, 140], [720, 190], [780, 190], [780, 210], [822, 210], [822, 285]
        ], 'fill': '#1b263b'},
        # Building windows (yellow lights)
        {'type': 'rect', 'x': 90, 'y': 190, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        {'type': 'rect', 'x': 170, 'y': 170, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        {'type': 'rect', 'x': 250, 'y': 155, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        {'type': 'rect', 'x': 390, 'y': 145, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        {'type': 'rect', 'x': 530, 'y': 135, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        {'type': 'rect', 'x': 690, 'y': 155, 'width': 8, 'height': 10, 'fill': '#ffd60a'},
        # Caption box
        {'type': 'rect', 'x': 40, 'y': 40, 'width': 220, 'height': 50, 
         'fill': '#fef3c7', 'stroke': '#000000', 'stroke_width': 1},
        {'type': 'text', 'x': 50, 'y': 58, 'text': 'MIDNIGHT.', 
         'font_size': 14, 'fill': '#000000'},
        {'type': 'text', 'x': 50, 'y': 78, 'text': 'THE CITY HOLDS ITS BREATH.', 
         'font_size': 12, 'fill': '#333333'},
        
        # === PANEL 2: CHARACTER INTRO (Left, medium) ===
        {'type': 'rect', 'x': margin, 'y': 300, 'width': 380, 'height': 240,
         'fill': '#1a1a2e', 'stroke': '#000000', 'stroke_width': 3},
        # Gradient atmosphere
        {'type': 'gradient', 'x': margin + 3, 'y': 303, 'width': 374, 'height': 234,
         'colors': ['#16213e', '#1a1a2e'], 'angle': 180},
        # Character silhouette
        {'type': 'ellipse', 'x': 140, 'y': 360, 'width': 120, 'height': 150, 'fill': '#0d0d1a'},
        # Glowing eyes
        {'type': 'ellipse', 'x': 170, 'y': 400, 'width': 25, 'height': 12, 'fill': '#00d4ff'},
        {'type': 'ellipse', 'x': 220, 'y': 400, 'width': 25, 'height': 12, 'fill': '#00d4ff'},
        {'type': 'circle', 'x': 182, 'y': 406, 'radius': 3, 'fill': '#ffffff'},
        {'type': 'circle', 'x': 232, 'y': 406, 'radius': 3, 'fill': '#ffffff'},
        # Thought bubble
        {'type': 'ellipse', 'x': 260, 'y': 340, 'width': 120, 'height': 60, 
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'circle', 'x': 255, 'y': 410, 'radius': 8, 'fill': '#ffffff', 'stroke': '#000000'},
        {'type': 'circle', 'x': 245, 'y': 440, 'radius': 5, 'fill': '#ffffff', 'stroke': '#000000'},
        {'type': 'text', 'x': 320, 'y': 340, 'text': 'They think', 'font_size': 13, 
         'fill': '#000000', 'align': 'center'},
        {'type': 'text', 'x': 320, 'y': 358, 'text': "I'm gone...", 'font_size': 13, 
         'fill': '#000000', 'align': 'center'},
        
        # === PANEL 3: REACTION (Right, small) ===  
        {'type': 'rect', 'x': 420, 'y': 300, 'width': 405, 'height': 115,
         'fill': '#2d3436', 'stroke': '#000000', 'stroke_width': 3},
        # Character (scared civilian)
        {'type': 'circle', 'x': 500, 'y': 360, 'radius': 30, 'fill': '#ffeaa7'},  # Head
        {'type': 'circle', 'x': 490, 'y': 355, 'radius': 6, 'fill': '#ffffff'},  # Eye
        {'type': 'circle', 'x': 510, 'y': 355, 'radius': 6, 'fill': '#ffffff'},  # Eye
        {'type': 'circle', 'x': 490, 'y': 355, 'radius': 3, 'fill': '#000000'},  # Pupil
        {'type': 'circle', 'x': 510, 'y': 355, 'radius': 3, 'fill': '#000000'},  # Pupil
        {'type': 'ellipse', 'x': 490, 'y': 375, 'width': 20, 'height': 12, 'fill': '#000000'},  # Mouth (gasp)
        # Speech bubble
        {'type': 'ellipse', 'x': 600, 'y': 340, 'width': 180, 'height': 55,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'polygon', 'points': [[590, 365], [560, 360], [580, 390]], 'fill': '#ffffff'},
        {'type': 'line', 'x1': 590, 'y1': 365, 'x2': 560, 'y2': 360, 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'text', 'x': 690, 'y': 340, 'text': 'W-WHO ARE', 'font_size': 14, 
         'fill': '#000000', 'align': 'center'},
        {'type': 'text', 'x': 690, 'y': 358, 'text': 'YOU?!', 'font_size': 16, 
         'fill': '#000000', 'align': 'center'},
        
        # === PANEL 4: ACTION (Right, medium) ===
        {'type': 'rect', 'x': 420, 'y': 425, 'width': 405, 'height': 115,
         'fill': '#c0392b', 'stroke': '#000000', 'stroke_width': 3},
        # Speed lines
        {'type': 'line', 'x1': 420, 'y1': 430, 'x2': 600, 'y2': 480, 'stroke': '#e74c3c', 'stroke_width': 2},
        {'type': 'line', 'x1': 420, 'y1': 450, 'x2': 580, 'y2': 490, 'stroke': '#e74c3c', 'stroke_width': 2},
        {'type': 'line', 'x1': 420, 'y1': 470, 'x2': 560, 'y2': 500, 'stroke': '#e74c3c', 'stroke_width': 2},
        {'type': 'line', 'x1': 420, 'y1': 490, 'x2': 540, 'y2': 510, 'stroke': '#e74c3c', 'stroke_width': 2},
        {'type': 'line', 'x1': 420, 'y1': 510, 'x2': 520, 'y2': 525, 'stroke': '#e74c3c', 'stroke_width': 2},
        # Impact star
        {'type': 'star', 'x': 650, 'y': 440, 'size': 100, 'points_count': 8, 'fill': '#ffd60a'},
        # Sound effect
        {'type': 'comic_text', 'x': 700, 'y': 480, 'text': 'WHAM!',
         'font_size': 36, 'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 3, 'align': 'center'},
        
        # === PANEL 5: DIALOGUE (Bottom left) ===
        {'type': 'rect', 'x': margin, 'y': 555, 'width': 260, 'height': 200,
         'fill': '#dfe6e9', 'stroke': '#000000', 'stroke_width': 3},
        # Two characters
        {'type': 'circle', 'x': 90, 'y': 680, 'radius': 35, 'fill': '#74b9ff'},  # Hero
        {'type': 'rect', 'x': 65, 'y': 715, 'width': 50, 'height': 35, 'fill': '#0984e3'},
        {'type': 'circle', 'x': 200, 'y': 690, 'radius': 30, 'fill': '#fd79a8'},  # Civilian
        {'type': 'rect', 'x': 180, 'y': 720, 'width': 40, 'height': 30, 'fill': '#e84393'},
        # Speech bubbles
        {'type': 'ellipse', 'x': 60, 'y': 590, 'width': 130, 'height': 55,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'polygon', 'points': [[90, 640], [95, 665], [110, 645]], 'fill': '#ffffff'},
        {'type': 'text', 'x': 125, 'y': 585, 'text': "You're safe", 'font_size': 12, 
         'fill': '#000000', 'align': 'center'},
        {'type': 'text', 'x': 125, 'y': 602, 'text': 'now.', 'font_size': 12, 
         'fill': '#000000', 'align': 'center'},
        {'type': 'ellipse', 'x': 155, 'y': 665, 'width': 100, 'height': 40,
         'fill': '#ffffff', 'stroke': '#000000', 'stroke_width': 2},
        {'type': 'polygon', 'points': [[190, 700], [195, 720], [205, 705]], 'fill': '#ffffff'},
        {'type': 'text', 'x': 205, 'y': 665, 'text': 'Thank you!', 'font_size': 11, 
         'fill': '#000000', 'align': 'center'},
        
        # === PANEL 6: DRAMATIC EXIT (Bottom center/right) ===
        {'type': 'rect', 'x': 300, 'y': 555, 'width': 525, 'height': 200,
         'fill': '#2d3436', 'stroke': '#000000', 'stroke_width': 3},
        # Dramatic gradient
        {'type': 'gradient', 'x': 303, 'y': 558, 'width': 519, 'height': 194,
         'colors': ['#6c5ce7', '#a29bfe', '#fd79a8'], 'angle': 0},
        # Silhouette on rooftop
        {'type': 'rect', 'x': 303, 'y': 680, 'width': 519, 'height': 72, 'fill': '#1a1a2e'},
        # Hero silhouette
        {'type': 'polygon', 'points': [[500, 620], [480, 680], [520, 680]], 'fill': '#0d0d1a'},  # Body
        {'type': 'circle', 'x': 500, 'y': 605, 'radius': 18, 'fill': '#0d0d1a'},  # Head
        {'type': 'polygon', 'points': [[485, 630], [440, 660], [480, 650]], 'fill': '#0d0d1a'},  # Cape
        # Caption
        {'type': 'rect', 'x': 550, 'y': 700, 'width': 250, 'height': 45,
         'fill': '#fef3c7', 'stroke': '#000000', 'stroke_width': 1},
        {'type': 'text', 'x': 560, 'y': 718, 'text': '"THE CITY NEEDS A', 'font_size': 11, 'fill': '#000000'},
        {'type': 'text', 'x': 560, 'y': 735, 'text': 'GUARDIAN. I WILL BE THAT."', 'font_size': 11, 'fill': '#000000'},
        
        # === FOOTER ===
        {'type': 'rect', 'x': margin, 'y': 770, 'width': W - 2*margin, 'height': 305,
         'fill': '#1a1a2e', 'stroke': '#000000', 'stroke_width': 3},
        # Dramatic wide shot
        {'type': 'gradient', 'x': margin + 3, 'y': 773, 'width': W - 2*margin - 6, 'height': 230,
         'colors': ['#0d1b2a', '#1b263b', '#415a77', '#778da9'], 'angle': 180},
        # Large moon
        {'type': 'circle', 'x': 425, 'y': 850, 'radius': 80, 'fill': '#e8e4d9'},
        # Hero silhouette in moonlight
        {'type': 'polygon', 'points': [[400, 880], [360, 1000], [440, 1000]], 'fill': '#0d0d1a'},
        {'type': 'circle', 'x': 400, 'y': 860, 'radius': 25, 'fill': '#0d0d1a'},
        {'type': 'polygon', 'points': [[375, 890], [300, 950], [370, 930]], 'fill': '#0d0d1a'},  # Cape flowing
        # "TO BE CONTINUED" text
        {'type': 'text', 'x': 700, 'y': 1020, 'text': 'TO BE CONTINUED...', 
         'font_size': 18, 'fill': '#ffffff'},
        
        # === PAGE NUMBER ===
        {'type': 'text', 'x': W // 2, 'y': H - 20, 'text': '— 1 —',
         'font_size': 14, 'fill': '#666666', 'align': 'center'},
    ]
    
    return {
        'canvas': {'width': W, 'height': H, 'background': '#f5f5f0'},
        'elements': elements
    }


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("Creating professional comic page...\n")
    
    drawing = create_pro_comic()
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/09_comic_page.png')
    print("✅ output/09_comic_page.png")
    
    print("\n🎨 Professional comic page created!")


if __name__ == '__main__':
    main()
