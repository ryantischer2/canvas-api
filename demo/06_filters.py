#!/usr/bin/env python3
"""
Demo 07: Filters & Effects
Shows all available image filters and effects.
"""
import sys
sys.path.insert(0, '..')

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig, apply_filter


def apply_filters(img, filters):
    """Apply a list of filters to an image"""
    for f in filters:
        img = apply_filter(img, f)
    return img

def create_base_image():
    """Create a base image to apply filters to"""
    drawing = {
        'canvas': {'width': 300, 'height': 200, 'background': '#ffffff'},
        'elements': [
            # Gradient background
            {'type': 'gradient', 'x': 0, 'y': 0, 'width': 300, 'height': 200,
             'colors': ['#3498db', '#9b59b6'], 'angle': 45},
            
            # Some shapes
            {'type': 'circle', 'x': 80, 'y': 100, 'radius': 40, 'fill': '#e74c3c'},
            {'type': 'rect', 'x': 150, 'y': 60, 'width': 80, 'height': 80, 'fill': '#2ecc71'},
            {'type': 'triangle', 'x': 200, 'y': 100, 'size': 60, 'fill': '#f39c12'},
            
            # Text
            {'type': 'text', 'x': 150, 'y': 170, 'text': 'FILTERS', 
             'font_size': 24, 'fill': '#ffffff', 'align': 'center'},
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    request = DrawRequest(canvas=canvas, elements=drawing['elements'])
    return render_drawing(request)


def main():
    import os
    from PIL import Image
    
    os.makedirs('output', exist_ok=True)
    
    print("Canvas API - Filter Demos\n")
    
    # Create base image
    print("Creating base image...")
    base_img = create_base_image()
    base_img.save('output/06_filter_original.png')
    print("✅ Saved output/06_filter_original.png\n")
    
    # Define all filters to demonstrate
    filters_to_demo = [
        {'name': 'blur', 'filter': {'type': 'blur', 'radius': 5}},
        {'name': 'sharpen', 'filter': {'type': 'sharpen', 'factor': 2.0}},
        {'name': 'brightness_up', 'filter': {'type': 'brightness', 'factor': 1.5}},
        {'name': 'brightness_down', 'filter': {'type': 'brightness', 'factor': 0.6}},
        {'name': 'contrast_up', 'filter': {'type': 'contrast', 'factor': 1.8}},
        {'name': 'saturation_up', 'filter': {'type': 'saturation', 'factor': 2.0}},
        {'name': 'saturation_down', 'filter': {'type': 'saturation', 'factor': 0.3}},
        {'name': 'grayscale', 'filter': {'type': 'grayscale'}},
        {'name': 'sepia', 'filter': {'type': 'sepia'}},
        {'name': 'invert', 'filter': {'type': 'invert'}},
        {'name': 'posterize', 'filter': {'type': 'posterize', 'levels': 4}},
        {'name': 'pixelate', 'filter': {'type': 'pixelate', 'pixel_size': 10}},
        {'name': 'noise', 'filter': {'type': 'noise', 'amount': 30}},
    ]
    
    print("Applying filters...")
    
    for f in filters_to_demo:
        img_copy = base_img.copy()
        filtered = apply_filters(img_copy, [f['filter']])
        filtered.save(f"output/06_filter_{f['name']}.png")
        print(f"  ✅ {f['name']}")
    
    # Create a comparison grid
    print("\nCreating comparison grid...")
    
    grid_width = 4
    grid_height = 4
    thumb_w, thumb_h = 300, 200
    padding = 10
    label_height = 30
    
    grid_img = Image.new('RGB', 
        (grid_width * (thumb_w + padding) + padding, 
         grid_height * (thumb_h + label_height + padding) + padding),
        '#1e1e1e')
    
    from PIL import ImageDraw, ImageFont
    grid_draw = ImageDraw.Draw(grid_img)
    
    all_images = [{'name': 'Original', 'img': base_img}]
    for f in filters_to_demo:
        img = Image.open(f"output/06_filter_{f['name']}.png")
        all_images.append({'name': f['name'].replace('_', ' ').title(), 'img': img})
    
    for idx, item in enumerate(all_images[:16]):
        row = idx // grid_width
        col = idx % grid_width
        
        x = padding + col * (thumb_w + padding)
        y = padding + row * (thumb_h + label_height + padding)
        
        grid_img.paste(item['img'], (x, y))
        
        # Add label
        label_y = y + thumb_h + 5
        try:
            grid_draw.text((x + thumb_w // 2, label_y), item['name'], 
                          fill='#ffffff', anchor='mt')
        except:
            grid_draw.text((x + 10, label_y), item['name'], fill='#ffffff')
    
    grid_img.save('output/06_filters_grid.png')
    print("✅ Saved output/06_filters_grid.png")
    
    print("\n🎉 Filter demos complete!")
    print("   Check the output/ directory for filtered images.")


if __name__ == '__main__':
    main()
