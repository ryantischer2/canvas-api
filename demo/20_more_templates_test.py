#!/usr/bin/env python3
"""Demo 20: Phase 4 - More Templates"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.routers.draw import render_drawing, DrawRequest, CanvasConfig

def test_business_card():
    elements = [{
        'type': 'template',
        'template': 'business_card',
        'name': 'Ryan Tischer',
        'title': 'Solutions Architect',
        'company': 'NVIDIA',
        'email': 'ryan@nvidia.com',
        'phone': '+1 (555) 123-4567',
        'website': 'nvidia.com',
        'style': 'modern',
        'accent_color': '#76b900'
    }]
    canvas = CanvasConfig(width=350, height=200)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/20_business_card.png')
    print('✅ Business card')

def test_album_cover():
    elements = [{
        'type': 'template',
        'template': 'album_cover',
        'title': 'MIDNIGHT RUN',
        'artist': 'Synthwave Dreams',
        'style': 'synthwave'
    }]
    canvas = CanvasConfig(width=500, height=500)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/20_album_cover.png')
    print('✅ Album cover')

def test_event_flyer():
    elements = [{
        'type': 'template',
        'template': 'event_flyer',
        'event_name': 'TECH SUMMIT',
        'date': 'March 15, 2026',
        'time': '9:00 AM - 5:00 PM',
        'venue': 'Convention Center',
        'style': 'corporate'
    }]
    canvas = CanvasConfig(width=400, height=600)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/20_event_flyer.png')
    print('✅ Event flyer')

def test_meme():
    elements = [{
        'type': 'template',
        'template': 'meme',
        'top_text': 'When the code works',
        'bottom_text': 'On the first try',
        'style': 'impact'
    }]
    canvas = CanvasConfig(width=500, height=500)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/20_meme.png')
    print('✅ Meme')

def test_logo():
    elements = [{
        'type': 'template',
        'template': 'logo_text',
        'text': 'CANVAS',
        'style': 'tech'
    }]
    canvas = CanvasConfig(width=400, height=200)
    request = DrawRequest(canvas=canvas, elements=elements)
    img = render_drawing(request)
    img.save('output/20_logo.png')
    print('✅ Logo')

def main():
    import os
    os.makedirs('output', exist_ok=True)
    print('\n🎨 Phase 4: More Templates\n')
    test_business_card()
    test_album_cover()
    test_event_flyer()
    test_meme()
    test_logo()
    print('\n✅ Phase 4 complete!')

if __name__ == '__main__':
    main()
