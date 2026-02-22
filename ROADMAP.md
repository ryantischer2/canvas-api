# Canvas Draw API - Roadmap

Based on architectural review (Feb 2026) with recommendations for making the API more powerful for AI workflows and comic/manga creators.

## ✅ Phase 1: Layering & Blending (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Layer System
- Multi-layer support via `layers` array in DrawRequest
- Each layer has: `id`, `elements`, `opacity`, `blend_mode`, `visible`, `filters`
- Backward compatible - legacy `elements` array still works

### Blend Modes Implemented
- `normal` - Standard compositing
- `multiply` - Darken, multiply colors
- `screen` - Lighten, inverse multiply
- `overlay` - Combines multiply/screen based on base
- `soft_light` - Softer overlay variant
- `hard_light` - Harsh overlay variant
- `difference` - Absolute difference
- `add` - Additive blending
- `subtract` - Subtractive blending
- `darken` - Keep darker pixels
- `lighten` - Keep lighter pixels

### Filters Implemented (per-layer)
- `blur` - Gaussian blur with configurable radius
- `sharpen` - Edge sharpening
- `glow` - Blur + screen blend for glow effect
- `bloom` - Threshold-based highlight glow
- `emboss` - 3D emboss effect
- `contour` - Edge detection
- `edge_enhance` - Sharpen edges
- `smooth` - Noise reduction
- `vignette` - Darkened edges
- `noise` - Random noise overlay
- `grayscale` - Desaturate
- `sepia` - Warm vintage tone
- `invert` - Color inversion

### Example Usage
```json
{
  "canvas": {"width": 800, "height": 600, "background": "#ffffff"},
  "layers": [
    {
      "id": "background",
      "elements": [{"type": "rect", "x": 0, "y": 0, "width": 800, "height": 600, "fill": "#f0f0f0"}]
    },
    {
      "id": "shapes",
      "elements": [{"type": "circle", "cx": 400, "cy": 300, "r": 100, "fill": "#ff0000"}],
      "blend_mode": "multiply",
      "opacity": 0.8
    },
    {
      "id": "glow_layer",
      "elements": [{"type": "text", "x": 300, "y": 280, "text": "GLOW", "font_size": 48}],
      "filters": [{"filter_type": "glow", "radius": 10}]
    }
  ]
}
```

---

## ✅ Phase 2: Text Enhancements (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Features Implemented
- [x] Gradient fills on text (linear, multi-color)
- [x] Drop shadows with configurable offset/blur/color
- [x] Text along path (arc, circle, wave, bezier curves)
- [x] Outline/stroke on text with configurable width
- [x] Letter spacing control
- [x] Line height control
- [x] Word wrap with max_width
- [x] Text alignment (left, center, right)
- [ ] 3D extrusion effect (future)

### Text Element Properties
```json
{
  "type": "text",
  "x": 50, "y": 80,
  "text": "Enhanced Text",
  "font_size": 36,
  "fill": "#333333",
  "letter_spacing": 5,
  "line_height": 1.4,
  "max_width": 300,
  "align": "center",
  "shadow": {"color": "#00000080", "offset_x": 3, "offset_y": 3, "blur": 4},
  "outline": {"color": "#ffffff", "width": 2},
  "gradient": {"colors": ["#ff0000", "#0000ff"], "angle": 45}
}
```

### Text Path Element (Curved Text)
```json
{
  "type": "text_path",
  "text": "CURVED TEXT",
  "path_type": "arc",  // arc, circle, wave, bezier
  "cx": 200, "cy": 200,
  "radius": 100,
  "font_size": 24,
  "fill": "#000000"
}
```

Path types:
- `arc` - Text follows circular arc (cx, cy, radius, start_angle)
- `circle` - Text distributed around full circle
- `wave` - Sinusoidal wave (x, y, amplitude, frequency)
- `bezier` - Cubic bezier curve (points: [[x,y], [x,y], [x,y], [x,y]])

---

## ✅ Phase 3: Multi-Format Output (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoints Added

| Endpoint | Format | Features |
|----------|--------|----------|
| `POST /api/draw/render?format=webp` | WebP | Quality param (1-100) |
| `POST /api/draw/render/webp` | WebP | Quality + lossless options |
| `POST /api/draw/render/pdf` | PDF | DPI control, print-ready |
| `POST /api/draw/render/svg` | SVG | Vector output, scalable |

### WebP Export
```bash
POST /api/draw/render/webp?quality=90&lossless=false
```

### PDF Export
```bash
POST /api/draw/render/pdf?dpi=300&title=MyDrawing
```
- Configurable DPI for print quality
- Requires reportlab (installed)

### SVG Export
```bash
POST /api/draw/render/svg
```
- Converts basic shapes (rect, circle, ellipse, line, text, polygon, path)
- Complex effects rendered as embedded raster (best effort)
- Fully scalable vector output

---

## ✅ Phase 4: Animation Frames (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoint
```bash
POST /api/draw/render/animation
```

### Features
- [x] GIF sequence generation
- [x] APNG export (animated PNG with transparency)
- [x] Per-frame duration control
- [x] Loop control
- [x] Each frame supports full elements/layers

### Request Format
```json
{
  "canvas": {"width": 200, "height": 200, "background": "#ffffff"},
  "frames": [
    {
      "elements": [{"type": "circle", "cx": 50, "cy": 100, "r": 30, "fill": "#ff0000"}],
      "duration_ms": 100
    },
    {
      "elements": [{"type": "circle", "cx": 100, "cy": 100, "r": 30, "fill": "#ff0000"}],
      "duration_ms": 100
    },
    {
      "elements": [{"type": "circle", "cx": 150, "cy": 100, "r": 30, "fill": "#ff0000"}],
      "duration_ms": 100
    }
  ],
  "loop": true,
  "format": "gif"
}
```

### Output Formats
- `gif` - Standard GIF (256 colors, lossy transparency)
- `apng` - Animated PNG (full color, alpha transparency)

---

## ✅ Phase 5: Script-to-Layout (Comics) (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoints
- `POST /api/draw/comic/layout` - Render comic from script
- `POST /api/draw/comic/layout/json` - Get layout as JSON for customization

### Features
- [x] Auto panel layout generation (1-6+ panels)
- [x] Multiple layout styles: auto, grid, manga, webtoon
- [x] Dialogue to speech bubble conversion
- [x] Emotion-based bubble styles (speech, thought, shout)
- [x] Action/caption box generation
- [x] Page numbering
- [ ] CBZ/PDF multi-page export (future)
- [ ] Right-to-left manga mode (future)

### Request Format
```json
{
  "canvas": {"width": 800, "height": 1000, "background": "#ffffff"},
  "panels": [
    {
      "dialogue": [
        {"character": "Hero", "text": "Hello!", "emotion": "happy"},
        {"character": "Villain", "text": "We meet again!", "emotion": "angry"}
      ],
      "action": "Our heroes face off in the abandoned warehouse.",
      "size": "large"
    },
    {
      "dialogue": [{"character": "Hero", "text": "This ends now."}],
      "size": "normal"
    }
  ],
  "style": "comic"
}
```

### Layout Types
- `auto` - Intelligent layout based on panel count
- `grid` - Even grid layout (2x2, 2x3, etc.)
- `manga` - Vertical strips, right-to-left reading
- `webtoon` - Tall stacked panels for vertical scroll

---

## ✅ Phase 7: GPU Acceleration (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoints
- `GET /api/draw/gpu/status` - Check GPU availability
- `POST /api/draw/gpu/benchmark` - Run performance benchmark
- `POST /api/draw/gpu/batch` - Batch process images

### Features
- [x] CuPy/NumPy dual backend (auto-detect GPU)
- [x] GPU-accelerated filters: blur, brightness, contrast, saturation, grayscale, invert, threshold
- [x] GPU-accelerated blend modes: multiply, screen, overlay, add
- [x] Batch processing endpoint
- [x] Performance benchmarking
- [ ] 4K+ resolution optimization (future)

### Usage
```python
# Check backend
GET /api/draw/gpu/status
# → {"gpu_available": true, "backend": "cuda", ...}

# Batch process
POST /api/draw/gpu/batch
{
  "operation": "blur",
  "images": ["base64...", "base64..."],
  "params": {"radius": 5}
}
```

---

## ✅ Phase 8: AI Integration (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoints
- `GET /api/draw/ai/status` - Check Ollama connection
- `POST /api/draw/ai/generate` - Natural language → image
- `POST /api/draw/ai/generate/json` - NL → JSON only
- `POST /api/draw/ai/refine` - Modify existing drawing with NL
- `POST /api/draw/ai/scene` - Scene description → comic panel
- `POST /api/draw/ai/template` - Template + customization
- `GET /api/draw/ai/templates` - List available templates

### Features
- [x] Natural language → drawing JSON (via Llama 3.3 on Spark)
- [x] Iterative refinement endpoint
- [x] Scene description → comic elements
- [x] Template-based generation with AI customization
- [x] Template library: social_post, youtube_thumbnail, comic_panel, meme
- [ ] Webhooks for async rendering (future)
- [ ] Batch variants generation (future)

### Usage
```bash
# Generate from description
POST /api/draw/ai/generate
{"prompt": "A sunset gradient background with 'Hello World' in white text centered"}

# Refine existing
POST /api/draw/ai/refine
{
  "current": {"canvas": {...}, "elements": [...]},
  "refinement": "Make the background darker and add a border"
}

# Scene to comic
POST /api/draw/ai/scene
{"description": "A hero stands on a cliff looking at the sunset", "style": "manga"}
```

### Configuration
- `OLLAMA_URL`: Ollama endpoint (default: http://192.168.1.153:11434)
- `OLLAMA_MODEL`: Default model (default: llama3.3:70b)

---

## ✅ Phase 6: Asset Library (COMPLETE)

**Status:** Implemented Feb 22, 2026

### Endpoints
- `POST /api/draw/assets` - Create/update asset
- `GET /api/draw/assets` - List assets (filter by type)
- `GET /api/draw/assets/{id}` - Get asset by ID
- `DELETE /api/draw/assets/{id}` - Delete asset
- `POST /api/draw/assets/preload` - Load built-in assets
- `POST /api/draw/render/with-assets` - Render with asset resolution

### Asset Types
- `gradient` - Reusable gradient definitions
- `pattern` - Halftone/texture patterns
- `template` - Element templates (bubbles, layouts)
- `image` - Base64 encoded images

### Built-in Assets (via /preload)
**Gradients:** sunset, ocean, forest, fire, purple, night
**Patterns:** dots, lines, grid
**Templates:** speech/thought/shout bubbles, panel layouts

### Usage
```json
{
  "elements": [
    {"asset": "gradient_sunset", "x": 0, "y": 0, "width": 800, "height": 600},
    {"asset": "bubble_speech", "x": 100, "y": 100, "width": 200, "height": 80, "text": "Hello!"}
  ]
}
```

Asset properties can be overridden in the element definition.

---

## Architecture Notes

### Current Stack
- **Backend:** Python 3.11+ / FastAPI
- **Rendering:** Pillow (PIL) with NumPy for advanced blend modes
- **Storage:** Local filesystem
- **Server:** Uvicorn

### Infrastructure
- **Primary:** Mac Mini M4 (development)
- **GPU Server:** DGX Spark @ 192.168.1.153 (NVIDIA Grace, Ollama)

### API Endpoints
- `POST /api/draw/render` - Main render endpoint (PNG/JPEG/WebP)
- `POST /api/draw/preview` - Thumbnail preview (base64)
- `GET /api/draw/elements` - List available element types (TODO)
- `GET /api/draw/filters` - List available filters (TODO)

---

## Contributing

This is a personal project but structured for potential open-source release. Key principles:
1. JSON-in, image-out simplicity
2. No external API dependencies for core rendering
3. GPU optional, CPU fallback always works
4. Backward compatible API changes
