# Canvas API Demos

Production-ready templates and examples.

## Quick Start

```bash
cd demo
./run_all.sh              # Run all demos
python 09_comic_page.py   # Run specific demo
```

## Demos

| # | Name | Description |
|---|------|-------------|
| 01 | [Shapes](01_shapes.py) | All supported shape types |
| 02 | [Gradients](02_gradients.py) | Gradients & background patterns |
| 03 | [Text Effects](03_text_effects.py) | Shadows, glow, outlines |
| 04 | [AI Pipeline](04_ai_pipeline.py) | Natural language → image (requires Ollama) |
| 05 | [Animation](05_animation.py) | Animated GIFs |
| 06 | [Filters](06_filters.py) | All 13 image filters |
| 07 | [YouTube Thumbnails](07_youtube_thumbnail.py) | 4 style variants (1280×720) |
| 08 | [Social Posts](08_social_posts.py) | Instagram, Twitter, LinkedIn templates |
| 09 | [Comic Page](09_comic_page.py) | Professional 6-panel comic |
| 10 | [Covers & Infographics](10_covers_infographic.py) | Podcast, album art, stats |
| 11 | [Dog Hero Comic](11_comic_dog_hero.py) | **Full comic story** - 8 panels with hero dog |
| 12 | [Movie Generator](12_movie_generator.py) | **10-second video** - 120 frames, dawn to dusk |

## Output Gallery

### Comic Page
![Comic](../docs/images/demo_comic.png)

### Quote Card
![Quote](../docs/images/demo_quote.png)

### Shape Gallery
![Shapes](../docs/images/demo_shapes.png)

## Using Templates

Each template is a reusable function:

```python
from demo.08_social_posts import instagram_quote

drawing = instagram_quote(
    quote="Your quote here",
    author="Author Name",
    style="dark"  # minimal, dark, or warm
)
```

### Available Templates

**07_youtube_thumbnail.py:**
- `create_thumbnail(title, subtitle, style)` — styles: tech, gaming, business, creative

**08_social_posts.py:**
- `instagram_quote(quote, author, style)` — 1080×1080
- `instagram_announcement(headline, subtext, cta)` — 1080×1080
- `twitter_header(brand_name, tagline)` — 1500×500
- `linkedin_post(stat_number, stat_label, context)` — 1200×628

**10_covers_infographic.py:**
- `podcast_cover(title, subtitle, episode_num)` — 1400×1400
- `album_cover(artist, album_title, style)` — 1500×1500
- `infographic_stats(title, stats)` — 800×1200

## AI Demo

Requires [Ollama](https://ollama.ai):

```bash
ollama pull mistral:7b-instruct-v0.3-q4_0
export OLLAMA_URL=http://your-server:11434  # if remote
python 04_ai_pipeline.py
```
