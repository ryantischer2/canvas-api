"""
Enhanced Text Effects for Canvas API
- 3D Extruded Text
- Multi-layer Outlines
- Comic Book Text Styling
- Gradient Text with better control
- Glow and Shadow effects
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math
from typing import List, Tuple, Optional, Union


def parse_color(color: str) -> Tuple[int, int, int, int]:
    """Parse color string to RGBA tuple"""
    if color is None:
        return (0, 0, 0, 255)
    if isinstance(color, tuple):
        return color if len(color) == 4 else color + (255,)
    if color.startswith("#"):
        color = color[1:]
    if len(color) == 6:
        r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
        return (r, g, b, 255)
    elif len(color) == 8:
        r, g, b, a = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16), int(color[6:8], 16)
        return (r, g, b, a)
    return (0, 0, 0, 255)


def get_font(font_family: str, font_size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Load a font with fallbacks"""
    # Common font paths
    font_paths = []
    
    # Comic/display fonts to try first
    comic_fonts = [
        "Impact", "Bangers", "Anton", "Bebas Neue", "Oswald",
        "Arial Black", "Helvetica Bold", "Futura Bold"
    ]
    
    if font_family:
        font_paths.extend([
            f"/System/Library/Fonts/{font_family}.ttf",
            f"/System/Library/Fonts/{font_family}.ttc",
            f"/System/Library/Fonts/Supplemental/{font_family}.ttf",
            f"/Library/Fonts/{font_family}.ttf",
            f"/usr/share/fonts/truetype/{font_family.lower()}/{font_family}.ttf",
        ])
    
    # Add comic fonts as fallbacks
    for cf in comic_fonts:
        font_paths.extend([
            f"/System/Library/Fonts/{cf}.ttf",
            f"/System/Library/Fonts/Supplemental/{cf}.ttf",
            f"/Library/Fonts/{cf}.ttf",
        ])
    
    # System fallbacks
    font_paths.extend([
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ])
    
    for fp in font_paths:
        try:
            return ImageFont.truetype(fp, font_size)
        except:
            continue
    
    # Last resort
    try:
        return ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", font_size)
    except:
        return ImageFont.load_default()


def apply_slant(img: Image.Image, slant: float) -> Image.Image:
    """Apply italic/slant transformation to image"""
    if slant == 0:
        return img
    
    # Slant is in degrees, convert to shear factor
    shear = math.tan(math.radians(slant))
    
    width, height = img.size
    new_width = int(width + abs(shear) * height)
    
    # Create transform matrix for shear
    # Affine transform: (a, b, c, d, e, f) where new_x = a*x + b*y + c, new_y = d*x + e*y + f
    if shear > 0:
        # Slant right (italic)
        transform = (1, shear, 0, 0, 1, 0)
    else:
        # Slant left
        transform = (1, shear, -shear * height, 0, 1, 0)
    
    return img.transform((new_width, height), Image.AFFINE, transform, resample=Image.BICUBIC)


def draw_text_3d(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw 3D extruded text with depth effect
    
    Parameters:
    - text: The text to render
    - x, y: Position
    - font_size: Size
    - font_family: Font name
    - fill: Face color (top layer)
    - extrude_color: 3D depth color
    - depth: How many pixels of depth (default 10)
    - angle: Extrusion angle in degrees (default 135 = down-right)
    - outlines: List of outlines [{"color": "#000", "width": 3}, ...]
    - shadow: Optional shadow {"color": "#000", "blur": 5, "offset_x": 5, "offset_y": 5}
    - glow: Optional glow {"color": "#fff", "radius": 10}
    - slant: Italic slant in degrees (positive = right lean)
    - rotation: Rotation in degrees
    """
    x, y = elem.get("x", 0), elem.get("y", 0)
    text = elem.get("text", "")
    font_size = elem.get("font_size", 72)
    font_family = elem.get("font_family", "Impact")
    fill = elem.get("fill", "#ffcc00")
    extrude_color = elem.get("extrude_color", "#8b4513")
    depth = elem.get("depth", 10)
    angle = elem.get("angle", 135)  # degrees, 135 = down-right
    outlines = elem.get("outlines", [])
    shadow = elem.get("shadow")
    glow = elem.get("glow")
    align = elem.get("align", "left")
    
    # Calculate extrusion offset per layer
    angle_rad = math.radians(angle)
    dx = math.cos(angle_rad)
    dy = math.sin(angle_rad)
    
    font = get_font(font_family, font_size, bold=True)
    
    # Get text dimensions for alignment
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Adjust x for alignment
    if align == "center":
        x = x - text_width // 2
    elif align == "right":
        x = x - text_width
    
    # Layer 1: Glow (if specified)
    if glow:
        glow_color = parse_color(glow.get("color", "#ffffff"))
        glow_radius = glow.get("radius", 10)
        
        glow_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow_img)
        glow_draw.text((x, y), text, fill=glow_color, font=font)
        glow_img = glow_img.filter(ImageFilter.GaussianBlur(radius=glow_radius))
        img.paste(glow_img, (0, 0), glow_img)
    
    # Layer 2: Shadow (if specified)
    if shadow:
        shadow_color = parse_color(shadow.get("color", "#000000"))
        shadow_blur = shadow.get("blur", 5)
        shadow_ox = shadow.get("offset_x", 5)
        shadow_oy = shadow.get("offset_y", 5)
        
        shadow_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_img)
        shadow_draw.text((x + shadow_ox, y + shadow_oy), text, fill=shadow_color, font=font)
        if shadow_blur > 0:
            shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        img.paste(shadow_img, (0, 0), shadow_img)
    
    # Layer 3: 3D Extrusion (back to front)
    extrude_rgba = parse_color(extrude_color)
    
    # Draw extrusion layers from back to front
    for i in range(depth, 0, -1):
        layer_x = x + int(dx * i)
        layer_y = y + int(dy * i)
        
        # Slight color darkening for depth effect
        darken = 1 - (i / depth) * 0.3
        layer_color = tuple(int(c * darken) for c in extrude_rgba[:3]) + (extrude_rgba[3],)
        
        draw.text((layer_x, layer_y), text, fill=layer_color, font=font)
    
    # Layer 4: Outlines (outer to inner)
    for outline in reversed(outlines):
        outline_color = parse_color(outline.get("color", "#000000"))
        outline_width = outline.get("width", 2)
        
        for ox in range(-outline_width, outline_width + 1):
            for oy in range(-outline_width, outline_width + 1):
                if ox != 0 or oy != 0:
                    distance = math.sqrt(ox*ox + oy*oy)
                    if distance <= outline_width:
                        draw.text((x + ox, y + oy), text, fill=outline_color, font=font)
    
    # Layer 5: Face (top layer)
    fill_color = parse_color(fill)
    draw.text((x, y), text, fill=fill_color, font=font)


def draw_text_comic(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw comic book style text with classic effects
    
    Features:
    - Bold, impactful font
    - Multiple colored outlines
    - Optional 3D effect
    - Halftone shading option
    - Slight rotation for dynamism
    """
    x, y = elem.get("x", 0), elem.get("y", 0)
    text = elem.get("text", "").upper()  # Comics are often uppercase
    font_size = elem.get("font_size", 72)
    font_family = elem.get("font_family", "Impact")
    
    # Default comic colors
    fill = elem.get("fill", "#ffcc00")  # Yellow
    outline_1 = elem.get("outline_primary", "#000000")  # Black outline
    outline_2 = elem.get("outline_secondary")  # Optional second outline
    extrude = elem.get("extrude", True)
    extrude_color = elem.get("extrude_color", "#cc6600")
    depth = elem.get("depth", 6)
    rotation = elem.get("rotation", -5)  # Slight tilt
    align = elem.get("align", "center")
    
    font = get_font(font_family, font_size, bold=True)
    
    # Handle rotation
    if rotation != 0:
        # Render to temp image, rotate, composite
        margin = 100
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0] + depth + margin * 2
        text_h = bbox[3] - bbox[1] + depth + margin * 2
        
        # Make temp image large enough for rotation
        temp_size = int(math.sqrt(text_w**2 + text_h**2)) + margin * 2
        temp_img = Image.new("RGBA", (temp_size, temp_size), (0, 0, 0, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        
        # Draw at center of temp
        center_x = temp_size // 2
        center_y = temp_size // 2
        
        # Recursively draw without rotation
        elem_copy = elem.copy()
        elem_copy["x"] = center_x
        elem_copy["y"] = center_y
        elem_copy["rotation"] = 0
        elem_copy["align"] = "center"
        
        draw_text_comic(temp_img, temp_draw, elem_copy)
        
        # Rotate
        rotated = temp_img.rotate(-rotation, resample=Image.BICUBIC, expand=False, 
                                   center=(center_x, center_y))
        
        # Calculate paste position
        paste_x = int(x - center_x)
        paste_y = int(y - center_y)
        
        img.paste(rotated, (paste_x, paste_y), rotated)
        return
    
    # Get text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    
    # Adjust for alignment
    if align == "center":
        x = x - text_width // 2
    elif align == "right":
        x = x - text_width
    
    # 3D extrusion
    if extrude:
        extrude_rgba = parse_color(extrude_color)
        for i in range(depth, 0, -1):
            darken = 0.7 + (depth - i) / depth * 0.3
            layer_color = tuple(int(c * darken) for c in extrude_rgba[:3]) + (255,)
            draw.text((x + i, y + i), text, fill=layer_color, font=font)
    
    # Secondary outline (if specified)
    if outline_2:
        outline_2_color = parse_color(outline_2)
        outline_2_width = 6
        for ox in range(-outline_2_width, outline_2_width + 1):
            for oy in range(-outline_2_width, outline_2_width + 1):
                if math.sqrt(ox*ox + oy*oy) <= outline_2_width:
                    draw.text((x + ox, y + oy), text, fill=outline_2_color, font=font)
    
    # Primary outline
    outline_1_color = parse_color(outline_1)
    outline_1_width = 3
    for ox in range(-outline_1_width, outline_1_width + 1):
        for oy in range(-outline_1_width, outline_1_width + 1):
            if ox != 0 or oy != 0:
                draw.text((x + ox, y + oy), text, fill=outline_1_color, font=font)
    
    # Face color
    fill_color = parse_color(fill)
    draw.text((x, y), text, fill=fill_color, font=font)


def draw_text_gradient(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw text with gradient fill and optional effects
    
    Parameters:
    - gradient_colors: List of colors for gradient
    - gradient_angle: Angle of gradient (0 = horizontal, 90 = vertical)
    - outlines: List of outlines
    - shadow: Shadow settings
    - bevel: Simple bevel effect (light/dark edges)
    """
    x, y = elem.get("x", 0), elem.get("y", 0)
    text = elem.get("text", "")
    font_size = elem.get("font_size", 72)
    font_family = elem.get("font_family", "Impact")
    gradient_colors = elem.get("gradient_colors", ["#ff0000", "#ffff00"])
    gradient_angle = elem.get("gradient_angle", 90)  # 90 = top to bottom
    outlines = elem.get("outlines", [{"color": "#000000", "width": 3}])
    shadow = elem.get("shadow")
    bevel = elem.get("bevel", False)
    align = elem.get("align", "left")
    
    font = get_font(font_family, font_size, bold=True)
    
    # Get text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Adjust for alignment
    if align == "center":
        x = x - text_width // 2
    elif align == "right":
        x = x - text_width
    
    # Shadow
    if shadow:
        shadow_color = parse_color(shadow.get("color", "#000000"))
        shadow_ox = shadow.get("offset_x", 3)
        shadow_oy = shadow.get("offset_y", 3)
        shadow_blur = shadow.get("blur", 2)
        
        shadow_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_img)
        shadow_draw.text((x + shadow_ox, y + shadow_oy), text, fill=shadow_color, font=font)
        if shadow_blur > 0:
            shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        img.paste(shadow_img, (0, 0), shadow_img)
    
    # Outlines (outer to inner)
    for outline in reversed(outlines):
        outline_color = parse_color(outline.get("color", "#000000"))
        outline_width = outline.get("width", 2)
        
        for ox in range(-outline_width, outline_width + 1):
            for oy in range(-outline_width, outline_width + 1):
                dist = math.sqrt(ox*ox + oy*oy)
                if dist <= outline_width and (ox != 0 or oy != 0):
                    draw.text((x + ox, y + oy), text, fill=outline_color, font=font)
    
    # Bevel effect (light top-left, dark bottom-right)
    if bevel:
        light = (255, 255, 255, 100)
        dark = (0, 0, 0, 100)
        draw.text((x - 1, y - 1), text, fill=light, font=font)
        draw.text((x + 1, y + 1), text, fill=dark, font=font)
    
    # Create gradient text
    # First, create text mask
    mask_img = Image.new("L", img.size, 0)
    mask_draw = ImageDraw.Draw(mask_img)
    mask_draw.text((x, y), text, fill=255, font=font)
    
    # Get bounding box of text
    mask_bbox = mask_img.getbbox()
    if not mask_bbox:
        return
    
    gx, gy, gx2, gy2 = mask_bbox
    gw, gh = gx2 - gx, gy2 - gy
    
    # Create gradient
    gradient_img = Image.new("RGBA", (gw, gh))
    
    # Parse colors
    colors = [parse_color(c) for c in gradient_colors]
    
    # Calculate gradient
    angle_rad = math.radians(gradient_angle)
    cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
    
    for py in range(gh):
        for px in range(gw):
            # Project point onto gradient line
            proj = px * cos_a + py * sin_a
            max_proj = gw * abs(cos_a) + gh * abs(sin_a)
            t = (proj / max_proj) if max_proj > 0 else 0
            t = max(0, min(1, t))
            
            # Interpolate through color stops
            segment = t * (len(colors) - 1)
            idx = min(int(segment), len(colors) - 2)
            frac = segment - idx
            
            c1, c2 = colors[idx], colors[idx + 1]
            color = tuple(int(c1[i] + (c2[i] - c1[i]) * frac) for i in range(4))
            
            gradient_img.putpixel((px, py), color)
    
    # Apply mask
    text_mask = mask_img.crop(mask_bbox)
    gradient_img.putalpha(text_mask)
    
    # Paste onto main image
    img.paste(gradient_img, (gx, gy), gradient_img)


def draw_grunge_texture(img: Image.Image, elem: dict):
    """
    Add grunge/noise texture overlay
    
    Parameters:
    - intensity: 0-1, how strong the effect
    - style: "noise", "scratches", "dust", "grain"
    - color: Tint color
    - blend: "multiply", "overlay", "soft_light"
    """
    import random
    
    intensity = elem.get("intensity", 0.3)
    style = elem.get("style", "noise")
    color = parse_color(elem.get("color", "#000000"))
    blend = elem.get("blend", "multiply")
    
    width, height = img.size
    texture = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    
    if style == "noise":
        # Random noise
        pixels = texture.load()
        for py in range(height):
            for px in range(width):
                if random.random() < intensity * 0.5:
                    alpha = int(random.random() * 255 * intensity)
                    pixels[px, py] = color[:3] + (alpha,)
    
    elif style == "grain":
        # Film grain effect
        pixels = texture.load()
        for py in range(height):
            for px in range(width):
                noise = int((random.random() - 0.5) * 255 * intensity)
                gray = 128 + noise
                gray = max(0, min(255, gray))
                alpha = int(abs(noise) * 2)
                pixels[px, py] = (gray, gray, gray, alpha)
    
    elif style == "scratches":
        # Random scratches
        tex_draw = ImageDraw.Draw(texture)
        num_scratches = int(width * height * intensity / 10000)
        for _ in range(num_scratches):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            length = random.randint(20, 100)
            angle = random.random() * math.pi
            x2 = x1 + int(length * math.cos(angle))
            y2 = y1 + int(length * math.sin(angle))
            alpha = random.randint(50, 150)
            tex_draw.line([(x1, y1), (x2, y2)], fill=color[:3] + (alpha,), width=1)
    
    elif style == "dust":
        # Dust particles
        tex_draw = ImageDraw.Draw(texture)
        num_particles = int(width * height * intensity / 5000)
        for _ in range(num_particles):
            px = random.randint(0, width - 1)
            py = random.randint(0, height - 1)
            size = random.randint(1, 3)
            alpha = random.randint(30, 100)
            tex_draw.ellipse([px, py, px + size, py + size], fill=color[:3] + (alpha,))
    
    # Blend texture onto image
    if blend == "multiply":
        # Darken
        result = ImageChops.multiply(img.convert("RGB"), texture.convert("RGB"))
        result = result.convert("RGBA")
        result.putalpha(img.split()[3] if img.mode == "RGBA" else None)
        img.paste(result)
    elif blend == "overlay":
        # Overlay blend
        img.paste(texture, (0, 0), texture)
    else:
        # Default: alpha composite
        img.alpha_composite(texture)


def draw_explosion_burst(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw a jagged comic explosion/starburst shape
    
    Parameters:
    - cx, cy: Center position
    - size: Overall size (radius)
    - fill: Fill color (default yellow)
    - outline: Outline color (default black)
    - outline_width: Outline thickness
    - points: Number of spikes (default 24)
    - irregularity: How random the spikes are (0-1)
    """
    import random
    
    cx = elem.get("cx", elem.get("x", 100))
    cy = elem.get("cy", elem.get("y", 100))
    size = elem.get("size", elem.get("radius", 100))
    fill = parse_color(elem.get("fill", "#ffeb3b"))
    outline = parse_color(elem.get("outline", "#000000"))
    outline_width = elem.get("outline_width", 3)
    num_points = elem.get("points", 24)
    irregularity = elem.get("irregularity", 0.15)
    
    # Use seed for reproducibility if provided
    seed = elem.get("seed")
    if seed:
        random.seed(seed)
    
    points = []
    for i in range(num_points):
        angle = math.radians(i * (360 / num_points) - 90)
        
        # Alternate between outer and inner radius with randomness
        if i % 2 == 0:
            r = size * (0.85 + random.uniform(-irregularity, irregularity))
        else:
            r = size * (0.5 + random.uniform(-irregularity, irregularity))
        
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        points.append((int(x), int(y)))
    
    # Draw filled polygon
    draw.polygon(points, fill=fill[:3])
    
    # Draw outline
    if outline_width > 0:
        for i in range(len(points)):
            p1 = points[i]
            p2 = points[(i + 1) % len(points)]
            draw.line([p1, p2], fill=outline[:3], width=outline_width)


def draw_halftone_cloud(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw a cloud/puff shape with halftone dots inside
    
    Parameters:
    - cx, cy: Center position
    - width, height: Ellipse dimensions
    - fill: Cloud fill color
    - outline: Outline color
    - dot_color: Halftone dot color
    - dot_spacing: Space between dots
    - dot_radius: Size of dots
    """
    import random
    
    cx = elem.get("cx", elem.get("x", 100))
    cy = elem.get("cy", elem.get("y", 100))
    width = elem.get("width", 100)
    height = elem.get("height", 70)
    fill = parse_color(elem.get("fill", "#fffde7"))
    outline = parse_color(elem.get("outline", "#000000"))
    outline_width = elem.get("outline_width", 2)
    dot_color = parse_color(elem.get("dot_color", "#000000"))
    dot_spacing = elem.get("dot_spacing", 8)
    dot_radius = elem.get("dot_radius", 2)
    
    # Draw main ellipse
    bbox = [cx - width//2, cy - height//2, cx + width//2, cy + height//2]
    draw.ellipse(bbox, fill=fill[:3], outline=outline[:3], width=outline_width)
    
    # Add halftone dots inside
    for dy in range(-height//2 + dot_spacing, height//2 - dot_spacing, dot_spacing):
        for dx in range(-width//2 + dot_spacing, width//2 - dot_spacing, dot_spacing):
            # Check if point is inside ellipse (with margin)
            if (dx / (width/2 - dot_spacing))**2 + (dy / (height/2 - dot_spacing))**2 <= 0.85:
                dot_x = cx + dx + random.randint(-1, 1)
                dot_y = cy + dy + random.randint(-1, 1)
                draw.ellipse([dot_x - dot_radius, dot_y - dot_radius,
                             dot_x + dot_radius, dot_y + dot_radius],
                            fill=dot_color[:3])


def draw_speed_lines(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw radiating speed/action lines
    
    Parameters:
    - cx, cy: Center point
    - inner_radius: Where lines start
    - outer_radius: Where lines end
    - num_lines: Number of lines
    - color: Line color
    - width: Line thickness
    """
    import random
    
    cx = elem.get("cx", elem.get("x", 400))
    cy = elem.get("cy", elem.get("y", 400))
    inner_radius = elem.get("inner_radius", 150)
    outer_radius = elem.get("outer_radius", 400)
    num_lines = elem.get("num_lines", 60)
    color = parse_color(elem.get("color", "#000000"))
    line_width = elem.get("width", 1)
    
    seed = elem.get("seed")
    if seed:
        random.seed(seed)
    
    for i in range(num_lines):
        angle = math.radians(random.uniform(0, 360))
        
        # Randomize start and end positions
        start_r = inner_radius + random.uniform(0, inner_radius * 0.3)
        end_r = outer_radius + random.uniform(-outer_radius * 0.2, outer_radius * 0.3)
        
        x1 = cx + start_r * math.cos(angle)
        y1 = cy + start_r * math.sin(angle)
        x2 = cx + end_r * math.cos(angle)
        y2 = cy + end_r * math.sin(angle)
        
        draw.line([(int(x1), int(y1)), (int(x2), int(y2))], 
                  fill=color[:3], width=line_width)


def draw_sunburst(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw alternating colored sunburst rays
    
    Parameters:
    - cx, cy: Center point
    - radius: How far rays extend
    - num_rays: Number of ray segments
    - colors: List of alternating colors
    """
    cx = elem.get("cx", elem.get("x", 400))
    cy = elem.get("cy", elem.get("y", 400))
    radius = elem.get("radius", 600)
    num_rays = elem.get("num_rays", 24)
    colors = elem.get("colors", ['#00bcd4', '#ff5722'])
    
    # Parse colors
    parsed_colors = [parse_color(c) for c in colors]
    
    for i in range(num_rays):
        angle1 = math.radians(i * (360 / num_rays) - 90)
        angle2 = math.radians((i + 1) * (360 / num_rays) - 90)
        
        points = [
            (int(cx), int(cy)),
            (int(cx + radius * 1.5 * math.cos(angle1)), 
             int(cy + radius * 1.5 * math.sin(angle1))),
            (int(cx + radius * 1.5 * math.cos(angle2)), 
             int(cy + radius * 1.5 * math.sin(angle2)))
        ]
        
        color = parsed_colors[i % len(parsed_colors)]
        draw.polygon(points, fill=color[:3])


def draw_comic_awesome(img: Image.Image, draw: ImageDraw.Draw, elem: dict):
    """
    Draw complete "Awesome!" comic style composition
    
    All-in-one element that creates the full effect:
    - Sunburst background
    - Speed lines
    - Explosion burst
    - Halftone clouds
    - 3D text
    - Scattered dots
    """
    import random
    
    cx = elem.get("cx", 400)
    cy = elem.get("cy", 400)
    text = elem.get("text", "Awesome!")
    font_size = elem.get("font_size", 100)
    
    # Sunburst colors
    ray_colors = elem.get("ray_colors", ['#00bcd4', '#ff5722', '#e91e63', '#ff9800'])
    
    # Text colors
    text_fill = parse_color(elem.get("text_fill", "#e91e63"))
    text_extrude = parse_color(elem.get("text_extrude", "#880e4f"))
    
    seed = elem.get("seed", 42)
    random.seed(seed)
    
    # Get canvas size
    width, height = img.size
    
    # 1. Sunburst rays
    draw_sunburst(img, draw, {
        "cx": cx, "cy": cy,
        "radius": max(width, height),
        "num_rays": 32,
        "colors": ray_colors
    })
    
    # 2. Speed lines
    draw_speed_lines(img, draw, {
        "cx": cx, "cy": cy,
        "inner_radius": 150,
        "outer_radius": max(width, height) * 0.6,
        "num_lines": 80,
        "color": "#000000",
        "seed": seed
    })
    
    # 3. Halftone clouds
    cloud_positions = [
        (width * 0.15, height * 0.15, 100, 70),
        (width * 0.85, height * 0.12, 90, 60),
        (width * 0.1, height * 0.6, 85, 55),
        (width * 0.9, height * 0.55, 95, 65),
        (width * 0.18, height * 0.85, 90, 60),
        (width * 0.82, height * 0.88, 85, 55),
    ]
    for x, y, w, h in cloud_positions:
        draw_halftone_cloud(img, draw, {
            "cx": int(x), "cy": int(y),
            "width": w, "height": h
        })
    
    # 4. Explosion burst
    draw_explosion_burst(img, draw, {
        "cx": cx, "cy": cy,
        "size": min(width, height) * 0.35,
        "fill": "#ffeb3b",
        "points": 24,
        "seed": seed
    })
    
    # 5. Scattered dots
    for _ in range(25):
        dx = random.randint(50, width - 50)
        dy = random.randint(50, height - 50)
        # Avoid center
        if abs(dx - cx) < 150 and abs(dy - cy) < 100:
            continue
        radius = random.randint(5, 18)
        draw.ellipse([dx - radius, dy - radius, dx + radius, dy + radius],
                    fill=(255, 253, 231), outline=(0, 0, 0), width=2)
    
    # 6. Text with 3D effect
    font = get_font("Impact", font_size, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    tx = cx - text_width // 2
    ty = cy - text_height // 2 - 20
    
    # Extrusion
    for i in range(8, 0, -1):
        draw.text((tx - i*0.5, ty + i), text, fill=text_extrude[:3], font=font)
    
    # Outline
    for ox in range(-4, 5):
        for oy in range(-4, 5):
            if ox != 0 or oy != 0:
                draw.text((tx + ox, ty + oy), text, fill=(0, 0, 0), font=font)
    
    # Main text
    draw.text((tx, ty), text, fill=text_fill[:3], font=font)


def draw_halftone_overlay(img: Image.Image, elem: dict):
    """
    Add halftone dot pattern overlay
    
    Parameters:
    - dot_size: Size of dots
    - spacing: Space between dots
    - color: Dot color
    - angle: Pattern rotation
    - opacity: Overall opacity
    """
    dot_size = elem.get("dot_size", 4)
    spacing = elem.get("spacing", 8)
    color = parse_color(elem.get("color", "#000000"))
    angle = elem.get("angle", 45)
    opacity = elem.get("opacity", 0.3)
    
    width, height = img.size
    
    # Create halftone pattern
    pattern = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pattern_draw = ImageDraw.Draw(pattern)
    
    # Calculate rotated grid
    angle_rad = math.radians(angle)
    cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
    
    # Extend range to cover rotated pattern
    max_dim = int(math.sqrt(width**2 + height**2))
    
    for gy in range(-max_dim, max_dim, spacing):
        for gx in range(-max_dim, max_dim, spacing):
            # Rotate point
            rx = int(gx * cos_a - gy * sin_a + width // 2)
            ry = int(gx * sin_a + gy * cos_a + height // 2)
            
            if 0 <= rx < width and 0 <= ry < height:
                alpha = int(255 * opacity)
                pattern_draw.ellipse(
                    [rx - dot_size//2, ry - dot_size//2, 
                     rx + dot_size//2, ry + dot_size//2],
                    fill=color[:3] + (alpha,)
                )
    
    # Composite onto image
    img.alpha_composite(pattern)
