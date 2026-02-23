# Canvas API Demos

Run demos from the project root with the virtual environment activated:

```bash
cd ~/Projects/canvas-api
source .venv/bin/activate
python demo/01_shapes.py
```

Output goes to `demo/output/`.

---

## Basic Elements

| Demo | Description |
|------|-------------|
| **01_shapes.py** | Basic shapes: rect, circle, ellipse, line, polygon, star |
| **02_gradients.py** | Linear, radial, and conic gradients |
| **03_text_effects.py** | Text styling: shadows, outlines, 3D extrusion |

## Advanced Features

| Demo | Description |
|------|-------------|
| **04_ai_pipeline.py** | AI image generation integration (Stablehorde) |
| **05_animation.py** | Keyframe animations, GIF export |
| **06_filters.py** | Image filters: blur, grayscale, sepia, etc. |

## Production Templates

| Demo | Description |
|------|-------------|
| **07_youtube_thumbnail.py** | YouTube thumbnail templates |
| **08_social_posts.py** | Social media post templates |
| **09_comic_page.py** | Comic page layout basics |
| **10_covers_infographic.py** | Book covers and infographics |

## Comic Creation

| Demo | Description |
|------|-------------|
| **11_comic_dog_hero.py** | Simple comic with dog silhouettes |
| **12_movie_generator.py** | Animated movie (120 frames @ 12fps) |
| **13_bark_knight_comic.py** | ⭐ **Full comic workflow**: AI art + Canvas API composition |

## Element Showcases

| Demo | Description |
|------|-------------|
| **14_text_effects_showcase.py** | All text effect options |
| **15_awesome_reference.py** | `comic_awesome` element demo |
| **16_comic_elements_test.py** | Speech bubbles, speed lines, bursts |
| **17_svg_import_test.py** | SVG vector import |
| **18_templates_test.py** | Template system |
| **19_patterns_test.py** | Pattern fills |
| **20_more_templates_test.py** | Additional templates |
| **21_animation_test.py** | Animation keyframes |

## Hand-Drawn / Sketch Mode

| Demo | Description |
|------|-------------|
| **23_laser_elephant.py** | Artistic recreation with 2600+ elements |
| **24_sketch_mode.py** | Sketch/wobble mode comparison on shapes |
| **25_hand_drawn_scene.py** | Full sketchy scene: house, trees, notes |
| **26_notebook_effects.py** | Graph paper, highlighters, coffee stains |
| **27_art_supplies.py** | ⭐ **Full art toolkit**: pencil, charcoal, torn paper, arrows, whiteboard, chalkboard |

---

## Highlight: Bark Knight Comic (Demo 13)

Full hybrid AI + Canvas API workflow:

1. **AI Panel Generation** - Stablehorde generates character art
2. **Canvas Composition** - Adds speech bubbles, captions, SFX, layout
3. **Production Ready** - 800x1200 comic page output

Key patterns demonstrated:
- `text_box` element for centered captions
- `create_speech_bubble()` with proper text sizing
- `create_sfx()` with starburst effects
- Panel layout with borders and gutters

```bash
python demo/13_bark_knight_comic.py
# Output: demo/output/13_bark_knight_comic.png
```
