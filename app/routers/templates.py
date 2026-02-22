"""
Pre-built Templates for Canvas API

Ready-to-use compositions:
- Movie posters
- Comic book pages
- YouTube thumbnails
- Social media posts
- Infographics
"""

from PIL import Image, ImageDraw
import math
import random
from typing import List, Dict, Any, Optional

from .text_effects import (
    draw_text_3d, draw_text_comic, draw_sunburst, 
    draw_explosion_burst, draw_halftone_cloud, draw_speed_lines,
    parse_color, get_font
)


def template_movie_poster(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate a movie poster layout
    
    Parameters:
    - title: Movie title
    - tagline: Tagline text
    - artwork: Path to main artwork image (optional)
    - credits: List of credit strings
    - rating: Rating badge (G, PG, PG-13, R)
    - style: "action", "horror", "comedy", "drama"
    - color_scheme: Primary color for accents
    """
    width, height = img.size
    
    title = elem.get("title", "MOVIE TITLE")
    tagline = elem.get("tagline", "Coming Soon")
    artwork_path = elem.get("artwork")
    credits = elem.get("credits", [])
    rating = elem.get("rating", "PG-13")
    style = elem.get("style", "action")
    color = parse_color(elem.get("color_scheme", "#cc0000"))
    
    # Style presets
    style_presets = {
        "action": {"bg": "#1a1a1a", "accent": "#ff4400", "text": "#ffffff"},
        "horror": {"bg": "#0a0a0a", "accent": "#8b0000", "text": "#cc0000"},
        "comedy": {"bg": "#fff8dc", "accent": "#ff6b6b", "text": "#333333"},
        "drama": {"bg": "#1a1a2e", "accent": "#c9a227", "text": "#ffffff"},
        "scifi": {"bg": "#0a0a1a", "accent": "#00ffff", "text": "#00cccc"},
    }
    
    preset = style_presets.get(style, style_presets["action"])
    bg_color = parse_color(preset["bg"])
    accent = parse_color(preset["accent"])
    text_color = parse_color(preset["text"])
    
    # Background
    draw.rectangle([0, 0, width, height], fill=bg_color[:3])
    
    # Grunge texture
    for _ in range(int(width * height * 0.0001)):
        x, y = random.randint(0, width-1), random.randint(0, height-1)
        alpha = random.randint(10, 40)
        draw.point((x, y), fill=(0, 0, 0))
    
    # Artwork area (top 60%)
    if artwork_path:
        try:
            from .svg_import import draw_svg
            if artwork_path.endswith('.svg'):
                # SVG artwork
                draw_svg(img, draw, {
                    'src': artwork_path,
                    'x': 0, 'y': 0,
                    'width': width,
                    'height': int(height * 0.6)
                })
            else:
                # Raster artwork
                artwork = Image.open(artwork_path)
                artwork = artwork.resize((width, int(height * 0.6)), Image.LANCZOS)
                img.paste(artwork, (0, 0))
        except:
            pass
    
    # Title area
    title_y = int(height * 0.65)
    
    # Title with 3D effect
    font_size = min(width // 8, 100)
    draw_text_3d(img, draw, {
        'text': title.upper(),
        'x': width // 2,
        'y': title_y,
        'font_size': font_size,
        'fill': text_color,
        'extrude_color': accent,
        'depth': 5,
        'outlines': [{'color': '#000000', 'width': 2}],
        'align': 'center'
    })
    
    # Tagline
    font = get_font("Georgia", 20)
    bbox = draw.textbbox((0, 0), tagline, font=font)
    tag_width = bbox[2] - bbox[0]
    draw.text((width // 2 - tag_width // 2, title_y + font_size + 20), 
              tagline, fill=text_color[:3], font=font)
    
    # Credits block at bottom
    credits_y = height - 60
    credits_font = get_font("Arial", 8)
    for i, credit in enumerate(credits[:3]):
        bbox = draw.textbbox((0, 0), credit, font=credits_font)
        cw = bbox[2] - bbox[0]
        draw.text((width // 2 - cw // 2, credits_y + i * 12), 
                  credit, fill=(128, 128, 128), font=credits_font)
    
    # Rating badge
    if rating:
        badge_x = width - 60
        badge_y = height - 50
        draw.rectangle([badge_x - 20, badge_y - 15, badge_x + 20, badge_y + 15],
                      outline=text_color[:3], width=2)
        rating_font = get_font("Arial", 14, bold=True)
        bbox = draw.textbbox((0, 0), rating, font=rating_font)
        rw = bbox[2] - bbox[0]
        draw.text((badge_x - rw // 2, badge_y - 7), rating, 
                  fill=text_color[:3], font=rating_font)


def template_youtube_thumbnail(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate a YouTube thumbnail
    
    Parameters:
    - title: Main text (big, attention-grabbing)
    - subtitle: Secondary text
    - style: "gaming", "tech", "vlog", "tutorial", "reaction"
    - face_image: Path to face/person image (optional)
    - emoji: Emoji to include
    - arrow: Add arrow pointing to something
    - circle: Add attention circle
    """
    width, height = img.size
    
    title = elem.get("title", "CLICK HERE!")
    subtitle = elem.get("subtitle", "")
    style = elem.get("style", "gaming")
    emoji = elem.get("emoji", "")
    show_arrow = elem.get("arrow", False)
    show_circle = elem.get("circle", False)
    
    # Style presets
    presets = {
        "gaming": {
            "colors": ["#9b59b6", "#3498db", "#e74c3c"],
            "text_color": "#ffffff",
            "font_size": 80
        },
        "tech": {
            "colors": ["#2c3e50", "#3498db", "#1abc9c"],
            "text_color": "#ffffff",
            "font_size": 70
        },
        "vlog": {
            "colors": ["#e74c3c", "#f39c12", "#e67e22"],
            "text_color": "#ffffff",
            "font_size": 75
        },
        "tutorial": {
            "colors": ["#27ae60", "#2ecc71", "#f1c40f"],
            "text_color": "#ffffff",
            "font_size": 65
        },
        "reaction": {
            "colors": ["#e74c3c", "#c0392b", "#f39c12"],
            "text_color": "#ffff00",
            "font_size": 85
        }
    }
    
    preset = presets.get(style, presets["gaming"])
    
    # Gradient background
    colors = [parse_color(c) for c in preset["colors"]]
    for y in range(height):
        t = y / height
        if t < 0.5:
            t2 = t * 2
            r = int(colors[0][0] + (colors[1][0] - colors[0][0]) * t2)
            g = int(colors[0][1] + (colors[1][1] - colors[0][1]) * t2)
            b = int(colors[0][2] + (colors[1][2] - colors[0][2]) * t2)
        else:
            t2 = (t - 0.5) * 2
            r = int(colors[1][0] + (colors[2][0] - colors[1][0]) * t2)
            g = int(colors[1][1] + (colors[2][1] - colors[1][1]) * t2)
            b = int(colors[1][2] + (colors[2][2] - colors[1][2]) * t2)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # Main title
    text_color = parse_color(preset["text_color"])
    draw_text_3d(img, draw, {
        'text': title.upper(),
        'x': width // 2,
        'y': height // 2 - 30,
        'font_size': preset["font_size"],
        'fill': '#ffff00',
        'extrude_color': '#ff6600',
        'depth': 8,
        'outlines': [
            {'color': '#ffffff', 'width': 5},
            {'color': '#000000', 'width': 2}
        ],
        'align': 'center'
    })
    
    # Subtitle
    if subtitle:
        font = get_font("Impact", 30)
        bbox = draw.textbbox((0, 0), subtitle, font=font)
        sw = bbox[2] - bbox[0]
        # Outline
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                draw.text((width // 2 - sw // 2 + ox, height // 2 + 50 + oy),
                         subtitle, fill=(0, 0, 0), font=font)
        draw.text((width // 2 - sw // 2, height // 2 + 50),
                 subtitle, fill=text_color[:3], font=font)
    
    # Arrow
    if show_arrow:
        arrow_points = [
            (width - 100, height // 2),
            (width - 50, height // 2 - 30),
            (width - 50, height // 2 - 10),
            (width - 20, height // 2 - 10),
            (width - 20, height // 2 + 10),
            (width - 50, height // 2 + 10),
            (width - 50, height // 2 + 30),
        ]
        draw.polygon(arrow_points, fill=(255, 0, 0), outline=(255, 255, 255))
    
    # Attention circle
    if show_circle:
        cx, cy = width - 150, height - 100
        draw.ellipse([cx - 40, cy - 40, cx + 40, cy + 40],
                    outline=(255, 0, 0), width=5)


def template_comic_page(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate a comic book page layout
    
    Parameters:
    - panels: List of panel configs with positions and content
    - gutter: Space between panels (default 10)
    - border_color: Panel border color
    - layout: "grid_2x2", "grid_3x2", "action" (dynamic), "splash"
    """
    width, height = img.size
    
    layout = elem.get("layout", "grid_2x2")
    gutter = elem.get("gutter", 10)
    border_color = parse_color(elem.get("border_color", "#000000"))
    bg_color = parse_color(elem.get("background", "#ffffff"))
    panels = elem.get("panels", [])
    
    # Fill background
    draw.rectangle([0, 0, width, height], fill=bg_color[:3])
    
    # Layout presets
    if layout == "grid_2x2":
        panel_rects = [
            (gutter, gutter, width//2 - gutter//2, height//2 - gutter//2),
            (width//2 + gutter//2, gutter, width - gutter, height//2 - gutter//2),
            (gutter, height//2 + gutter//2, width//2 - gutter//2, height - gutter),
            (width//2 + gutter//2, height//2 + gutter//2, width - gutter, height - gutter),
        ]
    elif layout == "grid_3x2":
        pw = (width - gutter * 4) // 3
        ph = (height - gutter * 3) // 2
        panel_rects = []
        for row in range(2):
            for col in range(3):
                x1 = gutter + col * (pw + gutter)
                y1 = gutter + row * (ph + gutter)
                panel_rects.append((x1, y1, x1 + pw, y1 + ph))
    elif layout == "action":
        # Dynamic action layout
        panel_rects = [
            (gutter, gutter, width * 0.6, height * 0.4),
            (width * 0.6 + gutter, gutter, width - gutter, height * 0.5),
            (gutter, height * 0.4 + gutter, width * 0.4, height - gutter),
            (width * 0.4 + gutter, height * 0.5 + gutter, width - gutter, height - gutter),
        ]
    elif layout == "splash":
        # One big panel
        panel_rects = [(gutter, gutter, width - gutter, height - gutter)]
    else:
        panel_rects = [(gutter, gutter, width - gutter, height - gutter)]
    
    # Draw panels
    for i, rect in enumerate(panel_rects):
        x1, y1, x2, y2 = [int(v) for v in rect]
        
        # Panel background (white)
        draw.rectangle([x1, y1, x2, y2], fill=(255, 255, 255))
        
        # Panel content from config
        if i < len(panels):
            panel = panels[i]
            
            # Image
            if 'image' in panel:
                try:
                    panel_img = Image.open(panel['image'])
                    panel_img = panel_img.resize((x2 - x1, y2 - y1), Image.LANCZOS)
                    img.paste(panel_img, (x1, y1))
                except:
                    pass
            
            # Text/speech bubble
            if 'text' in panel:
                # Simple speech bubble
                text = panel['text']
                bx = x1 + (x2 - x1) // 2
                by = y1 + 40
                bw, bh = 150, 50
                
                draw.ellipse([bx - bw//2, by - bh//2, bx + bw//2, by + bh//2],
                           fill=(255, 255, 255), outline=(0, 0, 0), width=2)
                
                font = get_font("Arial", 14)
                bbox = draw.textbbox((0, 0), text, font=font)
                tw = bbox[2] - bbox[0]
                draw.text((bx - tw//2, by - 8), text, fill=(0, 0, 0), font=font)
            
            # Sound effect
            if 'sfx' in panel:
                draw_text_comic(img, draw, {
                    'text': panel['sfx'],
                    'x': x1 + (x2 - x1) // 2,
                    'y': y1 + (y2 - y1) // 2,
                    'font_size': 40,
                    'fill': '#ffcc00',
                    'rotation': -10
                })
        
        # Panel border
        draw.rectangle([x1, y1, x2, y2], outline=border_color[:3], width=3)


def template_social_quote(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate an Instagram/social media quote card
    
    Parameters:
    - quote: The quote text
    - author: Attribution
    - style: "minimal", "gradient", "photo", "neon"
    - background_image: Optional background
    """
    width, height = img.size
    
    quote = elem.get("quote", "Be the change you wish to see.")
    author = elem.get("author", "- Unknown")
    style = elem.get("style", "gradient")
    bg_image = elem.get("background_image")
    
    styles = {
        "minimal": {"bg": "#ffffff", "text": "#333333", "accent": "#e91e63"},
        "gradient": {"bg": ["#667eea", "#764ba2"], "text": "#ffffff", "accent": "#ffd700"},
        "dark": {"bg": "#1a1a2e", "text": "#ffffff", "accent": "#00ffff"},
        "neon": {"bg": "#0a0a0a", "text": "#ff00ff", "accent": "#00ffff"},
    }
    
    s = styles.get(style, styles["gradient"])
    
    # Background
    if isinstance(s["bg"], list):
        # Gradient
        c1 = parse_color(s["bg"][0])
        c2 = parse_color(s["bg"][1])
        for y in range(height):
            t = y / height
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
    else:
        bg = parse_color(s["bg"])
        draw.rectangle([0, 0, width, height], fill=bg[:3])
    
    # Quote marks
    text_color = parse_color(s["text"])
    accent = parse_color(s["accent"])
    
    quote_font = get_font("Georgia", 24)
    draw.text((50, height // 3 - 50), '"', fill=accent[:3], 
              font=get_font("Georgia", 80))
    
    # Quote text (word wrap)
    words = quote.split()
    lines = []
    current = []
    for word in words:
        test = ' '.join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=quote_font)
        if bbox[2] - bbox[0] > width - 100:
            lines.append(' '.join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(' '.join(current))
    
    y = height // 3
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=quote_font)
        lw = bbox[2] - bbox[0]
        draw.text((width // 2 - lw // 2, y), line, fill=text_color[:3], font=quote_font)
        y += 35
    
    # Author
    author_font = get_font("Arial", 18)
    bbox = draw.textbbox((0, 0), author, font=author_font)
    aw = bbox[2] - bbox[0]
    draw.text((width // 2 - aw // 2, y + 30), author, fill=accent[:3], font=author_font)


def template_infographic_stat(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate an infographic stat card
    
    Parameters:
    - stat: The big number/stat
    - label: What the stat represents
    - icon: Icon name or emoji
    - color: Accent color
    - style: "circle", "bar", "minimal"
    """
    width, height = img.size
    
    stat = elem.get("stat", "99%")
    label = elem.get("label", "Success Rate")
    color = parse_color(elem.get("color", "#3498db"))
    style = elem.get("style", "circle")
    
    # Background
    draw.rectangle([0, 0, width, height], fill=(250, 250, 250))
    
    if style == "circle":
        # Progress circle
        cx, cy = width // 2, height // 2 - 30
        radius = min(width, height) // 3
        
        # Background circle
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                    outline=(220, 220, 220), width=15)
        
        # Progress arc (simplified - full circle for now)
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                    outline=color[:3], width=15)
        
        # Stat text
        draw_text_3d(img, draw, {
            'text': stat,
            'x': cx,
            'y': cy,
            'font_size': 60,
            'fill': color,
            'depth': 3,
            'align': 'center'
        })
    
    # Label
    font = get_font("Arial", 20)
    bbox = draw.textbbox((0, 0), label, font=font)
    lw = bbox[2] - bbox[0]
    draw.text((width // 2 - lw // 2, height - 60), label, fill=(100, 100, 100), font=font)


def template_business_card(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate a business card
    
    Parameters:
    - name: Person's name
    - title: Job title
    - company: Company name
    - email, phone, website: Contact info
    - style: "modern", "classic", "minimal", "creative"
    - logo_path: Path to logo image
    - accent_color: Primary accent color
    """
    width, height = img.size
    
    name = elem.get("name", "John Doe")
    title = elem.get("title", "Software Engineer")
    company = elem.get("company", "Tech Company")
    email = elem.get("email", "john@example.com")
    phone = elem.get("phone", "+1 (555) 123-4567")
    website = elem.get("website", "www.example.com")
    style = elem.get("style", "modern")
    accent = parse_color(elem.get("accent_color", "#3498db"))
    
    styles = {
        "modern": {"bg": "#ffffff", "text": "#2c3e50", "accent_pos": "left"},
        "classic": {"bg": "#f5f5dc", "text": "#333333", "accent_pos": "bottom"},
        "minimal": {"bg": "#ffffff", "text": "#000000", "accent_pos": "none"},
        "creative": {"bg": "#2c3e50", "text": "#ffffff", "accent_pos": "diagonal"},
    }
    
    s = styles.get(style, styles["modern"])
    bg = parse_color(s["bg"])
    text_color = parse_color(s["text"])
    
    # Background
    draw.rectangle([0, 0, width, height], fill=bg[:3])
    
    # Accent element
    if s["accent_pos"] == "left":
        draw.rectangle([0, 0, 8, height], fill=accent[:3])
    elif s["accent_pos"] == "bottom":
        draw.rectangle([0, height - 5, width, height], fill=accent[:3])
    elif s["accent_pos"] == "diagonal":
        points = [(0, 0), (width * 0.4, 0), (0, height * 0.6)]
        draw.polygon(points, fill=accent[:3])
    
    # Name
    name_font = get_font("Arial", 28, bold=True)
    name_x = 30 if s["accent_pos"] == "left" else 20
    draw.text((name_x, 30), name, fill=text_color[:3], font=name_font)
    
    # Title
    title_font = get_font("Arial", 14)
    draw.text((name_x, 65), title, fill=accent[:3], font=title_font)
    
    # Company
    company_font = get_font("Arial", 12)
    draw.text((name_x, 85), company, fill=text_color[:3], font=company_font)
    
    # Contact info
    contact_font = get_font("Arial", 10)
    contact_y = height - 60
    for info in [email, phone, website]:
        if info:
            draw.text((name_x, contact_y), info, fill=text_color[:3], font=contact_font)
            contact_y += 15


def template_album_cover(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate an album/podcast cover
    
    Parameters:
    - title: Album/podcast title
    - artist: Artist name
    - style: "synthwave", "minimal", "grunge", "neon", "vintage"
    - artwork_path: Background artwork
    """
    width, height = img.size
    
    title = elem.get("title", "ALBUM TITLE")
    artist = elem.get("artist", "Artist Name")
    style = elem.get("style", "synthwave")
    
    styles = {
        "synthwave": {
            "colors": ["#0f0c29", "#302b63", "#24243e"],
            "accent": "#ff006e",
            "text": "#00fff5"
        },
        "minimal": {
            "colors": ["#ffffff", "#f0f0f0"],
            "accent": "#000000",
            "text": "#000000"
        },
        "grunge": {
            "colors": ["#1a1a1a", "#2d2d2d", "#1a1a1a"],
            "accent": "#8b0000",
            "text": "#d4d4d4"
        },
        "neon": {
            "colors": ["#000000", "#1a0a2e", "#000000"],
            "accent": "#ff00ff",
            "text": "#00ff00"
        },
        "vintage": {
            "colors": ["#d4a574", "#c4956a", "#b4855a"],
            "accent": "#8b4513",
            "text": "#2c1810"
        }
    }
    
    s = styles.get(style, styles["synthwave"])
    colors = [parse_color(c) for c in s["colors"]]
    accent = parse_color(s["accent"])
    text_color = parse_color(s["text"])
    
    # Gradient background
    for y in range(height):
        t = y / height
        idx = min(int(t * (len(colors) - 1)), len(colors) - 2)
        frac = (t * (len(colors) - 1)) - idx
        c1, c2 = colors[idx], colors[idx + 1]
        color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    
    # Style-specific elements
    if style == "synthwave":
        # Grid lines
        for y in range(height // 2, height, 20):
            alpha = int(100 * (y - height // 2) / (height // 2))
            draw.line([(0, y), (width, y)], fill=(255, 0, 110, alpha), width=1)
        # Sun
        draw.ellipse([width//2 - 80, height//3 - 80, width//2 + 80, height//3 + 80],
                    fill=(255, 100, 0))
    elif style == "neon":
        # Glow effect (simplified)
        for i in range(3):
            draw.rectangle([20 + i*2, 20 + i*2, width - 20 - i*2, height - 20 - i*2],
                          outline=accent[:3], width=2)
    
    # Title
    draw_text_3d(img, draw, {
        'text': title.upper(),
        'x': width // 2,
        'y': height // 2,
        'font_size': min(width // 8, 60),
        'fill': text_color,
        'extrude_color': accent,
        'depth': 4,
        'outlines': [{'color': accent[:3], 'width': 2}],
        'align': 'center'
    })
    
    # Artist
    artist_font = get_font("Arial", 18)
    bbox = draw.textbbox((0, 0), artist, font=artist_font)
    aw = bbox[2] - bbox[0]
    draw.text((width // 2 - aw // 2, height - 50), artist, fill=text_color[:3], font=artist_font)


def template_event_flyer(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate an event flyer
    
    Parameters:
    - event_name: Name of the event
    - date: Event date
    - time: Event time
    - venue: Location
    - description: Short description
    - style: "party", "corporate", "concert", "sports"
    """
    width, height = img.size
    
    event_name = elem.get("event_name", "EVENT NAME")
    date = elem.get("date", "December 31, 2026")
    time = elem.get("time", "9:00 PM")
    venue = elem.get("venue", "Main Street Arena")
    description = elem.get("description", "")
    style = elem.get("style", "party")
    
    styles = {
        "party": {"bg": ["#ff006e", "#8338ec"], "text": "#ffffff", "accent": "#ffbe0b"},
        "corporate": {"bg": ["#1a365d", "#2c5282"], "text": "#ffffff", "accent": "#ecc94b"},
        "concert": {"bg": ["#000000", "#1a1a2e"], "text": "#ffffff", "accent": "#e63946"},
        "sports": {"bg": ["#065f46", "#047857"], "text": "#ffffff", "accent": "#fbbf24"},
    }
    
    s = styles.get(style, styles["party"])
    colors = [parse_color(c) for c in s["bg"]]
    text_color = parse_color(s["text"])
    accent = parse_color(s["accent"])
    
    # Gradient background
    for y in range(height):
        t = y / height
        color = tuple(int(colors[0][i] + (colors[1][i] - colors[0][i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    
    # Decorative elements
    if style == "party":
        # Confetti-like dots
        for _ in range(50):
            x, y = random.randint(0, width), random.randint(0, height // 3)
            r = random.randint(3, 8)
            c = random.choice([(255, 255, 255), accent[:3], (255, 200, 0)])
            draw.ellipse([x-r, y-r, x+r, y+r], fill=c)
    
    # Event name
    draw_text_3d(img, draw, {
        'text': event_name.upper(),
        'x': width // 2,
        'y': height // 4,
        'font_size': min(width // 6, 70),
        'fill': text_color,
        'extrude_color': accent,
        'depth': 6,
        'outlines': [{'color': '#000000', 'width': 2}],
        'align': 'center'
    })
    
    # Date/Time box
    box_y = height // 2
    draw.rectangle([width // 4, box_y, width * 3 // 4, box_y + 80],
                  fill=accent[:3], outline=(0, 0, 0), width=2)
    
    date_font = get_font("Arial", 24, bold=True)
    time_font = get_font("Arial", 18)
    
    bbox = draw.textbbox((0, 0), date, font=date_font)
    dw = bbox[2] - bbox[0]
    draw.text((width // 2 - dw // 2, box_y + 15), date, fill=(0, 0, 0), font=date_font)
    
    bbox = draw.textbbox((0, 0), time, font=time_font)
    tw = bbox[2] - bbox[0]
    draw.text((width // 2 - tw // 2, box_y + 48), time, fill=(0, 0, 0), font=time_font)
    
    # Venue
    venue_font = get_font("Arial", 20)
    bbox = draw.textbbox((0, 0), venue, font=venue_font)
    vw = bbox[2] - bbox[0]
    draw.text((width // 2 - vw // 2, height - 80), venue, fill=text_color[:3], font=venue_font)


def template_meme(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate a meme template
    
    Parameters:
    - top_text: Top caption
    - bottom_text: Bottom caption
    - image_path: Background meme image
    - style: "impact", "modern"
    """
    width, height = img.size
    
    top_text = elem.get("top_text", "TOP TEXT")
    bottom_text = elem.get("bottom_text", "BOTTOM TEXT")
    style = elem.get("style", "impact")
    image_path = elem.get("image_path")
    
    # Background (gray if no image)
    if image_path:
        try:
            bg = Image.open(image_path).resize((width, height), Image.LANCZOS)
            img.paste(bg, (0, 0))
        except:
            draw.rectangle([0, 0, width, height], fill=(128, 128, 128))
    else:
        draw.rectangle([0, 0, width, height], fill=(128, 128, 128))
    
    # Text style
    if style == "impact":
        font_size = width // 10
        font = get_font("Impact", font_size)
        
        def draw_meme_text(text, y):
            text = text.upper()
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            x = width // 2 - tw // 2
            
            # Black outline
            for ox in range(-3, 4):
                for oy in range(-3, 4):
                    draw.text((x + ox, y + oy), text, fill=(0, 0, 0), font=font)
            # White fill
            draw.text((x, y), text, fill=(255, 255, 255), font=font)
        
        if top_text:
            draw_meme_text(top_text, 20)
        if bottom_text:
            bbox = draw.textbbox((0, 0), bottom_text.upper(), font=font)
            th = bbox[3] - bbox[1]
            draw_meme_text(bottom_text, height - th - 30)
    else:
        # Modern style
        font = get_font("Arial", width // 12, bold=True)
        
        if top_text:
            bbox = draw.textbbox((0, 0), top_text, font=font)
            tw = bbox[2] - bbox[0]
            draw.text((width // 2 - tw // 2, 30), top_text, fill=(255, 255, 255), font=font)
        
        if bottom_text:
            bbox = draw.textbbox((0, 0), bottom_text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text((width // 2 - tw // 2, height - th - 30), bottom_text, 
                     fill=(255, 255, 255), font=font)


def template_logo_text(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Generate text-based logo
    
    Parameters:
    - text: Logo text
    - style: "tech", "elegant", "bold", "playful"
    - colors: Color scheme
    """
    width, height = img.size
    
    text = elem.get("text", "LOGO")
    style = elem.get("style", "tech")
    
    styles = {
        "tech": {"font": "Arial", "colors": ["#00d4ff", "#0099cc"], "bg": "#0a0a0a"},
        "elegant": {"font": "Georgia", "colors": ["#c9a227", "#8b7355"], "bg": "#1a1a1a"},
        "bold": {"font": "Impact", "colors": ["#ff4444", "#cc0000"], "bg": "#ffffff"},
        "playful": {"font": "Arial", "colors": ["#ff6b6b", "#feca57", "#48dbfb"], "bg": "#2d3436"},
    }
    
    s = styles.get(style, styles["tech"])
    bg = parse_color(s["bg"])
    colors = [parse_color(c) for c in s["colors"]]
    
    # Background
    draw.rectangle([0, 0, width, height], fill=bg[:3])
    
    font_size = min(width // len(text) * 2, height // 2)
    
    if style == "playful":
        # Each letter different color
        font = get_font(s["font"], font_size, bold=True)
        total_width = sum(draw.textbbox((0, 0), c, font=font)[2] for c in text)
        x = (width - total_width) // 2
        
        for i, char in enumerate(text):
            color = colors[i % len(colors)]
            bbox = draw.textbbox((0, 0), char, font=font)
            char_w = bbox[2] - bbox[0]
            y = height // 2 - font_size // 2
            
            # Outline
            for ox in range(-2, 3):
                for oy in range(-2, 3):
                    draw.text((x + ox, y + oy), char, fill=(0, 0, 0), font=font)
            draw.text((x, y), char, fill=color[:3], font=font)
            x += char_w
    else:
        # Gradient text effect
        draw_text_3d(img, draw, {
            'text': text,
            'x': width // 2,
            'y': height // 2,
            'font_size': font_size,
            'fill': colors[0],
            'extrude_color': colors[-1],
            'depth': 5,
            'align': 'center'
        })


# Register all templates
TEMPLATES = {
    'movie_poster': template_movie_poster,
    'youtube_thumbnail': template_youtube_thumbnail,
    'comic_page': template_comic_page,
    'social_quote': template_social_quote,
    'infographic_stat': template_infographic_stat,
    'business_card': template_business_card,
    'album_cover': template_album_cover,
    'event_flyer': template_event_flyer,
    'meme': template_meme,
    'logo_text': template_logo_text,
}


def draw_template(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """Main template handler"""
    template_name = elem.get('template', elem.get('name', ''))
    
    if template_name in TEMPLATES:
        TEMPLATES[template_name](img, draw, elem)
    else:
        # Unknown template - draw error message
        font = get_font("Arial", 20)
        draw.text((50, 50), f"Unknown template: {template_name}", 
                  fill=(255, 0, 0), font=font)
