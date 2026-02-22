"""
AI Integration Module
Uses Llama 3.3 on DGX Spark for natural language → JSON conversion
"""
import httpx
import json
import os
from typing import Optional

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://192.168.1.153:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.3:70b")

SYSTEM_PROMPT = """You are a drawing API assistant. Convert natural language descriptions into JSON drawing commands.

RULES:
1. Return ONLY valid JSON - no explanations, no markdown code blocks
2. Use ACTUAL NUMBERS for all coordinates and sizes (not variables like N)
3. Default canvas: 800x600 unless specified
4. All coordinates are in pixels from top-left origin

Element types:
- rect: {type:"rect", x:100, y:100, width:200, height:150, fill:"#3498db", stroke:"#000", stroke_width:2}
- circle: {type:"circle", x:400, y:300, radius:50, fill:"#e74c3c"}
- text: {type:"text", x:400, y:300, text:"Hello", font_size:32, fill:"#ffffff", align:"center"}
- gradient_rect: {type:"gradient_rect", x:0, y:0, width:800, height:600, colors:["#ff7e5f","#feb47b"], angle:45}
- effect_text: {type:"effect_text", x:400, y:300, text:"Title", effect:"shadow", font_size:48, fill:"#fff"}

Output format:
{"canvas":{"width":800,"height":600,"background":"#ffffff"},"elements":[...]}

IMPORTANT: All x, y, width, height, radius, font_size values MUST be actual integers like 100, 400, 32 - NOT placeholders."""


async def generate_drawing_json(prompt: str, model: str = DEFAULT_MODEL) -> dict:
    """Convert natural language to drawing JSON using Llama"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,  # Lower for more deterministic output
                        "num_predict": 2048,
                    }
                }
            )
            response.raise_for_status()
            
            result = response.json()
            raw_text = result.get("response", "")
            
            # Extract JSON from response
            json_str = extract_json(raw_text)
            return json.loads(json_str)
            
        except httpx.HTTPError as e:
            raise Exception(f"Ollama API error: {e}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON from AI: {e}\nRaw: {raw_text[:500]}")


def extract_json(text: str) -> str:
    """Extract JSON object from AI response"""
    # Try to find JSON object
    text = text.strip()
    
    # Remove markdown code blocks
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]
    
    # Find JSON boundaries
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON object found")
    
    # Find matching closing brace
    depth = 0
    for i, char in enumerate(text[start:], start):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:i+1]
    
    raise ValueError("Unclosed JSON object")


async def refine_drawing(current_json: dict, refinement: str, model: str = DEFAULT_MODEL) -> dict:
    """Refine an existing drawing based on natural language instructions"""
    
    refine_prompt = f"""Current drawing JSON:
{json.dumps(current_json, indent=2)}

User wants to: {refinement}

Return the modified JSON with the requested changes applied.
Return ONLY the complete modified JSON, no explanation."""
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": refine_prompt,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 4096,
                    }
                }
            )
            response.raise_for_status()
            
            result = response.json()
            raw_text = result.get("response", "")
            json_str = extract_json(raw_text)
            return json.loads(json_str)
            
        except Exception as e:
            raise Exception(f"Refinement failed: {e}")


async def describe_image_to_elements(description: str, style: str = "comic", 
                                     model: str = DEFAULT_MODEL) -> dict:
    """Convert scene description to comic panel elements"""
    
    scene_prompt = f"""Create a {style}-style comic panel from this scene description:

"{description}"

Generate drawing elements that represent this scene. Include:
- Background elements (rectangles, gradients)
- Character placeholders (circles/ellipses for heads, rectangles for bodies)
- Speech bubbles if dialogue is implied
- Action lines or effects if needed

Return JSON with canvas and elements array."""
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": scene_prompt,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "num_predict": 4096,
                    }
                }
            )
            response.raise_for_status()
            
            result = response.json()
            raw_text = result.get("response", "")
            json_str = extract_json(raw_text)
            return json.loads(json_str)
            
        except Exception as e:
            raise Exception(f"Scene generation failed: {e}")


# Template generation with randomization
TEMPLATES = {
    "social_post": {
        "canvas": {"width": 1080, "height": 1080, "background": "#ffffff"},
        "placeholders": ["background_gradient", "main_text", "accent_shape"]
    },
    "youtube_thumbnail": {
        "canvas": {"width": 1280, "height": 720, "background": "#1a1a2e"},
        "placeholders": ["background", "title_text", "face_circle", "badge"]
    },
    "comic_panel": {
        "canvas": {"width": 800, "height": 600, "background": "#ffffff"},
        "placeholders": ["panel_border", "background", "speech_bubble"]
    },
    "meme": {
        "canvas": {"width": 800, "height": 800, "background": "#ffffff"},
        "placeholders": ["top_text", "bottom_text", "image_area"]
    }
}


async def generate_from_template(template_name: str, customization: str,
                                  model: str = DEFAULT_MODEL) -> dict:
    """Generate drawing from template with AI customization"""
    
    if template_name not in TEMPLATES:
        raise ValueError(f"Unknown template: {template_name}. Available: {list(TEMPLATES.keys())}")
    
    template = TEMPLATES[template_name]
    
    template_prompt = f"""Using this template structure:
Canvas: {template['canvas']}
Required elements: {', '.join(template['placeholders'])}

User customization: "{customization}"

Generate a complete drawing JSON that follows this template structure
and incorporates the user's customization. Include actual element definitions
for each placeholder with appropriate values."""
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": template_prompt,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "num_predict": 4096,
                    }
                }
            )
            response.raise_for_status()
            
            result = response.json()
            raw_text = result.get("response", "")
            json_str = extract_json(raw_text)
            return json.loads(json_str)
            
        except Exception as e:
            raise Exception(f"Template generation failed: {e}")


async def check_ollama_health() -> dict:
    """Check if Ollama is reachable and get available models"""
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            # Check tags endpoint
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            response.raise_for_status()
            
            models = response.json().get("models", [])
            model_names = [m.get("name", "unknown") for m in models]
            
            return {
                "status": "healthy",
                "url": OLLAMA_URL,
                "models": model_names,
                "default_model": DEFAULT_MODEL
            }
        except Exception as e:
            return {
                "status": "unreachable",
                "url": OLLAMA_URL,
                "error": str(e)
            }
