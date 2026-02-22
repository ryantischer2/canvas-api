#!/usr/bin/env python3
"""
Demo 18: Template Tests

Tests the pre-built templates:
- Movie poster
- YouTube thumbnail  
- Comic page
- Social quote
- Infographic stat
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


def test_movie_poster():
    """Test movie poster template"""
    elements = [{
        'type': 'template',
        'template': 'movie_poster',
        'title': 'ROBOT WARS',
        'tagline': 'The machines are rising...',
        'style': 'scifi',
        'rating': 'PG-13',
        'credits': [
            'DIRECTED BY JOHN SMITH',
            'STARRING JANE DOE • BOB WILSON',
            'A BLOCKBUSTER PRODUCTION © 2026'
        ]
    }]
    
    canvas = CanvasConfig(width=600, height=900, background='#000000')
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/18_template_movie_poster.png')
    print('✅ Saved output/18_template_movie_poster.png')


def test_youtube_thumbnail():
    """Test YouTube thumbnail template"""
    elements = [{
        'type': 'template',
        'template': 'youtube_thumbnail',
        'title': 'YOU WON\'T BELIEVE THIS!',
        'subtitle': 'Watch until the end...',
        'style': 'reaction',
        'arrow': True,
        'circle': True
    }]
    
    canvas = CanvasConfig(width=1280, height=720, background='#000000')
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/18_template_youtube.png')
    print('✅ Saved output/18_template_youtube.png')


def test_comic_page():
    """Test comic page template"""
    elements = [{
        'type': 'template',
        'template': 'comic_page',
        'layout': 'action',
        'gutter': 12,
        'panels': [
            {'text': 'Meanwhile...'},
            {'sfx': 'CRASH!'},
            {'text': 'Look out!'},
            {'sfx': 'BOOM!'}
        ]
    }]
    
    canvas = CanvasConfig(width=600, height=800, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/18_template_comic.png')
    print('✅ Saved output/18_template_comic.png')


def test_social_quote():
    """Test social quote template"""
    elements = [{
        'type': 'template',
        'template': 'social_quote',
        'quote': 'The only way to do great work is to love what you do.',
        'author': '— Steve Jobs',
        'style': 'gradient'
    }]
    
    canvas = CanvasConfig(width=1080, height=1080, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/18_template_quote.png')
    print('✅ Saved output/18_template_quote.png')


def test_infographic():
    """Test infographic stat template"""
    elements = [{
        'type': 'template',
        'template': 'infographic_stat',
        'stat': '87%',
        'label': 'Customer Satisfaction',
        'color': '#27ae60',
        'style': 'circle'
    }]
    
    canvas = CanvasConfig(width=400, height=400, background='#ffffff')
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/18_template_infographic.png')
    print('✅ Saved output/18_template_infographic.png')


def main():
    import os
    os.makedirs('output', exist_ok=True)
    
    print('\n🎨 Template Tests\n')
    
    test_movie_poster()
    test_youtube_thumbnail()
    test_comic_page()
    test_social_quote()
    test_infographic()
    
    print('\n✨ All template tests complete!')


if __name__ == '__main__':
    main()
