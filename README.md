# Canvas API

**Programmatic image generation via JSON descriptions**

A powerful Python/FastAPI drawing engine that generates images from declarative JSON. Perfect for:
- YouTube thumbnails with text effects
- Comic book pages and panels
- Social media graphics
- Infographics and diagrams
- Movie poster layouts
- Dynamic image generation

## 🚀 Quick Start

```python
from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

drawing = {
    'canvas': {'width': 800, 'height': 600, 'background': '#1a1a2e'},
    'elements': [
        {'type': 'rect', 'x': 50, 'y': 50, 'width': 200, 'height': 100, 'fill': '#ff6600'},
        {'type': 'text_3d', 'text': 'HELLO!', 'x': 400, 'y': 300, 'font_size': 72,
         'fill': '#ffcc00', 'extrude_color': '#ff6600', 'depth': 10, 'align': 'center'}
    ]
}

canvas = CanvasConfig(width=800, height=600)
request = DrawRequest(canvas=canvas, elements=drawing['elements'])
img = render_drawing(request)
img.save('output.png')
```

## 📦 Installation

```bash
cd canvas-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 🎨 Element Types

### Basic Shapes
| Element | Key Properties |
|---------|---------------|
| `rect` | x, y, width, height, fill, stroke, rx (rounded) |
| `circle` | cx, cy, r, fill, stroke |
| `ellipse` | cx, cy, rx, ry, fill, stroke |
| `line` | x1, y1, x2, y2, stroke, stroke_width |
| `polygon` | points, fill, stroke |
| `path` | d (SVG path data), fill, stroke |
| `star` | cx, cy, outer_r, inner_r, points, fill |

### Text Effects
| Element | Key Properties |
|---------|---------------|
| `text` | x, y, text, font_size, fill, align, shadow, outline |
| `text_3d` | 3D extrusion with depth, shadows, glow, multi-outline |
| `text_comic` | Comic style with auto-uppercase, rotation, extrusion |
| `text_gradient` | Multi-color gradient fills with angle control |
| `text_path` | Text along a curved path |

### Comic Elements
| Element | Key Properties |
|---------|---------------|
| `sunburst` | cx, cy, radius, num_rays, colors |
| `speed_lines` | cx, cy, inner_radius, outer_radius, num_lines |
| `explosion_burst` | cx, cy, size, fill, points, irregularity |
| `halftone_cloud` | cx, cy, width, height, dot_spacing |
| `comic_awesome` | All-in-one comic composition |

### Textures & Overlays
| Element | Key Properties |
|---------|---------------|
| `grunge` | style (noise/scratches/dust/grain), intensity, color |
| `halftone_overlay` | dot_size, spacing, color, angle, opacity |

### Import
| Element | Key Properties |
|---------|---------------|
| `svg` | src, x, y, scale, width, height |
| `image` | src, x, y, width, height, fit (cover/contain/fill) |

## 💥 Comic Text Examples

### 3D Extruded Text
```python
{
    'type': 'text_3d',
    'text': 'AWESOME!',
    'x': 400, 'y': 300,
    'font_size': 100,
    'fill': '#ffcc00',           # Yellow face
    'extrude_color': '#ff6600',  # Orange depth
    'depth': 12,
    'angle': 135,                # Extrusion direction
    'outlines': [
        {'color': '#ffffff', 'width': 5},
        {'color': '#000000', 'width': 2}
    ],
    'shadow': {'color': '#000000', 'blur': 10, 'offset_x': 8, 'offset_y': 8},
    'glow': {'color': '#ffff00', 'radius': 15},
    'align': 'center'
}
```

### Full Comic Composition
```python
{
    'type': 'comic_awesome',
    'cx': 400, 'cy': 400,
    'text': 'POW!',
    'font_size': 120,
    'ray_colors': ['#00bcd4', '#ff5722', '#e91e63'],
    'text_fill': '#ffeb3b',
    'text_extrude': '#ff6600',
    'seed': 42  # Reproducible randomness
}
```

## 🖼️ SVG Import

Import vector art from SVG files:

```python
{
    'type': 'svg',
    'src': '/path/to/artwork.svg',
    'x': 100, 'y': 50,
    'scale': 1.5,
    'opacity': 0.9
}
```

Supported SVG features:
- Basic shapes (rect, circle, ellipse, line, polygon, polyline)
- Paths (M, L, H, V, C, S, Q, T, Z commands)
- Transforms (translate, scale, rotate)
- Fill and stroke colors
- Groups (`<g>` elements)

## 🎬 Hybrid Workflow: AI + Canvas API

For complex illustrations, use AI to generate artwork and Canvas API for composition:

```python
# 1. Generate panel art with AI (Stable Diffusion, DALL-E, etc.)
# 2. Composite with Canvas API

elements = [
    # AI-generated background
    {'type': 'image', 'src': 'ai_background.png', 'x': 0, 'y': 0, 'width': 800, 'height': 600},
    
    # Comic effects
    {'type': 'explosion_burst', 'cx': 400, 'cy': 300, 'size': 200, 'fill': '#ffeb3b'},
    
    # Text overlay
    {'type': 'text_3d', 'text': 'BOOM!', 'x': 400, 'y': 300, ...},
    
    # Speech bubbles, panels, etc.
]
```

## 📁 Project Structure

```
canvas-api/
├── app/
│   └── routers/
│       ├── draw.py          # Main rendering engine
│       ├── text_effects.py  # Enhanced text & comic elements
│       └── svg_import.py    # SVG file import
├── demo/
│   ├── output/              # Generated images
│   ├── test_assets/         # SVG test files
│   └── *.py                 # Demo scripts
├── docs/
│   └── images/              # Documentation images
└── requirements.txt
```

## 🏃 Running Demos

```bash
cd canvas-api
source .venv/bin/activate

# Run individual demo
python demo/16_comic_elements_test.py

# Run all demos
./demo/run_all.sh
```

## 📝 API Reference

### CanvasConfig
```python
CanvasConfig(
    width=800,
    height=600,
    background='#ffffff'  # Color or 'transparent'
)
```

### DrawRequest
```python
DrawRequest(
    canvas=CanvasConfig(...),
    elements=[...],  # List of element dicts
    layers=[...]     # Optional multi-layer support
)
```

### render_drawing()
```python
img = render_drawing(request)  # Returns PIL.Image
img.save('output.png')
```

## 🎯 Best Practices

1. **Use absolute paths** for image/SVG imports
2. **Set seed** for reproducible random elements
3. **Layer order matters** - elements render in list order
4. **Align text** with `align: 'center'` and position at center point
5. **Use `fit: 'cover'`** for image panels to avoid distortion

## 📄 License

MIT License - © 2026 Ryan Tischer

## 🔗 Links

- [OpenClaw](https://openclaw.ai) - AI assistant framework
- [Demo Gallery](./demo/output/) - Example outputs
