#!/usr/bin/env python3
"""
Demo 10: Social Media Posts
Instagram posts, Twitter cards, quote graphics - ready to use.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def instagram_quote(quote, author, style="minimal"):
    """Instagram quote card (1080x1080)"""
    
    styles = {
        "minimal": {
            "bg": "#ffffff",
            "text": "#1a1a1a", 
            "accent": "#000000",
            "quote_color": "#333333"
        },
        "dark": {
            "bg": "#0a0a0a",
            "text": "#ffffff",
            "accent": "#e94560",
            "quote_color": "#cccccc"
        },
        "warm": {
            "bg": "#fdf6e3",
            "text": "#5c4033",
            "accent": "#d4a574",
            "quote_color": "#6b5344"
        }
    }
    
    s = styles.get(style, styles["minimal"])
    
    # Text box: max_width=750, centered on 1080px canvas
    # x is LEFT edge of text box: (1080 - 750) / 2 = 165
    text_x = 165
    max_w = 750
    
    elements = [
        # Background
        {'type': 'rect', 'x': 0, 'y': 0, 'width': 1080, 'height': 1080, 'fill': s["bg"]},
        
        # Border frame
        {'type': 'rect', 'x': 80, 'y': 80, 'width': 920, 'height': 920,
         'stroke': s["accent"], 'stroke_width': 4},
        
        # Large quote mark (top left, subtle)
        {'type': 'text', 'x': 140, 'y': 220, 'text': '"', 
         'font_size': 180, 'fill': s["accent"] + "15"},
        
        # Quote text - x is LEFT edge, align:center centers within max_width
        {'type': 'text', 'x': text_x, 'y': 420, 'text': f'"{quote}"',
         'font_size': 42, 'fill': s["quote_color"], 'align': 'center',
         'max_width': max_w, 'line_height': 1.6},
        
        # Decorative line above author
        {'type': 'rect', 'x': 440, 'y': 700, 'width': 200, 'height': 3, 'fill': s["accent"]},
        
        # Author - also use text box approach for centering
        {'type': 'text', 'x': text_x, 'y': 780,
         'text': f'— {author}', 'font_size': 28, 'fill': s["text"], 
         'align': 'center', 'max_width': max_w},
    ]
    
    return {
        'canvas': {'width': 1080, 'height': 1080, 'background': s["bg"]},
        'elements': elements
    }


def instagram_announcement(headline, subtext, cta="LEARN MORE"):
    """Instagram announcement/promo (1080x1080)"""
    
    elements = [
        # Gradient background
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': 1080, 'height': 1080,
         'colors': ['#667eea', '#764ba2'], 'angle': 135},
        
        # Overlay pattern
        {'type': 'circle', 'x': 900, 'y': 100, 'radius': 200, 'fill': '#ffffff10'},
        {'type': 'circle', 'x': 100, 'y': 900, 'radius': 250, 'fill': '#ffffff08'},
        
        # Main content area
        {'type': 'rect', 'x': 100, 'y': 300, 'width': 880, 'height': 400,
         'fill': '#ffffff', 'corner_radius': 20},
        
        # Headline
        {'type': 'text', 'x': 540, 'y': 420, 'text': headline,
         'font_size': 56, 'fill': '#1a1a1a', 'align': 'center'},
        
        # Subtext
        {'type': 'text', 'x': 540, 'y': 500, 'text': subtext,
         'font_size': 28, 'fill': '#666666', 'align': 'center'},
        
        # CTA Button
        {'type': 'rect', 'x': 390, 'y': 580, 'width': 300, 'height': 60,
         'fill': '#667eea', 'corner_radius': 30},
        {'type': 'text', 'x': 540, 'y': 620, 'text': cta,
         'font_size': 22, 'fill': '#ffffff', 'align': 'center'},
        
        # Top badge
        {'type': 'rect', 'x': 390, 'y': 180, 'width': 300, 'height': 50,
         'fill': '#ffffff', 'corner_radius': 25},
        {'type': 'text', 'x': 540, 'y': 212, 'text': '✨ NEW',
         'font_size': 20, 'fill': '#667eea', 'align': 'center'},
    ]
    
    return {
        'canvas': {'width': 1080, 'height': 1080, 'background': '#667eea'},
        'elements': elements
    }


def twitter_header(brand_name, tagline):
    """Twitter/X header image (1500x500)"""
    
    elements = [
        # Dark gradient background
        {'type': 'gradient', 'x': 0, 'y': 0, 'width': 1500, 'height': 500,
         'colors': ['#0f0c29', '#302b63', '#24243e'], 'angle': 90},
        
        # Accent circles
        {'type': 'circle', 'x': 100, 'y': 400, 'radius': 200, 'fill': '#00d4ff10'},
        {'type': 'circle', 'x': 1400, 'y': 100, 'radius': 180, 'fill': '#e945600d'},
        
        # Grid pattern (subtle)
        {'type': 'grid_background', 'x': 0, 'y': 0, 'width': 1500, 'height': 500,
         'cell_size': 50, 'stroke': '#ffffff08'},
        
        # Brand name
        {'type': 'effect_text', 'x': 750, 'y': 200, 'text': brand_name,
         'font_size': 72, 'fill': '#ffffff', 'align': 'center',
         'effect': 'glow', 'glow_color': '#00d4ff', 'glow_radius': 10},
        
        # Tagline
        {'type': 'text', 'x': 750, 'y': 300, 'text': tagline,
         'font_size': 28, 'fill': '#888888', 'align': 'center'},
        
        # Accent line
        {'type': 'rect', 'x': 600, 'y': 340, 'width': 300, 'height': 3, 'fill': '#00d4ff'},
        
        # Bottom accent
        {'type': 'rect', 'x': 0, 'y': 490, 'width': 1500, 'height': 10,
         'fill': '#00d4ff'},
    ]
    
    return {
        'canvas': {'width': 1500, 'height': 500, 'background': '#0f0c29'},
        'elements': elements
    }


def linkedin_post(stat_number, stat_label, context):
    """LinkedIn stat post (1200x628)"""
    
    elements = [
        # Clean background
        {'type': 'rect', 'x': 0, 'y': 0, 'width': 1200, 'height': 628, 'fill': '#ffffff'},
        
        # Left accent bar
        {'type': 'rect', 'x': 0, 'y': 0, 'width': 12, 'height': 628, 'fill': '#0077b5'},
        
        # Big number
        {'type': 'text', 'x': 100, 'y': 280, 'text': stat_number,
         'font_size': 160, 'fill': '#0077b5'},
        
        # Stat label
        {'type': 'text', 'x': 100, 'y': 350, 'text': stat_label,
         'font_size': 42, 'fill': '#333333'},
        
        # Context
        {'type': 'text', 'x': 100, 'y': 450, 'text': context,
         'font_size': 24, 'fill': '#666666', 'max_width': 800},
        
        # Decorative element
        {'type': 'rect', 'x': 100, 'y': 520, 'width': 100, 'height': 4, 'fill': '#0077b5'},
        
        # Subtle pattern
        {'type': 'circle', 'x': 1050, 'y': 150, 'radius': 150, 'fill': '#0077b510'},
        {'type': 'circle', 'x': 1100, 'y': 500, 'radius': 100, 'fill': '#0077b508'},
    ]
    
    return {
        'canvas': {'width': 1200, 'height': 628, 'background': '#ffffff'},
        'elements': elements
    }


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print("Creating social media posts...\n")
    
    # Instagram quotes
    drawing = instagram_quote(
        "The only way to do great work is to love what you do.",
        "Steve Jobs",
        "minimal"
    )
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/08_ig_quote_minimal.png')
    print("✅ output/08_ig_quote_minimal.png")
    
    drawing = instagram_quote(
        "Innovation distinguishes between a leader and a follower.",
        "Steve Jobs",
        "dark"
    )
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/08_ig_quote_dark.png')
    print("✅ output/08_ig_quote_dark.png")
    
    # Instagram announcement
    drawing = instagram_announcement(
        "BIG NEWS",
        "We just launched something amazing",
        "CHECK IT OUT →"
    )
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/08_ig_announcement.png')
    print("✅ output/08_ig_announcement.png")
    
    # Twitter header
    drawing = twitter_header("CANVAS API", "Create stunning graphics with code")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/08_twitter_header.png')
    print("✅ output/08_twitter_header.png")
    
    # LinkedIn stat
    drawing = linkedin_post("73%", "Faster Development", 
        "Teams using our API ship visual features 73% faster than traditional methods.")
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/08_linkedin_stat.png')
    print("✅ output/08_linkedin_stat.png")


if __name__ == '__main__':
    main()
