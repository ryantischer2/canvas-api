#!/usr/bin/env python3
"""
Demo 12: Album/Podcast Covers & Infographics
Professional cover art and data visualization.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def podcast_cover(title, subtitle, episode_num=None):
    """Podcast cover art (1400x1400 for Apple Podcasts)"""
    
    elements = [
        # Background gradient
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': 1400, 'height': 1400,
         'colors': ['#1a1a2e', '#16213e', '#0f3460'], 'angle': 135},
        
        # Abstract wave pattern
        {'type': 'ellipse', 'x': -200, 'y': 800, 'width': 1000, 'height': 800, 'fill': '#e9456015'},
        {'type': 'ellipse', 'x': 600, 'y': -200, 'width': 1200, 'height': 900, 'fill': '#00d4ff10'},
        
        # Microphone icon (simplified)
        {'type': 'rect', 'x': 620, 'y': 350, 'width': 160, 'height': 280, 
         'fill': '#e94560', 'corner_radius': 80},
        {'type': 'rect', 'x': 680, 'y': 630, 'width': 40, 'height': 100, 'fill': '#e94560'},
        {'type': 'rect', 'x': 620, 'y': 730, 'width': 160, 'height': 20, 
         'fill': '#e94560', 'corner_radius': 10},
        # Mic details
        {'type': 'rect', 'x': 660, 'y': 400, 'width': 80, 'height': 8, 'fill': '#1a1a2e'},
        {'type': 'rect', 'x': 660, 'y': 430, 'width': 80, 'height': 8, 'fill': '#1a1a2e'},
        {'type': 'rect', 'x': 660, 'y': 460, 'width': 80, 'height': 8, 'fill': '#1a1a2e'},
        
        # Sound waves
        {'type': 'arc', 'x': 450, 'y': 400, 'width': 100, 'height': 200, 
         'start': 270, 'end': 90, 'stroke': '#00d4ff40', 'stroke_width': 4},
        {'type': 'arc', 'x': 400, 'y': 350, 'width': 150, 'height': 300, 
         'start': 270, 'end': 90, 'stroke': '#00d4ff30', 'stroke_width': 4},
        {'type': 'arc', 'x': 850, 'y': 400, 'width': 100, 'height': 200, 
         'start': 90, 'end': 270, 'stroke': '#00d4ff40', 'stroke_width': 4},
        {'type': 'arc', 'x': 850, 'y': 350, 'width': 150, 'height': 300, 
         'start': 90, 'end': 270, 'stroke': '#00d4ff30', 'stroke_width': 4},
        
        # Title
        {'type': 'text', 'x': 700, 'y': 950, 'text': title,
         'font_size': 72, 'fill': '#ffffff', 'align': 'center'},
        
        # Subtitle
        {'type': 'text', 'x': 700, 'y': 1030, 'text': subtitle,
         'font_size': 32, 'fill': '#00d4ff', 'align': 'center'},
        
        # Episode badge (if provided)
    ]
    
    if episode_num:
        elements.extend([
            {'type': 'circle', 'x': 1200, 'y': 200, 'radius': 80, 'fill': '#e94560'},
            {'type': 'text', 'x': 1200, 'y': 190, 'text': 'EP',
             'font_size': 24, 'fill': '#ffffff', 'align': 'center'},
            {'type': 'text', 'x': 1200, 'y': 225, 'text': str(episode_num),
             'font_size': 42, 'fill': '#ffffff', 'align': 'center'},
        ])
    
    # Bottom accent
    elements.append({'type': 'rect', 'x': 0, 'y': 1380, 'width': 1400, 'height': 20, 'fill': '#e94560'})
    
    return {
        'canvas': {'width': 1400, 'height': 1400, 'background': '#1a1a2e'},
        'elements': elements
    }


def album_cover(artist, album_title, style="synthwave"):
    """Album cover art (3000x3000 for high res, we'll do 1500)"""
    
    styles = {
        "synthwave": {
            "colors": ['#2d1b69', '#7b2cbf', '#e040fb'],
            "accent": '#00ffff',
            "text": '#ffffff'
        },
        "minimal": {
            "colors": ['#0a0a0a', '#1a1a1a'],
            "accent": '#ffffff',
            "text": '#ffffff'
        },
        "warm": {
            "colors": ['#1a0a00', '#4a1c00', '#8b4513'],
            "accent": '#ffd700',
            "text": '#ffffff'
        }
    }
    
    s = styles.get(style, styles["synthwave"])
    
    elements = [
        # Background
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': 1500, 'height': 1500,
         'colors': s["colors"], 'angle': 180},
    ]
    
    if style == "synthwave":
        # Grid floor
        for i in range(15):
            y = 900 + i * 40
            elements.append({'type': 'line', 'x1': 0, 'y1': y, 'x2': 1500, 'y2': y + 200,
                           'stroke': '#ff00ff30', 'stroke_width': 2})
        for i in range(20):
            x = i * 100 - 200
            elements.append({'type': 'line', 'x1': x, 'y1': 900, 'x2': 750, 'y2': 1500,
                           'stroke': '#ff00ff30', 'stroke_width': 2})
        # Sun
        {'type': 'circle', 'x': 750, 'y': 600, 'radius': 200, 'fill': '#ff6b6b'},
        elements.append({'type': 'gradient', 'x': 550, 'y': 400, 'width': 400, 'height': 400,
                        'colors': ['#ff6b6b', '#ffd93d'], 'angle': 180})
        # Sun lines
        for i in range(5):
            y = 450 + i * 60
            elements.append({'type': 'rect', 'x': 550, 'y': y, 'width': 400, 'height': 20,
                           'fill': '#2d1b69'})
    
    # Artist name
    elements.append({
        'type': 'text', 'x': 750, 'y': 1200, 'text': artist.upper(),
        'font_size': 64, 'fill': s["text"], 'align': 'center', 'letter_spacing': 15
    })
    
    # Album title
    elements.append({
        'type': 'text', 'x': 750, 'y': 1300, 'text': album_title,
        'font_size': 48, 'fill': s["accent"], 'align': 'center'
    })
    
    return {
        'canvas': {'width': 1500, 'height': 1500, 'background': s["colors"][0]},
        'elements': elements
    }


def infographic_stats(title, stats):
    """Vertical infographic with stats (800x1200)"""
    
    elements = [
        # Background
        {'type': 'rect', 'x': 0, 'y': 0, 'width': 800, 'height': 1200, 'fill': '#ffffff'},
        
        # Header
        {'type': 'rect', 'x': 0, 'y': 0, 'width': 800, 'height': 180, 'fill': '#2c3e50'},
        {'type': 'text', 'x': 400, 'y': 100, 'text': title,
         'font_size': 42, 'fill': '#ffffff', 'align': 'center'},
        
        # Decorative line
        {'type': 'rect', 'x': 300, 'y': 140, 'width': 200, 'height': 4, 'fill': '#3498db'},
    ]
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
    y_pos = 220
    
    for i, stat in enumerate(stats[:5]):
        color = colors[i % len(colors)]
        
        # Stat container
        elements.extend([
            # Icon circle
            {'type': 'circle', 'x': 80, 'y': y_pos + 60, 'radius': 40, 'fill': color},
            {'type': 'text', 'x': 80, 'y': y_pos + 70, 'text': stat.get('icon', '📊'),
             'font_size': 28, 'fill': '#ffffff', 'align': 'center'},
            
            # Number
            {'type': 'text', 'x': 150, 'y': y_pos + 40, 'text': stat['value'],
             'font_size': 56, 'fill': color},
            
            # Label
            {'type': 'text', 'x': 150, 'y': y_pos + 90, 'text': stat['label'],
             'font_size': 20, 'fill': '#666666'},
            
            # Progress bar background
            {'type': 'rect', 'x': 150, 'y': y_pos + 110, 'width': 600, 'height': 12,
             'fill': '#ecf0f1', 'corner_radius': 6},
            
            # Progress bar fill
            {'type': 'rect', 'x': 150, 'y': y_pos + 110, 
             'width': int(600 * stat.get('percent', 50) / 100), 'height': 12,
             'fill': color, 'corner_radius': 6},
            
            # Divider
            {'type': 'rect', 'x': 50, 'y': y_pos + 160, 'width': 700, 'height': 1, 
             'fill': '#ecf0f1'},
        ])
        
        y_pos += 180
    
    # Footer
    elements.extend([
        {'type': 'rect', 'x': 0, 'y': 1140, 'width': 800, 'height': 60, 'fill': '#2c3e50'},
        {'type': 'text', 'x': 400, 'y': 1175, 'text': 'Generated with Canvas API',
         'font_size': 16, 'fill': '#95a5a6', 'align': 'center'},
    ])
    
    return {
        'canvas': {'width': 800, 'height': 1200, 'background': '#ffffff'},
        'elements': elements
    }


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("Creating covers and infographics...\n")
    
    # Podcast cover
    drawing = podcast_cover("TECH TALK", "Weekly insights from the industry", episode_num=42)
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/10_podcast_cover.png')
    print("✅ output/10_podcast_cover.png")
    
    # Album cover (synthwave)
    drawing = album_cover("NEON DRIVER", "Midnight Run", "synthwave")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/10_album_synthwave.png')
    print("✅ output/10_album_synthwave.png")
    
    # Infographic
    stats = [
        {'value': '10M+', 'label': 'Images Generated', 'percent': 95, 'icon': '🖼️'},
        {'value': '500K', 'label': 'Active Users', 'percent': 75, 'icon': '👥'},
        {'value': '99.9%', 'label': 'Uptime', 'percent': 99, 'icon': '⚡'},
        {'value': '50ms', 'label': 'Avg Response Time', 'percent': 85, 'icon': '🚀'},
        {'value': '4.9/5', 'label': 'User Rating', 'percent': 98, 'icon': '⭐'},
    ]
    drawing = infographic_stats("CANVAS API BY THE NUMBERS", stats)
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/10_infographic.png')
    print("✅ output/10_infographic.png")
    
    print("\n🎨 Covers and infographic created!")


if __name__ == '__main__':
    main()
