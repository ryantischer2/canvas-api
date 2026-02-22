#!/bin/bash
# Run all Canvas API demos

set -e

echo "╔══════════════════════════════════════════════╗"
echo "║       Canvas API - Demo Suite                ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"
mkdir -p output

echo "Running demos..."
echo ""

for demo in 01_shapes 02_gradients 03_text_effects 05_animation 06_filters 07_youtube_thumbnail 08_social_posts 09_comic_page 10_covers_infographic 11_comic_dog_hero; do
    echo "━━━ ${demo}.py ━━━"
    python ${demo}.py
    echo ""
done

# AI demo (requires Ollama)
echo "━━━ AI Demo (requires Ollama) ━━━"
python 04_ai_pipeline.py || echo "⚠️  AI demo failed (Ollama may not be available)"
echo ""

# Movie generation (takes ~2 minutes)
echo "━━━ Movie Generator (120 frames, ~2 min) ━━━"
echo "Skipping by default. Run manually: python 12_movie_generator.py"
# python 12_movie_generator.py
echo ""

echo "╔══════════════════════════════════════════════╗"
echo "║             All demos complete!              ║"
echo "╚══════════════════════════════════════════════╝"
echo ""
echo "Output: $(pwd)/output/"
ls output/*.png output/*.gif 2>/dev/null | wc -l | xargs echo "Files generated:"
