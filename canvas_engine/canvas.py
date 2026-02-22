"""
Canvas - Main rendering engine using Cairo
"""
import cairo
import math
import re
from typing import List, Optional, Union, Tuple
from pathlib import Path as FilePath
from io import BytesIO

from .elements import (
    Element, Rect, Circle, Ellipse, Line, Path, Polygon,
    Text, Image, Group, Arc, Transform
)
from .styles import (
    LinearGradient, RadialGradient, Shadow, Stroke, 
    parse_color, ColorStop
)


class Canvas:
    """High-quality drawing canvas using Cairo"""
    
    def __init__(self, width: int, height: int, background: Optional[str] = None):
        self.width = width
        self.height = height
        self.background = background
        self.elements: List[Element] = []
        
        # Create Cairo surface and context
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        self.ctx = cairo.Context(self.surface)
        
        # Fill background if specified
        if background:
            r, g, b, a = parse_color(background)
            self.ctx.set_source_rgba(r, g, b, a)
            self.ctx.paint()
    
    def add(self, *elements: Element) -> "Canvas":
        """Add elements to the canvas"""
        for elem in elements:
            self.elements.append(elem)
            self._draw_element(elem)
        return self
    
    def clear(self, background: Optional[str] = None) -> "Canvas":
        """Clear the canvas"""
        bg = background or self.background or "#ffffff"
        r, g, b, a = parse_color(bg)
        self.ctx.set_source_rgba(r, g, b, a)
        self.ctx.paint()
        self.elements.clear()
        return self
    
    def _apply_transform(self, transform: Optional[Transform]):
        """Apply transformation to context"""
        if not transform:
            return
        
        self.ctx.save()
        
        # Translate to origin, transform, translate back
        self.ctx.translate(transform.origin_x, transform.origin_y)
        self.ctx.translate(transform.translate_x, transform.translate_y)
        self.ctx.rotate(math.radians(transform.rotate))
        self.ctx.scale(transform.scale_x, transform.scale_y)
        self.ctx.translate(-transform.origin_x, -transform.origin_y)
    
    def _set_fill(self, fill: Union[str, LinearGradient, RadialGradient, None],
                  bounds: Tuple[float, float, float, float] = None):
        """Set fill style on context"""
        if fill is None:
            return False
        
        if isinstance(fill, str):
            r, g, b, a = parse_color(fill)
            self.ctx.set_source_rgba(r, g, b, a)
        
        elif isinstance(fill, LinearGradient):
            pattern = cairo.LinearGradient(fill.x1, fill.y1, fill.x2, fill.y2)
            for stop in fill.stops:
                r, g, b, a = parse_color(stop.color)
                pattern.add_color_stop_rgba(stop.offset, r, g, b, a)
            self.ctx.set_source(pattern)
        
        elif isinstance(fill, RadialGradient):
            fx = fill.fx if fill.fx is not None else fill.cx
            fy = fill.fy if fill.fy is not None else fill.cy
            pattern = cairo.RadialGradient(fx, fy, fill.fr, fill.cx, fill.cy, fill.radius)
            for stop in fill.stops:
                r, g, b, a = parse_color(stop.color)
                pattern.add_color_stop_rgba(stop.offset, r, g, b, a)
            self.ctx.set_source(pattern)
        
        return True
    
    def _set_stroke(self, stroke: Optional[Stroke]):
        """Set stroke style on context"""
        if not stroke:
            return False
        
        r, g, b, a = parse_color(stroke.color)
        self.ctx.set_source_rgba(r, g, b, a)
        self.ctx.set_line_width(stroke.width)
        
        # Line cap
        caps = {"butt": cairo.LINE_CAP_BUTT, "round": cairo.LINE_CAP_ROUND, "square": cairo.LINE_CAP_SQUARE}
        self.ctx.set_line_cap(caps.get(stroke.line_cap, cairo.LINE_CAP_ROUND))
        
        # Line join
        joins = {"miter": cairo.LINE_JOIN_MITER, "round": cairo.LINE_JOIN_ROUND, "bevel": cairo.LINE_JOIN_BEVEL}
        self.ctx.set_line_join(joins.get(stroke.line_join, cairo.LINE_JOIN_ROUND))
        
        # Dash pattern
        if stroke.dash:
            self.ctx.set_dash(stroke.dash)
        else:
            self.ctx.set_dash([])
        
        return True
    
    def _draw_shadow(self, elem: Element, draw_path_fn):
        """Draw shadow for an element"""
        if not elem.shadow:
            return
        
        shadow = elem.shadow
        self.ctx.save()
        
        # Offset for shadow
        self.ctx.translate(shadow.offset_x, shadow.offset_y)
        
        # Draw shadow shape
        draw_path_fn()
        r, g, b, a = parse_color(shadow.color)
        self.ctx.set_source_rgba(r, g, b, a)
        self.ctx.fill()
        
        self.ctx.restore()
    
    def _draw_element(self, elem: Element):
        """Draw a single element"""
        self.ctx.save()
        
        # Apply opacity
        if elem.opacity < 1.0:
            self.ctx.push_group()
        
        # Apply transform
        if elem.transform:
            self._apply_transform(elem.transform)
        
        # Dispatch to specific draw method
        if isinstance(elem, Rect):
            self._draw_rect(elem)
        elif isinstance(elem, Circle):
            self._draw_circle(elem)
        elif isinstance(elem, Ellipse):
            self._draw_ellipse(elem)
        elif isinstance(elem, Line):
            self._draw_line(elem)
        elif isinstance(elem, Path):
            self._draw_path(elem)
        elif isinstance(elem, Polygon):
            self._draw_polygon(elem)
        elif isinstance(elem, Arc):
            self._draw_arc(elem)
        elif isinstance(elem, Text):
            self._draw_text(elem)
        elif isinstance(elem, Image):
            self._draw_image(elem)
        elif isinstance(elem, Group):
            self._draw_group(elem)
        
        # Apply opacity
        if elem.opacity < 1.0:
            self.ctx.pop_group_to_source()
            self.ctx.paint_with_alpha(elem.opacity)
        
        self.ctx.restore()
    
    def _draw_rect(self, rect: Rect):
        """Draw a rectangle"""
        def path_fn():
            if rect.corner_radius > 0:
                r = rect.corner_radius
                x, y, w, h = rect.x, rect.y, rect.width, rect.height
                self.ctx.new_path()
                self.ctx.arc(x + w - r, y + r, r, -math.pi/2, 0)
                self.ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
                self.ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi)
                self.ctx.arc(x + r, y + r, r, math.pi, 3*math.pi/2)
                self.ctx.close_path()
            else:
                self.ctx.rectangle(rect.x, rect.y, rect.width, rect.height)
        
        # Shadow
        self._draw_shadow(rect, path_fn)
        
        # Fill
        path_fn()
        if self._set_fill(rect.fill):
            self.ctx.fill_preserve()
        
        # Stroke
        stroke = rect.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_circle(self, circle: Circle):
        """Draw a circle"""
        def path_fn():
            self.ctx.arc(circle.cx, circle.cy, circle.r, 0, 2 * math.pi)
        
        self._draw_shadow(circle, path_fn)
        
        path_fn()
        if self._set_fill(circle.fill):
            self.ctx.fill_preserve()
        
        stroke = circle.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_ellipse(self, ellipse: Ellipse):
        """Draw an ellipse"""
        def path_fn():
            self.ctx.save()
            self.ctx.translate(ellipse.cx, ellipse.cy)
            self.ctx.scale(ellipse.rx, ellipse.ry)
            self.ctx.arc(0, 0, 1, 0, 2 * math.pi)
            self.ctx.restore()
        
        self._draw_shadow(ellipse, path_fn)
        
        path_fn()
        if self._set_fill(ellipse.fill):
            self.ctx.fill_preserve()
        
        stroke = ellipse.get_stroke()
        if stroke and self._set_stroke(stroke):
            # Adjust stroke width for scaling
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_line(self, line: Line):
        """Draw a line"""
        self.ctx.move_to(line.x1, line.y1)
        self.ctx.line_to(line.x2, line.y2)
        
        stroke = line.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _parse_svg_path(self, d: str):
        """Parse SVG path data and draw to context"""
        commands = re.findall(r'([MmLlHhVvCcSsQqTtAaZz])\s*([-\d.,\s]*)', d)
        
        current_x, current_y = 0, 0
        start_x, start_y = 0, 0
        last_control = None
        
        for cmd, args in commands:
            nums = [float(n) for n in re.findall(r'-?\d+\.?\d*', args)]
            relative = cmd.islower()
            cmd = cmd.upper()
            
            if cmd == 'M':
                if relative and self.ctx.has_current_point():
                    current_x += nums[0]
                    current_y += nums[1]
                else:
                    current_x, current_y = nums[0], nums[1]
                self.ctx.move_to(current_x, current_y)
                start_x, start_y = current_x, current_y
                
            elif cmd == 'L':
                for i in range(0, len(nums), 2):
                    if relative:
                        current_x += nums[i]
                        current_y += nums[i+1]
                    else:
                        current_x, current_y = nums[i], nums[i+1]
                    self.ctx.line_to(current_x, current_y)
                    
            elif cmd == 'H':
                for n in nums:
                    if relative:
                        current_x += n
                    else:
                        current_x = n
                    self.ctx.line_to(current_x, current_y)
                    
            elif cmd == 'V':
                for n in nums:
                    if relative:
                        current_y += n
                    else:
                        current_y = n
                    self.ctx.line_to(current_x, current_y)
                    
            elif cmd == 'C':
                for i in range(0, len(nums), 6):
                    x1, y1, x2, y2, x, y = nums[i:i+6]
                    if relative:
                        x1 += current_x; y1 += current_y
                        x2 += current_x; y2 += current_y
                        x += current_x; y += current_y
                    self.ctx.curve_to(x1, y1, x2, y2, x, y)
                    last_control = (x2, y2)
                    current_x, current_y = x, y
                    
            elif cmd == 'Q':
                for i in range(0, len(nums), 4):
                    x1, y1, x, y = nums[i:i+4]
                    if relative:
                        x1 += current_x; y1 += current_y
                        x += current_x; y += current_y
                    # Convert quadratic to cubic
                    cx1 = current_x + 2/3 * (x1 - current_x)
                    cy1 = current_y + 2/3 * (y1 - current_y)
                    cx2 = x + 2/3 * (x1 - x)
                    cy2 = y + 2/3 * (y1 - y)
                    self.ctx.curve_to(cx1, cy1, cx2, cy2, x, y)
                    last_control = (x1, y1)
                    current_x, current_y = x, y
                    
            elif cmd == 'Z':
                self.ctx.close_path()
                current_x, current_y = start_x, start_y
    
    def _draw_path(self, path: Path):
        """Draw an SVG path"""
        def path_fn():
            self.ctx.new_path()
            self._parse_svg_path(path.d)
        
        self._draw_shadow(path, path_fn)
        
        path_fn()
        if self._set_fill(path.fill):
            self.ctx.fill_preserve()
        
        stroke = path.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_polygon(self, polygon: Polygon):
        """Draw a polygon"""
        if len(polygon.points) < 3:
            return
        
        def path_fn():
            self.ctx.move_to(polygon.points[0][0], polygon.points[0][1])
            for p in polygon.points[1:]:
                self.ctx.line_to(p[0], p[1])
            self.ctx.close_path()
        
        self._draw_shadow(polygon, path_fn)
        
        path_fn()
        if self._set_fill(polygon.fill):
            self.ctx.fill_preserve()
        
        stroke = polygon.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_arc(self, arc: Arc):
        """Draw an arc or pie slice"""
        start = math.radians(arc.start_angle)
        end = math.radians(arc.end_angle)
        
        def path_fn():
            if arc.pie:
                self.ctx.move_to(arc.cx, arc.cy)
                self.ctx.arc(arc.cx, arc.cy, arc.r, start, end)
                self.ctx.close_path()
            else:
                self.ctx.arc(arc.cx, arc.cy, arc.r, start, end)
        
        self._draw_shadow(arc, path_fn)
        
        path_fn()
        if self._set_fill(arc.fill):
            self.ctx.fill_preserve()
        
        stroke = arc.get_stroke()
        if stroke and self._set_stroke(stroke):
            self.ctx.stroke()
        else:
            self.ctx.new_path()
    
    def _draw_text(self, text: Text):
        """Draw text"""
        # Set font
        weight = cairo.FONT_WEIGHT_BOLD if text.font_weight == "bold" else cairo.FONT_WEIGHT_NORMAL
        slant = cairo.FONT_SLANT_ITALIC if text.font_style == "italic" else cairo.FONT_SLANT_NORMAL
        self.ctx.select_font_face(text.font_family, slant, weight)
        self.ctx.set_font_size(text.font_size)
        
        # Get text extents for alignment
        extents = self.ctx.text_extents(text.text)
        
        x = text.x
        y = text.y
        
        # Horizontal alignment
        if text.align == "center":
            x -= extents.width / 2
        elif text.align == "right":
            x -= extents.width
        
        # Vertical baseline
        if text.baseline == "middle":
            y += extents.height / 2
        elif text.baseline == "bottom":
            y += extents.height
        
        self.ctx.move_to(x, y)
        
        if self._set_fill(text.fill):
            self.ctx.show_text(text.text)
    
    def _draw_image(self, img: Image):
        """Draw an external image"""
        try:
            # Load image
            img_surface = cairo.ImageSurface.create_from_png(img.src)
            img_width = img_surface.get_width()
            img_height = img_surface.get_height()
            
            # Calculate dimensions
            w = img.width or img_width
            h = img.height or img_height
            
            self.ctx.save()
            self.ctx.translate(img.x, img.y)
            
            if img.width or img.height:
                scale_x = w / img_width
                scale_y = h / img_height
                self.ctx.scale(scale_x, scale_y)
            
            self.ctx.set_source_surface(img_surface, 0, 0)
            self.ctx.paint_with_alpha(img.opacity)
            self.ctx.restore()
        except Exception as e:
            print(f"Failed to load image {img.src}: {e}")
    
    def _draw_group(self, group: Group):
        """Draw a group of elements"""
        self.ctx.save()
        
        if group.transform:
            self._apply_transform(group.transform)
        
        for child in group.children:
            self._draw_element(child)
        
        self.ctx.restore()
    
    # Output methods
    def save(self, path: str, format: str = None):
        """Save canvas to file"""
        path = FilePath(path)
        fmt = format or path.suffix.lower().lstrip('.')
        
        if fmt == 'png':
            self.surface.write_to_png(str(path))
        elif fmt == 'pdf':
            pdf = cairo.PDFSurface(str(path), self.width, self.height)
            ctx = cairo.Context(pdf)
            ctx.set_source_surface(self.surface, 0, 0)
            ctx.paint()
            pdf.finish()
        elif fmt == 'svg':
            svg = cairo.SVGSurface(str(path), self.width, self.height)
            ctx = cairo.Context(svg)
            ctx.set_source_surface(self.surface, 0, 0)
            ctx.paint()
            svg.finish()
        else:
            raise ValueError(f"Unsupported format: {fmt}")
    
    def to_png_bytes(self) -> bytes:
        """Get PNG as bytes"""
        buf = BytesIO()
        self.surface.write_to_png(buf)
        return buf.getvalue()
    
    def to_base64(self) -> str:
        """Get PNG as base64 string"""
        import base64
        return base64.b64encode(self.to_png_bytes()).decode()
    
    def to_data_url(self) -> str:
        """Get PNG as data URL"""
        return f"data:image/png;base64,{self.to_base64()}"
