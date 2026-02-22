#!/usr/bin/env python3
"""
Demo 05: AI Pipeline
Full natural language → image generation using Llama 3.3.
This demonstrates the AI integration capabilities.

Requirements:
- Ollama running at OLLAMA_URL (default: http://192.168.1.153:11434)
- llama3.3:70b or mistral:7b-instruct-v0.3-q4_0 model available
"""
import sys
import asyncio
import os
sys.path.insert(0, '..')

from app.ai import generate_drawing_json, check_ollama_health
from app.routers.draw import render_drawing, DrawRequest, CanvasConfig


async def demo_ai_generation():
    """Generate images from natural language descriptions"""
    
    # Check Ollama connection
    print("🔍 Checking AI backend...")
    health = await check_ollama_health()
    
    if health['status'] != 'healthy':
        print(f"❌ Ollama not available: {health.get('error', 'Unknown error')}")
        print("   Make sure Ollama is running and accessible.")
        return
    
    print(f"✅ Connected to Ollama at {health['url']}")
    print(f"   Available models: {', '.join(health['models'][:3])}...")
    
    # Use faster model for demos (or llama3.3:70b for better quality)
    model = "mistral:7b-instruct-v0.3-q4_0"
    if "llama3.3:70b" in health['models']:
        # Uncomment for higher quality (slower):
        # model = "llama3.3:70b"
        pass
    
    print(f"   Using model: {model}\n")
    
    # Demo 1: Simple gradient + text
    print("🎨 Demo 1: Gradient background with text...")
    try:
        drawing = await generate_drawing_json(
            "Create an 800x400 image with a gradient background from dark blue (#1a1a2e) to purple (#4a148c). "
            "Add the text 'AI GENERATED' in large white letters centered in the middle.",
            model=model
        )
        
        canvas = CanvasConfig(**drawing.get('canvas', {'width': 800, 'height': 400}))
        img = render_drawing(DrawRequest(canvas=canvas, elements=drawing.get('elements', [])))
        img.save('output/05_ai_demo1_gradient.png')
        print("   ✅ Saved output/05_ai_demo1_gradient.png")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Demo 2: Shapes
    print("\n🎨 Demo 2: Abstract shapes...")
    try:
        drawing = await generate_drawing_json(
            "800x600 white canvas with three shapes: a red circle (radius 60) on the left, "
            "a blue rectangle (150x100) in the center, and a green triangle on the right.",
            model=model
        )
        
        canvas = CanvasConfig(**drawing.get('canvas', {'width': 800, 'height': 600}))
        img = render_drawing(DrawRequest(canvas=canvas, elements=drawing.get('elements', [])))
        img.save('output/05_ai_demo2_shapes.png')
        print("   ✅ Saved output/05_ai_demo2_shapes.png")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Demo 3: Social media post
    print("\n🎨 Demo 3: Social media style post...")
    try:
        drawing = await generate_drawing_json(
            "Create a 1080x1080 social media post with a sunset gradient background (orange to pink). "
            "Add a large emoji-style yellow circle (like a sun) in the upper portion. "
            "At the bottom, add white text saying 'GOOD VIBES ONLY' with font size 48.",
            model=model
        )
        
        canvas = CanvasConfig(**drawing.get('canvas', {'width': 1080, 'height': 1080}))
        img = render_drawing(DrawRequest(canvas=canvas, elements=drawing.get('elements', [])))
        img.save('output/05_ai_demo3_social.png')
        print("   ✅ Saved output/05_ai_demo3_social.png")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Demo 4: Data visualization style
    print("\n🎨 Demo 4: Simple data visualization...")
    try:
        drawing = await generate_drawing_json(
            "Create an 800x500 chart-style image with a dark background (#1e1e1e). "
            "Draw 5 vertical bars of increasing height from left to right, "
            "colors: blue, green, yellow, orange, red. "
            "Add a title 'Monthly Growth' at the top in white.",
            model=model
        )
        
        canvas = CanvasConfig(**drawing.get('canvas', {'width': 800, 'height': 500}))
        img = render_drawing(DrawRequest(canvas=canvas, elements=drawing.get('elements', [])))
        img.save('output/05_ai_demo4_chart.png')
        print("   ✅ Saved output/05_ai_demo4_chart.png")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    print("\n🎉 AI Pipeline demos complete!")
    print("   Check the output/ directory for generated images.")


async def demo_ai_without_ollama():
    """Fallback demo showing what AI would generate (static)"""
    print("⚠️  Running in offline mode (no Ollama connection)")
    print("   Generating sample outputs from predefined JSON...\n")
    
    # Sample 1: What AI would generate for gradient + text
    drawing = {
        'canvas': {'width': 800, 'height': 400, 'background': '#1a1a2e'},
        'elements': [
            {'type': 'gradient', 'x': 0, 'y': 0, 'width': 800, 'height': 400,
             'colors': ['#1a1a2e', '#4a148c'], 'angle': 90},
            {'type': 'text', 'x': 400, 'y': 200, 'text': 'AI GENERATED',
             'font_size': 64, 'fill': '#ffffff', 'align': 'center'}
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/05_ai_demo1_gradient.png')
    print("✅ Saved output/05_ai_demo1_gradient.png (static)")
    
    # Sample 2: Shapes
    drawing = {
        'canvas': {'width': 800, 'height': 600, 'background': '#ffffff'},
        'elements': [
            {'type': 'circle', 'x': 150, 'y': 300, 'radius': 60, 'fill': '#e74c3c'},
            {'type': 'rect', 'x': 325, 'y': 250, 'width': 150, 'height': 100, 'fill': '#3498db'},
            {'type': 'triangle', 'x': 575, 'y': 230, 'size': 120, 'fill': '#2ecc71'}
        ]
    }
    
    canvas = CanvasConfig(**drawing['canvas'])
    img = render_drawing(DrawRequest(canvas=canvas, elements=drawing['elements']))
    img.save('output/05_ai_demo2_shapes.png')
    print("✅ Saved output/05_ai_demo2_shapes.png (static)")
    
    print("\n💡 To enable live AI generation:")
    print("   1. Install Ollama: https://ollama.ai")
    print("   2. Pull a model: ollama pull mistral:7b-instruct-v0.3-q4_0")
    print("   3. Set OLLAMA_URL environment variable if not localhost")


async def main():
    os.makedirs('output', exist_ok=True)
    
    # Try live AI first, fall back to static
    health = await check_ollama_health()
    
    if health['status'] == 'healthy':
        await demo_ai_generation()
    else:
        await demo_ai_without_ollama()


if __name__ == '__main__':
    asyncio.run(main())
